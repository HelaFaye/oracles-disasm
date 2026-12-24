# Project Twinrova handoff

**Repository:** `HelaFaye/oracles-disasm`  
**Branch:** `voxel`  
**Project:** Oracle of Seasons voxel reconstruction  
**Last updated:** 2026-12-24  
**Current decoder implementation:** `tools/twinrova/room_decoder.py`  
**Current decoder test suite:** `tools/twinrova/test_room_decoder.py`

## Authority and scope

- Root `AGENTS.md` and root README govern repository policy and supported
  build regions.
- Initial scope is Oracle of Seasons, US revision only.
- Start with [the blueprint](01-blueprint.md) and
  [the source-data contract](02-source-data-contract.md).
- Oracle of Ages is deferred; do not silently combine its room/tileset state.
- The disassembly remains the authority for game-specific behavior.

## Engineering references

- Picori mesh source pin: `HelaFaye/tmc:vr`,
  `c9427e0ac4266cf7944666989dd3587943e4fbe2`; original blob
  `f7c8aa9283a95f8bbe58dde815984d2d36584aec`. Vendored under
  `tools/twinrova/mesh.py`, GPL-3.0-or-later; see
  `tools/twinrova/NOTICE.md` and `COPYING`.
- Four Swords reference pin:
  `inputloop/fourSwordsFromThePast:main`,
  `e5849ce4ea27d145b512ab373a23b7a675b95b73`. Comparative reference only;
  no code/assets copied.

## Current implementation

- `tools/twinrova/source_audit.py`: ROM-free check of layout, mapping,
  collision, and season source data.
- `tools/twinrova/room_decoder.py`: deterministic room/metatile JSON decoder.
  The committed real-room integration case is group 0 / room 0x0067.
- `tools/twinrova/mesh.py`: Picori-derived generic pixel-surface mesh core.
- `tools/twinrova/test_source_audit.py`,
  `test_room_decoder.py`, and `test_mesh.py`: source, decoder, and mesh
  regression coverage.
- `.github/workflows/twinrova-source-audit.yml`: push validation for branch
  `voxel`, pull-request path validation, and manual dispatch.
- `docs/twinrova/PROGRESS.md`: verified work and remaining gates.

## Verified room 0x0067

The current real-room fixture resolves as follows:

- Layout: group 0, room 0x0067, small-room 10×8 metatiles, 10-byte row stride.
- Room pack: index 0x14 (20).
- Default season: Spring (encoded value 0).
- Assigned tileset: seasonal tileset definition 0, Spring record.
- Mapping/collision: tileset mapping set 0; each room metatile expands to four
  8×8 tile indices, four attribute bytes, and one collision byte.
- Room GFX handler: 0x09, the scent-tree graphics handler; its graphics overlay
  is identified but not executed or rendered by the decoder.

The decoder applies simple table-driven single-tile changes when the caller
supplies the relevant room flags. It detects room-specific assembly tile
handlers and fails closed when one is present but not interpreted. Assembly
label aliases are handled explicitly so consecutive labels share their
following data block.

## Decoder boundaries

The JSON output is not a GBC image and is not a full runtime-state emulator.
The current implementation does not yet:
- parse GFX-header loading/decompression into runtime VRAM slots;
- load unique graphics or execute room-specific GFX overlays;
- parse palette data into GBC hardware colors;
- render animation frames;
- simulate global event flags, companion variants, or every room-specific
  assembly routine;
- classify collision bytes into height/floor geometry.

Non-seasonal tileset definitions fail closed. Collision data is preserved as
raw source bytes; the decoder does not turn every nonzero byte into a wall.
No room has been claimed as voxelized.

## Verification commands

From the repository root:

```sh
python3 tools/twinrova/source_audit.py
python3 -m pip install -r tools/twinrova/requirements.txt
python3 -m unittest discover -s tools/twinrova -p 'test_*.py' -v
python3 tools/twinrova/room_decoder.py --group 0 --room 0x67 --season default \
  --output tools/twinrova/out/room-0067.json
```

