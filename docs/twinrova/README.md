# Project Twinrova

Project Twinrova is the Oracle of Seasons voxel reconstruction workstream in
this repository. It reuses Project Picori's generic voxel surface-mesh core
and studies Four Swords From the Past as a comparative 3D reconstruction and
rendering reference.

The initial target is **Oracle of Seasons (US revision)**. Oracle of Ages is
not part of the first implementation slice; its related but distinct data
model will be considered only after the Seasons adapter is established.

## Current status

- [x] Audit the checked-in Seasons room-layout, tileset mapping, collision,
      room-state, and graphics source paths.
- [x] Add a ROM-free source-corpus audit and CI workflow.
- [x] Vendor Picori's generic surface mesh builder with GPL-3.0-or-later
      attribution and license text.
- [ ] Decode a complete static Seasons room state into a deterministic
      indexed-color/palette-correct image.
- [ ] Derive collision-aware floor/height/solid classifications.
- [ ] Fit the Picori height/surface model to Oracle room pixels and validate
      it from multiple turned views.
- [ ] Establish named room captures and a local review workflow.
- [ ] Choose a runtime renderer only after the geometry/data model is stable.

**No Oracle room has been claimed as voxelized yet.** The current checks
validate source inputs and the generic mesh primitive, not geometry quality.

## Start here

1. [Blueprint](01-blueprint.md) — project boundaries, pipeline, and references.
2. [Source-data contract](02-source-data-contract.md) — the Oracle-specific
   files and state dimensions that define a reproducible room.
3. [Progress](PROGRESS.md) — verified work and open findings.
4. [Handoff](HANDOFF.md) — branch, exact revision, tests, blockers, next steps.

Run the ROM-free checks from the repository root:

```sh
python3 tools/twinrova/source_audit.py
python3 -m pip install -r tools/twinrova/requirements.txt
python3 -m unittest discover -s tools/twinrova -p 'test_*.py' -v
```

Generated room images, meshes, captures, and caches belong under the ignored
`tools/twinrova/out/`, `tools/twinrova/review/`, or
`tools/twinrova/cache/` directories. Do not commit ROMs or newly extracted
ROM-derived output.

## Engineering references

- [Project Picori](https://github.com/HelaFaye/tmc/tree/vr) — generic
  pixel-height-to-surface geometry, with the vendored core pinned in
  [NOTICE.md](../../tools/twinrova/NOTICE.md).
- [Four Swords From the Past](https://github.com/inputloop/fourSwordsFromThePast)
  — comparative collision-aware world reconstruction, camera-dependent wall
  presentation, sprite cards, and capture/render separation. Its source
  revision and applicable license boundaries are recorded in the blueprint.
