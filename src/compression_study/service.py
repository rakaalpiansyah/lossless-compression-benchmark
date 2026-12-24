from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Iterable
from uuid import uuid4

from PIL import Image

from .algorithms import ALGORITHMS, CompressionAlgorithm
from .models import CompressionResult
from .utils import is_supported_image, reduction_percent, safe_filename


class CompressionService:
    def __init__(self, output_dir: Path | str = "outputs") -> None:
        self.output_dir = Path(output_dir)
        self.compressed_dir = self.output_dir / "compressed"
        self.preview_dir = self.output_dir / "previews"

    @property
    def report_path(self) -> Path:
        return self.compressed_dir / "report.json"

    def start_new_run(self) -> None:
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid4().hex
        self.compressed_dir = self.output_dir / "compressed" / run_id
        self.preview_dir = self.output_dir / "previews" / run_id

    def prepare_output_dirs(self) -> None:
        self.compressed_dir.mkdir(parents=True, exist_ok=True)
        self.preview_dir.mkdir(parents=True, exist_ok=True)

    def collect_images_from_folder(self, folder: Path) -> list[Path]:
        if not folder.exists():
            return []
        return sorted(path for path in folder.iterdir() if path.is_file() and is_supported_image(path))

    def validate_images(self, image_paths: Iterable[Path], minimum_count: int = 10) -> list[Path]:
        images = [Path(path) for path in image_paths if is_supported_image(Path(path))]
        unique_images = sorted(set(images))
        if len(unique_images) < minimum_count:
            raise ValueError(f"Dataset harus berisi minimal {minimum_count} file gambar yang didukung.")
        return unique_images

    def compress_dataset(self, image_paths: Iterable[Path]) -> list[CompressionResult]:
        self.start_new_run()
        self.prepare_output_dirs()
        valid_images = self.validate_images(image_paths)
        results: list[CompressionResult] = []

        for index, image_path in enumerate(valid_images, start=1):
            original_bytes = image_path.read_bytes()
            self._verify_image(image_path)

            for algorithm in ALGORITHMS:
                results.append(self._compress_single(image_path, original_bytes, algorithm, index))

        report = [
            {
                "image": result.image_path.name,
                "algorithm": result.algorithm_name,
                "original_size": result.original_size,
                "compressed_size": result.compressed_size,
                "reduction_percent": result.reduction_percent,
                "elapsed_ms": result.elapsed_ms,
                "compressed_path": result.compressed_path.name,
                "preview_path": result.preview_path.name,
            }
            for result in results
        ]
        self.report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return results

    def _compress_single(
        self,
        image_path: Path,
        original_bytes: bytes,
        algorithm: CompressionAlgorithm,
        index: int,
    ) -> CompressionResult:
        base_name = f"{index:04d}_{safe_filename(image_path.stem)}"
        algorithm_name = safe_filename(algorithm.name.lower())
        compressed_path = self.compressed_dir / f"{base_name}_{algorithm_name}{algorithm.file_suffix}"
        preview_path = self.preview_dir / f"{base_name}_{algorithm_name}_preview{image_path.suffix.lower()}"

        started = time.perf_counter()
        compressed_bytes = algorithm.compress(original_bytes)
        restored_bytes = algorithm.decompress(compressed_bytes)
        elapsed_ms = (time.perf_counter() - started) * 1000

        if restored_bytes != original_bytes:
            raise ValueError(f"Hasil dekompresi {algorithm.name} tidak identik untuk {image_path.name}.")

        compressed_path.write_bytes(compressed_bytes)
        preview_path.write_bytes(restored_bytes)

        return CompressionResult(
            image_path=image_path,
            algorithm_name=algorithm.name,
            original_size=len(original_bytes),
            compressed_size=len(compressed_bytes),
            reduction_percent=reduction_percent(len(original_bytes), len(compressed_bytes)),
            compressed_path=compressed_path,
            preview_path=preview_path,
            elapsed_ms=elapsed_ms,
        )

    @staticmethod
    def _verify_image(image_path: Path) -> None:
        with Image.open(image_path) as image:
            image.verify()


