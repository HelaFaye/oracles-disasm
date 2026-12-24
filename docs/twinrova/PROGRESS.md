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
- Added the ROM-free source audit, six structural tests, and
  `.github/workflows/twinrova-source-audit.yml`.
- Vendored Picori's generic `tools/vox/mesh.py` geometry primitive with
  source commit/blob, GPL-3.0-or-later notice, and license text.
- Added synthetic mesh tests and pinned the NumPy test dependency.
- Added the Twinrova blueprint and source-data contract.

## Verified

- Source-audit workflow run: pending final run URL update.
- No retail ROM is required for the source-audit tests.
- No room image, mesh output, or ROM-derived capture has been added.

## Not yet implemented

- Oracle room layout/tileset/GFX/palette decoder.
- Original 2D room reconstruction and exact image/palette verification.
- Collision semantic expansion and the Oracle-specific height solver.
- Projection calibration and turned-view real-room review.
- Any runtime renderer or game-state capture path.

## Immediate next step

Implement a deterministic, headless **Oracle of Seasons room-state decoder**
for one named room using the committed small/large layout, tileset assignment,
mapping/collision, GFX header, and palette sources. Its output should be a
synthetic-free local PNG or raw indexed image plus a machine-readable manifest
of the complete room-state key. Do not begin voxel height fitting until the
original 2D output is correct.
