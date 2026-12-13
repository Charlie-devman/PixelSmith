from pixelsmith.algorithms.spirals import generate_spiral
from pixelsmith.algorithms.fractals import generate_mandelbrot
from pixelsmith.algorithms.julia import generate_julia
from pixelsmith.core.palette import PALETTES


def render_artwork(
    seed,
    complexity,
    symmetry,
    palette_name,
    algorithm_name="Spiral",
    width=1400,
    height=1000,
):
    palette = PALETTES[palette_name]

    if algorithm_name == "Spiral":
        return generate_spiral(
            width=width,
            height=height,
            seed=seed,
            complexity=complexity,
            symmetry=symmetry,
            palette=palette,
        )

    elif algorithm_name == "Mandelbrot":
        return generate_mandelbrot(
            width=width,
            height=height,
            complexity=complexity,
            palette=palette,
        )

    elif algorithm_name == "Julia":
        return generate_julia(
            width=width,
            height=height,
            complexity=complexity,
            palette=palette,
            seed=seed,
        )

    raise ValueError(f"Unknown algorithm: {algorithm_name}")
