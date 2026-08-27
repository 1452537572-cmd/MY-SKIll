from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from normalize_png import normalize  # noqa: E402


class NormalizePngTests(unittest.TestCase):
    def test_resizes_same_aspect_rgba_to_source_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.jpg"
            generated = root / "generated.png"
            output = root / "output.png"
            Image.new("RGB", (40, 20), "white").save(source)
            image = Image.new("RGBA", (80, 40), (20, 30, 40, 255))
            image.putpixel((0, 0), (0, 0, 0, 0))
            image.save(generated)

            report = normalize(source, generated, output)

            self.assertTrue(report["resized"])
            with Image.open(output) as result:
                self.assertEqual(result.size, (40, 20))
                self.assertEqual(result.mode, "RGBA")

    def test_rejects_fully_opaque_generated_image(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            generated = root / "generated.png"
            output = root / "output.png"
            Image.new("RGB", (20, 20), "white").save(source)
            Image.new("RGBA", (20, 20), (20, 30, 40, 255)).save(generated)

            with self.assertRaisesRegex(ValueError, "fully opaque"):
                normalize(source, generated, output)

    def test_rejects_aspect_ratio_drift(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            generated = root / "generated.png"
            output = root / "output.png"
            Image.new("RGB", (40, 20), "white").save(source)
            Image.new("RGBA", (40, 40), (20, 30, 40, 100)).save(generated)

            with self.assertRaisesRegex(ValueError, "aspect ratio"):
                normalize(source, generated, output)


if __name__ == "__main__":
    unittest.main()

