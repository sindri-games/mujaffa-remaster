"""BMW-CAM (`carCam`, 1295): the film from the back seat during a pick-up.

The car's inside is the original's: rear window, both seats in the fabric the
workshop fitted, the camera's frame and its `[rec]` strip. The nine films are
not. Those are jokes drawn here, and each can be replaced: PNG frames in
`carcam/film-N/` (N is 1-9) play instead of joke N. See `carcam/README.md`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import swf_title_extract as T

CLIP = 1295
MASK = 1232
SEAT_BACK, SEAT_FRONT, STRIP = 1242, 1282, 1294
STRIP_FRAMES = 10  # the red dot blinks
BACK = (1233, 1234, SEAT_BACK, 1243)
FRONT = (SEAT_FRONT, 1283, 1284, 1285)
# `workshop.interior` (0 polyester, 1 tiger, 2 skai, 3 zebra) as seat frames.
FABRICS = {0: 3, 1: 1, 2: 4, 3: 2}
WINDOW = (-130.0, -100.0, 260.0, 200.0)
SCALE = 1.5
TICKS = 48  # the clip's frames 2-49, at 12 a second
CELLS = 12  # drawings per joke, four ticks each
IN_FRONT = {9}  # `knep9` plays in front of the seats, the others behind them
JOKES_IN_FRONT = {5, 6, 7, 9}  # a test card, a lens cap and police lights cover the lens
CAPTIONS = {
    1: "En elg? I BMW'en?!",
    2: "Bestemor er med.\nKjør pent, gutten min.",
    3: "Ekte kjærlighet:\nekstra hvitløkssaus.",
    4: "De spiller ludo.\nHun vinner.",
    5: "Fetter'n tapet over\nmed bryllupet sitt.",
    6: "6000 kr, bhaia.\nSeks TUSEN.",
    7: "Onkel politi lurer\npå noe.",
    8: "Wooferen tok\nhele baksetet.",
    9: "Måken stjal\npommes fritesen!",
}
INK = 'stroke="#000" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
RISE = (78, 50, 20, -4, 0, 0, 0, 0, 0, 0, 30, 78)


def _at(x: float, y: float, body: str, turn: float = 0.0, size: float = 1.0) -> str:
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({turn:.2f}) scale({size:.3f})">{body}</g>'


def _eyes(x: float, y: float, gap: float, look: float, shut: bool, r: float = 7.0) -> str:
    out = ""
    for side in (-gap, gap):
        if shut:
            out += f'<path d="M{x + side - r} {y} h{2 * r}" fill="none" {INK}/>'
        else:
            out += f'<circle cx="{x + side}" cy="{y}" r="{r}" fill="#fff" {INK}/><circle cx="{x + side + look}" cy="{y + 1}" r="{r * 0.42}" fill="#000"/>'
    return out


def moose(t: int) -> str:
    chew = 4 if t % 2 else 0
    antler = ('<path d="M10 -28 C30 -30 34 -44 32 -58 L42 -46 L50 -62 L56 -44 L70 -56 L70 -38 L86 -42 '
              f'C80 -18 46 -10 14 -16 Z" fill="#d8b071" {INK}/>')
    body = (f'<path d="M-46 90 C-46 40 -30 20 0 20 C30 20 46 40 46 90 Z" fill="#5d3a1a" {INK}/>{antler}<g transform="scale(-1 1)">{antler}</g>'
            f'<path d="M-24 -12 L-44 -4 L-26 4 Z M24 -12 L44 -4 L26 4 Z" fill="#7a4d24" {INK}/>'
            f'<path d="M-22 -26 C-14 -36 14 -36 22 -26 L24 14 L-24 14 Z" fill="#7a4d24" {INK}/>'
            f'<path d="M-28 {12 + chew} C-32 40 32 40 28 {12 + chew} Z" fill="#5d3a1a" {INK}/>'
            f'<path d="M-24 6 C-34 32 34 32 24 6 C12 -2 -12 -2 -24 6 Z" fill="#a9743c" {INK}/>'
            '<ellipse cx="-9" cy="14" rx="4" ry="3"/><ellipse cx="9" cy="14" rx="4" ry="3"/>')
    return _at(0, -32 + RISE[t], body + _eyes(0, -14, 11, -3 if t < 7 else 3, t == 6), size=0.92)


def grandma(t: int) -> str:
    scold = t >= 7
    needle = 12 if t % 2 else -12
    arms = (f'<path d="M34 34 L52 {-6 - (6 if t % 2 else 0)}" fill="none" stroke="#000" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M34 34 L52 {-6 - (6 if t % 2 else 0)}" fill="none" stroke="#f0c9a0" stroke-width="8" stroke-linecap="round"/>'
            if scold else
            f'<path d="M-26 30 h52 v26 h-52 Z" fill="#e23b3b" {INK}/><path d="M-22 38 h44 M-22 46 h44" stroke="#fff" stroke-width="3"/>'
            f'<path d="M-30 {24 + needle / 3} L8 34 M30 {24 - needle / 3} L-8 34" fill="none" stroke="#444" stroke-width="3"/>')
    mouth = f'<ellipse cx="0" cy="12" rx="6" ry="{6 if t % 2 else 3}" fill="#7a1020" {INK}/>' if scold else f'<path d="M-7 12 Q0 9 7 12" fill="none" {INK}/>'
    body = (f'<path d="M-40 90 C-40 40 -24 26 0 26 C24 26 40 40 40 90 Z" fill="#7b4fa3" {INK}/>'
            f'<circle cx="0" cy="-42" r="13" fill="#e8e8ee" {INK}/>'
            f'<path d="M-30 0 C-36 -44 36 -44 30 0 Z" fill="#e8e8ee" {INK}/>'
            f'<path d="M-24 -8 C-24 32 24 32 24 -8 C16 -20 -16 -20 -24 -8 Z" fill="#f0c9a0" {INK}/>')
    glasses = _eyes(0, -3, 10, 0, t == 4, 8)
    brows = f'<path d="M-20 {-18 if not scold else -17} L-4 {-15 if not scold else -11} M20 {-18 if not scold else -17} L4 {-15 if not scold else -11}" {INK}/>'
    return _at(0, -24, body + glasses + '<path d="M-2 -3 h4" stroke="#000" stroke-width="3"/>' + brows + mouth + arms, size=0.95)


def kebab(t: int) -> str:
    wobble = 4 * math.sin(t * math.pi / 3)
    bands = "".join(f'<path d="M{-30 + abs(i) * 3 - i} {i * 13} q{15 + 6 * math.sin(t * math.pi / 3 + i)} 9 {60 - abs(i) * 6} 0" fill="none" stroke="#6e3310" stroke-width="4" stroke-linecap="round"/>' for i in range(-3, 3))
    hearts = "".join(_at(x, -52 - ((t * 6 + k * 24) % 48), f'<path d="M0 6 C-14 -6 -6 -14 0 -6 C6 -14 14 -6 0 6 Z" fill="#ff3b6b" {INK}/>') for k, x in enumerate((-66, 66, -46)))
    body = (f'<path d="M0 -74 V70" stroke="#000" stroke-width="9"/><path d="M0 -72 V70" stroke="#c9ced6" stroke-width="4"/>'
            f'<path d="M-36 -44 C-30 -56 30 -56 36 -44 C40 -10 30 20 20 60 H-20 C-30 20 -40 -10 -36 -44 Z" fill="#b5652b" {INK}/>{bands}'
            f'<path d="M-34 -46 C-26 -38 -20 -30 -14 -44 C-6 -26 4 -28 8 -44 C16 -34 26 -30 34 -46 C30 -58 -30 -58 -34 -46 Z" fill="#fffbe8" {INK}/>'
            f'<path d="M-36 -26 L26 40" stroke="#000" stroke-width="13"/><path d="M-36 -26 L26 40" stroke="#4a4f5c" stroke-width="8"/>'
            + _eyes(2, -16, 10, 3 * math.sin(t), t in (5, 9)) + f'<path d="M-8 0 Q2 10 12 0" fill="none" {INK}/>')
    return hearts + _at(0, -14, body, wobble)


def ludo(t: int) -> str:
    def player(x: float, hair: str, shirt: str, cap: bool, cheer: bool) -> str:
        lift = -8 if cheer and t % 2 else 0
        top = (f'<path d="M-22 -14 C-22 -36 22 -36 22 -14 Z" fill="{hair}" {INK}/><path d="M12 -16 h22" {INK}/>' if cap else
               f'<path d="M-26 14 C-34 -40 34 -40 26 14 L18 -8 H-18 Z" fill="{hair}" {INK}/>')
        hands = f'<path d="M-24 34 L-38 -14 M24 34 L38 -14" stroke="#000" stroke-width="12" stroke-linecap="round"/><path d="M-24 34 L-38 -14 M24 34 L38 -14" stroke="{shirt}" stroke-width="7" stroke-linecap="round"/>' if cheer else ""
        mouth = f'<path d="M-9 8 Q0 20 9 8 Z" fill="#7a1020" {INK}/>' if cheer else f'<path d="M-7 14 Q0 7 7 14" fill="none" {INK}/>'
        return _at(x, -26 + lift, f'<path d="M-30 90 C-32 6 32 6 30 90 Z" fill="{shirt}" {INK}/>{hands}'
                   f'<path d="M-20 -10 C-22 28 22 28 20 -10 Z" fill="{"#8a5a34" if cap else "#f0c9a0"}" {INK}/>{top}' + _eyes(0, -3, 8, -2 if x > 0 else 2, t == 7, 6) + mouth)
    won = t >= 6
    board = _at(0, -14, f'<path d="M-32 -20 H32 V22 H-32 Z" fill="#fff" {INK}/><path d="M-32 -20 h24 v16 h-24 Z" fill="#e23b3b"/><path d="M8 -20 h24 v16 h-24 Z" fill="#2f9e44"/>'
                      '<circle cx="-20" cy="-12" r="4" fill="#fff"/><circle cx="20" cy="-12" r="4" fill="#fff"/>')
    slide = (0, 0, 0, 0, 60, 150, 300, 300, 300, 300, 300, 300)[t]
    bar = f'<rect x="{-112 + slide}" y="-66" width="224" height="62" fill="#000"/>'
    return player(-66, "#d42a2a", "#f4f4f4", True, False) + player(66, "#ffd84a", "#ff8ad0", False, won) + board + bar


def no_signal(t: int) -> str:
    colors = ("#f4f4f4", "#ffe14a", "#4ae0e0", "#4ade5a", "#e04ad6", "#e23b3b", "#3b52e2")
    roll = (t * 17) % 200
    bars = "".join(f'<rect x="{-130 + i * 37.2:.1f}" y="-100" width="37.6" height="200" fill="{c}"/>' for i, c in enumerate(colors))
    return (bars + f'<rect x="-130" y="{roll - 112}" width="260" height="24" fill="#fff" opacity="0.35"/>'
            f'<rect x="-96" y="-44" width="192" height="60" fill="#000"/>')


def lens_cap(t: int) -> str:
    return ('<rect x="-130" y="-100" width="260" height="200" fill="#16181c"/><circle cx="0" cy="-14" r="78" fill="#23262d"/>'
            f'<circle cx="0" cy="-14" r="66" fill="none" stroke="#3a3f49" stroke-width="4"/>')


def police(t: int) -> str:
    blue = t % 2 == 0
    # In the rear window (its glass is y -78..-31), so the seats' tops hide the rest.
    drop = (60, 36, 12, 0, 0, 0, 0, 0, 0, 0, 0, 0)[t]
    sweep = -62 + 124 * (0.5 - 0.5 * math.cos(t * math.pi / 5.5))
    man = (f'<path d="M-44 60 C-44 26 44 26 44 60 Z" fill="#1d2b52" {INK}/><path d="M-22 -10 C-24 30 24 30 22 -10 Z" fill="#f0c9a0" {INK}/>'
           f'<path d="M-30 -12 C-32 -32 32 -32 30 -12 Z" fill="#1d2b52" {INK}/><path d="M-26 -12 H26 L20 -5 H-20 Z" fill="#000"/>'
           '<circle cx="0" cy="-20" r="5" fill="#ffd84a" stroke="#000" stroke-width="2"/>' + _eyes(0, 2, 9, 3 if sweep > 0 else -3, False, 6)
           + f'<path d="M-13 14 C-8 8 8 8 13 14 C6 18 -6 18 -13 14 Z" fill="#5d3a1a" {INK}/>')
    glow = f'<rect x="-130" y="-100" width="260" height="200" fill="{"#1746ff" if blue else "#050a24"}" opacity="{0.38 if blue else 0.5}"/>'
    beam = f'<path d="M30 -28 L{sweep - 34:.1f} 62 H{sweep + 34:.1f} Z" fill="#fff7b0" opacity="0.55"/>'
    clip = '<clipPath id="glass"><path d="M-99 -30 C-92 -74 -60 -80 0 -80 C60 -80 84 -70 90 -30 Z"/></clipPath>'
    return f'<defs>{clip}</defs>{glow}<g clip-path="url(#glass)">{_at(0, -46 + drop, man)}</g>' + (beam if drop == 0 else "")


def woofer(t: int) -> str:
    beat = t % 3 == 0
    cone = 30 if beat else 25
    shake = 3 if beat else 0
    rings = "".join(f'<path d="M{s * (88 + k * 14)} -60 q{s * 14} 32 0 64" fill="none" stroke="#ffd84a" stroke-width="5" stroke-linecap="round"/>' for s in (-1, 1) for k in range(1 + (t % 3)))
    def speaker(x: float) -> str:
        return (f'<circle cx="{x}" cy="-28" r="36" fill="#3b3f48" {INK}/><circle cx="{x}" cy="-28" r="{cone}" fill="#17191d" {INK}/>'
                f'<circle cx="{x}" cy="-28" r="{cone * 0.42:.1f}" fill="#c9ced6" {INK}/>')
    return rings + _at(0, -shake, f'<rect x="-84" y="-72" width="168" height="150" rx="8" fill="#6a4fb0" {INK}/>' + speaker(-41) + speaker(41))


def seagull(t: int) -> str:
    fries = t >= 4
    lunge = (150, 70, 10, -8, 0, 0, 3, 0, 3, 0, 60, 160)[t]
    stick = "".join(f'<path d="M{-62 - k * 5} {4 + k * 7} l-26 {-10 + k * 8}" stroke="#000" stroke-width="10" stroke-linecap="round"/><path d="M{-62 - k * 5} {4 + k * 7} l-26 {-10 + k * 8}" stroke="#ffd84a" stroke-width="6" stroke-linecap="round"/>' for k in range(3)) if fries else ""
    gape = 0 if fries else 12
    body = (f'<path d="M-4 40 C10 20 60 14 120 50 V160 H-10 Z" fill="#fff" {INK}/><path d="M46 70 C70 44 110 50 130 76 L126 130 C90 130 60 110 46 70 Z" fill="#aab4c2" {INK}/>'
            f'<path d="M-26 -6 C-26 -58 58 -58 56 6 C56 40 44 60 26 70 L-6 56 C6 40 -26 30 -26 -6 Z" fill="#fff" {INK}/>{stick}'
            f'<path d="M-20 {-4 - gape / 2} L-84 {2 - gape} L-80 {12 - gape} L-22 12 Z" fill="#ffb52e" {INK}/><path d="M-22 10 L-70 {13 + gape} L-20 22 Z" fill="#e8951a" {INK}/>'
            f'<circle cx="6" cy="-16" r="13" fill="#ffe14a" {INK}/><circle cx="{2 if t % 4 else 9}" cy="-15" r="5"/><path d="M-10 -34 L20 -28" {INK}/>')
    return _at(14 + lunge, -4, body)


JOKES = {1: moose, 2: grandma, 3: kebab, 4: ludo, 5: no_signal, 6: lens_cap, 7: police, 8: woofer, 9: seagull}
# Words in the pictures: film -> (text, x, y, size, color), centred.
WORDS = {4: [("SENSURERT", 0, -35, 30, "#ffffff")], 5: [("INGEN SIGNAL", 0, -14, 25, "#ffffff")],
         6: [("LINSEDEKSELET", 0, -25, 14, "#8d95a3"), ("ER PÅ", 0, -5, 14, "#8d95a3")]}


def joke_cells(film: int, project: Path) -> list:
    """The twelve drawings of one joke, as pictures of the camera's window."""
    import cairosvg
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont

    x, y, w, h = WINDOW
    size = (round(w * SCALE), round(h * SCALE))
    cells = []
    for t in range(CELLS):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}">{JOKES[film](t)}</svg>'
        cell = Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=size[0], output_height=size[1]))).convert("RGBA")
        slide = (0, 0, 0, 0, 60, 150, 300, 300, 300, 300, 300, 300)[t] if film == 4 else 0
        for words, tx, ty, points, color in WORDS.get(film, []):
            font = ImageFont.truetype(str(project / "fonts/LiberationSans-Bold.ttf"), round(points * SCALE))
            ImageDraw.Draw(cell).text(((tx + slide - x) * SCALE, (ty - y) * SCALE), words, font=font, fill=color, anchor="mm")
        cells.append(cell)
    return cells


