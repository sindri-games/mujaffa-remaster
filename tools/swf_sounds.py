#!/usr/bin/env python3
"""Cut the original's sounds out of the SWF.

Every sound in the movie is MP3. Event sounds (`DefineSound`) are decoded and
trimmed to the exact samples Flash played -- an MP3 carries silence in front
that `SeekSamples` tells the player to skip, which a loop would otherwise
stutter on -- and written as WAV. The two streamed tracks that are used
(Mujaffa's welcome on the main timeline, the BMW driving out of the garage in
clip 875) are their own MP3 frames, joined.

`SOUNDS` names each clip after what it is for; `docs/sound.md` lists where the
original starts it. Needs `ffmpeg` on the path to decode. Run it after the
workshop installers, which write the `[assets]` list this adds to.
"""
from __future__ import annotations

import argparse
import array
import json
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from swf_car_extract import iter_tags, swf_tags  # noqa: E402

OUT = "assets/generated/audio"
RATES = (5512, 11025, 22050, 44100)
MP3 = 2

# DefineSound id -> clip name.
SOUNDS = {
    60: "music-title",      # title, instructions and the map
    179: "arrival",         # "Bhaias Verksted"
    221: "music-garage",    # the workshop (looped) and GAME OVER (once)
    394: "register",        # money leaving `penge` in the workshop
    887: "horn-1",
    888: "horn-2",
    889: "horn-3",
    971: "burnout",
    974: "condom",
    1006: "splat",
    1079: "cousin",
    1131: "greeting",
    1135: "girl-in",
    1148: "girl-no",
    1158: "crash",
    1305: "gold",
    1324: "pick-up",
    1329: "music-drive",
}
# Streamed tracks: None is the main timeline, otherwise the sprite.
STREAMS = {None: "welcome", 875: "drive-away"}
# Sounds whose StartSound carries a volume envelope that belongs to the clip
# itself, and the tag path (sprite or None, frame) it is started from.
ENVELOPES = {179: (None, 756), 1006: (1007, 2)}


def timelines(raw: bytes, offset: int):
    """(sprite id or None, its tags) for the main timeline and every sprite."""
    main = list(iter_tags(raw, offset))
    yield None, main
    for code, payload in main:
        if code == 39:
            yield struct.unpack_from("<H", payload)[0], list(iter_tags(payload, 4))


def envelope(start: bytes) -> list[tuple[int, float]]:
    """A StartSound tag's envelope: (44.1 kHz sample, level), both sides averaged."""
    flags = start[2]
    cursor = 3 + (4 if flags & 1 else 0) + (4 if flags & 2 else 0) + (2 if flags & 4 else 0)
    if not flags & 8:
        return []
    points = []
    for index in range(start[cursor]):
        position, left, right = struct.unpack_from("<IHH", start, cursor + 1 + index * 8)
        points.append((position, (left + right) / 65536.0))
    return points


def level_at(points: list[tuple[int, float]], position: float) -> float:
    if not points:
        return 1.0
    if position <= points[0][0]:
        return points[0][1]
    for (p0, l0), (p1, l1) in zip(points, points[1:]):
        if position <= p1:
            return l0 + (l1 - l0) * (position - p0) / max(p1 - p0, 1)
    return points[-1][1]


def decode(mp3: bytes, rate: int) -> array.array:
    done = subprocess.run(
        ["ffmpeg", "-v", "error", "-flags2", "+skip_manual", "-f", "mp3", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "-ar", str(rate), "pipe:1"],
        input=mp3, capture_output=True, check=True)
    samples = array.array("h")
    samples.frombytes(done.stdout)
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def write_wav(path: Path, samples: array.array, rate: int) -> None:
    if sys.byteorder == "big":
        samples = array.array("h", samples)
        samples.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples.tobytes())


def extract(swf: Path, out: Path) -> dict:
    if shutil.which("ffmpeg") is None:
        raise SystemExit("swf_sounds.py needs ffmpeg to decode the original's MP3s")
    raw, offset = swf_tags(swf)
    clips = dict(timelines(raw, offset))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    points: dict[int, list] = {}
    for sound, (sprite, frame) in ENVELOPES.items():
        at = 1
        for code, payload in clips[sprite]:
            if code == 1:
                at += 1
            elif code == 15 and at == frame and struct.unpack_from("<H", payload)[0] == sound:
                points[sound] = envelope(payload)
        if not points.get(sound):
            raise SystemExit(f"sound {sound} has no envelope at {sprite}/{frame}")

    manifest: dict = {"source": swf.name, "sounds": {}}
    for code, payload in clips[None]:
        if code != 14:
            continue
        sound, info, count = struct.unpack_from("<HBI", payload)
        name = SOUNDS.get(sound)
        if name is None:
            continue
        if info >> 4 != MP3:
            raise SystemExit(f"sound {sound} is not MP3")
        rate = RATES[(info >> 2) & 3]
        seek = struct.unpack_from("<h", payload, 7)[0]
        samples = decode(payload[9:], rate)[seek : seek + count]
        # The last MP3 frame can end a little short of the declared count.
        if count - len(samples) > 1152 * 2:
            raise SystemExit(f"sound {sound} decoded to {len(samples)} of {count} samples")
        if sound in points:
            step = 44100 / rate
            samples = array.array("h", (int(v * level_at(points[sound], i * step)) for i, v in enumerate(samples)))
        write_wav(out / f"{name}.wav", samples, rate)
        manifest["sounds"][name] = {"character": sound, "file": f"{name}.wav", "seconds": round(len(samples) / rate, 3)}

    for sprite, name in STREAMS.items():
        frame, first, last, body = 1, None, None, bytearray()
        for code, payload in clips[sprite]:
            if code == 1:
                frame += 1
            elif code == 19 and len(payload) >= 4:
                first = first or frame
                last = frame
                body += payload[4:]   # sample count, seek
        if first is None:
            raise SystemExit(f"no sound is streamed on {sprite or 'the main timeline'}")
        (out / f"{name}.mp3").write_bytes(bytes(body))
        manifest["sounds"][name] = {"stream": sprite or "main", "file": f"{name}.mp3", "first_frame": first, "last_frame": last}

    missing = set(SOUNDS.values()) - set(manifest["sounds"])
    if missing:
        raise SystemExit(f"sounds missing from the SWF: {sorted(missing)}")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def include(project: Path, manifest: dict) -> None:
    """List the sounds under `[assets] include`: only scripts name them, and an
    export gathers what scenes name."""
    config = project / "sindri.toml"
    head, _, tail = config.read_text(encoding="utf-8").partition("\n[assets]\ninclude = ")
    listed = json.loads(tail.strip()) if tail else []
    sounds = (f"{OUT}/{sound['file']}" for sound in manifest["sounds"].values())
    listed = sorted({*listed, *sounds})
    config.write_text(head.rstrip() + "\n\n[assets]\ninclude = " + json.dumps(listed, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", type=Path, default=Path("."))
    args = ap.parse_args()
    project = args.project.resolve()
    manifest = extract(project / "mujaffa_3juni_2003.swf", project / OUT)
    include(project, manifest)
    print(f"cut {len(manifest['sounds'])} original sounds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
