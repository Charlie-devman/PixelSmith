from pixelsmith.algorithms.spirals import generate_spiral
from pixelsmith.algorithms.fractals import generate_mandelbrot
from pixelsmith.algorithms.julia import generate_julia
from pixelsmith.algorithms.flow_fields import generate_flow_field
from pixelsmith.algorithms.voronoi import generate_voronoi
from pixelsmith.algorithms.reaction_diffusion import generate_reaction_diffusion
from pixelsmith.core.palette import PALETTES


def render_artwork(
    seed,
    complexity,
    symmetry,
    palette_name,
    algorithm_name="Spiral",
    width=1400,
    height=1000,
    particle_density=1.0,
    line_length=1.0,
    flow_scale=1.0,
    cell_density=1.0,
    feed_rate=0.035,
    kill_rate=0.062,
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


    elif algorithm_name == "Flow Field":
        return generate_flow_field(
            width=width,
            height=height,
            seed=seed,
            complexity=complexity,
            symmetry=symmetry,
            palette=palette,
            particle_density=particle_density,
            line_length=line_length,
            flow_scale=flow_scale,
        )

    elif algorithm_name == "Voronoi":
        return generate_voronoi(
            width=width,
            height=height,
            seed=seed,
            complexity=complexity,
            palette=palette,
            cell_density=cell_density,
        )

    elif algorithm_name == "Reaction-Diffusion":
        return generate_reaction_diffusion(
            width=width,
            height=height,
            seed=seed,
            complexity=complexity,
            palette=palette,
            feed_rate=feed_rate,
            kill_rate=kill_rate,
        )

    raise ValueError(f"Unknown algorithm: {algorithm_name}")
