"""Scene contracts for both renderers, independent of the SWF extraction."""
import copy
import json
from pathlib import Path

from tools.install_remaster import install
from tools.install_title_scene import graphics_menu

ROOT = Path(__file__).resolve().parents[1]


def test_graphics_menu_matches_checked_in_title():
    scene = json.loads((ROOT / "title.scene.json").read_text(encoding="utf8"))
    controls = [e for e in scene["entities"] if e["id"].startswith("hd-")]
    assert controls == graphics_menu()
    assert [e["id"] for e in controls if not e.get("disabled")] == ["hd-settings"]
    for e in controls:
        assert (ROOT / e["components"]["sindri.sprite"]["texture"]).is_file()


def test_install_keeps_upgrade_state_and_animations():
    scene = {"entities": [
        {"id": "drive"}, {"id": "drive-stripes", "parent": "drive"},
        {"id": "workshop-view"}, {"id": "parity-car"},
        {"id": "drive-car", "parent": "drive"},
        {"id": "car-layer-paint", "parent": "parity-car"},
        {"id": "drive-car-heks-2", "parent": "drive-car", "disabled": True},
        {"id": "drive-car-boom", "parent": "drive-car"},
        {"id": "drive-car-girl", "parent": "drive-car"},
        {"id": "drive-car-volla", "parent": "drive-car"},
    ]}
    install(scene)
    once = copy.deepcopy(scene)
    install(scene)
    assert scene == once
    by_id = {e["id"]: e for e in scene["entities"]}
    assert len(by_id) == len(scene["entities"])
    assert by_id["car-layer-paint"]["parent"] == "hd-garage-parts"
    assert by_id["drive-car-heks-2"]["parent"] == "hd-drive-parts"
    assert by_id["drive-car-heks-2"]["disabled"]
    for effect in ("boom", "girl", "volla"):
        assert by_id["drive-car-" + effect]["parent"] == "drive-car"
    for e in by_id.values():
        if "parent" in e:
            assert e["parent"] in by_id
        if "sindri.sprite" in e.get("components", {}):
            assert (ROOT / e["components"]["sindri.sprite"]["texture"]).is_file()

    north = by_id["hd-north"]["transform_3d"]
    south = by_id["hd-south"]["transform_3d"]
    assert north["scale"] == south["scale"]
    assert north["position"][1] - south["position"][1] == south["scale"][1]
