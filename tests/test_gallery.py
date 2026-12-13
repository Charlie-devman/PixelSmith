import tempfile
import unittest
from pathlib import Path

from PySide6.QtGui import QColor, QImage

from pixelsmith.core.gallery import GalleryStore


class TestGalleryStore(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = Path(self.temp_dir.name) / "gallery.db"

        self.gallery = GalleryStore(database_path)

        self.image = QImage(
            120,
            80,
            QImage.Format.Format_ARGB32,
        )
        self.image.fill(QColor("#a78bfa"))

    def tearDown(self):
        self.temp_dir.cleanup()

    def save_test_artwork(self):
        return self.gallery.save_artwork(
            name="Test Artwork",
            image=self.image,
            algorithm="Julia",
            seed=12345,
            complexity=5,
            symmetry=6,
            palette="Neon Dreams",
        )

    def test_save_artwork(self):
        artwork_id = self.save_test_artwork()

        self.assertIsNotNone(artwork_id)

        artworks = self.gallery.get_artworks()

        self.assertEqual(len(artworks), 1)
        self.assertEqual(artworks[0]["name"], "Test Artwork")

    def test_artwork_metadata(self):
        self.save_test_artwork()

        artwork = self.gallery.get_artworks()[0]

        self.assertEqual(artwork["algorithm"], "Julia")
        self.assertEqual(artwork["seed"], 12345)
        self.assertEqual(artwork["complexity"], 5)
        self.assertEqual(artwork["symmetry"], 6)
        self.assertEqual(artwork["palette"], "Neon Dreams")

    def test_load_saved_image(self):
        artwork_id = self.save_test_artwork()

        loaded_image = self.gallery.load_image(artwork_id)

        self.assertIsNotNone(loaded_image)
        self.assertFalse(loaded_image.isNull())
        self.assertEqual(loaded_image.width(), 120)
        self.assertEqual(loaded_image.height(), 80)

    def test_delete_artwork(self):
        artwork_id = self.save_test_artwork()

        self.assertTrue(
            self.gallery.delete_artwork(artwork_id)
        )

        self.assertEqual(
            self.gallery.get_artworks(),
            [],
        )

        self.assertIsNone(
            self.gallery.load_image(artwork_id)
        )

    def test_reject_empty_name(self):
        with self.assertRaises(ValueError):
            self.gallery.save_artwork(
                name=" ",
                image=self.image,
                algorithm="Spiral",
                seed=123,
                complexity=5,
                symmetry=6,
                palette="Ocean",
            )

    def test_reject_empty_image(self):
        empty_image = QImage()

        with self.assertRaises(ValueError):
            self.gallery.save_artwork(
                name="Empty Test",
                image=empty_image,
                algorithm="Spiral",
                seed=123,
                complexity=5,
                symmetry=6,
                palette="Ocean",
            )


if __name__ == "__main__":
    unittest.main()
