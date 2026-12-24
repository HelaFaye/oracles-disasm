#!/usr/bin/env python3
"""Tests for the Oracle of Seasons room-state decoder."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from room_decoder import (
    DecodeError,
    decode_room,
    decode_room_layout,
    parse_season_table,
    parse_seasonal_tileset,
    _group_room_pairs,
)
from source_audit import ROOT


def seasonal_tileset_source() -> str:
    lines = ["tileset00Seasons:"]
    for _season in range(4):
        lines.extend(
            [
                "    .db $0f, $01",
                "    .db UNIQUE_GFXH_TEST",
                "    .db GFXH_TEST",
                "    .db PALH_TEST",
                "    .db $00, $00, $00",
            ]
        )
    lines.append("tileset01Seasons:")
    return "\n".join(lines) + "\n"


def season_table_source(default: int = 2) -> str:
    values = [0] * 30
    values[20] = default
    return "roomPackSeasonTable:\n    .db " + ", ".join(
        "$%02x" % value for value in values
    ) + "\n"


class RoomLayoutDecoderTests(unittest.TestCase):
    def test_small_room_layout_is_row_major_10_by_8(self):
        data = bytes(range(0x50))
        width, height, stride, cells = decode_room_layout(data, "small")
        self.assertEqual((width, height, stride), (10, 8, 10))
        self.assertEqual(cells, list(range(0x50)))

    def test_large_room_layout_ignores_zero_padding_column(self):
        rows = [bytes(range(row * 15, row * 15 + 15)) + b"\0" for row in range(11)]
        data = b"".join(rows)
        width, height, stride, cells = decode_room_layout(data, "large")
        self.assertEqual((width, height, stride), (15, 11, 16))
        self.assertEqual(len(cells), 165)
        self.assertEqual(cells[:15], list(range(15)))
        self.assertEqual(cells[15:30], list(range(15, 30)))

    def test_large_room_rejects_nonzero_padding(self):
        data = bytearray(0xB0)
        data[15] = 1
        with self.assertRaisesRegex(DecodeError, "padding"):
            decode_room_layout(bytes(data), "large")

    def test_seasonal_tileset_parser_selects_fourth_record(self):
        record = parse_seasonal_tileset(seasonal_tileset_source(), 0, 3)
        self.assertEqual(record["season"], "winter")
        self.assertEqual(record["mapping_id"], 0)
        self.assertEqual(record["active_collision_nibble"], 0)
        self.assertEqual(record["unique_graphics"], "UNIQUE_GFXH_TEST")

    def test_season_table_requires_exactly_thirty_valid_entries(self):
        values = parse_season_table(season_table_source(3))
        self.assertEqual(len(values), 30)
        self.assertEqual(values[20], 3)
        with self.assertRaises(DecodeError):
            parse_season_table("roomPackSeasonTable:\n .db $04\n")

    def _fixture_root(self, root: Path) -> Path:
        (root / "rooms/seasons/small").mkdir(parents=True)
        (root / "tileset_layouts/seasons").mkdir(parents=True)
        (root / "data/seasons").mkdir(parents=True)
        (root / "code/seasons").mkdir(parents=True)

        room = bytearray(0x50)
        room[0] = 1
        room[1] = 2
        room[2] = 3
        (root / "rooms/seasons/small/room0067.bin").write_bytes(room)

        assignments = bytearray(0x100)
        assignments[0x67] = 0
        (root / "rooms/seasons/group0Tilesets.bin").write_bytes(assignments)

        packs = bytearray(0x100)
        packs[0x67] = 20
        (root / "rooms/seasons/roomPacks.bin").write_bytes(packs)

        mappings = bytearray(0x800)
        mappings[1 * 8 : 1 * 8 + 8] = bytes([10, 11, 12, 13, 1, 2, 3, 4])
        mappings[2 * 8 : 2 * 8 + 8] = bytes([20, 21, 22, 23, 5, 6, 7, 8])
        mappings[3 * 8 : 3 * 8 + 8] = bytes([30, 31, 32, 33, 9, 10, 11, 12])
        (root / "tileset_layouts/seasons/tilesetMappings00.bin").write_bytes(mappings)
        collisions = bytearray(0x100)
        collisions[1] = 0x0A
        collisions[2] = 0x19
        collisions[3] = 0x10
        (root / "tileset_layouts/seasons/tilesetCollisions00.bin").write_bytes(collisions)

        (root / "data/seasons/tilesets.s").write_text(seasonal_tileset_source())
        (root / "data/seasons/roomPackSeasonTable.s").write_text(
            season_table_source(2)
        )
        (root / "data/seasons/singleTileChanges.s").write_text(
            "singleTileChangeGroup0Data:\n"
            "    .db $67, $40, $02, $2a\n"
            "    .db $00, $00\n"
        )
        (root / "code/seasons/roomSpecificTileChanges.s").write_text(
            "roomTileChangerCodeGroup0Data:\n    .db $00\n"
        )
        (root / "code/seasons/roomGfxChanges.s").write_text(
            "@group0:\n    .db $67, $09\n    .db $00\n"
            "@group1:\n    .db $00\n"
        )
        return root

    def test_nonexistent_room_layout_group_seven_is_rejected(self):
        with self.assertRaisesRegex(DecodeError, "group must be in 0..6"):
            decode_room(ROOT, 7, 0x67)

    def test_aliased_assembly_labels_share_the_following_data_block(self):
        source = (
            "singleTileChangeGroup2Data:\n"
            "singleTileChangeGroup3Data:\n"
            "singleTileChangeGroup4Data:\n"
            "    .db $39, $80, $07, $a0\n"
            "    .db $00, $00\n"
            "singleTileChangeGroup5Data:\n"
            "    .db $00, $00\n"
        )
        expected = [(0x39, 0x80, 0x07, 0xA0)]
        self.assertEqual(
            _group_room_pairs(source, "singleTileChangeGroup2Data", 4),
            expected,
        )
        self.assertEqual(
            _group_room_pairs(source, "singleTileChangeGroup3Data", 4),
            expected,
        )
        self.assertEqual(
            _group_room_pairs(source, "singleTileChangeGroup4Data", 4),
            expected,
        )

    def test_real_committed_room_067_resolves_season_and_metatiles(self):
        manifest = decode_room(ROOT, 0, 0x67)
        self.assertEqual(manifest["room"]["id"], "0067")
        self.assertEqual(
            (
                manifest["room"]["width_metatiles"],
                manifest["room"]["height_metatiles"],
                manifest["room"]["storage_stride"],
            ),
            (10, 8, 10),
        )
        self.assertEqual(manifest["state"]["room_pack"]["index"], 20)
        self.assertEqual(manifest["state"]["season"], "spring")
        self.assertEqual(manifest["state"]["tileset"]["definition_index"], 0)
        self.assertEqual(manifest["state"]["tileset"]["mapping_id"], 0)
        self.assertEqual(manifest["state"]["room_gfx_handler"], 0x09)
        self.assertEqual(len(manifest["cells"]), 80)
        self.assertEqual(len(manifest["source_sha256"]), 10)

    def test_fixture_decoder_expands_mapping_and_collision_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture_root(Path(directory))
            manifest = decode_room(root, 0, 0x67)
        self.assertEqual(manifest["state"]["season"], "autumn")
        self.assertEqual(manifest["cells"][0]["subtiles"], [10, 11, 12, 13])
        self.assertEqual(manifest["cells"][0]["attributes"], [1, 2, 3, 4])
        self.assertEqual(manifest["cells"][0]["collision"], 0x0A)
        self.assertEqual(manifest["cells"][1]["subtiles"], [20, 21, 22, 23])
        self.assertEqual(manifest["cells"][1]["collision"], 0x19)

    def test_single_tile_change_is_applied_only_when_flag_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture_root(Path(directory))
            baseline = decode_room(root, 0, 0x67, room_flags=0)
            changed = decode_room(root, 0, 0x67, room_flags=0x40)
        self.assertEqual(baseline["cells"][2]["metatile"], 3)
        self.assertEqual(changed["cells"][2]["metatile"], 0x2A)
        self.assertEqual(len(changed["state"]["single_tile_changes"]), 1)

    def test_unimplemented_room_specific_tile_routine_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self._fixture_root(Path(directory))
            (root / "code/seasons/roomSpecificTileChanges.s").write_text(
                "roomTileChangerCodeGroup0Data:\n"
                "    .db $67, $02\n"
                "    .db $00\n"
            )
            with self.assertRaisesRegex(DecodeError, "not interpreted"):
                decode_room(root, 0, 0x67)


if __name__ == "__main__":
    unittest.main(verbosity=2)
