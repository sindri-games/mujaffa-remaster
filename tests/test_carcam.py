"""BMW-CAM: the camera window, its nine jokes and the films that can replace them."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import carcam as C  # noqa: E402
import install_drive as D  # noqa: E402
import swf_title_extract as T  # noqa: E402

DRIVE = (ROOT / "scripts/drive_controller.decay").read_text(encoding="utf-8")
MOVIE = T.TitleMovie(ROOT / "mujaffa_3juni_2003.swf")


def test_the_window_runs_as_long_as_the_original():
    assert D.sprite_frames(MOVIE, C.CLIP) == C.TICKS + 1  # its first frame is empty
    assert D.sprite_frames(MOVIE, C.STRIP) == C.STRIP_FRAMES


def test_the_pick_up_waits_for_the_girl_clip():
    # The script's waits are the lengths of the clips it plays.
    for name in ("ok", "ok2"):
        assert len(D.GIRL_CLIPS[name][0]) == 91
        assert len(D.GIRL_CLIPS[f"{name}-cam"][0]) == 98
    assert "this.pick_hold = 91.0;" in DRIVE and "this.pick_hold = 98.0;" in DRIVE
    # `cam_on` (127) opens the window; it closes 48 ticks later.
    opens = 98 - D.GIRL_CLIPS["ok-cam"][0].index(127)
    assert f"if this.pick_hold == {opens}.0 {{ open_cam(); }}" in DRIVE
    assert f"if this.pick_hold == {opens - C.TICKS}.0 {{ close_cam(); }}" in DRIVE


def test_the_window_never_outlives_the_pick_up():
    for start, end in (("fn begin()", "World.set_active"), ("fn crash()", "sound_crash();")):
        body = DRIVE[DRIVE.index(start):]
        assert "close_cam();" in body[:body.index(end)]


def test_there_are_nine_captioned_jokes():
    assert set(C.JOKES) == set(C.CAPTIONS) == set(range(1, 10))
    for film in C.JOKES:
        cells = C.joke_cells(film, ROOT)
        assert len(cells) == C.CELLS
        assert any(cell.getbbox() for cell in cells)
    assert all(len(line) <= 26 for text in C.CAPTIONS.values() for line in text.split("\n"))


def test_any_number_of_frames_fills_the_film():
    for count in (1, 5, 12, 48):
        ticks = C.sequence(count)
        assert len(ticks) == C.TICKS
        assert ticks[0] == "cell-000" and ticks[-1] == f"cell-{count - 1:03d}"
        assert ticks == sorted(ticks)


def test_own_frames_replace_a_joke(tmp_path):
    from PIL import Image

    assert C.own_cells(tmp_path / "film-1") == []
    for n in range(1, 49):
        Image.new("RGBA", (520, 400), (n, 0, 0, 255)).save(tmp_path / f"{n:02d}.png")
    cells = C.own_cells(tmp_path)
    assert [cell.getpixel((9, 9))[0] for cell in cells] == list(range(1, 49))

    class Art:
        out = tmp_path / "drive"

    entry = C.write_sheet(Art, "cam-film-1", cells, Image.new("RGBA", (260, 200), (0, 0, 0, 255)))
    assert len(set(entry["frames"])) == 48
    # WebGL2 only promises 2048 pixels a side.
    assert max(Image.open(Art.out / "png/cam-film-1.png").size) <= 2048

    Image.new("RGBA", (260, 200)).save(tmp_path / "49.png")
    with pytest.raises(SystemExit):
        C.own_cells(tmp_path)
