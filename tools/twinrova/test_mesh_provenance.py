#!/usr/bin/env python3
"""Pin the vendored Twinrova mesh implementation to its Picori source body."""
from __future__ import annotations

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent
SOURCE_MARKER = '"""The solved pixels as a surface.'
EXPECTED_FNV1A64 = "6fce34fe5edfe59b"
SOURCE_COMMIT = "c9427e0ac4266cf7944666989dd3587943e4fbe2"
SOURCE_BLOB = "f7c8aa9283a95f8bbe58dde815984d2d36584aec"


def _implementation_body() -> str:
    source = (ROOT / "mesh.py").read_text(encoding="utf-8")
    marker = source.find(SOURCE_MARKER)
    if marker < 0:
        raise AssertionError("vendored mesh implementation marker is missing")
    return source[marker:]


def _fnv1a64(value: str) -> str:
    """Small deterministic drift sentinel; provenance remains in NOTICE.md."""
    result = 0xCBF29CE484222325
    for byte in value.encode("utf-8"):
        result ^= byte
        result = (result * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return f"{result:016x}"


class MeshProvenanceTests(unittest.TestCase):
    def test_implementation_matches_reviewed_picori_source_body(self):
        self.assertEqual(_fnv1a64(_implementation_body()), EXPECTED_FNV1A64)

    def test_notice_records_the_same_source_pin(self):
        notice = (ROOT / "NOTICE.md").read_text(encoding="utf-8")
        self.assertIn(SOURCE_COMMIT, notice)
        self.assertIn(SOURCE_BLOB, notice)

    def test_module_header_records_the_same_source_pin(self):
        module = (ROOT / "mesh.py").read_text(encoding="utf-8")
        self.assertIn(SOURCE_COMMIT, module)
        self.assertIn(SOURCE_BLOB, module)


if __name__ == "__main__":
    unittest.main(verbosity=2)
