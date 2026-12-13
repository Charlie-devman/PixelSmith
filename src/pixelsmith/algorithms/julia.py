
import random

import numpy as np
from PySide6.QtGui import QImage

from pixelsmith.core.fractal_colour import colourise_fractal


def generate_julia(
    width,
    height,
    complexity,
    palette,
    seed,
):
    rng = random.Random(seed)

    parameters = [
        (-0.745, 0.186),
        (-0.123, 0.745),
        (-0.391, -0.587),
        (0.285, 0.010),
        (-0.162, 0.651),
        (0.355, 0.355),
        (-0.701, 0.270),
        (-0.400, 0.600),
    ]

    c_real, c_imag = rng.choice(parameters)
    c = complex(c_real, c_imag)

    aspect = width / height

    x = np.linspace(
        -1.6 * aspect / 1.4,
        1.6 * aspect / 1.4,
        width,
    )
    y = np.linspace(-1.6, 1.6, height)

    real, imag = np.meshgrid(x, y)
    z = real + 1j * imag

    smooth_iterations = np.zeros(z.shape, dtype=np.float32)
    active = np.ones(z.shape, dtype=bool)

    max_iterations = 40 + complexity * 35

    for i in range(max_iterations):
        z[active] = z[active] ** 2 + c

        magnitude = np.abs(z)
        newly_escaped = active & (magnitude > 2.0)

        if np.any(newly_escaped):
            escaped_magnitude = magnitude[newly_escaped]

            smooth = (
                i + 1
                - np.log(np.log(escaped_magnitude)) / np.log(2.0)
            )

            smooth_iterations[newly_escaped] = smooth

        active[newly_escaped] = False

        if not np.any(active):
            break

    escaped = ~active

    rgb = colourise_fractal(
        smooth_iterations,
        escaped,
        max_iterations,
        palette,
    )

    image = QImage(
        rgb.data,
        width,
        height,
        width * 3,
        QImage.Format.Format_RGB888,
    )

    return image.copy()
