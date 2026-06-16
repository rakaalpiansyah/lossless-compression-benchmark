from __future__ import annotations

from pathlib import Path


SUPPORTED_EXTENSIONS = {".tiff", ".tif", ".jpg", ".jpeg", ".bmp", ".png", ".nef"}


def is_supported_image(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_EXTENSIONS


def format_bytes(size: int) -> str:
    units = ("B", "KB", "MB", "GB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.2f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{size} B"


def reduction_percent(original_size: int, compressed_size: int) -> float:
    if original_size <= 0:
        return 0.0
    return ((original_size - compressed_size) / original_size) * 100


def safe_filename(value: str) -> str:
    allowed = []
    for char in value:
        allowed.append(char if char.isalnum() or char in ("-", "_") else "_")
    return "".join(allowed).strip("_") or "file"
