from __future__ import annotations

import unittest
import uuid
from pathlib import Path

from PIL import Image

from src.compression_study.service import CompressionService


class CompressionServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_root = Path.cwd() / "temp_tests" / uuid.uuid4().hex
        self.temp_root.mkdir(parents=True, exist_ok=True)

    def test_compress_dataset_creates_three_results_for_each_image(self) -> None:
        root = self.temp_root / "compress_case"
        root.mkdir()
        images = []
        for index in range(10):
            path = root / f"image_{index:02d}.jpg"
            image = Image.new("RGB", (80, 60), (20 + index, 80, 140))
            image.save(path, format="JPEG")
            images.append(path)

        output_dir = root / "outputs"
        service = CompressionService(output_dir)
        results = service.compress_dataset(images)

        self.assertEqual(len(results), 30)
        self.assertTrue(service.report_path.exists())
        for result in results:
            self.assertTrue(result.compressed_path.exists())
            self.assertTrue(result.preview_path.exists())
            self.assertGreater(result.original_size, 0)
            self.assertGreater(result.compressed_size, 0)

    def test_validate_images_requires_minimum_ten_files(self) -> None:
        root = self.temp_root / "validation_case"
        root.mkdir()
        images = []
        for index in range(9):
            path = root / f"image_{index:02d}.jpg"
            path.write_bytes(b"not used by validation")
            images.append(path)

        service = CompressionService(root / "outputs")
        with self.assertRaises(ValueError):
            service.validate_images(images)


if __name__ == "__main__":
    unittest.main()
