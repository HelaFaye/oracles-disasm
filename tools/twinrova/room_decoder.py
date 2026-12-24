#!/usr/bin/env python3
"""Decode Oracle of Seasons room layouts into deterministic metatile manifests.

This first adapter resolves room 0x067 and other rooms whose selected tileset
uses the existing four-season tileset records. It does not render graphics,
apply assembly-only room-specific tile routines, or infer voxel heights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SEASONS = ("spring", "summer", "autumn", "winter")
SMALL_GROUPS = frozenset(range(5))
TILESET_ASSIGNMENT_FILES = {
    0: "group0Tilesets.bin",
    1: "group1Tilesets.bin",
    2: "group1Tilesets.bin",
    3: "group1Tilesets.bin",
    4: "group4Tilesets.bin",
    5: "group5Tilesets.bin",
    6: "group4Tilesets.bin",
    7: "group5Tilesets.bin",
}


class DecodeError(ValueError):
    """Raised when the available source data cannot resolve a room safely."""


def _strip_comment(line: str) -> str:
    return line.split(";", 1)[0].strip()


def _label_db_values(source: str, label: str) -> list[str]:
    """Return tokens from consecutive .db directives following an exact label."""
    lines = source.splitlines()
    label_re = re.compile(r"^\s*" + re.escape(label) + r"\s*:")
    start = next((i for i, line in enumerate(lines) if label_re.match(line)), None)
    if start is None:
        raise DecodeError(f"assembly label not found: {label}")

    values: list[str] = []
    found_data = False
    for line in lines[start + 1 :]:
        stripped = _strip_comment(line)
        if re.match(r"^[A-Za-z_@][A-Za-z0-9_@]*\s*:", stripped):
            # Several assembly tables intentionally alias the same data block
            # by placing consecutive labels before its first .db directive.
            if found_data:
                break
            continue
        if not stripped.startswith(".db"):
            continue
        found_data = True
        body = stripped[3:].strip()
        values.extend(token for token in re.split(r"[\s,]+", body) if token)
    return values


def _byte(token: str, context: str) -> int:
    token = token.strip()
    if token.startswith("$"):
        value = int(token[1:], 16)
    elif token.lower().startswith("0x"):
        value = int(token, 16)
    else:
        raise DecodeError(f"expected an explicit hexadecimal byte in {context}: {token}")
    if not 0 <= value <= 0xFF:
        raise DecodeError(f"byte outside range in {context}: {token}")
    return value


def _source_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_season(value: str | int | None) -> tuple[int | None, str]:
    if value is None or value == "default":
        return None, "room-pack default"
    if isinstance(value, int):
        index = value
    elif value.lower() in SEASONS:
        index = SEASONS.index(value.lower())
    else:
        try:
            index = int(value, 0)
        except ValueError as exc:
            raise DecodeError(f"unknown season: {value}") from exc
    if index not in range(4):
        raise DecodeError(f"season must be in 0..3, got {index}")
    return index, "command line override"


def parse_season_table(source: str) -> list[int]:
    """Read the literal season bytes from roomPackSeasonTable.s."""
    values: list[int] = []
    for line in source.splitlines():
        stripped = _strip_comment(line)
        if not stripped.startswith(".db"):
            continue
        body = stripped[3:].strip()
        for token in (part for part in re.split(r"[\s,]+", body) if part):
            values.append(_byte(token, "roomPackSeasonTable.s"))
    if len(values) != 30 or any(value not in range(4) for value in values):
        raise DecodeError(
            "roomPackSeasonTable.s must contain exactly 30 season bytes in the range 0..3"
        )
    return values


def parse_seasonal_tileset(
    source: str, tileset_index: int, season: int
) -> dict[str, Any]:
    """Resolve one eight-byte seasonal tileset definition record."""
    if tileset_index not in range(0x1B):
        raise DecodeError(
            f"tileset 0x{tileset_index:02x} is not in the seasonal definition table"
        )
    label = f"tileset{tileset_index:02x}Seasons"
    tokens = _label_db_values(source, label)
    if len(tokens) != 32:
        raise DecodeError(
            f"{label} must contain four eight-byte records; found {len(tokens)} tokens"
        )

    records = [tokens[offset : offset + 8] for offset in range(0, 32, 8)]
    record = records[season]
    word = _byte(record[0], f"{label} season {season}")
    flags = _byte(record[1], f"{label} season {season}")
    mapping_id, layout_group, animation_group = (
        _byte(record[i], f"{label} trailing fields") for i in (5, 6, 7)
    )
    return {
        "definition_index": tileset_index,
        "definition_label": label,
        "season_index": season,
        "season": SEASONS[season],
        "collision_word": word,
        "dungeon_index": None if (word & 0x0F) == 0x0F else word & 0x0F,
        "active_collision_nibble": word >> 4,
        "tileset_flags": flags,
        "unique_graphics": record[2],
        "graphics_header": record[3],
        "palette_header": record[4],
        "mapping_id": mapping_id,
        "layout_group": layout_group,
        "animation_group": animation_group,
    }


def decode_room_layout(data: bytes, layout_type: str) -> tuple[int, int, int, list[int]]:
    """Return width, height, stride, and visible row-major metatile IDs."""
    if layout_type == "small":
        width, height, stride, expected = 10, 8, 10, 0x50
    elif layout_type == "large":
        width, height, stride, expected = 15, 11, 16, 0xB0
    else:
        raise DecodeError(f"unknown room layout type: {layout_type}")

    if len(data) != expected:
        raise DecodeError(
            f"{layout_type} room layout must be {expected:#x} bytes; found {len(data):#x}"
        )
    if layout_type == "large":
        padding = data[15::16]
        if len(padding) != height or any(padding):
            raise DecodeError("large-room row padding must be 11 zero bytes")

    cells = [
        data[y * stride + x]
        for y in range(height)
        for x in range(width)
    ]
    return width, height, stride, cells


def _group_room_pairs(source: str, label: str, width: int) -> list[tuple[int, ...]]:
    tokens = _label_db_values(source, label)
    values = [_byte(token, label) for token in tokens]
    records: list[tuple[int, ...]] = []
    offset = 0
    while offset < len(values):
        if values[offset] == 0:
            break
        if offset + width > len(values):
            raise DecodeError(f"incomplete record in {label}")
        records.append(tuple(values[offset : offset + width]))
        offset += width
    return records


def _apply_single_tile_changes(
    source: str, group: int, room: int, room_flags: int, cells: list[int]
) -> list[dict[str, int]]:
    label = f"singleTileChangeGroup{group}Data"
    changes: list[dict[str, int]] = []
    for room_id, mask, position, replacement in _group_room_pairs(source, label, 4):
        if room_id != room or not (mask & room_flags):
            continue
        if position >= len(cells):
            raise DecodeError(
                f"{label} position 0x{position:02x} is outside the decoded room"
            )
        before = cells[position]
        cells[position] = replacement
        changes.append(
            {
                "position": position,
                "room_flag_mask": mask,
                "before": before,
                "after": replacement,
            }
        )
    return changes


def _room_specific_tile_handler(source: str, group: int, room: int) -> int | None:
    label = f"roomTileChangerCodeGroup{group}Data"
    for room_id, handler in _group_room_pairs(source, label, 2):
        if room_id == room:
            return handler
    return None


def _room_gfx_handler(source: str, group: int, room: int) -> int | None:
    label = f"@group{group}"
    for room_id, handler in _group_room_pairs(source, label, 2):
        if room_id == room:
            return handler
    return None


def decode_room(
    root: Path,
    group: int,
    room: int,
    season: str | int | None = None,
    room_flags: int = 0,
) -> dict[str, Any]:
    if group not in TILESET_ASSIGNMENT_FILES:
        raise DecodeError(f"room group must be in 0..7, got {group}")
    if room not in range(0x100):
        raise DecodeError(f"room index must be in 0..255, got {room}")
    if room_flags not in range(0x100):
        raise DecodeError(f"room flags must be in 0..255, got {room_flags}")

    layout_type = "small" if group in SMALL_GROUPS else "large"
    layout_path = root / f"rooms/seasons/{layout_type}/room{group:02x}{room:02x}.bin"
    assignment_path = root / (
        "rooms/seasons/" + TILESET_ASSIGNMENT_FILES[group]
    )
    layout_data = layout_path.read_bytes()
    width, height, stride, cells = decode_room_layout(layout_data, layout_type)

    assignment_data = assignment_path.read_bytes()
    if len(assignment_data) != 0x100:
        raise DecodeError(f"{assignment_path} must be exactly 256 bytes")
    assignment = assignment_data[room]
    assigned_tileset = assignment & 0x7F

    season_table_path = root / "data/seasons/roomPackSeasonTable.s"
    room_pack_path = root / "rooms/seasons/roomPacks.bin"
    room_pack: dict[str, int] | None = None
    default_season: int | None = None
    if group == 0:
        room_packs = room_pack_path.read_bytes()
        if len(room_packs) != 0x100:
            raise DecodeError("rooms/seasons/roomPacks.bin must be exactly 256 bytes")
        pack = room_packs[room]
        if pack != 0xFF:
            season_table = parse_season_table(season_table_path.read_text())
            if pack >= len(season_table):
                raise DecodeError(
                    f"room 0x{room:02x} references room pack 0x{pack:02x}, "
                    "outside the season table"
                )
            default_season = season_table[pack]
            room_pack = {
                "index": pack,
                "default_season_index": default_season,
                "default_season": SEASONS[default_season],
            }
    selected_season, season_source = _parse_season(season)
    if selected_season is None:
        if default_season is None:
            raise DecodeError(
                "no room-pack default season is available; pass --season explicitly"
            )
        selected_season = default_season

    tilesets_source_path = root / "data/seasons/tilesets.s"
    tileset = parse_seasonal_tileset(
        tilesets_source_path.read_text(), assigned_tileset, selected_season
    )

    mapping_path = (
        root
        / f"tileset_layouts/seasons/tilesetMappings{tileset['mapping_id']:02x}.bin"
    )
    collision_path = (
        root
        / f"tileset_layouts/seasons/tilesetCollisions{tileset['mapping_id']:02x}.bin"
    )
    mapping_data = mapping_path.read_bytes()
    collision_data = collision_path.read_bytes()
    if len(mapping_data) != 0x800:
        raise DecodeError(f"{mapping_path} must be exactly 0x800 bytes")
    if len(collision_data) != 0x100:
        raise DecodeError(f"{collision_path} must be exactly 0x100 bytes")

    single_changes_path = root / "data/seasons/singleTileChanges.s"
    single_changes = _apply_single_tile_changes(
        single_changes_path.read_text(), group, room, room_flags, cells
    )

    specific_changes_path = root / "code/seasons/roomSpecificTileChanges.s"
    specific_handler = _room_specific_tile_handler(
        specific_changes_path.read_text(), group, room
    )
    if specific_handler is not None:
        raise DecodeError(
            f"room-specific tile handler 0x{specific_handler:02x} applies to "
            f"group {group}, room 0x{room:02x}; its assembly routine is not "
            "interpreted by this decoder"
        )

    gfx_changes_path = root / "code/seasons/roomGfxChanges.s"
    gfx_handler = _room_gfx_handler(gfx_changes_path.read_text(), group, room)

    decoded_cells: list[dict[str, Any]] = []
    for index, metatile in enumerate(cells):
        x = index % width
        y = index // width
        record_offset = metatile * 8
        record = mapping_data[record_offset : record_offset + 8]
        if len(record) != 8:
            raise DecodeError(f"mapping record for metatile 0x{metatile:02x} is truncated")
        decoded_cells.append(
            {
                "x": x,
                "y": y,
                "metatile": metatile,
                "subtiles": list(record[:4]),
                "attributes": list(record[4:]),
                "collision": collision_data[metatile],
            }
        )

    source_paths = [
        layout_path,
        assignment_path,
        mapping_path,
        collision_path,
        tilesets_source_path,
        season_table_path,
        single_changes_path,
        specific_changes_path,
        gfx_changes_path,
    ]
    if group == 0:
        source_paths.append(room_pack_path)

    return {
        "schema_version": 1,
        "game": "oracle_of_seasons",
        "region": "US",
        "room": {
            "group": group,
            "index": room,
            "id": f"{group:02x}{room:02x}",
            "layout_type": layout_type,
            "width_metatiles": width,
            "height_metatiles": height,
            "storage_stride": stride,
            "source": str(layout_path.relative_to(root)),
        },
        "state": {
            "season_index": selected_season,
            "season": SEASONS[selected_season],
            "season_source": (
                "room-pack default" if season_source == "room-pack default"
                else "command line override"
            ),
            "room_pack": room_pack,
            "room_flags": room_flags,
            "tileset_assignment_byte": assignment,
            "unique_graphics_assignment_bit": bool(assignment & 0x80),
            "tileset": tileset,
            "single_tile_changes": single_changes,
            "room_specific_tile_handler": None,
            "room_gfx_handler": gfx_handler,
        },
        "tileset_sources": {
            "mapping": str(mapping_path.relative_to(root)),
            "collision": str(collision_path.relative_to(root)),
        },
        "rendering_status": {
            "decoded": [
                "room metatile layout",
                "2x2 subtile indices",
                "per-subtile attributes",
                "metatile collision bytes",
            ],
            "not_rendered": [
                "graphics-header VRAM loading",
                "palette data and hardware color conversion",
                "unique graphics payloads",
                "room GFX handler overlays",
                "animated tiles",
            ],
        },
        "source_sha256": {
            str(path.relative_to(root)): _source_hash(path)
            for path in source_paths
        },
        "cells": decoded_cells,
    }


def _number(value: str) -> int:
    value = value.strip()
    if value.startswith("$"):
        return int(value[1:], 16)
    return int(value, 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--group", type=_number, default=0)
    parser.add_argument("--room", type=_number, required=True, help="room byte, e.g. 0x67")
    parser.add_argument(
        "--season",
        default="default",
        help="default, spring, summer, autumn, winter, or numeric 0..3",
    )
    parser.add_argument("--room-flags", type=_number, default=0)
    parser.add_argument("--output", type=Path, help="write the JSON manifest to this path")
    args = parser.parse_args()

    try:
        manifest = decode_room(
            args.root,
            args.group,
            args.room,
            args.season,
            args.room_flags,
        )
    except (DecodeError, OSError) as exc:
        parser.error(str(exc))
        return 2

    output = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
