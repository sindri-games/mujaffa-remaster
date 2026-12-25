"""The highscore: the original's two pages, with the list in the player's save."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import install_drive as D  # noqa: E402
import swf_title_extract as T  # noqa: E402

TRIP = (ROOT / "scripts/trip_controller.decay").read_text(encoding="utf-8")
MOVIE = T.TitleMovie(ROOT / "mujaffa_3juni_2003.swf")


def test_the_pages_hold_the_fields_the_installer_fills():
    def variables(frame):
        return {MOVIE.edit_texts[i["character"]]["variable"] for i in MOVIE.main_display(frame) if i.get("character") in MOVIE.edit_texts}
    assert "spillerNavn" in variables(D.HISCORE_ENTRY)
    rows = {f"{kind}{row}" for kind in ("navn", "score", "penge") for row in range(1, 6)}
    assert rows <= variables(D.HISCORE_LIST)
    # The SWF's sample names are never baked into the picture.
    assert rows <= D.LIVE_VARIABLES


def test_there_is_a_face_for_every_status():
    assert D.face_frames(MOVIE) == [2, 3, 4, 5, 6]


def test_scores_stay_on_the_device():
    for script in (ROOT / "scripts").glob("*.decay"):
        assert "http" not in script.read_text(encoding="utf-8"), script.name
    assert 'Save.set_number("hi.cool." + at, cool);' in TRIP
    # 682: only a score above the lowest on the list asks for a name.
    assert 'if Game.get("game.cool", 0.0) > best(5.0) {' in TRIP


def test_status_goes_on_to_the_highscore_and_then_the_title():
    assert "if Ui.is_pressed(this.status_go) { open_hiscore(); }" in TRIP
    assert TRIP.count('Scene.go("title.scene.json");') == 1
    assert TRIP.index("if Ui.is_pressed(this.hiscore_next)") < TRIP.index('Scene.go("title.scene.json");')


def test_every_face_is_seen_through_the_clip_mask():
    # Without its mask a face is the whole status figure, running off the page.
    for frame in D.face_frames(MOVIE):
        assert any("clip_depth" in item for item in MOVIE.sprite_display(D.HISCORE_FACE, frame))
    assert "art.masked(f\"face-{tier}\"" in (ROOT / "tools/install_drive.py").read_text(encoding="utf-8")
