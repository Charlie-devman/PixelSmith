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
    QInputDialog,
    QDialog,
    QColorDialog,
    QMessageBox,
    QScrollArea,
    QSpinBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPixmap

from pixelsmith.ui.canvas import ArtworkCanvas
from pixelsmith.ui.gallery_dialog import GalleryDialog
from pixelsmith.core.renderer import render_artwork
from pixelsmith.core.palette import (
    PALETTES,
    CUSTOM_PALETTES,
    save_custom_palettes,
)
from pixelsmith.core.gallery import GalleryStore


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PixelSmith | Generative Art Studio")
        self.resize(1450, 900)

        self.current_image = None
        self.gallery_store = GalleryStore()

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

            QPushButton#gallery {
                background-color: #374151;
                border: 1px solid #7c3aed;
            }

            QPushButton#gallery:hover {
                background-color: #493080;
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

            QScrollBar:vertical {
            background: #111421;
            width: 7px;
            border: none;
            margin: 0;
            }

            QScrollBar::handle:vertical {
                background: #41465c;
                min-height: 25px;
                border-radius: 3px;
            }

            QScrollBar::handle:vertical:hover {
                background: #8b5cf6;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }

        """)

        self.build_interface()

        self.live_update_timer = QTimer(self)
        self.live_update_timer.setSingleShot(True)
        self.live_update_timer.setInterval(350)
        self.live_update_timer.timeout.connect(
            self.generate_artwork
        )

        self.complexity_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.symmetry_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.particle_density_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.line_length_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.flow_scale_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.cell_density_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.feed_rate_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.kill_rate_slider.valueChanged.connect(
            self.schedule_live_update
        )

        self.algorithm_combo.currentTextChanged.connect(
            self.schedule_live_update
        )

        self.palette_combo.currentTextChanged.connect(
            self.schedule_live_update
        )

        self.seed_input.editingFinished.connect(
            self.schedule_live_update
        )

        self.generate_artwork()

    def build_interface(self):

        central = QWidget()
        main_layout = QHBoxLayout(central)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(285)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        scroll_content = QWidget()
        side_layout = QVBoxLayout(scroll_content)
        side_layout.setContentsMargins(22, 25, 22, 25)
        side_layout.setSpacing(15)

        scroll_area.setWidget(scroll_content)
        sidebar_layout.addWidget(scroll_area)

        title = QLabel("PixelSmith")
        title.setObjectName("title")

        subtitle = QLabel("PROCEDURAL ART STUDIO")
        subtitle.setObjectName("muted")

        side_layout.addWidget(title)
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(20)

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

        side_layout.addSpacing(15)

        algorithm_section = QLabel("ART GENERATION")
        algorithm_section.setObjectName("section")
        side_layout.addWidget(algorithm_section)

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems([
            "Spiral",
            "Mandelbrot",
            "Julia",
            "Flow Field",
            "Voronoi",
            "Reaction-Diffusion",
        ])
        side_layout.addWidget(self.algorithm_combo)

        self.algorithm_combo.currentTextChanged.connect(
            self.update_algorithm_controls
        )

        self.flow_controls = QFrame()
        flow_layout = QVBoxLayout(self.flow_controls)
        flow_layout.setContentsMargins(0, 8, 0, 8)
        flow_layout.setSpacing(5)

        flow_heading = QLabel("FLOW FIELD SETTINGS")
        flow_heading.setObjectName("section")
        flow_layout.addWidget(flow_heading)

        flow_layout.addWidget(QLabel("Particle Density"))

        self.particle_density_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.particle_density_slider.setRange(2, 30)
        self.particle_density_slider.setValue(10)

        self.particle_density_label = QLabel("1.0x")

        flow_layout.addWidget(self.particle_density_slider)
        flow_layout.addWidget(self.particle_density_label)

        flow_layout.addWidget(QLabel("Line Length"))

        self.line_length_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.line_length_slider.setRange(2, 30)
        self.line_length_slider.setValue(10)

        self.line_length_label = QLabel("1.0x")

        flow_layout.addWidget(self.line_length_slider)
        flow_layout.addWidget(self.line_length_label)

        flow_layout.addWidget(QLabel("Flow Scale"))

        self.flow_scale_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.flow_scale_slider.setRange(3, 30)
        self.flow_scale_slider.setValue(10)

        self.flow_scale_label = QLabel("1.0x")

        flow_layout.addWidget(self.flow_scale_slider)
        flow_layout.addWidget(self.flow_scale_label)

        side_layout.addWidget(self.flow_controls)

        self.voronoi_controls = QFrame()
        voronoi_layout = QVBoxLayout(self.voronoi_controls)
        voronoi_layout.setContentsMargins(0, 8, 0, 8)
        voronoi_layout.setSpacing(5)

        voronoi_heading = QLabel("VORONOI SETTINGS")
        voronoi_heading.setObjectName("section")
        voronoi_layout.addWidget(voronoi_heading)

        voronoi_layout.addWidget(QLabel("Cell Density"))

        self.cell_density_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.cell_density_slider.setRange(2, 30)
        self.cell_density_slider.setValue(10)

        self.cell_density_label = QLabel("1.0x")

        voronoi_layout.addWidget(self.cell_density_slider)
        voronoi_layout.addWidget(self.cell_density_label)

        side_layout.addWidget(self.voronoi_controls)

        self.reaction_controls = QFrame()
        reaction_layout = QVBoxLayout(self.reaction_controls)
        reaction_layout.setContentsMargins(0, 8, 0, 8)
        reaction_layout.setSpacing(5)

        reaction_heading = QLabel("REACTION-DIFFUSION SETTINGS")
        reaction_heading.setObjectName("section")
        reaction_layout.addWidget(reaction_heading)

        reaction_layout.addWidget(QLabel("Feed Rate"))

        self.feed_rate_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.feed_rate_slider.setRange(10, 80)
        self.feed_rate_slider.setValue(35)
        self.feed_rate_label = QLabel("0.035")

        reaction_layout.addWidget(self.feed_rate_slider)
        reaction_layout.addWidget(self.feed_rate_label)

        reaction_layout.addWidget(QLabel("Kill Rate"))

        self.kill_rate_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.kill_rate_slider.setRange(30, 80)
        self.kill_rate_slider.setValue(62)
        self.kill_rate_label = QLabel("0.062")

        reaction_layout.addWidget(self.kill_rate_slider)
        reaction_layout.addWidget(self.kill_rate_label)

        side_layout.addWidget(self.reaction_controls)

        self.feed_rate_slider.valueChanged.connect(
            lambda value: self.feed_rate_label.setText(
                f"{value / 1000:.3f}"
            )
        )

        self.kill_rate_slider.valueChanged.connect(
            lambda value: self.kill_rate_label.setText(
                f"{value / 1000:.3f}"
            )
        )

        self.update_algorithm_controls(
            self.algorithm_combo.currentText()
        )

        self.particle_density_slider.valueChanged.connect(
            lambda value: self.particle_density_label.setText(
                f"{value / 10:.1f}x"
            )
        )

        self.line_length_slider.valueChanged.connect(
            lambda value: self.line_length_label.setText(
                f"{value / 10:.1f}x"
            )
        )

        self.flow_scale_slider.valueChanged.connect(
            lambda value: self.flow_scale_label.setText(
                f"{value / 10:.1f}x"
            )
        )

        self.cell_density_slider.valueChanged.connect(
            lambda value: self.cell_density_label.setText(
                f"{value / 10:.1f}x"
            )
        )

        side_layout.addSpacing(20)

        colour_section = QLabel("COLOUR STUDIO")
        colour_section.setObjectName("section")
        side_layout.addWidget(colour_section)

        self.palette_combo = QComboBox()
        self.palette_combo.addItems(PALETTES.keys())
        side_layout.addWidget(self.palette_combo)

        self.custom_palette_button = QPushButton(
            "＋ Create Custom Palette"
        )
        self.custom_palette_button.clicked.connect(
            self.create_custom_palette
        )
        side_layout.addWidget(self.custom_palette_button)

        self.manage_palette_button = QPushButton(
            "⚙ Manage Custom Palettes"
        )
        self.manage_palette_button.clicked.connect(
            self.open_palette_manager
        )
        side_layout.addWidget(self.manage_palette_button)

        side_layout.addSpacing(20)

        self.generate_button = QPushButton("Generate Artwork")
        self.generate_button.setObjectName("generate")
        self.generate_button.clicked.connect(self.generate_artwork)
        side_layout.addWidget(self.generate_button)

        self.random_button = QPushButton("Randomise")
        self.random_button.clicked.connect(self.randomise)
        side_layout.addWidget(self.random_button)

        side_layout.addSpacing(10)

        self.export_button = QPushButton("Export PNG")
        self.export_button.setObjectName("export")
        self.export_button.clicked.connect(self.export_artwork)
        side_layout.addWidget(self.export_button)

        self.save_gallery_button = QPushButton("Save to Gallery")
        self.save_gallery_button.setObjectName("gallery")
        self.save_gallery_button.clicked.connect(self.save_to_gallery)
        side_layout.addWidget(self.save_gallery_button)

        self.open_gallery_button = QPushButton("Open Gallery")
        self.open_gallery_button.setObjectName("gallery")
        self.open_gallery_button.clicked.connect(self.open_gallery)
        side_layout.addWidget(self.open_gallery_button)

        side_layout.addStretch()

        footer = QLabel("PixelSmith V0.3 | Gallery Studio")
        footer.setObjectName("muted")
        side_layout.addWidget(footer)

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

    def open_palette_manager(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Palette Manager")
        dialog.setMinimumWidth(380)

        layout = QVBoxLayout(dialog)

        title = QLabel("CUSTOM PALETTE MANAGER")
        title.setObjectName("section")
        layout.addWidget(title)

        palette_select = QComboBox()
        palette_select.addItems(sorted(CUSTOM_PALETTES.keys()))
        layout.addWidget(palette_select)

        colour_buttons = []

        def update_colour_buttons():

            name = palette_select.currentText()

            if not name or name not in CUSTOM_PALETTES:
                return

            for index, button in enumerate(colour_buttons):

                colour = CUSTOM_PALETTES[name][index]

                button.setText(
                    f"Colour {index + 1}: {colour}"
                )

                button.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: {colour};
                        color: #111421;
                        padding: 12px;
                        border-radius: 6px;
                        font-weight: bold;
                    }}
                    """
                )

        for index in range(4):

            button = QPushButton()

            def choose_colour(checked=False, colour_index=index):

                name = palette_select.currentText()

                if not name or name not in CUSTOM_PALETTES:
                    return

                current_colour = CUSTOM_PALETTES[name][colour_index]

                colour = QColorDialog.getColor(
                    initial=__import__(
                        "PySide6.QtGui",
                        fromlist=["QColor"]
                    ).QColor(current_colour),
                    parent=dialog,
                    title=f"Edit Colour {colour_index + 1}",
                )

                if not colour.isValid():
                    return

                CUSTOM_PALETTES[name][colour_index] = colour.name()
                PALETTES[name] = CUSTOM_PALETTES[name]

                save_custom_palettes(CUSTOM_PALETTES)

                update_colour_buttons()
                self.schedule_live_update()

            button.clicked.connect(choose_colour)

            colour_buttons.append(button)
            layout.addWidget(button)

        palette_select.currentTextChanged.connect(
            update_colour_buttons
        )

        update_colour_buttons()

        delete_button = QPushButton("Delete Selected Palette")
        delete_button.setStyleSheet(
            "background-color: #8b2635;"
        )

        def delete_palette():

            name = palette_select.currentText()

            if not name:
                return

            answer = QMessageBox.question(
                dialog,
                "Delete Palette",
                f'Are you sure you want to delete "{name}"?',
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

            CUSTOM_PALETTES.pop(name, None)
            PALETTES.pop(name, None)

            save_custom_palettes(CUSTOM_PALETTES)

            current_name = self.palette_combo.currentText()

            self.palette_combo.blockSignals(True)
            self.palette_combo.clear()
            self.palette_combo.addItems(PALETTES.keys())

            if current_name == name:
                self.palette_combo.setCurrentText("Neon Dreams")
            else:
                self.palette_combo.setCurrentText(current_name)

            self.palette_combo.blockSignals(False)

            self.schedule_live_update()

            palette_select.removeItem(
                palette_select.currentIndex()
            )

            if palette_select.count() == 0:
                dialog.accept()
            else:
                update_colour_buttons()

        delete_button.clicked.connect(delete_palette)
        layout.addWidget(delete_button)

        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)

        dialog.exec()

    def create_custom_palette(self):

        name, accepted = QInputDialog.getText(
            self,
            "Create Custom Palette",
            "Enter a name for your palette:",
        )

        if not accepted:
            return

        name = name.strip()

        if not name:
            QMessageBox.warning(self, "Invalid Name", "Please enter a palette name.")
            return

        if name in PALETTES:
            QMessageBox.warning(
                self, "Name Already Exists",
                "A palette with that name already exists.",
            )
            return

        colours = ["#ff00cc", "#8b5cf6", "#00d4ff", "#00ff99"]
        PALETTES[name] = colours

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Create Palette — {name}")
        dialog.setMinimumWidth(540)

        layout = QVBoxLayout(dialog)

        heading = QLabel("LIVE PALETTE PREVIEW")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(heading)

        algorithm_label = QLabel("Preview Art Type")
        layout.addWidget(algorithm_label)

        algorithm_combo = QComboBox()
        algorithm_combo.addItems([
            "Spiral",
            "Mandelbrot",
            "Julia",
            "Flow Field",
            "Voronoi",
            "Reaction-Diffusion",
        ])
        layout.addWidget(algorithm_combo)

        preview = QLabel("Generating preview...")
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview.setMinimumSize(460, 300)
        layout.addWidget(preview)

        colour_layout = QHBoxLayout()
        colour_buttons = []

        def update_preview():

            try:
                image = render_artwork(
                    seed=12345,
                    complexity=5,
                    symmetry=6,
                    palette_name=name,
                    algorithm_name=algorithm_combo.currentText(),
                    width=700,
                    height=450,
                )

                pixmap = QPixmap.fromImage(image)

                preview.setPixmap(
                    pixmap.scaled(
                        preview.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )

            except Exception as error:
                preview.setText(f"Preview unavailable: {error}")

        def update_colour_buttons():

            for index, button in enumerate(colour_buttons):
                button.setStyleSheet(
                    f"background-color: {colours[index]};"
                    "color: white; padding: 12px; border-radius: 6px;"
                )

            update_preview()

        def choose_colour(index):

            colour = QColorDialog.getColor(
                QColor(colours[index]),
                dialog,
                f"Choose Colour {index + 1}",
            )

            if colour.isValid():
                colours[index] = colour.name()
                PALETTES[name] = colours
                update_colour_buttons()

        for index in range(4):

            button = QPushButton(f"Colour {index + 1}")
            button.clicked.connect(
                lambda checked=False, i=index: choose_colour(i)
            )

            colour_buttons.append(button)
            colour_layout.addWidget(button)

        layout.addLayout(colour_layout)

        button_layout = QHBoxLayout()

        save_button = QPushButton("Save Palette")
        cancel_button = QPushButton("Cancel")

        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

        def save_palette():

            CUSTOM_PALETTES[name] = list(colours)
            PALETTES[name] = list(colours)

            save_custom_palettes(CUSTOM_PALETTES)

            self.palette_combo.addItem(name)
            self.palette_combo.setCurrentText(name)

            dialog.accept()

        save_button.clicked.connect(save_palette)
        cancel_button.clicked.connect(dialog.reject)

        algorithm_combo.currentTextChanged.connect(
            lambda _: update_preview()
        )

        update_colour_buttons()

        dialog.exec()

        if dialog.result() != QDialog.DialogCode.Accepted:
            PALETTES.pop(name, None)

    def schedule_live_update(self, *args):

        if getattr(self, "_restoring_artwork", False):
            return

        self.live_update_timer.start()

    def update_algorithm_controls(self, algorithm):

        is_flow_field = algorithm == "Flow Field"
        is_voronoi = algorithm == "Voronoi"
        is_reaction = algorithm == "Reaction-Diffusion"

        self.flow_controls.setVisible(is_flow_field)
        self.voronoi_controls.setVisible(is_voronoi)
        self.reaction_controls.setVisible(is_reaction)

        if algorithm in (
            "Mandelbrot",
            "Julia",
            "Flow Field",
            "Voronoi",
            "Reaction-Diffusion",
        ):
            self.symmetry_slider.setEnabled(False)
            self.symmetry_slider.setToolTip(
                "Symmetry is not used by this algorithm."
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

        self.statusBar().showMessage("Generating artwork...")
        self.generate_button.setEnabled(False)

        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            self.current_image = render_artwork(
                seed=seed,
                complexity=self.complexity_slider.value(),
                symmetry=self.symmetry_slider.value(),
                palette_name=self.palette_combo.currentText(),
                algorithm_name=self.algorithm_combo.currentText(),
                particle_density=self.particle_density_slider.value() / 10,
                line_length=self.line_length_slider.value() / 10,
                flow_scale=self.flow_scale_slider.value() / 10,
                cell_density=self.cell_density_slider.value() / 10,
                feed_rate=self.feed_rate_slider.value() / 1000,
                kill_rate=self.kill_rate_slider.value() / 1000,
            )

            self.canvas.set_image(self.current_image)

            self.statusBar().showMessage(
                f"Artwork generated | Seed: {seed}"
            )

        except Exception as error:
            self.statusBar().showMessage(
                f"Generation failed: {error}"
            )

        finally:
            self.generate_button.setEnabled(True)

    def randomise(self):

        seed = random.randint(0, 999999999)
        self.seed_input.setText(str(seed))
        self.generate_artwork()

    def export_artwork(self):

        if self.current_image is None:
            self.statusBar().showMessage(
                "Generate artwork before exporting."
            )
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Export Artwork")
        dialog.setMinimumWidth(420)

        layout = QVBoxLayout(dialog)

        heading = QLabel("HIGH-RESOLUTION EXPORT")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(heading)

        description = QLabel(
            "Choose the resolution for your exported artwork."
        )
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(description)

        quality_combo = QComboBox()
        quality_combo.addItem("Standard — 1400 × 1000", (1400, 1000))
        quality_combo.addItem("High — 2800 × 2000", (2800, 2000))
        quality_combo.addItem("Ultra — 5600 × 4000", (5600, 4000))
        quality_combo.addItem("Custom Resolution", None)
        layout.addWidget(quality_combo)

        layout.addWidget(QLabel("Aspect Ratio"))

        ratio_combo = QComboBox()
        ratio_combo.addItem("Original (7:5)", (7, 5))
        ratio_combo.addItem("Square (1:1)", (1, 1))
        ratio_combo.addItem("Widescreen (16:9)", (16, 9))
        ratio_combo.addItem("Classic (4:3)", (4, 3))
        ratio_combo.addItem("Photography (3:2)", (3, 2))
        ratio_combo.addItem("Portrait (3:4)", (3, 4))
        ratio_combo.addItem("Tall Portrait (9:16)", (9, 16))
        ratio_combo.addItem("Ultrawide (21:9)", (21, 9))
        layout.addWidget(ratio_combo)

        custom_layout = QHBoxLayout()

        width_input = QSpinBox()
        width_input.setRange(100, 8000)
        width_input.setValue(3840)
        width_input.setSuffix(" px")

        height_input = QSpinBox()
        height_input.setRange(100, 8000)
        height_input.setValue(2160)
        height_input.setSuffix(" px")

        custom_layout.addWidget(QLabel("Width:"))
        custom_layout.addWidget(width_input)
        custom_layout.addWidget(QLabel("Height:"))
        custom_layout.addWidget(height_input)

        custom_labels_widget = QWidget()
        custom_labels_widget.setLayout(custom_layout)
        custom_labels_widget.setVisible(False)
        layout.addWidget(custom_labels_widget)

        dimensions_preview = QLabel()
        dimensions_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(dimensions_preview)

        def calculate_dimensions():

            dimensions = quality_combo.currentData()

            if dimensions is None:
                return width_input.value(), height_input.value()

            base_width, base_height = dimensions
            long_edge = max(base_width, base_height)

            ratio_width, ratio_height = ratio_combo.currentData()

            if ratio_width >= ratio_height:
                width = long_edge
                height = round(long_edge * ratio_height / ratio_width)
            else:
                height = long_edge
                width = round(long_edge * ratio_width / ratio_height)

            return width, height

        def update_resolution_controls(index=None):

            is_custom = quality_combo.currentData() is None

            custom_labels_widget.setVisible(is_custom)
            ratio_combo.setVisible(not is_custom)

            width, height = calculate_dimensions()

            dimensions_preview.setText(
                f"Output dimensions: {width} × {height} pixels"
            )

        quality_combo.currentIndexChanged.connect(
            update_resolution_controls
        )

        ratio_combo.currentIndexChanged.connect(
            update_resolution_controls
        )

        width_input.valueChanged.connect(update_resolution_controls)
        height_input.valueChanged.connect(update_resolution_controls)

        update_resolution_controls()

        format_combo = QComboBox()
        format_combo.addItems(["PNG", "JPEG"])
        layout.addWidget(QLabel("File Format"))
        layout.addWidget(format_combo)

        layout.addWidget(QLabel("Filename"))

        filename_input = QLineEdit()
        filename_input.setText(
            f"PixelSmith_{self.algorithm_combo.currentText()}_Artwork"
        )
        layout.addWidget(filename_input)

        button_layout = QHBoxLayout()

        export_button = QPushButton("Export Artwork")
        cancel_button = QPushButton("Cancel")

        button_layout.addWidget(export_button)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

        export_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        width, height = calculate_dimensions()

        if width < 100 or height < 100:
            QMessageBox.warning(
                self,
                "Resolution Too Small",
                "Export dimensions must be at least 100 pixels.",
            )
            return

        if width > 8000 or height > 8000 or width * height > 64_000_000:
            QMessageBox.warning(
                self,
                "Resolution Too Large",
                "Exports are limited to 8000 pixels per dimension "
                "and 64 million pixels overall.",
            )
            return

        file_format = format_combo.currentText()

        extension = ".png" if file_format == "PNG" else ".jpg"

        chosen_name = filename_input.text().strip()

        if not chosen_name:
            QMessageBox.warning(
                self,
                "Filename Required",
                "Please enter a filename before exporting.",
            )
            return

        # Remove an existing image extension so the selected format
        # determines the final extension.
        for existing_extension in (".png", ".jpg", ".jpeg"):
            if chosen_name.lower().endswith(existing_extension):
                chosen_name = chosen_name[:-len(existing_extension)]
                break

        if not chosen_name:
            QMessageBox.warning(
                self,
                "Invalid Filename",
                "Please enter a valid filename.",
            )
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Artwork",
            f"{chosen_name}_{width}x{height}{extension}",
            "PNG Images (*.png)" if file_format == "PNG"
            else "JPEG Images (*.jpg *.jpeg)",
        )

        if not filename:
            return

        if not filename.lower().endswith((".png", ".jpg", ".jpeg")):
            filename += extension

        try:
            from PySide6.QtWidgets import QApplication

            self.statusBar().showMessage(
                f"Rendering {width} × {height} artwork..."
            )
            QApplication.processEvents()

            high_res_image = render_artwork(
                seed=int(self.seed_input.text()),
                complexity=self.complexity_slider.value(),
                symmetry=self.symmetry_slider.value(),
                palette_name=self.palette_combo.currentText(),
                algorithm_name=self.algorithm_combo.currentText(),
                width=width,
                height=height,
                particle_density=self.particle_density_slider.value() / 10,
                line_length=self.line_length_slider.value() / 10,
                flow_scale=self.flow_scale_slider.value() / 10,
                cell_density=self.cell_density_slider.value() / 10,
                feed_rate=self.feed_rate_slider.value() / 1000,
                kill_rate=self.kill_rate_slider.value() / 1000,
            )

            if file_format == "JPEG":
                from PySide6.QtGui import QImage

                converted_image = high_res_image.convertToFormat(
                    QImage.Format.Format_RGB32
                )

                success = converted_image.save(filename, "JPEG", 95)
            else:
                success = high_res_image.save(filename, "PNG")

            if success:
                self.statusBar().showMessage(
                    f"Exported {width} × {height} artwork successfully."
                )
                QMessageBox.information(
                    self,
                    "Export Complete",
                    f"Your artwork has been exported successfully.\n\n"
                    f"Resolution: {width} × {height}\n"
                    f"Format: {file_format}\n"
                    f"File: {filename}",
                )
            else:
                raise RuntimeError("Could not save the exported image.")

        except Exception as error:
            self.statusBar().showMessage(
                f"Export failed: {error}"
            )
            QMessageBox.critical(
                self,
                "Export Failed",
                str(error),
            )

    def save_to_gallery(self):

        if self.current_image is None:
            self.statusBar().showMessage(
                "Generate artwork before saving."
            )
            return

        name, accepted = QInputDialog.getText(
            self,
            "Save Artwork",
            "Give your artwork a name:",
        )

        if not accepted:
            return

        try:
            artwork_id = self.gallery_store.save_artwork(
                name=name,
                image=self.current_image,
                algorithm=self.algorithm_combo.currentText(),
                seed=int(self.seed_input.text()),
                complexity=self.complexity_slider.value(),
                symmetry=self.symmetry_slider.value(),
                palette=self.palette_combo.currentText(),
            )

            self.statusBar().showMessage(
                f"Artwork saved to gallery | ID: {artwork_id[:8]}"
            )

        except Exception as error:
            self.statusBar().showMessage(
                f"Could not save artwork: {error}"
            )

    def open_gallery(self):

        dialog = GalleryDialog(self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        artwork = dialog.selected_artwork

        if artwork is None:
            return

        image = self.gallery_store.load_image(artwork["id"])

        if image is None:
            self.statusBar().showMessage(
                "Could not load the saved artwork image."
            )
            return

        self.current_image = image
        self.canvas.set_image(image)

        self.live_update_timer.stop()
        self._restoring_artwork = True

        self.seed_input.setText(str(artwork["seed"]))
        self.complexity_slider.setValue(artwork["complexity"])
        self.symmetry_slider.setValue(artwork["symmetry"])

        self.algorithm_combo.setCurrentText(artwork["algorithm"])
        self.palette_combo.setCurrentText(artwork["palette"])

        self.update_algorithm_controls(artwork["algorithm"])

        self._restoring_artwork = False

        self.statusBar().showMessage(
            f'Loaded artwork: {artwork["name"]}'
        )
