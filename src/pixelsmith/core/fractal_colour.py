
import numpy as np


def colourise_fractal(smooth_iterations, escaped, max_iterations, palette):
    palette_rgb = np.array(
        [
            [int(colour[j:j + 2], 16) for j in (1, 3, 5)]
            for colour in palette
        ],
        dtype=np.float32,
    )

    # Normalise smooth escape values.
    values = np.clip(
        smooth_iterations / max_iterations,
        0.0,
        1.0,
    )

    # Map values across the selected palette.
    positions = values * (len(palette_rgb) - 1)

    lower = np.floor(positions).astype(int)
    upper = np.minimum(lower + 1, len(palette_rgb) - 1)

    fraction = (positions - lower)[..., None]

    rgb = (
        palette_rgb[lower] * (1.0 - fraction)
        + palette_rgb[upper] * fraction
    )

    # Give points that never escaped a dark background.
    rgb[~escaped] = [5, 5, 15]

    return np.ascontiguousarray(
        np.clip(rgb, 0, 255).astype(np.uint8)
    )
