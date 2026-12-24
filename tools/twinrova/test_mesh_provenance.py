#!/usr/bin/env python3
"""Pin vendored Twinrova geometry and presentation modules to Picori source."""
from __future__ import annotations

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent
SOURCE_MARKER = '"""The solved pixels as a surface.'
EXPECTED_FNV1A64 = "6fce34fe5edfe59b"
SOURCE_COMMIT = "c9427e0ac4266cf7944666989dd3587943e4fbe2"
SOURCE_BLOB = "f7c8aa9283a95f8bbe58dde815984d2d36584aec"
OBJECT_MODEL_COMMIT = "72d19e038dfb55255522d9cfed26f7520546ded3"
OBJECT_MODEL_BLOB = "5c8b72b040a179ea9b35a506072a706f34c0e4af"
OBJECT_MODEL_FNV1A64 = "b1f1580238cb984d"
OBJECT_MODEL_MARKER = '"""Game-neutral stable object presentation and optional relief selection.'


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


def _object_model_body() -> str:
    source = (ROOT / "object_model.py").read_text(encoding="utf-8")
    marker = source.find(OBJECT_MODEL_MARKER)
    if marker < 0:
        raise AssertionError("vendored object model implementation marker is missing")
    return source[marker:]


class MeshProvenanceTests(unittest.TestCase):
    def test_implementation_matches_reviewed_picori_source_body(self):
        self.assertEqual(_fnv1a64(_implementation_body()), EXPECTED_FNV1A64)

    def test_notice_records_the_same_source_pin(self):
        notice = (ROOT / "NOTICE.md").read_text(encoding="utf-8")
        self.assertIn(SOURCE_COMMIT, notice)
        self.assertIn(SOURCE_BLOB, notice)

    def test_module_headers_record_both_source_pins(self):
        mesh = (ROOT / "mesh.py").read_text(encoding="utf-8")
        model = (ROOT / "object_model.py").read_text(encoding="utf-8")
        self.assertIn(SOURCE_COMMIT, mesh)
        self.assertIn(SOURCE_BLOB, mesh)
        self.assertIn(OBJECT_MODEL_COMMIT, model)
        self.assertIn(OBJECT_MODEL_BLOB, model)

    def test_object_model_matches_reviewed_picori_source_body(self):
        self.assertEqual(_fnv1a64(_object_model_body()), OBJECT_MODEL_FNV1A64)

    def test_notice_records_both_source_pins(self):
        notice = (ROOT / "NOTICE.md").read_text(encoding="utf-8")
        for pin in (
            SOURCE_COMMIT,
            SOURCE_BLOB,
            OBJECT_MODEL_COMMIT,
            OBJECT_MODEL_BLOB,
        ):
            self.assertIn(pin, notice)


if __name__ == "__main__":
    unittest.main(verbosity=2)
