import unittest

from pixelsmith.algorithms.spirals import generate_spiral
from pixelsmith.algorithms.fractals import generate_mandelbrot
from pixelsmith.algorithms.julia import generate_julia
from pixelsmith.core.palette import PALETTES


class TestPixelSmithAlgorithms(unittest.TestCase):

    def setUp(self):
        self.width = 160
        self.height = 120
        self.palette = PALETTES["Neon Dreams"]
        self.complexity = 2

    def check_image(self, image):
        self.assertIsNotNone(image)
        self.assertFalse(image.isNull())
        self.assertEqual(image.width(), self.width)
        self.assertEqual(image.height(), self.height)

    def image_signature(self, image):
        return tuple(
            image.pixel(x, y)
            for x in (10, 40, 80, 120, 150)
            for y in (10, 30, 60, 90, 110)
        )

    def test_spiral_generation(self):
        image = generate_spiral(
            width=self.width,
            height=self.height,
            seed=1234,
            complexity=self.complexity,
            symmetry=6,
            palette=self.palette,
        )
        self.check_image(image)

    def test_spiral_seed_reproducibility(self):
        first = generate_spiral(
            self.width, self.height, 1234,
            self.complexity, 6, self.palette
        )
        second = generate_spiral(
            self.width, self.height, 1234,
            self.complexity, 6, self.palette
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_mandelbrot_generation(self):
        image = generate_mandelbrot(
            self.width,
            self.height,
            self.complexity,
            self.palette,
        )
        self.check_image(image)

    def test_mandelbrot_reproducibility(self):
        first = generate_mandelbrot(
            self.width, self.height,
            self.complexity, self.palette
        )
        second = generate_mandelbrot(
            self.width, self.height,
            self.complexity, self.palette
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_julia_generation(self):
        image = generate_julia(
            self.width,
            self.height,
            self.complexity,
            self.palette,
            seed=1234,
        )
        self.check_image(image)

    def test_julia_seed_reproducibility(self):
        first = generate_julia(
            self.width, self.height,
            self.complexity, self.palette, 1234
        )
        second = generate_julia(
            self.width, self.height,
            self.complexity, self.palette, 1234
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )


if __name__ == "__main__":
    unittest.main()
