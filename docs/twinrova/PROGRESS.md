# Project Twinrova progress

**Date:** 2026-12-24  
**Repository / branch:** `HelaFaye/oracles-disasm:voxel`

## Completed

- Read the repository's root `AGENTS.md`, README, `files.md`,
  `notes/seasonsCollisions.txt`, `text/info.txt`, and the archive README.
- Traced the Seasons room/tileset source through the room-layout dump format,
  mapping/collision definitions, tileset loader, room-pack seasons, and
  room-specific tile/GFX handlers.
- Verified the source corpus: 1,280 small layouts (0x50 bytes), 428 large
  layouts (0xB0 bytes), and 51 paired mapping/collision sets (0x800 / 0x100).
- Added the ROM-free source audit and six structural tests.
- Vendored Picori's generic `tools/vox/mesh.py` surface builder with three
  synthetic geometry tests, pinned NumPy dependency, source commit/blob,
  GPL-3.0-or-later notice, and license text.
- Added `.github/workflows/twinrova-source-audit.yml`.
- Added the Twinrova blueprint and source-data contract.
- Added `tools/twinrova/room_decoder.py`, which parses room layouts,
  per-room tileset assignments, group-0 room-pack defaults, four-way seasonal
  tileset records, mapping records, collision bytes, simple flag-gated
  single-tile edits, and room GFX handler identifiers. It emits a deterministic
  JSON manifest with source SHA-256 hashes.
- Added decoder tests for small/large layout shapes, large-room padding,
  seasonal records, season table validity, mapping/attribute/collision
  expansion, flag-gated substitutions, fail-closed room-specific handlers,
  aliased assembly labels, rejection of nonexistent group 7, and the committed
  room 0x0067.
- Corrected room filenames to use the two-digit group prefix used by the
  repository (for example `room0067.bin`), and taught the parser to handle
  consecutive assembly labels which alias the following data block.

## Verified

- The initial decoder CI run exposed the room filename prefix bug. That was
  corrected; the subsequent run passed all 18 tests.
