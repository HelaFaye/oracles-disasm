# Project Twinrova handoff

**Repository:** `HelaFaye/oracles-disasm`  
**Branch:** `voxel`  
**Project:** Oracle of Seasons voxel reconstruction  
**Last updated:** 2026-12-24
**Last CI-validated implementation head:** `b7285e9753174ac00c8a75737244b0f8dd93739d`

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
  `tools/twinrova/NOTICE.md` and `tools/twinrova/COPYING`.
- Four Swords reference pin:
  `inputloop/fourSwordsFromThePast:main`,
  `e5849ce4ea27d145b512ab373a23b7a675b95b73`. Comparative reference only;
  no code/assets copied.

## Current implementation

- `tools/twinrova/source_audit.py`: ROM-free check of layout, mapping,
  collision, and season source data.
- `tools/twinrova/mesh.py`: Picori-derived generic pixel-surface mesh core.
- `tools/twinrova/test_source_audit.py` and `test_mesh.py`: synthetic /
  structural tests.
- `.github/workflows/twinrova-source-audit.yml`: push validation for branch
  `voxel`, pull-request path validation, and manual dispatch.
- `docs/twinrova/PROGRESS.md`: progress and remaining work.

## Verification commands

From the repository root:

```sh
python3 tools/twinrova/source_audit.py
python3 -m pip install -r tools/twinrova/requirements.txt
python3 -m unittest discover -s tools/twinrova -p 'test_*.py' -v
```

Latest CI: [run 51631746415](https://github.com/HelaFaye/oracles-disasm/actions/runs/51631746415) — success, nine tests passed.

The source audit is ROM-free. The mesh tests validate the generic surface
builder on synthetic arrays. Neither establishes room image correctness,
Oracle collision semantics, real-room geometry validity, or projection parity.

## Next steps

1. Build a deterministic decoder for one representative Seasons small room.
2. Resolve room group, room ID, layout type, assigned tileset, room pack,
   current season, and any active room/global state before rendering.
3. Decode its 2×2 subtile indices and attributes, then resolve loaded graphics
   and palette headers to reconstruct the original 2D image.
4. Compare the output with an original-game capture from a verified US ROM
   and emulator. Keep the capture local.
5. Only after 2D reconstruction is correct, add collision-aware heights and
   run canonical plus turned-view geometry review.

## Constraints

- Do not commit ROMs or newly generated ROM-derived images/meshes.
- Keep source mapping and collision records distinct.
- Large room data has a 16-byte stride; the final byte of each row is padding.
- Do not interpret `notes/seasonsCollisions.txt` as map terrain.
- Do not assume Picori's GBA projection scale or Four Swords' camera directly
  describes Oracle's Game Boy Color projection.
- Do not modify assembly/runtime behavior in this tooling workstream.
