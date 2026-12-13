
import random

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QSlider,
    QLineEdit,
    QComboBox,
    QFileDialog,
    QFrame,
)
from PySide6.QtCore import Qt

from pixelsmith.ui.canvas import ArtworkCanvas
from pixelsmith.core.renderer import render_artwork
from pixelsmith.core.palette import PALETTES


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PixelSmith | Generative Art Studio")
        self.resize(1450, 900)

        self.current_image = None

        self.setStyleSheet("""
            QMainWindow {
                background-color: #090b14;
            }

            QWidget {
                color: #e5e7eb;
                font-family: Arial;
                font-size: 13px;
            }

            QFrame#sidebar {
                background-color: #111421;
                border-right: 1px solid #262b3b;
            }

            QLabel#title {
                font-size: 27px;
                font-weight: bold;
                color: #a78bfa;
            }

            QLabel#section {
                color: #a78bfa;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#muted {
                color: #9299aa;
            }

            QPushButton {
                background-color: #292d40;
                border: none;
                border-radius: 7px;
                padding: 11px;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #3a3e55;
            }

            QPushButton#generate {
                background-color: #7c3aed;
            }

            QPushButton#generate:hover {
                background-color: #8b5cf6;
            }

            QPushButton#export {
                background-color: #087f70;
            }

            QPushButton#export:hover {
                background-color: #0d9b87;
            }

            QLineEdit, QComboBox {
                background-color: #1b2030;
                border: 1px solid #34394d;
                border-radius: 6px;
                padding: 9px;
            }

            QSlider::groove:horizontal {
                background: #303449;
                height: 5px;
                border-radius: 2px;
            }

            QSlider::handle:horizontal {
                background: #a78bfa;
                width: 15px;
                margin: -5px 0;
                border-radius: 7px;
            }
        """)

        self.build_interface()
        self.generate_artwork()

    def build_interface(self):

        central = QWidget()
        main_layout = QHBoxLayout(central)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(285)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(22, 25, 22, 25)
        side_layout.setSpacing(15)

        title = QLabel("PixelSmith")
        title.setObjectName("title")

        subtitle = QLabel("PROCEDURAL ART STUDIO")
        subtitle.setObjectName("muted")

        side_layout.addWidget(title)
        side_layout.addWidget(subtitle)

        side_layout.addSpacing(20)

        # GENERATION

        section = QLabel("COMPOSITION")
        section.setObjectName("section")
        side_layout.addWidget(section)

        side_layout.addWidget(QLabel("Random seed"))

        self.seed_input = QLineEdit("12345")
        side_layout.addWidget(self.seed_input)

        side_layout.addWidget(QLabel("Complexity"))

        self.complexity_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.complexity_slider.setRange(1, 10)
        self.complexity_slider.setValue(5)

        self.complexity_label = QLabel("5")

        side_layout.addWidget(self.complexity_slider)
        side_layout.addWidget(self.complexity_label)

        self.complexity_slider.valueChanged.connect(
            lambda value: self.complexity_label.setText(str(value))
        )

        side_layout.addWidget(QLabel("Symmetry"))

        self.symmetry_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.symmetry_slider.setRange(1, 12)
        self.symmetry_slider.setValue(6)

        self.symmetry_label = QLabel("6")

        side_layout.addWidget(self.symmetry_slider)
        side_layout.addWidget(self.symmetry_label)

        self.symmetry_slider.valueChanged.connect(
            lambda value: self.symmetry_label.setText(str(value))
        )

        # COLOURS

        side_layout.addSpacing(15)

        colour_section = QLabel("COLOUR STUDIO")
        colour_section.setObjectName("section")

        side_layout.addWidget(colour_section)

        # ALGORITHM SELECTOR
        side_layout.addSpacing(15)

        algorithm_section = QLabel("ART GENERATION")
        algorithm_section.setObjectName("section")
        side_layout.addWidget(algorithm_section)

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems([
            "Spiral",
            "Mandelbrot",
            "Julia",
        ])
        side_layout.addWidget(self.algorithm_combo)

        self.algorithm_combo.currentTextChanged.connect(
            self.update_algorithm_controls
        )

        self.update_algorithm_controls(
            self.algorithm_combo.currentText()
        )

        self.palette_combo = QComboBox()
        self.palette_combo.addItems(PALETTES.keys())

        side_layout.addWidget(self.palette_combo)

        side_layout.addSpacing(20)

        # BUTTONS

        self.generate_button = QPushButton("Generate Artwork")
        self.generate_button.setObjectName("generate")

        self.generate_button.clicked.connect(
            self.generate_artwork
        )

        side_layout.addWidget(self.generate_button)

        self.random_button = QPushButton("Randomise")
        self.random_button.clicked.connect(
            self.randomise
        )

        side_layout.addWidget(self.random_button)

        side_layout.addSpacing(10)

        self.export_button = QPushButton("Export PNG")
        self.export_button.setObjectName("export")
        self.export_button.clicked.connect(
            self.export_artwork
        )

        side_layout.addWidget(self.export_button)

        side_layout.addStretch()

        footer = QLabel("PixelSmith V0.1 | Experimental")
        footer.setObjectName("muted")

        side_layout.addWidget(footer)

        # ARTWORK AREA

        artwork_panel = QWidget()
        artwork_layout = QVBoxLayout(artwork_panel)

        artwork_layout.setContentsMargins(20, 20, 20, 20)

        heading = QLabel("Your Creative Workspace")
        heading.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )

        artwork_layout.addWidget(heading)

        self.canvas = ArtworkCanvas()
        artwork_layout.addWidget(self.canvas, 1)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(artwork_panel, 1)

        self.setCentralWidget(central)

    def update_algorithm_controls(self, algorithm):
        if algorithm in ("Mandelbrot", "Julia"):
            self.symmetry_slider.setEnabled(False)
            self.symmetry_slider.setToolTip(
                "Symmetry is only used by the Spiral algorithm."
            )
        else:
            self.symmetry_slider.setEnabled(True)
            self.symmetry_slider.setToolTip(
                "Controls the number of spiral arms."
            )

    def generate_artwork(self):

        try:
            seed = int(self.seed_input.text())
        except ValueError:
            self.statusBar().showMessage(
                "Please enter a valid numerical seed."
            )
            return

        self.statusBar().showMessage(
            "Generating artwork..."
        )

        self.generate_button.setEnabled(False)

        from PySide6.QtWidgets import QApplication

        QApplication.processEvents()

        
        self.current_image = render_artwork(
            seed=seed,
            complexity=self.complexity_slider.value(),
            symmetry=self.symmetry_slider.value(),
            palette_name=self.palette_combo.currentText(),
            algorithm_name=self.algorithm_combo.currentText(),
        )


        self.canvas.set_image(self.current_image)

        self.generate_button.setEnabled(True)

        self.statusBar().showMessage(
            f"Artwork generated | Seed: {seed}"
        )

    def randomise(self):

        seed = random.randint(0, 999999999)

        self.seed_input.setText(str(seed))

        self.generate_artwork()

    def export_artwork(self):

        if self.current_image is None:
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Artwork",
            "PixelSmith_Artwork.png",
            "PNG Images (*.png);;JPEG Images (*.jpg)"
        )

        if filename:

            if self.current_image.save(filename):
                self.statusBar().showMessage(
                    f"Artwork exported successfully: {filename}"
                )
            else:
                self.statusBar().showMessage(
                    "Could not save artwork."
                )
