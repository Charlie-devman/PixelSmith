
import math
import random

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


def generate_spiral(
    width,
    height,
    seed,
    complexity,
    symmetry,
    palette,
):
    rng = random.Random(seed)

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

    cx = width / 2
    cy = height / 2

    gradient = QRadialGradient(
        cx, cy, max(width, height) * 0.75
    )
    gradient.setColorAt(0, QColor("#202039"))
    gradient.setColorAt(1, QColor("#080a12"))

    painter.fillRect(image.rect(), gradient)

    painter.translate(cx, cy)

    max_radius = min(width, height) * 0.43
    turns = 5 + complexity * 1.4
    steps = 500 + complexity * 220

    for arm in range(symmetry):

        path = QPainterPath()

        phase = rng.uniform(0, math.tau)
        wobble = rng.uniform(0.5, 2.5)

        for i in range(steps + 1):

            t = i / steps
            angle = t * turns * math.tau + phase

            radius = (
                max_radius * t
                + math.sin(angle * wobble) * complexity * 0.7
            )

            x = radius * math.cos(angle)
            y = radius * math.sin(angle)

            if i == 0:
                path.moveTo(x, y)
            else:
                path.lineTo(x, y)

        colour = QColor(palette[arm % len(palette)])

        pen = QPen(colour)
        pen.setWidthF(
            rng.uniform(1.0, 2.8)
        )
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)

        painter.save()

        painter.rotate(
            arm * (360 / symmetry)
        )

        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        painter.restore()

    painter.end()

    return image
