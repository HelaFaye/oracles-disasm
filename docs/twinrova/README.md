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
- [x] Decode a deterministic room/metatile manifest for Seasons room
      group 0, room 0x0067, including its room-pack season, selected seasonal
      tileset, subtile indices, subtile attributes, and collision bytes.
- [ ] Reconstruct the original room as an indexed-color, palette-correct image.
- [ ] Derive collision-aware floor/height/solid classifications.
- [ ] Classify Oracle tiles/objects and derive Oracle-specific height and
      surface fields; validate them from multiple turned views.
- [ ] Establish named room captures and a local review workflow.
- [ ] Choose a runtime renderer only after the geometry/data model is stable.

**No Oracle room has been claimed as voxelized yet.** The current checks
validate source inputs and the generic mesh primitive, not geometry quality.

The shared object-presentation API is also vendored from Picori at
`tools/twinrova/object_model.py`. It defines stable adapter-namespaced
identities, a versioned manifest, and global/per-object default-off relief
selection between prebuilt mesh references. It does not discover Oracle
objects or generate relief geometry. See
[03 — Shared geometry base](03-shared-geometry-base.md).

The shared geometry contract is deliberately limited to Picori's
height/rise-field-to-textured-quad builder. The two repositories carry
matching ROM-free conformance assertions for world/texture origins and UVs,
raised-surface closure, and the `open_` mask. Twinrova's vendored source is
pinned and provenance-tested; it is not a runtime dependency on Picori.

The schema-v1 object-presentation model and default-off selector are
implemented. A scene master toggle and per-object opt-in can select an existing
derived relief mesh; no relief mesh is generated automatically. There is still
no relief UI or validated Oracle relief geometry. The base mesh and game
collision/state must remain invariant when relief is disabled or enabled.


The current decoder is a data/state decoder, not yet a graphics renderer.
It resolves the first real-room slice (group 0, room 0x0067) and writes a
machine-readable JSON manifest. It reports the room's graphics handler but
does not execute room-specific assembly graphics routines, load graphics into
simulated VRAM, convert GBC palettes, or render animated tiles. Unsupported
assembly-only tile replacement handlers fail closed. No room has been claimed
as voxelized.

Decode the checked-in room and save its manifest under the ignored output
directory:

```sh
python3 tools/twinrova/room_decoder.py --group 0 --room 0x67 --season default \
  --output tools/twinrova/out/room-0067.json
```

The default season comes from `rooms/seasons/roomPacks.bin` and
`data/seasons/roomPackSeasonTable.s`. The output preserves mapping and
collision records separately; it does not infer terrain heights.

## Start here

1. [Blueprint](01-blueprint.md) — project boundaries, pipeline, and references.
2. [Source-data contract](02-source-data-contract.md) — the Oracle-specific
   files and state dimensions that define a reproducible room.
3. [Shared geometry base](03-shared-geometry-base.md) — the Picori/Twinrova
   mesh boundary and optional per-object relief contract.
4. [Progress](PROGRESS.md) — verified work and open findings.
5. [Handoff](HANDOFF.md) — branch, exact revision, tests, blockers, next steps.

Run the ROM-free checks from the repository root:

```sh
python3 tools/twinrova/source_audit.py
python3 -m pip install -r tools/twinrova/requirements.txt
python3 -m unittest discover -s tools/twinrova -p 'test_*.py' -v
```

The suite includes the source audit, room decoder, synthetic mesh tests,
source-provenance checks, and the mirrored shared-mesh conformance vectors.
The current branch-head source-audit workflow is linked from
[the handoff](HANDOFF.md).

Generated room images, meshes, captures, and caches belong under the ignored
`tools/twinrova/out/`, `tools/twinrova/review/`, or
`tools/twinrova/cache/` directories. Do not commit ROMs or newly extracted
ROM-derived output.

## Engineering references

- [Project Picori](https://github.com/HelaFaye/tmc/tree/vr) — canonical
  low-level surface mesh primitive and tile/object/template methodology;
  the shared boundary and per-object relief contract are in
  [03-shared-geometry-base.md](03-shared-geometry-base.md), with the exact
  vendored source pin in [NOTICE.md](../../tools/twinrova/NOTICE.md).
- [Four Swords From the Past](https://github.com/inputloop/fourSwordsFromThePast)
  — comparative collision-aware world reconstruction, camera-dependent wall
  presentation, sprite cards, and capture/render separation. Its source
  revision and applicable license boundaries are recorded in the blueprint.
