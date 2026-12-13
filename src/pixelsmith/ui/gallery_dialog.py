from datetime import datetime

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QMessageBox,
    QLineEdit,
    QComboBox,
    QFileDialog,
    QFrame,
)

from pixelsmith.core.gallery import GalleryStore


class GalleryDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("PixelSmith | Artwork Gallery")
        self.resize(1150, 720)

        self.store = GalleryStore()
        self.selected_artwork = None
        self.artworks = []

        self.setStyleSheet("""
            QDialog {
                background-color: #090b14;
            }

            QLabel {
                color: #e5e7eb;
            }

            QLabel#heading {
                font-size: 25px;
                font-weight: bold;
                color: #a78bfa;
            }

            QLabel#muted {
                color: #9299aa;
            }

            QLabel#detail_title {
                font-size: 19px;
                font-weight: bold;
                color: #a78bfa;
            }

            QFrame#details {
                background-color: #111421;
                border: 1px solid #262b3b;
                border-radius: 9px;
            }

            QFrame#separator {
                background-color: #262b3b;
                max-height: 1px;
            }

            QListWidget {
                background-color: #111421;
                border: 1px solid #262b3b;
                border-radius: 8px;
                padding: 10px;
            }

            QListWidget::item {
                background-color: #1b2030;
                border-radius: 7px;
                padding: 9px;
                margin: 5px;
                color: #e5e7eb;
            }

            QListWidget::item:selected {
                background-color: #493080;
                border: 1px solid #a78bfa;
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

            QPushButton#open {
                background-color: #7c3aed;
            }

            QPushButton#open:hover {
                background-color: #8b5cf6;
            }

            QPushButton#delete {
                background-color: #7f2938;
            }

            QPushButton#delete:hover {
                background-color: #a83248;
            }

            QLineEdit, QComboBox {
                background-color: #1b2030;
                border: 1px solid #34394d;
                border-radius: 6px;
                padding: 9px;
                color: #e5e7eb;
            }
        """)

        self.build_interface()
        self.refresh_gallery()

    def build_interface(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(16)

        heading = QLabel("Your Artwork Collection")
        heading.setObjectName("heading")

        subtitle = QLabel(
            "Explore, organise and revisit your creations."
        )
        subtitle.setObjectName("muted")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        # SEARCH AND SORT

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search artwork names or algorithms..."
        )
        self.search_input.textChanged.connect(
            self.refresh_gallery
        )

        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Newest first",
            "Oldest first",
            "Name: A–Z",
            "Name: Z–A",
        ])
        self.sort_combo.currentTextChanged.connect(
            self.refresh_gallery
        )

        toolbar.addWidget(self.search_input, 1)
        toolbar.addWidget(QLabel("Sort:"))
        toolbar.addWidget(self.sort_combo)

        layout.addLayout(toolbar)

        # MAIN GALLERY AREA

        content = QHBoxLayout()
        content.setSpacing(18)

        self.artwork_list = QListWidget()
        self.artwork_list.setViewMode(
            QListWidget.ViewMode.IconMode
        )
        self.artwork_list.setIconSize(QSize(170, 170))
        self.artwork_list.setGridSize(QSize(215, 245))
        self.artwork_list.setResizeMode(
            QListWidget.ResizeMode.Adjust
        )
        self.artwork_list.setMovement(
            QListWidget.Movement.Static
        )
        self.artwork_list.setSpacing(10)

        self.artwork_list.currentItemChanged.connect(
            self.update_details
        )

        self.artwork_list.itemDoubleClicked.connect(
            self.open_selected
        )

        content.addWidget(self.artwork_list, 1)

        # DETAILS PANEL

        details = QFrame()
        details.setObjectName("details")
        details.setFixedWidth(260)

        details_layout = QVBoxLayout(details)
        details_layout.setContentsMargins(18, 20, 18, 20)
        details_layout.setSpacing(13)

        details_heading = QLabel("ARTWORK DETAILS")
        details_heading.setStyleSheet(
            "color: #a78bfa; font-size: 11px; font-weight: bold;"
        )

        self.preview_label = QLabel("Select an artwork")
        self.preview_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.preview_label.setFixedHeight(175)
        self.preview_label.setStyleSheet(
            "background-color: #1b2030; border-radius: 7px; "
            "color: #9299aa;"
        )

        self.name_label = QLabel("No artwork selected")
        self.name_label.setObjectName("detail_title")
        self.name_label.setWordWrap(True)

        self.algorithm_label = QLabel("Algorithm: —")
        self.seed_label = QLabel("Seed: —")
        self.complexity_label = QLabel("Complexity: —")
        self.symmetry_label = QLabel("Symmetry: —")
        self.palette_label = QLabel("Palette: —")
        self.date_label = QLabel("Created: —")

        for label in (
            self.algorithm_label,
            self.seed_label,
            self.complexity_label,
            self.symmetry_label,
            self.palette_label,
            self.date_label,
        ):
            label.setObjectName("muted")
            label.setWordWrap(True)

        details_layout.addWidget(details_heading)
        details_layout.addWidget(self.preview_label)
        details_layout.addWidget(self.name_label)
        details_layout.addWidget(self.make_separator())
        details_layout.addWidget(self.algorithm_label)
        details_layout.addWidget(self.seed_label)
        details_layout.addWidget(self.complexity_label)
        details_layout.addWidget(self.symmetry_label)
        details_layout.addWidget(self.palette_label)
        details_layout.addWidget(self.make_separator())
        details_layout.addWidget(self.date_label)
        details_layout.addStretch()

        content.addWidget(details)

        layout.addLayout(content, 1)

        # BOTTOM BUTTONS

        buttons = QHBoxLayout()

        self.count_label = QLabel("0 artworks")
        self.count_label.setObjectName("muted")

        self.delete_button = QPushButton("Delete Artwork")
        self.delete_button.setObjectName("delete")
        self.delete_button.clicked.connect(
            self.delete_selected
        )

        close_button = QPushButton("Close")
        close_button.clicked.connect(self.reject)

        self.open_button = QPushButton("Open Artwork")
        self.open_button.setObjectName("open")
        self.open_button.clicked.connect(
            self.open_selected
        )

        buttons.addWidget(self.count_label)
        buttons.addStretch()

        self.import_button = QPushButton("Import Collection")
        self.import_button.clicked.connect(self.import_collection)

        self.export_button = QPushButton("Export Collection")
        self.export_button.clicked.connect(self.export_collection)

        buttons.addWidget(self.import_button)
        buttons.addWidget(self.export_button)
        buttons.addWidget(self.delete_button)
        buttons.addWidget(close_button)
        buttons.addWidget(self.open_button)

        layout.addLayout(buttons)

    def make_separator(self):

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)

        return separator

    def refresh_gallery(self, *args):

        selected_id = None

        current_item = self.artwork_list.currentItem()

        if current_item is not None:
            artwork = current_item.data(
                Qt.ItemDataRole.UserRole
            )

            if artwork:
                selected_id = artwork["id"]

        self.artwork_list.clear()

        self.artworks = self.store.get_artworks()

        # SEARCH

        search = self.search_input.text().strip().lower()

        if search:
            self.artworks = [
                artwork
                for artwork in self.artworks
                if search in artwork["name"].lower()
                or search in artwork["algorithm"].lower()
                or search in artwork["palette"].lower()
            ]

        # SORT

        sort_option = self.sort_combo.currentText()

        if sort_option == "Oldest first":
            self.artworks.sort(
                key=lambda artwork: artwork["created_at"]
            )

        elif sort_option == "Name: A–Z":
            self.artworks.sort(
                key=lambda artwork: artwork["name"].lower()
            )

        elif sort_option == "Name: Z–A":
            self.artworks.sort(
                key=lambda artwork: artwork["name"].lower(),
                reverse=True,
            )

        else:
            self.artworks.sort(
                key=lambda artwork: artwork["created_at"],
                reverse=True,
            )

        # POPULATE GALLERY

        for artwork in self.artworks:

            image = self.store.load_image(artwork["id"])

            if image is None:
                continue

            pixmap = QPixmap.fromImage(image).scaled(
                170,
                170,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            item = QListWidgetItem(
                QIcon(pixmap),
                artwork["name"],
            )

            item.setToolTip(
                f'{artwork["name"]}\n'
                f'Algorithm: {artwork["algorithm"]}\n'
                f'Seed: {artwork["seed"]}'
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                artwork,
            )

            self.artwork_list.addItem(item)

            if artwork["id"] == selected_id:
                self.artwork_list.setCurrentItem(item)

        self.count_label.setText(
            f"{self.artwork_list.count()} artworks"
        )

        if self.artwork_list.count() == 0:
            self.name_label.setText("No artwork found")
            self.preview_label.setPixmap(QPixmap())
            self.preview_label.setText("No preview available")
            self.algorithm_label.setText("Algorithm: —")
            self.seed_label.setText("Seed: —")
            self.complexity_label.setText("Complexity: —")
            self.symmetry_label.setText("Symmetry: —")
            self.palette_label.setText("Palette: —")
            self.date_label.setText("Created: —")

    def update_details(self, current, previous=None):

        if current is None:
            return

        artwork = current.data(
            Qt.ItemDataRole.UserRole
        )

        if artwork is None:
            return

        image = self.store.load_image(artwork["id"])

        if image is not None:
            pixmap = QPixmap.fromImage(image).scaled(
                220,
                170,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            self.preview_label.setPixmap(pixmap)
            self.preview_label.setText("")

        self.name_label.setText(artwork["name"])

        self.algorithm_label.setText(
            f'Algorithm: {artwork["algorithm"]}'
        )

        self.seed_label.setText(
            f'Seed: {artwork["seed"]}'
        )

        self.complexity_label.setText(
            f'Complexity: {artwork["complexity"]}'
        )

        self.symmetry_label.setText(
            f'Symmetry: {artwork["symmetry"]}'
        )

        self.palette_label.setText(
            f'Palette: {artwork["palette"]}'
        )

        created = datetime.fromisoformat(
            artwork["created_at"]
        ).astimezone().strftime("%d %b %Y, %H:%M")

        self.date_label.setText(
            f"Created: {created}"
        )


    def export_collection(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export PixelSmith Gallery",
            "PixelSmith_Gallery.zip",
            "ZIP Archives (*.zip)",
        )

        if not filename:
            return

        if not filename.lower().endswith(".zip"):
            filename += ".zip"

        try:
            count = self.store.export_gallery(filename)

            QMessageBox.information(
                self,
                "Gallery Exported",
                f"Successfully exported {count} artworks.\\n\\n"
                f"Saved to:\\n{filename}",
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Export Failed",
                str(error),
            )

    
    def import_collection(self):

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Import PixelSmith Gallery",
            "",
            "ZIP Archives (*.zip)",
        )

        if not filename:
            return

        try:
            # Inspect the archive without importing anything.
            preview = self.store.preview_import(filename)

            # Build confirmation message.
            message = QMessageBox(self)
            message.setWindowTitle("Import Gallery")
            message.setIcon(QMessageBox.Icon.Question)

            message.setText("Review your gallery import")

            message.setInformativeText(
                f"Total artworks: {preview['total']}\n\n"
                f"New artworks to import: {preview['imported']}\n"
                f"Duplicates to skip: {preview['skipped']}\n\n"
                "Would you like to continue?"
            )

            import_button = message.addButton(
                "Import Collection",
                QMessageBox.ButtonRole.AcceptRole,
            )

            message.addButton(
                "Cancel",
                QMessageBox.ButtonRole.RejectRole,
            )

            message.setDefaultButton(
                message.button(
                    QMessageBox.StandardButton.Cancel
                )
            )

            message.exec()

            if message.clickedButton() != import_button:
                return

            # Perform the actual import.
            result = self.store.import_gallery(filename)

            self.refresh_gallery()

            QMessageBox.information(
                self,
                "Gallery Imported",
                f"Import complete!\n\n"
                f"Imported: {result['imported']}\n"
                f"Skipped: {result['skipped']}",
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Import Failed",
                str(error),
            )


    def open_selected(self, item=None):

        item = item or self.artwork_list.currentItem()

        if item is None:
            return

        artwork = item.data(
            Qt.ItemDataRole.UserRole
        )

        if artwork is None:
            return

        self.selected_artwork = artwork
        self.accept()

    def delete_selected(self):

        item = self.artwork_list.currentItem()

        if item is None:
            return

        artwork = item.data(
            Qt.ItemDataRole.UserRole
        )

        if artwork is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Artwork",
            f'Are you sure you want to delete "{artwork["name"]}"?',
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.store.delete_artwork(artwork["id"])
            self.refresh_gallery()
