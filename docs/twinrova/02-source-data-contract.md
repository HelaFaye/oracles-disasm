# 02 — Oracle of Seasons source-data contract

This document identifies the checked-in inputs used by Twinrova. Paths are
relative to the repository root. The source disassembly and the room/tileset
tables are authoritative; rendered guesses and old notes are not.

## Verified static corpus

The `voxel` branch's committed file inventory was inspected before the
first Twinrova changes:

| Source | Current inventory | Binary contract |
|---|---:|---|
| `rooms/seasons/small/roomXXXX.bin` | 1,280 files | 0x50 = 80 metatiles, 10×8 |
| `rooms/seasons/large/roomXXXX.bin` | 428 files | 0xB0 = 176 bytes, 16-byte row stride × 11 rows; 15 columns are room data and the final byte of each row is padding |
| `tileset_layouts/seasons/tilesetMappingsXX.bin` | 51 files | 0x800 = 256 records × 8 bytes |
| `tileset_layouts/seasons/tilesetCollisionsXX.bin` | 51 files | 0x100 = 256 collision bytes |

The mapping and collision sets have matching tileset IDs. Each 8-byte mapping
record contains four 8×8 graphics tile indices followed by four attribute
bytes for the 2×2 subtile composition of a 16×16 metatile. The collision file
contains one collision property byte per metatile index. The source explanation
is also recorded in [files.md](../../files.md), and
`tools/build/parseTilesetLayouts.py` implements the 8-byte mapping split.

The large-room 16th byte is storage padding, not a 16th visible column. The
room decoder must preserve the 16-byte row stride while exposing only the
15×11 logical room cells to geometry.

## Authoritative room and tileset tables

- `data/seasons/roomLayoutGroupTable.s`: group, room type/compression, layout
  table, and base data pointers.
- `data/seasons/smallRoomLayoutTables.s` and
  `data/seasons/largeRoomLayoutTables.s`: per-room references and layout
  reuse/aliasing.
- `data/seasons/roomLayoutData.s`: room-data labels and source includes.
- `data/seasons/tilesetAssignments.s`: per-room tileset-group assignments.
- `data/seasons/tilesets.s`: tileset definitions, flags, GFX headers, palette
  headers, mapping index, layout group, and animation references. Seasons
  adds seasonal tileset records that point to four distinct definitions.
- `data/seasons/tilesetHeaders.s`,
  `data/seasons/tilesetMappings.s`, and
  `data/seasons/tilesetCollisions.s`: mapping/collision load descriptors.
- `data/seasons/roomPackSeasonTable.s` and `data/seasons/roomPacks.s`: room
  pack and default season relationship.
- `data/seasons/singleTileChanges.s`,
  `code/seasons/roomSpecificTileChanges.s`, and
  `code/seasons/roomGfxChanges.s`: stateful tile/graphics substitutions.
- `code/seasons/loadTilesetData.s`: dynamic tileset selection and special
  cases including Temple Remains, Moblin's Keep, and the Gnarled Root entrance.

The assembly macros in `include/macros.s` describe room layout references
and the mapping/collision load headers. The existing dump tools are useful
format documentation, but Twinrova's initial adapter consumes the checked-in
disassembly outputs rather than requiring a retail ROM in CI.

## Visual source and GBC attributes

- `gfx/seasons/`, `gfx_compressible/seasons/`, and their common graphics
  counterparts contain source graphics; many editable assets are indexed
  four-color PNGs with optional `.properties` files.
- `data/seasons/gfxHeaders.s`, `data/seasons/uniqueGfxHeaders.s`,
  `data/seasons/paletteHeaders.s`, `data/seasons/paletteData.s`, and the
  corresponding animation tables define which graphics/palettes are loaded
  for a room state.
- Metatile attributes and palette selection are part of the visual result;
  tile index alone is not a unique visual identity. Preserve flips, palette
  bank, priority, and any overlay behavior that the source format encodes.

A correct room picture requires assembling the graphics into the actual
runtime tile slots selected by the active headers. Do not assume that a
conveniently named `gfx_tileset_*.png` alone is a complete room atlas.

## Collision and gameplay semantics

Use `tileset_layouts/seasons/tilesetCollisionsXX.bin` together with:

- `constants/common/tileTypes.s`;
- `constants/common/specialCollisionValues.s`;
- `constants/common/tilesetFlags.s`;
- `data/seasons/tile_properties/`;
- `code/collisionEffects.s`, room/tileset loading code, and any relevant
  room-specific handler.

The byte values are not interchangeable with enemy/object collision modes.
In particular, `notes/seasonsCollisions.txt` inventories collision modes used
by enemies and parts; it is **not** the terrain collision table and must not
drive floor/height classification.

Collision may depend on the active collision set and game state. Special
values include holes, bridges, stairs, rising floors, and minecart tracks.
Do not reduce all nonzero values to a single generic wall.

## Required room-state identity

A normalized static room key must retain at least:

- game = Seasons;
- layout group and room index;
- small/large room type and the correct storage stride;
- assigned tileset and selected seasonal tileset definition;
- room pack and active season/state modifier;
- relevant tileset flags, room flags, and global event flags;
- animal-companion selection when it changes the room graphics (for example
  Moblin's Keep);
- room-specific tile substitutions, loaded GFX headers, palette headers, and
  animation frame/state when they affect the captured art or geometry.

Do not merge variants merely because their room IDs or layout bytes match.
Temple Remains' state and Moblin's Keep's companion-dependent variant are
explicit loader evidence that the same nominal room can have different static
appearance/tileset state.

## Current decoder slice

`tools/twinrova/room_decoder.py` currently validates one real room-state path:
Oracle of Seasons group 0, room `0x0067`. It resolves that room's layout,
assignment byte, room-pack index and default season, the selected four-way
seasonal tileset record, mapping/collision file pair, simple room-flag-gated
single-tile changes, and registered room-GFX handler ID. For each of the 80
metatiles it emits four subtile indices, four attribute bytes, and the
corresponding collision byte. It records SHA-256 hashes for the source inputs.

The seasonal tileset parser intentionally rejects non-seasonal definitions
until their eight-byte record path is implemented. The decoder reports but
does not execute room-GFX handler `0x09` for room `0x0067` (scent-tree graphics),
nor does it execute assembly-only room-specific tile handlers; a room with an
uninterpreted tile handler is rejected. It does not yet model global event
flags, companion variants, GFX-header VRAM upload order, decompression, palette
hardware conversion, overlays, or animation. This is a deterministic source
manifest, not a reconstructed image and not a complete runtime state key.

Run the first real-room slice from the repository root:

```sh
python3 tools/twinrova/room_decoder.py --group 0 --room 0x67 --season default \
  --output tools/twinrova/out/room-0067.json
```

`--season` accepts `default`, `spring`, `summer`, `autumn`, `winter`, or an
explicit numeric value from 0 through 3. Group 0's `default` is taken from the
room's pack entry and the season lookup table. The `out/` path is ignored by
Git and remains local.


## Shared geometry adapter boundary

The shared Picori primitive accepts only a solved two-dimensional base-height
and rise field plus independent world/picture origins and an optional
`open_` closure mask. It emits textured quad geometry; it does not decode
Oracle layouts, select seasonal graphics, interpret GBC attributes, classify
collision, identify objects, or solve heights. See
[03 — Shared geometry base](03-shared-geometry-base.md) for its exact pinned
source and mirrored conformance tests.

The current room decoder emits a source manifest, not a rendered image or a
solved geometry field. Do not feed its raw collision bytes directly to
`mesh.build`. First reconstruct and verify the original GBC room image,
classify collision and visual surfaces from Oracle data, establish stable
Oracle object/template identities, and solve Oracle-specific heights and
rises. Preserve all room-state dimensions in those identities.

Relief metadata is represented by the shared schema-v1 API in
`tools/twinrova/object_model.py`: an adapter-namespaced stable object identity,
base and optional relief mesh references, an object opt-in, and a scene master
toggle. It is separate from the source-state key and collision model; disabled
relief selects the exact accepted base mesh. The selector and manifest schema
exist, but no Oracle object identity mapping, relief geometry generator, or
relief UI has been implemented.

## First source-audit command

```sh
python3 tools/twinrova/source_audit.py
python3 -m unittest discover -s tools/twinrova -p 'test_*.py' -v
```

The audit checks room sizes and large-room row padding, mapping/collision
pair completeness and byte lengths, the 30 room-pack season entries and all
four encoded values, and required source tables. It does not yet decode a
room image or decide a voxel height.
