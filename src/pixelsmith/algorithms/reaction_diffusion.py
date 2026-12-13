import numpy as np

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QColor


def generate_reaction_diffusion(
    width,
    height,
    seed,
    complexity,
    palette,
    feed_rate=0.035,
    kill_rate=0.062,
):
    """
    Generate organic patterns using the Gray-Scott
    reaction-diffusion model.
    """

    rng = np.random.default_rng(seed)

    complexity = max(1, min(10, int(complexity)))

    # Keep simulation resolution manageable while
    # preserving enough detail for large exports.
    scale = min(1.0, 520 / max(width, height))

    sim_width = max(32, int(width * scale))
    sim_height = max(32, int(height * scale))

    # Chemical concentrations.
    u = np.ones((sim_height, sim_width), dtype=np.float32)
    v = np.zeros((sim_height, sim_width), dtype=np.float32)

    # Randomly seed small chemical reaction zones.
    yy, xx = np.ogrid[:sim_height, :sim_width]

    seed_count = 12 + complexity * 4

    for _ in range(seed_count):
        cx = int(rng.integers(0, sim_width))
        cy = int(rng.integers(0, sim_height))
        radius = int(rng.integers(3, 9))

        mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= radius ** 2

        v[mask] = 0.9
        u[mask] = 0.5

    # Gray-Scott simulation parameters.
    diffusion_u = 0.16
    diffusion_v = 0.08

    feed_rate = max(0.010, min(0.080, float(feed_rate)))
    kill_rate = max(0.030, min(0.080, float(kill_rate)))

    iterations = 450 + complexity * 55

    def laplacian(array):
        return (
            -array
            + 0.20 * (
                np.roll(array, 1, axis=0)
                + np.roll(array, -1, axis=0)
                + np.roll(array, 1, axis=1)
                + np.roll(array, -1, axis=1)
            )
            + 0.05 * (
                np.roll(np.roll(array, 1, axis=0), 1, axis=1)
                + np.roll(np.roll(array, 1, axis=0), -1, axis=1)
                + np.roll(np.roll(array, -1, axis=0), 1, axis=1)
                + np.roll(np.roll(array, -1, axis=0), -1, axis=1)
            )
        )

    for _ in range(iterations):
        lap_u = laplacian(u)
        lap_v = laplacian(v)

        reaction = u * v * v

        du = (
            diffusion_u * lap_u
            - reaction
            + feed_rate * (1 - u)
        )

        dv = (
            diffusion_v * lap_v
            + reaction
            - (feed_rate + kill_rate) * v
        )

        u += du
        v += dv

        np.clip(u, 0.0, 1.0, out=u)
        np.clip(v, 0.0, 1.0, out=v)

    # Map chemical concentration to the selected palette.
    colours = np.array(
        [
            [
                int(colour[i:i + 2], 16)
                for i in (1, 3, 5)
            ]
            for colour in palette
        ],
        dtype=np.float32,
    )

    lower, upper = np.percentile(v, [1, 99])

    if upper - lower < 1e-6:
        normalized = np.zeros_like(v)
    else:
        normalized = np.clip(
            (v - lower) / (upper - lower),
            0.0,
            1.0,
        )

    positions = normalized * (len(colours) - 1)

    lower_index = np.floor(positions).astype(np.int32)
    upper_index = np.minimum(lower_index + 1, len(colours) - 1)

    blend = (positions - lower_index)[..., None]

    rgb = (
        colours[lower_index] * (1 - blend)
        + colours[upper_index] * blend
    )

    # Slight contrast enhancement.
    rgb = np.clip((rgb - 128) * 1.12 + 128, 0, 255)

    rgba = np.empty(
        (sim_height, sim_width, 4),
        dtype=np.uint8,
    )

    rgba[..., :3] = rgb.astype(np.uint8)
    rgba[..., 3] = 255

    image = QImage(
        rgba.data,
        sim_width,
        sim_height,
        rgba.strides[0],
        QImage.Format.Format_RGBA8888,
    ).copy()

    if sim_width != width or sim_height != height:
        image = image.scaled(
            width,
            height,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    return image
