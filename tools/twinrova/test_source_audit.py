#!/usr/bin/env python3
"""ROM-free structural tests for Project Twinrova's Seasons input data."""
from __future__ import annotations

import unittest

from source_audit import EXPECTED_COUNTS, ROOT, inspect, issues


class SeasonsSourceCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = inspect(ROOT)

    def test_room_layout_inventory_and_lengths(self):
        self.assertEqual(self.report["small_rooms"], EXPECTED_COUNTS["small_rooms"])
        self.assertEqual(self.report["large_rooms"], EXPECTED_COUNTS["large_rooms"])
        self.assertEqual(self.report["small_bad"], [])
        self.assertEqual(self.report["large_bad"], [])

    def test_large_room_padding_is_explicit_and_zeroed(self):
        self.assertEqual(self.report["large_padding_bad"], [])

    def test_tileset_mapping_and_collision_records_are_paired(self):
        self.assertEqual(self.report["mappings"], EXPECTED_COUNTS["mappings"])
        self.assertEqual(self.report["collisions"], EXPECTED_COUNTS["collisions"])
        self.assertEqual(self.report["mapping_ids"], self.report["collision_ids"])
        self.assertEqual(self.report["mapping_bad"], [])
        self.assertEqual(self.report["collision_bad"], [])

    def test_room_pack_table_encodes_all_four_seasons(self):
        self.assertEqual(len(self.report["season_values"]), EXPECTED_COUNTS["room_pack_seasons"])
        self.assertEqual(set(self.report["season_values"]), {0, 1, 2, 3})
        self.assertEqual(self.report["season_bad"], [])

    def test_semantic_and_variant_sources_are_present(self):
        self.assertEqual(self.report["missing"], [])

    def test_complete_corpus_passes_audit(self):
        self.assertEqual(issues(self.report), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
