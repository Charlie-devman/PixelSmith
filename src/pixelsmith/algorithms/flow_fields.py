import math

import numpy as np

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen


def generate_flow_field(
    width,
    height,
    seed,
    complexity,
    symmetry,
    palette,
    particle_density=1.0,
    line_length=1.0,
    flow_scale=1.0,
):
    """
    Generate deterministic flow-field artwork.

    Particles follow a mathematical vector field, producing
    intricate curved paths influenced by the selected seed.
    """

    rng = np.random.default_rng(seed)

    image = QImage(
        width,
        height,
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(QColor("#090b14"))

    painter = QPainter(image)
    painter.setRenderHint(
        QPainter.RenderHint.Antialiasing
    )

    painter.setCompositionMode(
        QPainter.CompositionMode.CompositionMode_SourceOver
    )

    complexity = max(1, min(10, int(complexity)))
    symmetry = max(1, min(12, int(symmetry)))

    particle_density = max(0.1, min(3.0, particle_density))
    line_length = max(0.2, min(3.0, line_length))
    flow_scale = max(0.3, min(3.0, flow_scale))

    area = width * height

    particle_count = int(
        (area / 1200) * particle_density
        * (1 + symmetry * 0.08)
    )
    particle_count = max(20, min(particle_count, 18000))

    base_steps = 70 + complexity * 35

    # A nonlinear response makes the Line Length control
    # much more noticeable at both ends of its range.
    steps = int(base_steps * (line_length ** 1.35))
    steps = max(10, min(steps, 900))

    step_size = max(0.8, min(width, height) / 350)

    phase_x = rng.uniform(0, math.tau)
    phase_y = rng.uniform(0, math.tau)
    phase_z = rng.uniform(0, math.tau)

    frequency = (0.012 + complexity * 0.004) * flow_scale

    palette_colours = [
        QColor(colour) for colour in palette
    ]

    painter.setPen(
        QPen(
            QColor("#090b14"),
            1.0,
        )
    )

    for particle in range(particle_count):

        x = rng.uniform(0, width)
        y = rng.uniform(0, height)

        colour_index = int(
            (particle / particle_count) * len(palette_colours)
        )

        colour = QColor(
            palette_colours[
                colour_index % len(palette_colours)
            ]
        )

        colour.setAlpha(
            int(rng.integers(125, 225))
        )

        pen = QPen(colour)
        pen.setWidthF(
            float(rng.uniform(0.65, 1.5))
        )
        pen.setCapStyle(
            Qt.PenCapStyle.RoundCap
        )

        painter.setPen(pen)

        for step in range(steps):

            previous_x = x
            previous_y = y

            nx = x * frequency
            ny = y * frequency

            angle = (
                math.sin(ny * 1.4 + phase_x)
                + math.cos(nx * 1.2 + phase_y)
                + math.sin((nx + ny) * 0.8 + phase_z)
                + math.cos((nx - ny) * 0.6)
            ) * math.pi * 0.5

            angle += (
                math.sin(
                    math.atan2(y - height / 2, x - width / 2)
                    * symmetry
                ) * 0.18
            )

            x += math.cos(angle) * step_size
            y += math.sin(angle) * step_size

            if not (0 <= x < width and 0 <= y < height):
                break

            painter.drawLine(
                int(previous_x),
                int(previous_y),
                int(x),
                int(y),
            )

    painter.end()

    return image