- The subsequent alias-table parsing change has its own regression test.
  [Latest branch-head CI run 51634153631](https://github.com/HelaFaye/oracles-disasm/actions/runs/51634153631)
  passed on head `9bf228381dd6c3e38dc357b60f38a5ccd7688a30`; all 20 tests passed.
- The real committed room integration test resolves group 0 / room 0x0067 as
  a 10×8 room; room pack 0x14 (decimal 20); default season Spring (0); seasonal
  tileset definition 0; mapping set 0; and room GFX handler 0x09.
- For each of the room's 80 metatiles, the decoder emits four subtile tile
  indices, four per-subtile attributes, and the matching metatile collision
  byte.
- The source audit reports 1,280 small rooms, 428 large rooms, 51 matching
  mapping/collision pairs, and 30 room-pack season entries covering 0..3.
- No retail ROM, original-game capture, rendered room image, or voxel mesh was
  added to the repository.

## Current decoder boundary

- This is a deterministic room/metatile source manifest, not an indexed-color
  room renderer. The source graphics have not been assembled into runtime VRAM
  tile slots and GBC palettes have not been reconstructed.
- Seasonal tileset definitions are currently supported; non-seasonal
  definitions fail closed.
- The decoder applies simple single-tile table edits when the caller supplies
  room flags. It does not simulate global event flags, room-specific assembly
  tile routines, animal-companion variants, or dynamic loader state.
- Room GFX handler IDs are reported, not executed. Room 0x0067's handler 0x09
  loads scent-tree graphics; its overlay is not part of the decoded manifest.
- Collision bytes are preserved as source data. No collision taxonomy or
  height inference is claimed.
- No Oracle room has been claimed as voxelized.

## Next milestone: reconstruct the original 2D room

1. Trace GFX header parsing and decompression into runtime VRAM tile slots.
2. Resolve the active unique-GFX payload and the room 0x0067 scent-tree
   graphics overlay.
3. Parse the palette header/data path, including GBC palette attributes and
   hardware color conversion.
4. Render a deterministic 160×128 room image for group 0 / room 0x0067 after
   verifying the exact visible viewport and tile ordering against source code.
5. Compare locally against a capture from a verified US ROM in an appropriate
   Game Boy Color emulator. Keep ROMs and captures out of Git.
6. Only after image parity, classify collision semantics and begin height
   fitting with Picori's geometry core.


## Shared-base alignment (2026-12-24)

- Compared the vendored `tools/twinrova/mesh.py` implementation body with
  Picori `tools/vox/mesh.py` at commit
  `c9427e0ac4266cf7944666989dd3587943e4fbe2`; the 3,623-character body is
  identical after removing Twinrova's attribution header.
- Added `docs/twinrova/03-shared-geometry-base.md` to define the common
  game-neutral mesh boundary and the future per-object relief behavior.
- Added `test_mesh_provenance.py` to lock the currently reviewed copy to its
  source body and NOTICE pin. The existing workflow already discovers this
  test through its `test_*.py` pattern.
- Updated the blueprint to stop describing Picori's superseded
  pixel-column-first solver as the shared model. Picori's current
  tile/object/template architecture is the methodological reference; Oracle
  data and semantics remain Twinrova-owned.
- This remains an architecture/API stage: the room decoder still does not
  emit a GBC image or geometry field. The schema-v1 relief selector exists,
  but no Oracle object records, relief meshes, geometry generator, or UI exist.
- Alignment commit `ca1d3d1ce7db2b8c8c98f26879849e4664d095a6` passed
  [Twinrova CI run #41](https://github.com/HelaFaye/oracles-disasm/actions/runs/51639286730):
  the source audit passed and all 23 tests passed, including the three new
  mesh-provenance checks.
- Picori's contract/documentation commit `fa03d541280b34806f378ddd0d9597c4184fd9c6`
  passed [projection workflow run #5](https://github.com/HelaFaye/tmc/actions/runs/51639151538).
- The implementation and provenance test are unchanged after the validated
  alignment commit; a subsequent handoff-only update records these results.

## Shared mesh conformance (2026-12-24)

- Added three ROM-free conformance cases to mirror Picori's tests: independent
  world/texture origins and UV ordering; raised-row back/floor closure; and
  the `open_` closure mask.
- Picori counterpart: `tools/tests/test_vox_mesh_contract.py`; Twinrova:
  `tools/twinrova/test_mesh_contract.py`. The assertions are intentionally
  mirrored, with only the module import differing.
- Picori's existing projection workflow was widened to discover
  `test_vox_*.py` and to trigger when the new test changes. Twinrova's
  existing discovery pattern already includes the new file.
- Picori branch-head commit `41490f5c16c3e3ecbb4510ebdf89757b414ce5d1`
  passed [workflow run #10](https://github.com/HelaFaye/tmc/actions/runs/51640683722);
  all 6 projection and shared-mesh tests passed.
- Twinrova branch-head commit `833f010c01c794afeaa67c1473254caf11022f87`
  passed [workflow run #46](https://github.com/HelaFaye/oracles-disasm/actions/runs/51640657980);
  the Seasons source audit passed and all 26 tests passed.
- No game-specific semantics or relief implementation was added.

## Documentation alignment sweep (2026-12-24)

- Updated the root guidance to keep Picori's canonical mesh implementation
  and Twinrova's attributed vendor copy in sync, including the mirrored
  conformance assertions and their provenance rules.
- Updated the Twinrova blueprint and source-data contract to distinguish the
  shared mesh operation from Oracle-owned room decoding, GBC graphics/palette
  reconstruction, collision semantics, object identities, and projection.
- Updated the README, shared-base contract, and third-party NOTICE to explain
  both pinned shared modules, mirrored tests, the implemented selector, and
  the still-unimplemented relief generator/UI.
- Corrected a duplicated review instruction in the blueprint and maintained
  the root disassembly README's existing branch index entry for Project Twinrova.
- The completed documentation-sweep head
  `ef3be33864e758332f7741055ed2def97eebb386` passed
  [Twinrova workflow run #58](https://github.com/HelaFaye/oracles-disasm/actions/runs/51642127554):
  the source audit passed and all 26 tests passed.
- Picori's refreshed documentation head
  `7341d933f0ad2ebb4d4a0004f9ab27d1ab8503e9` passed
  [projection/mesh workflow run #27](https://github.com/HelaFaye/tmc/actions/runs/51642203653):
  all 6 ROM-free tests passed.
- No Oracle 2D renderer, accepted room geometry, Oracle object IDs, relief
  assets, or relief UI was added. The shared object-presentation API now exists;
  the next Twinrova gate remains 2D parity for Seasons room 0x0067.

## Shared object presentation API (2026-12-24)

- Added Picori's canonical schema-v1 object presentation module at
  `tools/vox/object_model.py`; Twinrova carries the attributed, provenance-
  checked copy at `tools/twinrova/object_model.py`.
- Canonical source pin: Picori commit
  `72d19e038dfb55255522d9cfed26f7520546ded3`, blob
  `5c8b72b040a179ea9b35a506072a706f34c0e4af`. The exact body is mirrored;
  Twinrova's provenance test and NOTICE record both mesh and object-model pins.
- Added `tools/twinrova/test_object_model.py`, mirrored from Picori's
  `tools/tests/test_vox_object_model.py`. It covers stable namespaced IDs,
  unique/deterministic manifests, scene master plus per-object opt-in,
  default-off behavior, and base-mesh fallback with explicit unavailable
  status when a requested relief asset is absent.
- Extended Picori's existing projection workflow to include the shared
  object-model module and test. Twinrova's existing workflow already discovers
  all `test_*.py` modules under `tools/twinrova/`.
- This is the second common game-neutral operation, not an object recognizer
  or geometry generator. Oracle room decoding still has no 2D image parity,
  stable object identities, accepted base geometry, relief assets, or UI.
- The selector never modifies collision, traversal, room state, or source
  measurements. The next Twinrova gate remains original-image reconstruction
  for Seasons group 0 / room 0x0067, then Oracle-specific object semantics.
- Verified Picori head `80162c17a304b4c4ff6349fd216519468dc6310f`
  with [run #38](https://github.com/HelaFaye/tmc/actions/runs/51644685120):
  15 projection, mesh, and object-presentation tests passed.
- Verified Twinrova head `d1012f3c5dbf55392f03f3d01bb1d28bc549b8f2`
  with [run #80](https://github.com/HelaFaye/oracles-disasm/actions/runs/51644897341):
  source audit and 37 tests passed.