def own_cells(folder: Path) -> list:
    """The PNG frames someone put in `carcam/film-N/`, fitted to the window."""
    from PIL import Image

    paths = sorted(folder.glob("*.png"))
    if len(paths) > TICKS:
        raise SystemExit(f"{folder} has {len(paths)} frames; the camera runs for {TICKS}")
    scale = SCALE if len(paths) <= CELLS else 1.0  # keeps the sheet under 2048 px
    size = (round(WINDOW[2] * scale), round(WINDOW[3] * scale))
    return [Image.open(path).convert("RGBA").resize(size, Image.LANCZOS) for path in paths]


def sequence(cells: int) -> list[str]:
    """A cell for each tick, so any number of frames fills the four seconds."""
    return [f"cell-{tick * cells // TICKS:03d}" for tick in range(TICKS)]


def write_sheet(art, name: str, cells: list, window) -> dict:
    from PIL import Image, ImageChops

    columns = math.ceil(math.sqrt(len(cells)))
    rows = math.ceil(len(cells) / columns)
    width, height = cells[0].size
    cover = window.resize((width, height)).getchannel("A")
    sheet = Image.new("RGBA", (columns * width, rows * height))
    for index, cell in enumerate(cells):
        cell.putalpha(ImageChops.multiply(cell.getchannel("A"), cover))
        sheet.paste(cell, (index % columns * width, index // columns * height))
    folder = art.out / "png"
    folder.mkdir(parents=True, exist_ok=True)
    sheet.save(folder / f"{name}.png")
    grid = {"columns": columns, "rows": rows, "size": list(sheet.size), "names": [f"cell-{i:03d}" for i in range(len(cells))]}
    (folder / f"{name}.sheet").write_text(json.dumps({"format_version": 1, "anchor": "center", "grid": grid}, indent=2) + "\n", encoding="utf-8")
    return {"png": f"assets/generated/drive/png/{name}.png", "rect": list(WINDOW), "frames": sequence(len(cells))}


def render(art, drive_frame: int) -> None:
    """Cut the car's inside and draw or load the nine films."""
    from PIL import Image

    placed = {item["character"]: item["matrix"] for item in art.movie.sprite_display(CLIP, 2) if "clip_depth" not in item}
    hole = next(item for item in art.movie.sprite_display(CLIP, 2) if item.get("character") == MASK)
    mask = art.draws(MASK, hole["matrix"])
    for fabric, frame in FABRICS.items():
        for name, parts in (("back", BACK), ("front", FRONT)):
            draws = [draw for part in parts for draw in art.draws(part, placed[part], {part: frame} if part in (SEAT_BACK, SEAT_FRONT) else {})]
            art.masked(f"cam-{name}-{fabric}", draws, mask, pad=0.0)
    art.sheet("cam-strip", [art.draws(STRIP, placed[STRIP], {STRIP: frame}) for frame in range(1, STRIP_FRAMES + 1)])
    x, y = art.placement(drive_frame, CLIP)[4:6]
    # Inside the camera's border, so a film never paints over it.
    window = Image.new("RGBA", (260, 200))
    window.paste((0, 0, 0, 255), (3, 4, 258, 196))
    films = {}
    for film in JOKES:
        folder = art.project / "carcam" / f"film-{film}"
        own = own_cells(folder)
        entry = write_sheet(art, f"cam-film-{film}", own or joke_cells(film, art.project), window)
        note = folder / "caption.txt"
        entry["caption"] = note.read_text(encoding="utf-8").strip() if note.is_file() else ("" if own else CAPTIONS[film])
        entry["front"] = film in (IN_FRONT if own else JOKES_IN_FRONT)
        films[str(film)] = entry
    art.manifest["cam"] = {"at": [round(x, 3), round(y, 3)], "films": films}


def entities(manifest: dict, build, parent: str) -> list[dict]:
    """The camera's group. `build` is `install_drive`, for its scene helpers."""
    cam, objects = manifest["cam"], manifest["objects"]
    out = [build.anchor("drive-cam", "Drive Cam", parent, *cam["at"], disabled=True)]
    for fabric in FABRICS:
        out.append(build.child_sprite(f"drive-cam-back-{fabric}", f"Drive Cam Back {fabric}", objects[f"cam-back-{fabric}"], 33, "drive-cam", disabled=True))
        out.append(build.child_sprite(f"drive-cam-front-{fabric}", f"Drive Cam Front {fabric}", objects[f"cam-front-{fabric}"], 35, "drive-cam", disabled=True))
    out.append(build.sheet_sprite("drive-cam-strip", "Drive Cam Strip", manifest["sheets"]["cam-strip"], 37, "drive-cam", {"rec": (list(range(1, STRIP_FRAMES + 1)), True)}))
    for number, film in cam["films"].items():
        group = f"drive-cam-film-{number}"
        out.append({"id": group, "name": f"Drive Cam Film {number}", "parent": "drive-cam", "transform_3d": build.transform(), "disabled": True})
        layer = 36 if film["front"] else 34
        out.append(build.sheet_sprite(f"{group}-art", f"Drive Cam Film {number} Art", film, layer, group, {"film": (list(range(1, TICKS + 1)), False)}))
        if film["caption"]:
            line = build.text(f"{group}-caption", f"Drive Cam Film {number} Caption", group, 0, 0, 12, [0.0, 0.0, 0.0, 1.0], 38, "left", value=film["caption"])
            line["transform_3d"] = build.transform((round(-46 * build.PX, 4), round(-77 * build.PX, 4), 0.0))
            # The strip is see-through, and tiger or zebra makes black hard to read.
            line["components"]["sindri.text"]["outline"] = {"width": 0.02, "color": [0.72, 1.0, 0.74, 1.0]}
            out.append(line)
    return out
