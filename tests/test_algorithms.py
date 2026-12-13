import unittest

from pixelsmith.algorithms.spirals import generate_spiral
from pixelsmith.algorithms.fractals import generate_mandelbrot
from pixelsmith.algorithms.julia import generate_julia
from pixelsmith.algorithms.flow_fields import generate_flow_field
from pixelsmith.algorithms.voronoi import generate_voronoi
from pixelsmith.algorithms.reaction_diffusion import generate_reaction_diffusion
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


    def test_voronoi_generation(self):
        image = generate_voronoi(
            width=self.width,
            height=self.height,
            seed=1234,
            complexity=self.complexity,
            palette=self.palette,
        )
        self.check_image(image)

    def test_voronoi_seed_reproducibility(self):
        first = generate_voronoi(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )
        second = generate_voronoi(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_voronoi_different_seeds(self):
        first = generate_voronoi(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )
        second = generate_voronoi(
            self.width, self.height, 5678,
            self.complexity, self.palette
        )

        self.assertNotEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_reaction_diffusion_generation(self):
        image = generate_reaction_diffusion(
            self.width,
            self.height,
            1234,
            self.complexity,
            self.palette,
        )
        self.check_image(image)

    def test_reaction_diffusion_seed_reproducibility(self):
        first = generate_reaction_diffusion(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )
        second = generate_reaction_diffusion(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_reaction_diffusion_different_seeds(self):
        first = generate_reaction_diffusion(
            self.width, self.height, 1234,
            self.complexity, self.palette
        )
        second = generate_reaction_diffusion(
            self.width, self.height, 5678,
            self.complexity, self.palette
        )

        self.assertNotEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_flow_field_generation(self):
        image = generate_flow_field(
            width=self.width,
            height=self.height,
            seed=1234,
            complexity=self.complexity,
            symmetry=6,
            palette=self.palette,
        )
        self.check_image(image)

    def test_flow_field_seed_reproducibility(self):
        first = generate_flow_field(
            self.width, self.height, 1234,
            self.complexity, 6, self.palette
        )
        second = generate_flow_field(
            self.width, self.height, 1234,
            self.complexity, 6, self.palette
        )

        self.assertEqual(
            self.image_signature(first),
            self.image_signature(second),
        )

    def test_flow_field_different_seeds(self):
        first = generate_flow_field(
            self.width, self.height, 1234,
            self.complexity, 6, self.palette
        )
        second = generate_flow_field(
            self.width, self.height, 5678,
            self.complexity, 6, self.palette
        )

        self.assertNotEqual(
            self.image_signature(first),
            self.image_signature(second),
        )


if __name__ == "__main__":
    unittest.main()
