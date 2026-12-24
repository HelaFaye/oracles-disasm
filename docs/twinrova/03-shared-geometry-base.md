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

This is a contract only. Twinrova has no object-level relief implementation
or relief UI yet. It belongs after 2D parity, Oracle object classification,
and a first accepted room geometry.

## Distribution and extraction decision

Picori remains the canonical source for the current primitive; Twinrova
keeps its license-preserving pinned copy. Do not add a floating dependency
on the full TMC repository. Do not create a standalone shared repository
until a second reusable operation or the object/relief interface has been
proven in both consumers. At that point, extract only game-neutral code and
fixtures, then migrate both projects to the same exact core revision.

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

## Verification status

The current conformance tests are
`tools/twinrova/test_mesh_contract.py` and Picori's
`tools/tests/test_vox_mesh_contract.py`. Their assertion bodies are
byte-identical. Twinrova branch-head workflow run
[#49](https://github.com/HelaFaye/oracles-disasm/actions/runs/51640901837)
passed on commit `2a7e858f85974789d53381ae45cd6d24f997cfe4`, with the source
audit and all 26 tests passing. The Picori six-test projection/mesh workflow
[#11](https://github.com/HelaFaye/tmc/actions/runs/51640793127) passed on
commit `65de42e898057d229c8f0ff134c0b13b0f413f40`; the subsequent Picori
commit only added documentation of the already-fixed test import failure.

## Tests and limitations

- Twinrova's synthetic mesh tests cover basic quads, origins, UVs, and
  surface orientation.
- The provenance regression checks that the vendored implementation still
  matches the reviewed Picori source body.
- Picori's camera-basis regression remains Picori-specific; Twinrova must
  implement an independent GBC projection test.
- No current test proves Oracle 2D image parity, collision classification,
  real-room geometry, relief behavior, or renderer integration.
