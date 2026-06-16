from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CompressionResult:
    image_path: Path
    algorithm_name: str
    original_size: int
    compressed_size: int
    reduction_percent: float
    compressed_path: Path
    preview_path: Path
    elapsed_ms: float

    @property
    def compression_ratio(self) -> float:
        if self.compressed_size == 0:
            return 0.0
        return self.original_size / self.compressed_size

