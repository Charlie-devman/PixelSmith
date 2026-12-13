import numpy as np

from scipy.spatial import Voronoi
from PySide6.QtCore import QPointF
from PySide6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPen,
    QBrush,
    QPolygonF,
)


def generate_voronoi(
    width,
    height,
    seed,
    complexity,
    palette,
    cell_density=1.0,
):
    """
    Generate colourful Voronoi artwork with glowing,
    layered polygon boundaries.
    """

    rng = np.random.default_rng(seed)

    complexity = max(1, min(10, int(complexity)))
    cell_density = max(0.2, min(3.0, float(cell_density)))

    image = QImage(
        width,
        height,
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(QColor("#090b14"))

    area = width * height

    point_count = int(
        (area / 1800)
        * cell_density
        * (0.7 + complexity * 0.12)
    )
    point_count = max(20, min(point_count, 2500))

    margin = max(width, height) * 0.5

    points = rng.uniform(
        [-margin, -margin],
        [width + margin, height + margin],
        size=(point_count, 2),
    )

    voronoi = Voronoi(points)

    colours = [QColor(colour) for colour in palette]

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    for index, region_index in enumerate(voronoi.point_region):

        region = voronoi.regions[region_index]

        if not region or -1 in region:
            continue

        polygon = QPolygonF([
            QPointF(
                float(voronoi.vertices[vertex][0]),
                float(voronoi.vertices[vertex][1]),
            )
            for vertex in region
        ])

        if len(polygon) < 3:
            continue

        base_colour = QColor(
            colours[index % len(colours)]
        )

        brightness = int(rng.integers(85, 121))
        fill_colour = base_colour.lighter(brightness)

        glow_colour = QColor(base_colour)
        glow_colour.setAlpha(65)

        border_colour = QColor("#090b14")

        highlight_colour = QColor(base_colour)
        highlight_colour.setAlpha(115)

        # Main polygon fill.
        painter.setPen(QtPenNone())
        painter.setBrush(QBrush(fill_colour))
        painter.drawPolygon(polygon)

        # Soft coloured outer glow.
        glow_pen = QPen(glow_colour)
        glow_pen.setWidthF(4.0)
        painter.setPen(glow_pen)
        painter.setBrush(QtBrushNone())
        painter.drawPolygon(polygon)

        # Crisp dark separation between cells.
        border_pen = QPen(border_colour)
        border_pen.setWidthF(1.2)
        painter.setPen(border_pen)
        painter.drawPolygon(polygon)

        # Fine coloured highlight.
        highlight_pen = QPen(highlight_colour)
        highlight_pen.setWidthF(0.45)
        painter.setPen(highlight_pen)
        painter.drawPolygon(polygon)

    painter.end()

    return image


def QtPenNone():
    from PySide6.QtCore import Qt
    return Qt.PenStyle.NoPen


def QtBrushNone():
    from PySide6.QtCore import Qt
    return Qt.BrushStyle.NoBrush
