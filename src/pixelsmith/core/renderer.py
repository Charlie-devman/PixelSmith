
from pixelsmith.algorithms.spirals import generate_spiral
from pixelsmith.core.palette import PALETTES


def render_artwork(
    seed,
    complexity,
    symmetry,
    palette_name,
    width=1400,
    height=1000,
):
    palette = PALETTES[palette_name]

    return generate_spiral(
        width=width,
        height=height,
        seed=seed,
        complexity=complexity,
        symmetry=symmetry,
        palette=palette,
    )
