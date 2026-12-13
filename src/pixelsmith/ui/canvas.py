
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt


class ArtworkCanvas(QWidget):

    def __init__(self):
        super().__init__()

        self.image = None
        self.setMinimumSize(500, 400)

    def set_image(self, image):
        self.image = image
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.fillRect(
            self.rect(),
            QColor("#090b14")
        )

        if self.image is not None:

            scaled = self.image.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2

            painter.drawImage(x, y, scaled)

        painter.end()
