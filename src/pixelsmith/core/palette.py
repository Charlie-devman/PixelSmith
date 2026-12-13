from pathlib import Path
import json


PALETTE_FILE = Path.home() / ".pixelsmith" / "custom_palettes.json"


PALETTES = {
    "Neon Dreams": [
        "#ff00cc",
        "#8b5cf6",
        "#00d4ff",
        "#00ff99",
    ],
    "Sunset": [
        "#ff512f",
        "#dd2476",
        "#ff9966",
        "#ffcc33",
    ],
    "Ocean": [
        "#0077b6",
        "#00b4d8",
        "#48cae4",
        "#90e0ef",
    ],
    "Forest": [
        "#386641",
        "#6a994e",
        "#a7c957",
        "#f2e8cf",
    ],
    "Monochrome": [
        "#ffffff",
        "#c4c4c4",
        "#858585",
        "#eeeeee",
    ],
    "Cyberpunk": [
        "#ff003c",
        "#00f5ff",
        "#ff00ff",
        "#ffff00",
    ],
}


def load_custom_palettes():

    if not PALETTE_FILE.exists():
        return {}

    try:
        with open(PALETTE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return {}

        return {
            name: colours
            for name, colours in data.items()
            if (
                isinstance(name, str)
                and isinstance(colours, list)
                and len(colours) >= 2
                and all(
                    isinstance(colour, str)
                    and len(colour) == 7
                    and colour.startswith("#")
                    for colour in colours
                )
            )
        }

    except (OSError, json.JSONDecodeError):
        return {}


def save_custom_palettes(custom_palettes):

    PALETTE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(PALETTE_FILE, "w", encoding="utf-8") as file:
        json.dump(
            custom_palettes,
            file,
            indent=4,
        )


CUSTOM_PALETTES = load_custom_palettes()

PALETTES.update(CUSTOM_PALETTES)