# 03 — Shared geometry base and relief contract

**Status:** bootstrap alignment, version 0.1  
**Canonical source:** [Project Picori `HelaFaye/tmc:vr`](https://github.com/HelaFaye/tmc/tree/vr)  
**Reviewed commit:** `c9427e0ac4266cf7944666989dd3587943e4fbe2`  
**Source path/blob:** `tools/vox/mesh.py` / `f7c8aa9283a95f8bbe58dde815984d2d36584aec`

## Current relationship

Twinrova's `tools/twinrova/mesh.py` is an attributed copy of Picori's
low-level surface builder. The implementation body was compared with the
canonical file at the pinned commit and is identical after removing the
Twinrova attribution header. `tools/twinrova/test_mesh_provenance.py`
locks that implementation body so local edits cannot silently create a
second, untracked version.

This is a source-level pin, not a runtime dependency on the TMC repository.
Twinrova must not import Picori's ROM parser, room model, tile classifiers,
object grouping, collision tables, height solver, GBA projection, or output
formats.

The active source pin remains Picori commit
`c9427e0ac4266cf7944666989dd3587943e4fbe2` and blob
`f7c8aa9283a95f8bbe58dde815984d2d36584aec`. Do not update the pin because
Picori documentation or tests changed; only a reviewed change to the canonical
mesh implementation requires a new source pin and synchronized vendor update.

## Shared boundary

The shared layer is deliberately small: deterministic conversion of a
game-adapter-produced surface field into textured quad geometry. Its current
coordinate convention is `(x, height, depth)`; world and texture origins are
independent; output consists of vertices, quad indices, and per-face UV
coordinates. The existing `open_` mask controls omitted closure faces.

The current `build(yb, s, ground, ...)` signature retains `ground`, but
the pinned implementation does not read that argument. It must not be
treated as a supported semantic input. Any cleanup or API revision must be
made in Picori first, reviewed, and then pinned here with matching tests.

Picori's current reconstruction workflow is tile-, object-, and
template-oriented. That is useful architectural guidance: stable reusable
units should be solved and reviewed once, then placed in rooms. It does not
make Picori's Minish Cap tile catalogue, object-binding heuristics,
collision rules, height thresholds, or camera model portable to Oracle.

## Twinrova-specific pipeline

Twinrova's adapter remains responsible for:

1. decoding the Oracle of Seasons room and complete static state;
2. reconstructing the original GBC image from graphics, VRAM placement,
   palette attributes, overlays, substitutions, and animation state;
3. classifying Oracle collision and visual surfaces using Oracle source;
4. identifying stable Oracle objects/templates and solving their heights;
5. feeding game-neutral surface fields to the shared mesh primitive;
6. validating Oracle's original camera separately from turned-view geometry.

The current room decoder stops before step 2. It emits a source manifest,
not a GBC image or geometry field. Do not connect it to the mesh builder
until the selected room achieves 2D image parity and the geometry inputs
have explicit Oracle semantics.

## Optional per-object relief

The intended feature is an optional, reversible visual relief layer in
Twinrova, aligned with Picori's common behavior:

- global relief master toggle;
- independent enable/disable on each stable reconstructed object;
- optional object-specific relief strength/profile;
- disabled by default;
- base geometry and source measurements remain intact;
- collision, traversal, room state, and original 2D image reconstruction
  are never modified by the toggle.

The renderer/viewer should select between the base object mesh and its
derived relief presentation. The base mesh must remain addressable for
comparison and exact restoration. Relief is not a substitute for solving
the object's actual volume and must not hide invalid geometry.

The schema-v1 identity/manifest/selection API now exists, but it is not
a relief geometry generator or relief UI. Twinrova must wait for original
2D image parity, verified Oracle object identities, and accepted base geometry
before publishing real object records or generating relief assets.

## Distribution and extraction decision

Picori is the canonical source for the low-level mesh primitive and the
object-presentation API. Twinrova keeps exact, license-preserving pinned copies
with provenance tests. Do not add a floating dependency on the full TMC
repository. The two game-neutral operations now have mirrored synthetic
conformance tests, but neither has yet been exercised with accepted Oracle
object geometry. Consider a standalone shared repository only after both
adapters consume these APIs using real, stable object instances; preserve
exact source revisions and migrate with reviewed diffs.

## Shared conformance suite

Twinrova mirrors Picori's ROM-free mesh conformance vectors in
`tools/twinrova/test_mesh_contract.py`. The matching Picori tests are in
`tools/tests/test_vox_mesh_contract.py`. Both consumers exercise the same
three cases:

- flat 2×2 surface with independent world/texture origins, face ordering,
  and texel-center UVs;
- a raised row with back and floor closure faces;
- an `open_` mask that suppresses closure while preserving primary quads.

Change both suites together when the shared contract changes. The tests
exercise only the low-level surface builder; they do not prove Oracle image
parity, collision classification, accepted room geometry, relief behavior,
or renderer integration. The Twinrova workflow discovers the new test
automatically through its existing `test_*.py` pattern.

## Shared object identity and relief presentation API (schema v1)

The second game-neutral operation is Picori's
`tools/vox/object_model.py`, vendored here as
`tools/twinrova/object_model.py`. Canonical Picori source:
commit `72d19e038dfb55255522d9cfed26f7520546ded3`, blob
`5c8b72b040a179ea9b35a506072a706f34c0e4af`. The vendor copy preserves the
GPL-3.0-or-later license and attribution in `NOTICE.md` and `COPYING`;
`test_mesh_provenance.py` locks the implementation body to that source.

The schema-v1 API consists of:

- `StableObjectIdentity(adapter, key)`: the Oracle adapter supplies a durable
  instance key within its namespace. Do not use a room-local connected
  component label, metatile enumeration index, renderer handle, or transient
  viewer selection index.
- `ObjectPresentation`: required unchanged `base_mesh_ref`, optional
  `relief_mesh_ref`, per-object `relief_enabled=false`, and optional named
  `relief_profile`.
- `ScenePresentation(relief_enabled=false)`: the scene master toggle.
- `resolve_mesh`: relief is selected only when the scene master and object
  opt-in are both true and a derived relief asset exists. A missing relief
  asset selects the base reference and reports `relief_available=false`.
- `create_manifest` / `parse_manifest`: deterministic versioned JSON
  serialization with unique object identities per scene.

Example schema-v1 record (asset references are illustrative only):

```json
{
  "schema_version": 1,
  "scene": { "relief_enabled": false },
  "objects": [
    {
      "identity": {
        "adapter": "twinrova.oracle-seasons-us",
        "key": "room:0067:object:west-tree"
      },
      "base_mesh_ref": "base/room-0067/west-tree.obj",
      "relief_mesh_ref": null,
      "relief_enabled": false,
      "relief_profile": null
    }
  ]
}
```

This is a presentation/asset-selection interface only. It does not infer
Oracle object identities, create base meshes, generate relief geometry,
provide a UI/renderer, or carry collision, traversal, room-state, or source
measurement data. Those remain Oracle adapter responsibilities. The current
room decoder's cell coordinates and metatile IDs are not yet accepted object
identities; stable Oracle object instances must be derived only after the
original GBC room image and source semantics have been validated.

The mirrored conformance tests are
`tools/twinrova/test_object_model.py` and
Picori's `tools/tests/test_vox_object_model.py`. They verify default-off
behavior, global/object toggle composition, deterministic manifests,
identity uniqueness, and fail-closed handling of missing relief assets.
They use synthetic mesh references and do not claim any Oracle relief output.

## Verification status

The mirrored mesh assertions are in
`tools/twinrova/test_mesh_contract.py` and
Picori's `tools/tests/test_vox_mesh_contract.py`. The mirrored
object-presentation assertions are in
`tools/twinrova/test_object_model.py` and
Picori's `tools/tests/test_vox_object_model.py`.

Current branch-head verification:
- Picori `80162c17a304b4c4ff6349fd216519468dc6310f`:
  [workflow run #38 passed](https://github.com/HelaFaye/tmc/actions/runs/51644685120),
  all 15 ROM-free projection, mesh, and object-presentation tests.
- Twinrova `d1012f3c5dbf55392f03f3d01bb1d28bc549b8f2`:
  [workflow run #80 passed](https://github.com/HelaFaye/oracles-disasm/actions/runs/51644897341),
  Seasons source audit plus all 37 tests, including both provenance checks
  and schema-v1 object-presentation tests.

These runs validate the shared metadata/selection API and existing synthetic
mesh contract only. They do not establish Oracle 2D image parity, accepted
Oracle objects, or generated relief geometry.

## Tests and limitations

- Twinrova's synthetic mesh tests cover basic quads, origins, UVs, and
  surface orientation.
- The provenance regression checks that the vendored implementation still
  matches the reviewed Picori source body.
- Picori's camera-basis regression remains Picori-specific; Twinrova must
  implement an independent GBC projection test.
- No current test proves Oracle 2D image parity, collision classification,
  real-room geometry, relief behavior, or renderer integration.
