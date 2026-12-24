#!/usr/bin/env python3
"""Validate the committed, ROM-free Oracle of Seasons voxel source corpus.

This checks the disassembly's already-extracted room layouts and tileset
records. It deliberately does not decompress a ROM, render Nintendo assets,
or infer terrain height from collision values.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SMALL_LAYOUT_BYTES = 0x50       # 10 x 8 metatiles
LARGE_LAYOUT_BYTES = 0xB0       # 16-byte stride x 11 rows; 15 columns are used
MAPPING_BYTES = 0x800           # 256 metatiles x 8 bytes (4 tile IDs + 4 attributes)
COLLISION_BYTES = 0x100         # 256 metatile collision bytes

# Counts describe the currently audited voxel branch corpus. Intentional
# additions/removals require rechecking the layout tables before changing them.
EXPECTED_COUNTS = {
    "small_rooms": 1280,
    "large_rooms": 428,
    "mappings": 51,
    "collisions": 51,
    "room_pack_seasons": 30,
}


def _season_values(path: Path) -> list[int]:
    values: list[int] = []
    for line in path.read_text().splitlines():
        line = line.split(";", 1)[0].strip()
        if not line.startswith(".db"):
            continue
        for token in line[3:].split():
            match = re.fullmatch(r"\$([0-9a-fA-F]{1,2})", token)
            if match:
                values.append(int(match.group(1), 16))
    return values


def inspect(root: Path = ROOT) -> dict:
    small = sorted((root / "rooms/seasons/small").glob("room*.bin"))
    large = sorted((root / "rooms/seasons/large").glob("room*.bin"))
    mappings = sorted((root / "tileset_layouts/seasons").glob("tilesetMappings*.bin"))
    collisions = sorted((root / "tileset_layouts/seasons").glob("tilesetCollisions*.bin"))

    mapping_ids = {p.name.removeprefix("tilesetMappings").removesuffix(".bin") for p in mappings}
    collision_ids = {p.name.removeprefix("tilesetCollisions").removesuffix(".bin") for p in collisions}

    small_bad = [(p, p.stat().st_size) for p in small if p.stat().st_size != SMALL_LAYOUT_BYTES]
    large_bad = [(p, p.stat().st_size) for p in large if p.stat().st_size != LARGE_LAYOUT_BYTES]
    mapping_bad = [(p, p.stat().st_size) for p in mappings if p.stat().st_size != MAPPING_BYTES]
    collision_bad = [(p, p.stat().st_size) for p in collisions if p.stat().st_size != COLLISION_BYTES]

    large_padding_bad = []
    for path in large:
        data = path.read_bytes()
        if len(data) == LARGE_LAYOUT_BYTES:
            padding = data[15::16]
            if len(padding) != 11 or any(padding):
                large_padding_bad.append(path)

    season_file = root / "data/seasons/roomPackSeasonTable.s"
    season_values = _season_values(season_file) if season_file.exists() else []
    season_bad = [v for v in season_values if v not in range(4)]

    required = [
        "data/seasons/roomLayoutGroupTable.s",
        "data/seasons/smallRoomLayoutTables.s",
        "data/seasons/largeRoomLayoutTables.s",
        "data/seasons/roomLayoutData.s",
        "data/seasons/tilesetAssignments.s",
        "data/seasons/tilesets.s",
        "data/seasons/tilesetHeaders.s",
        "data/seasons/tilesetMappings.s",
        "data/seasons/tilesetCollisions.s",
        "data/seasons/singleTileChanges.s",
        "code/seasons/loadTilesetData.s",
        "code/seasons/roomGfxChanges.s",
        "code/seasons/roomSpecificTileChanges.s",
        "constants/common/tileTypes.s",
        "constants/common/tilesetFlags.s",
        "constants/common/specialCollisionValues.s",
    ]
    missing = [p for p in required if not (root / p).is_file()]

    return {
        "small_rooms": len(small),
        "large_rooms": len(large),
        "mappings": len(mappings),
        "collisions": len(collisions),
        "small_bad": small_bad,
        "large_bad": large_bad,
        "large_padding_bad": large_padding_bad,
        "mapping_bad": mapping_bad,
        "collision_bad": collision_bad,
        "mapping_ids": mapping_ids,
        "collision_ids": collision_ids,
        "season_values": season_values,
        "season_bad": season_bad,
        "missing": missing,
    }


def issues(report: dict) -> list[str]:
    errors: list[str] = []
    for key, expected in EXPECTED_COUNTS.items():
        actual = len(report["season_values"]) if key == "room_pack_seasons" else report[key]
        if actual != expected:
            errors.append(f"{key}: expected {expected}, found {actual}")
    for key, label in (
        ("small_bad", "small room layout byte length"),
        ("large_bad", "large room layout byte length"),
        ("large_padding_bad", "large room row padding"),
        ("mapping_bad", "tileset mapping byte length"),
        ("collision_bad", "tileset collision byte length"),
        ("season_bad", "room-pack season value"),
        ("missing", "required source file"),
    ):
        for item in report[key]:
            errors.append(f"{label}: {item}")
    if report["mapping_ids"] != report["collision_ids"]:
        missing_collision = sorted(report["mapping_ids"] - report["collision_ids"])
        missing_mapping = sorted(report["collision_ids"] - report["mapping_ids"])
        errors.append(
            f"mapping/collision tileset IDs differ: missing collisions={missing_collision}, "
            f"missing mappings={missing_mapping}"
        )
    if set(report["season_values"]) != {0, 1, 2, 3}:
        errors.append(
            f"room-pack season table must exercise all four encoded states; "
            f"found {sorted(set(report['season_values']))}"
        )
    return errors


def main() -> int:
    report = inspect()
    print(
        f"small rooms: {report['small_rooms']} (expected {EXPECTED_COUNTS['small_rooms']})"
    )
    print(
        f"large rooms: {report['large_rooms']} (expected {EXPECTED_COUNTS['large_rooms']})"
    )
    print(
        f"tileset pairs: {report['mappings']} mapping files / "
        f"{report['collisions']} collision files"
    )
    print(f"room-pack season entries: {len(report['season_values'])}, values={sorted(set(report['season_values']))}")

    errors = issues(report)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1

    print("OK: room layouts, tileset records, source tables, and season states are structurally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
