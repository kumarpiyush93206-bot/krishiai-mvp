import unittest

import cv2
import numpy as np

from main import quality_check


def image_bytes(color: tuple[int, int, int], leaf: bool = False) -> bytes:
    rng = np.random.default_rng(42)
    background = (220, 50, 50) if leaf else color
    pixels = np.full((256, 256, 3), background, dtype=np.int16)
    if leaf:
        cv2.ellipse(pixels, (128, 128), (45, 100), -25, 0, 360, color, -1)
    pixels += rng.integers(-20, 21, pixels.shape)
    encoded, buffer = cv2.imencode('.jpg', np.clip(pixels, 0, 255).astype(np.uint8))
    if not encoded:
        raise AssertionError('Could not encode test image')
    return buffer.tobytes()


class QualityCheckTests(unittest.TestCase):
    def test_rejects_clear_image_without_crop_colors(self) -> None:
        result = quality_check(image_bytes((220, 50, 50)))

        self.assertFalse(result['acceptable'])
        self.assertIn('crop leaf', result['message'])

    def test_rejects_red_fruit_image(self) -> None:
        result = quality_check(image_bytes((0, 0, 220)))

        self.assertFalse(result['acceptable'])

    def test_rejects_generic_green_image_without_leaf_shape(self) -> None:
        result = quality_check(image_bytes((40, 150, 40)))

        self.assertFalse(result['acceptable'])
        self.assertIn('leaf is clearly visible', result['message'])

    def test_accepts_clear_leaf_shaped_image(self) -> None:
        result = quality_check(image_bytes((40, 150, 40), leaf=True))

        self.assertTrue(result['acceptable'])


if __name__ == '__main__':
    unittest.main()
