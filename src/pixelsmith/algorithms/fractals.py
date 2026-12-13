
import numpy as np
from PySide6.QtGui import QImage

from pixelsmith.core.fractal_colour import colourise_fractal


def generate_mandelbrot(
    width,
    height,
    complexity,
    palette,
):
    x = np.linspace(-2.5, 1.0, width)
    y = np.linspace(-1.3, 1.3, height)

    real, imag = np.meshgrid(x, y)
    c = real + 1j * imag

    z = np.zeros_like(c)

    smooth_iterations = np.zeros(c.shape, dtype=np.float32)
    active = np.ones(c.shape, dtype=bool)

    max_iterations = 40 + complexity * 35

    for i in range(max_iterations):
        z[active] = z[active] ** 2 + c[active]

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
