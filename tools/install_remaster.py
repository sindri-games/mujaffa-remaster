"""Add the alternate renderer after the classic scene installers have run."""
import argparse
import json
from pathlib import Path


def node(key, parent=None, x=250, y=250, w=50, h=50):
    entity = {
        "id": "hd-" + key,
        "name": "HD " + key,
        "transform_3d": {
            "position": [(x - 250) / 50, (250 - y) / 50, 0],
            "rotation": [0, 0, 0, 1],
            "scale": [w / 50, h / 50, 1],
        },
    }
    if parent:
        entity["parent"] = parent
    return entity


def art(key, parent, texture, layer, x, y, w, h):
    entity = node(key, parent, x, y, w, h)
    entity["components"] = {"sindri.sprite": {
        "texture": f"assets/remaster/{texture}.png",
        "layer": layer, "tint": [1, 1, 1, 1],
    }}
    return entity


def install(scene):
    entities = [e for e in scene["entities"] if not e["id"].startswith("hd-")]
    scene["entities"] = entities
    required = {"drive", "drive-stripes", "drive-car", "parity-car", "workshop-view"}
    missing = required.difference(e["id"] for e in entities)
    if missing:
        raise ValueError(f"Run workshop and drive installers first. Missing {sorted(missing)}")

    # Keep all authored layer switches intact, including disabled upgrade variants.
    # Passenger gestures and the crash animation stay above either car.
    for e in entities:
        if e.get("parent") == "parity-car":
            e["parent"] = "hd-garage-parts"
        if e.get("parent") == "drive-car" and e["id"] not in {
            "drive-car-volla", "drive-car-girl", "drive-car-boom"
        }:
            e["parent"] = "hd-drive-parts"

    controller = node("controller")
    controller["components"] = {"sindri.script": {
        "source": "scripts/graphics.decay", "script": "Graphics",
        "properties": {}, "enabled": True,
    }}
    entities.extend([
        controller,
        node("garage-parts", "parity-car"),
        node("drive-parts", "drive-car"),
        art("garage", "workshop-view", "garage", 21, 325, 215, 350, 270),
        art("coupe", "parity-car", "coupe", 32, 313, 252, 304, 171),
        node("district", "drive"),
        art("south", "hd-district", "street", 1, 250, 250, 500, 1000),
        art("north", "hd-district", "street", 1, 250, -750, 500, 1000),
        art("dashes", "drive-stripes", "dashes", 2, 255.6, 250, 6, 840),
        art("overhead", "drive-car", "overhead", 14, 250, 247, 99, 176),
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    project = parser.parse_args().project
    path = project / "main.scene.json"
    scene = json.loads(path.read_text(encoding="utf8"))
    install(scene)
    path.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