[Latest full branch-head CI run 51634153631](https://github.com/HelaFaye/oracles-disasm/actions/runs/51634153631)
passed on head `9bf228381dd6c3e38dc357b60f38a5ccd7688a30`. The source audit
passed and all 20 tests passed, including the aliased-table parser regression,
the rejection of nonexistent room group 7, and the real committed room 0x0067
decode. The subsequent change to `docs/twinrova/PROGRESS.md` only records that
successful run; no decoder code or test fixture changed after the validated
head.

The source audit is ROM-free. The mesh tests validate the generic surface
builder on synthetic arrays. The decoder test verifies a real checked-in room
layout/assignment/season/mapping/collision path, but does not establish image
parity, Oracle collision semantics, real-room geometry validity, or projection
parity.

## Next steps

1. Trace the graphics-header and graphics-decompression paths that determine
   runtime VRAM tile slots for room 0x0067.
2. Resolve and load the unique-GFX and scent-tree graphics payloads associated
   with that room's GFX handler 0x09.
3. Trace palette-header/data loading and the GBC palette attribute/color path.
4. Produce a deterministic room image locally; do not commit ROM-derived art
   or new captures.
5. Compare against a verified US ROM capture in an appropriate GBC emulator.
6. Only after 2D parity, classify collision semantics, fit the height/surface
   model, and review canonical plus turned views.

## Constraints

- Do not commit ROMs or newly generated ROM-derived images/meshes.
- Keep source mapping and collision records distinct.
- Large room data has a 16-byte stride; the final byte of each row is padding.
- Do not interpret `notes/seasonsCollisions.txt` as map terrain.
- Do not assume Picori's GBA projection scale or Four Swords' camera directly
  describes Oracle's Game Boy Color projection.
- Do not modify assembly/runtime behavior in this tooling workstream.


## Shared-base alignment (2026-12-24)

- Picori's canonical contract is
  [`docs/vr/15-shared-geometry-core.md`](https://github.com/HelaFaye/tmc/blob/vr/docs/vr/15-shared-geometry-core.md);
  Twinrova's consumer contract is `docs/twinrova/03-shared-geometry-base.md`.
- Picori branch `vr` documentation commit:
  `fa03d541280b34806f378ddd0d9597c4184fd9c6`. Its projection/mesh workflow
  [run #5 passed](https://github.com/HelaFaye/tmc/actions/runs/51639151538).
- Twinrova alignment commit:
  `ca1d3d1ce7db2b8c8c98f26879849e4664d095a6`. Its
  [CI run #41 passed](https://github.com/HelaFaye/oracles-disasm/actions/runs/51639286730):
  ROM-free source audit passed and all 23 tests passed, including the new
  provenance checks.
- The pinned mesh implementation body is unchanged and byte-for-byte
  identical to Picori's reviewed source after its attribution header is
  removed. The tests now detect local drift from that pinned body.
- The shared layer remains limited to low-level surface mesh construction.
  Picori's TMC-specific tile/object/level logic and GBA projection remain
  Picori-owned; Oracle state decoding, graphics/palette reconstruction,
  collision interpretation, and GBC projection remain Twinrova-owned.
- The shared schema-v1 object-presentation/relief selector is implemented
  and provenance-pinned to Picori, but no Oracle object records or relief
  meshes/UI exist. No Oracle room has been rendered or voxelized.
- No standalone shared-core repository or runtime dependency was created.
  Extraction is deferred until both projects demonstrate a stable need for
  more than the current common primitive.

## Shared mesh conformance handoff (2026-12-24)

- Matching synthetic cases are present in Picori
  `tools/tests/test_vox_mesh_contract.py` and Twinrova
  `tools/twinrova/test_mesh_contract.py`: world/texture origins and UVs,
  back/floor closure, and `open_` mask behavior.
- The test modules intentionally differ only in how they import the local
  canonical/vendored mesh implementation.
- Picori's projection workflow now includes both `test_vox_projection.py`
  and `test_vox_mesh_contract.py`; Twinrova's existing discovery includes
  its new conformance test.
- Verified branch-head CI:
  - Picori `41490f5c16c3e3ecbb4510ebdf89757b414ce5d1`:
    [run #10 passed](https://github.com/HelaFaye/tmc/actions/runs/51640683722),
    6 projection/mesh tests.
  - Twinrova `833f010c01c794afeaa67c1473254caf11022f87`:
    [run #46 passed](https://github.com/HelaFaye/oracles-disasm/actions/runs/51640657980),
    source audit plus 26 tests.
- The shared mesh pin remains Picori commit
  `c9427e0ac4266cf7944666989dd3587943e4fbe2` / blob
  `f7c8aa9283a95f8bbe58dde815984d2d36584aec`.
- The presentation selector exists, but Oracle object IDs and relief assets
  must wait for original 2D image parity, verified Oracle object semantics,
  and accepted base geometry. Do not derive durable object IDs from decoder
  metatile indexes or transient viewer labels.

## Documentation alignment handoff (2026-12-24)

- The cross-project contract is defined by Picori
  `docs/vr/15-shared-geometry-core.md` and Twinrova
  `docs/twinrova/03-shared-geometry-base.md`.
- Picori owns the canonical builder at
  `tools/vox/mesh.py`, commit
  `c9427e0ac4266cf7944666989dd3587943e4fbe2`, blob
  `f7c8aa9283a95f8bbe58dde815984d2d36584aec`. Twinrova vendors the attributed
  copy at `tools/twinrova/mesh.py`; the provenance test and NOTICE lock the pin.
- The mirrored conformance assertions are byte-identical in
  `tools/twinrova/test_mesh_contract.py` and
  Picori's `tools/tests/test_vox_mesh_contract.py`.
- Documentation now distinguishes the common surface mesher from all
  Oracle-specific source/state, graphics, palette, collision, object, and
  projection semantics. It also records relief as default-off future
  presentation behavior, not current functionality.
- The completed documentation-sweep head
  `ef3be33864e758332f7741055ed2def97eebb386` passed
  [Twinrova run #58](https://github.com/HelaFaye/oracles-disasm/actions/runs/51642127554),
  including the Seasons source audit and all 26 tests. Picori's refreshed
  documentation head `7341d933f0ad2ebb4d4a0004f9ab27d1ab8503e9` passed
  [run #27](https://github.com/HelaFaye/tmc/actions/runs/51642203653),
  all 6 projection/mesh tests.
- Current blocker is unchanged: room 0x0067 has a structured source manifest,
  but not original-image parity or accepted 3D geometry. The shared object
  presentation schema/selector is implemented; do not publish Oracle object
  records or generate relief assets until those gates and stable Oracle object
  identities exist.

## Shared object presentation API handoff (2026-12-24)

- Shared mesh primitive remains pinned to Picori
  `c9427e0ac4266cf7944666989dd3587943e4fbe2` /
  `f7c8aa9283a95f8bbe58dde815984d2d36584aec`.
- Shared object presentation module is pinned to Picori
  `72d19e038dfb55255522d9cfed26f7520546ded3` /
  `5c8b72b040a179ea9b35a506072a706f34c0e4af`. Vendor copy:
  `tools/twinrova/object_model.py`; provenance and GPL terms are recorded in
  `tools/twinrova/test_mesh_provenance.py`, `NOTICE.md`, and `COPYING`.
- Schema v1 defines `StableObjectIdentity(adapter, key)`,
  `ObjectPresentation` with required base and optional relief mesh refs,
  object-level default-off opt-in/profile, and `ScenePresentation` with a
  default-off master switch. `resolve_mesh` selects relief only when both
  switches are on and an asset exists; otherwise it selects the base mesh and
  reports whether the requested relief asset is unavailable.
- Mirrored ROM-free assertions live in
  `tools/twinrova/test_object_model.py` and
  Picori's `tools/tests/test_vox_object_model.py`.
- This is presentation metadata and asset selection only. No stable Oracle
  object IDs, relief mesh generation, or relief UI exist yet. Do not create
  object records from decoder cell indexes or transient viewer labels.
- The room 0x0067 source manifest remains pre-render. Continue with GFX header
  parsing/decompression, VRAM tile placement, palette reconstruction, and
  local GBC image comparison before Oracle geometry or relief work.
- Last verified code/documentation heads before this handoff update:
  - Picori `80162c17a304b4c4ff6349fd216519468dc6310f`:
    [run #38 passed](https://github.com/HelaFaye/tmc/actions/runs/51644685120),
    15 ROM-free tests.
  - Twinrova `d1012f3c5dbf55392f03f3d01bb1d28bc549b8f2`:
    [run #80 passed](https://github.com/HelaFaye/oracles-disasm/actions/runs/51644897341),
    source audit plus 37 tests.
