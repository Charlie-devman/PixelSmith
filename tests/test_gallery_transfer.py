
import tempfile
import unittest

from pathlib import Path

from PySide6.QtGui import QImage, QColor

from pixelsmith.core.gallery import GalleryStore


class GalleryTransferTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.store = GalleryStore(
            self.root / "gallery.db"
        )

        self.archive = self.root / "backup.zip"

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_artwork(self, name="Test Artwork"):

        image = QImage(100, 100, QImage.Format.Format_RGB32)
        image.fill(QColor("#a78bfa"))

        return self.store.save_artwork(
            name=name,
            image=image,
            algorithm="Spiral",
            seed=12345,
            complexity=5,
            symmetry=6,
            palette="Neon Dreams",
        )

    def test_export_gallery(self):

        self.create_artwork()

        count = self.store.export_gallery(self.archive)

        self.assertEqual(count, 1)
        self.assertTrue(self.archive.is_file())

    def test_import_gallery(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        second_store = GalleryStore(
            self.root / "second" / "gallery.db"
        )

        result = second_store.import_gallery(self.archive)

        self.assertEqual(result["imported"], 1)
        self.assertEqual(result["skipped"], 0)
        self.assertEqual(len(second_store.get_artworks()), 1)

    def test_import_preserves_image(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        second_store = GalleryStore(
            self.root / "second" / "gallery.db"
        )

        second_store.import_gallery(self.archive)

        artwork = second_store.get_artworks()[0]
        image = second_store.load_image(artwork["id"])

        self.assertIsNotNone(image)
        self.assertFalse(image.isNull())

    def test_duplicate_import_is_skipped(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        first = self.store.import_gallery(self.archive)
        second = self.store.import_gallery(self.archive)

        self.assertEqual(first["imported"], 0)
        self.assertEqual(first["skipped"], 1)
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["skipped"], 1)

    def test_invalid_archive_is_rejected(self):

        self.archive.write_text("not a ZIP file")

        with self.assertRaises(ValueError):
            self.store.import_gallery(self.archive)

    def test_empty_gallery_export(self):

        count = self.store.export_gallery(self.archive)

        self.assertEqual(count, 0)
        self.assertTrue(self.archive.is_file())

    # IMPORT PREVIEW TESTS

    def test_preview_new_collection(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        second_store = GalleryStore(
            self.root / "second" / "gallery.db"
        )

        preview = second_store.preview_import(self.archive)

        self.assertEqual(preview["total"], 1)
        self.assertEqual(preview["imported"], 1)
        self.assertEqual(preview["skipped"], 0)

        self.assertEqual(
            preview["artworks"][0]["name"],
            "Test Artwork",
        )

        self.assertFalse(
            preview["artworks"][0]["already_exists"]
        )

    def test_preview_duplicate_collection(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        preview = self.store.preview_import(self.archive)

        self.assertEqual(preview["total"], 1)
        self.assertEqual(preview["imported"], 0)
        self.assertEqual(preview["skipped"], 1)

        self.assertTrue(
            preview["artworks"][0]["already_exists"]
        )

    def test_preview_does_not_modify_gallery(self):

        self.create_artwork()
        self.store.export_gallery(self.archive)

        second_store = GalleryStore(
            self.root / "second" / "gallery.db"
        )

        before = second_store.get_artworks()

        second_store.preview_import(self.archive)

        after = second_store.get_artworks()

        self.assertEqual(before, after)
        self.assertEqual(len(after), 0)

        image_files = list(
            second_store.image_directory.glob("*.png")
        )

        self.assertEqual(len(image_files), 0)

    def test_preview_invalid_archive_is_rejected(self):

        self.archive.write_text("not a ZIP file")

        with self.assertRaises(ValueError):
            self.store.preview_import(self.archive)

    def test_preview_empty_collection(self):

        self.store.export_gallery(self.archive)

        preview = self.store.preview_import(self.archive)

        self.assertEqual(preview["total"], 0)
        self.assertEqual(preview["imported"], 0)
        self.assertEqual(preview["skipped"], 0)
        self.assertEqual(preview["artworks"], [])


if __name__ == "__main__":
    unittest.main()
