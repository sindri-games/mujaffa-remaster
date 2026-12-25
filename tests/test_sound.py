"""The original's sounds: cut by name, started where the original started them."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from swf_car_extract import swf_tags  # noqa: E402
from swf_sounds import ENVELOPES, OUT, SOUNDS, STREAMS, envelope, level_at, timelines  # noqa: E402

SCRIPTS = {path.name: path.read_text(encoding="utf-8") for path in (ROOT / "scripts").glob("*.decay")}
ALL = "\n".join(SCRIPTS.values())
CLIPS = {f"{OUT}/{name}.wav" for name in SOUNDS.values()} | {f"{OUT}/{name}.mp3" for name in STREAMS.values()}
TIMELINES = dict(timelines(*swf_tags(ROOT / "mujaffa_3juni_2003.swf")))


def starts(sprite):
    """(frame, sound id, tag) for each StartSound on a timeline."""
    frame, found = 1, []
    for code, payload in TIMELINES[sprite]:
        if code == 1:
            frame += 1
        elif code == 15:
            found.append((frame, int.from_bytes(payload[:2], "little"), payload))
    return found


def test_scripts_name_exactly_the_clips_that_are_cut():
    named = set(re.findall(rf'"({OUT}/[^"]+)"', ALL))
    assert named == CLIPS


def test_the_clips_are_the_sounds_the_original_starts_there():
    assert (756, 179) in [(f, s) for f, s, _ in starts(None)]
    assert (721, 221) in [(f, s) for f, s, _ in starts(None)]
    assert {s for _, s, _ in starts(1328)} == {887, 888, 889}
    assert [(f, s) for f, s, _ in starts(972)] == [(15, 971)]
    assert {f for f, s, _ in starts(1081) if s == 1079} == {15, 44}


def test_without_a_woofer_the_drive_music_is_quieter():
    quiet, loud = [tag for _, sound, tag in starts(1330) if sound == 1329]
    assert envelope(loud) == []
    assert abs(envelope(quiet)[0][1] - 0.57) < 0.01
    assert "var volume = 0.57;" in SCRIPTS["drive_controller.decay"]
    assert 'Game.get("workshop.audio.woofer", 0.0) > 0.0 { volume = 1.0; }' in SCRIPTS["drive_controller.decay"]


def test_envelopes_are_read_from_the_tag_that_starts_the_sound():
    for sound, (sprite, frame) in ENVELOPES.items():
        tag = next(tag for f, s, tag in starts(sprite) if (f, s) == (frame, sound))
        points = envelope(tag)
        assert len(points) >= 2 and all(0.0 <= level <= 1.0 for _, level in points)
    assert level_at([(0, 1.0), (100, 0.0)], 25) == 0.75
    assert level_at([], 10) == 1.0


def test_sounds_ship_with_an_export():
    pages = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    assert "python mujaffa/tools/swf_sounds.py --project mujaffa" in pages
    # After the installers that write `[assets]`, or they would drop the list.
    assert pages.index("swf_sounds.py") > pages.index("install_workshop_panels.py")
