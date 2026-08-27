from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from apply_alpha_mask import apply_mask  # noqa: E402


class ApplyAlphaMaskTests(unittest.TestCase):
    def test_preserves_source_rgb_including_one_pixel_fine_detail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            mask = root / "mask.png"
            output = root / "output.png"

            src = Image.new("RGB", (32, 24), "white")
            draw = ImageDraw.Draw(src)
            draw.line((16, 4, 16, 20), fill=(196, 151, 62), width=1)
            draw.ellipse((12, 15, 20, 23), fill=(220, 178, 83))
            src.save(source)

            matte = Image.new("L", (32, 24), 0)
            matte_draw = ImageDraw.Draw(matte)
            matte_draw.line((16, 4, 16, 20), fill=255, width=1)
            matte_draw.ellipse((12, 15, 20, 23), fill=255)
            matte.putpixel((15, 14), 128)
            matte.save(mask)

            report = apply_mask(source, mask, output)

            self.assertTrue(report["rgb_source_preserved"])
            with Image.open(source) as original, Image.open(output) as result:
                original_rgb = np.asarray(original.convert("RGB"))
                result_rgba = np.asarray(result.convert("RGBA"))
                np.testing.assert_array_equal(result_rgba[:, :, :3], original_rgb)
                self.assertEqual(result.getpixel((16, 4))[:3], (196, 151, 62))
                self.assertEqual(result.getpixel((16, 4))[3], 255)
                self.assertEqual(result.getpixel((0, 0))[3], 0)
                self.assertEqual(result.getpixel((15, 14))[3], 128)

    def test_uses_embedded_alpha_but_source_rgb(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            mask = root / "mask.png"
            output = root / "output.png"
            Image.new("RGB", (20, 20), (10, 20, 30)).save(source)
            generated = Image.new("RGBA", (20, 20), (250, 0, 250, 0))
            ImageDraw.Draw(generated).rectangle((5, 5, 14, 14), fill=(250, 0, 250, 255))
            generated.save(mask)

            report = apply_mask(source, mask, output)

            self.assertEqual(report["mask_kind"], "embedded-alpha")
            with Image.open(output) as result:
                self.assertEqual(result.getpixel((10, 10)), (10, 20, 30, 255))
                self.assertEqual(result.getpixel((0, 0)), (10, 20, 30, 0))

    def test_rejects_inverted_or_bad_border_mask(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            mask = root / "mask.png"
            output = root / "output.png"
            Image.new("RGB", (20, 20), "white").save(source)
            bad = Image.new("L", (20, 20), 255)
            ImageDraw.Draw(bad).rectangle((7, 7, 12, 12), fill=0)
            bad.save(mask)

            with self.assertRaisesRegex(ValueError, "canvas border"):
                apply_mask(source, mask, output)


if __name__ == "__main__":
    unittest.main()
