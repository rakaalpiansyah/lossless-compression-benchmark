from __future__ import annotations

import bz2
import lzma
import zlib
from dataclasses import dataclass
from typing import Callable


CompressFn = Callable[[bytes], bytes]
DecompressFn = Callable[[bytes], bytes]


@dataclass(frozen=True)
class CompressionAlgorithm:
    name: str
    file_suffix: str
    description: str
    compress: CompressFn
    decompress: DecompressFn


def _zlib_compress(data: bytes) -> bytes:
    return zlib.compress(data, level=9)


def _zlib_decompress(data: bytes) -> bytes:
    return zlib.decompress(data)


def _bz2_compress(data: bytes) -> bytes:
    return bz2.compress(data, compresslevel=9)


def _bz2_decompress(data: bytes) -> bytes:
    return bz2.decompress(data)


def _lzma_compress(data: bytes) -> bytes:
    return lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)


def _lzma_decompress(data: bytes) -> bytes:
    return lzma.decompress(data)


ALGORITHMS: tuple[CompressionAlgorithm, ...] = (
    CompressionAlgorithm(
        name="DEFLATE (zlib)",
        file_suffix=".zlib",
        description="LZ77 dictionary compression with Huffman coding.",
        compress=_zlib_compress,
        decompress=_zlib_decompress,
    ),
    CompressionAlgorithm(
        name="BZip2",
        file_suffix=".bz2",
        description="Burrows-Wheeler Transform with Huffman coding.",
        compress=_bz2_compress,
        decompress=_bz2_decompress,
    ),
    CompressionAlgorithm(
        name="LZMA",
        file_suffix=".xz",
        description="High-ratio dictionary compression.",
        compress=_lzma_compress,
        decompress=_lzma_decompress,
    ),
)
