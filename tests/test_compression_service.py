from __future__ import annotations

import json
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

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

    def test_same_names_and_same_second_runs_preserve_all_outputs(self) -> None:
        images = []
        for index in range(10):
            path = self.temp_root / str(index) / "data.png"
            path.parent.mkdir()
            Image.new("RGB", (4, 4), (index, 0, 0)).save(path)
            images.append(path)

        service = CompressionService(self.temp_root / "output")
        with patch("src.compression_study.service.datetime") as clock:
            clock.now.return_value.strftime.return_value = "20251201_120000"
            first = service.compress_dataset(images)
            self.assertEqual(len({r.compressed_path.name for r in first}), 30)
            report = service.report_path
            second = service.compress_dataset(images)

        self.assertNotEqual(report, service.report_path)
        self.assertNotEqual(first[0].compressed_path, second[0].compressed_path)
        rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), len(first))
        for row, result in zip(rows, first):
            self.assertEqual(row["compressed_path"], result.compressed_path.name)
            self.assertEqual(row["compressed_size"], result.compressed_path.stat().st_size)
            self.assertEqual(result.preview_path.read_bytes(), result.image_path.read_bytes())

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
