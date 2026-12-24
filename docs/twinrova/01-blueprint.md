# 01 — Project Twinrova blueprint

## Objective and scope

Build a coherent voxel/3D reconstruction of **Oracle of Seasons** from the
repository's disassembled Game Boy Color room, metatile, collision, tileset,
graphics, palette, and state data.

The first target is the repository-supported US revision. The root README
explicitly says JP and EU ROM versions are unsupported; the fact that a
standalone dump script was tested against additional regional ROMs does not
change the supported build contract.

The work lives in `tools/twinrova/` and `docs/twinrova/` on branch
`voxel`. It is a tooling/reconstruction project, not a game patch. Keep
assembly, original game behavior, and the default ROM build unchanged unless
a separate task specifically requires a disassembly correction.

Oracle of Ages is deliberately deferred. Shared geometry code should not
erase the games' different tile, room, era, or state semantics.

## Reference roles

### Project Picori — geometry base

Reviewed source: `HelaFaye/tmc:vr` at
`c9427e0ac4266cf7944666989dd3587943e4fbe2`.

The initial reusable primitive is Picori's low-level
`tools/vox/mesh.py` surface builder. It converts game-adapter-produced base
height/rise fields into textured quads, with explicit world and picture
origins and optional closure faces. It is vendored as
`tools/twinrova/mesh.py`; see `tools/twinrova/NOTICE.md` and `COPYING`.
The shared boundary is defined in `03-shared-geometry-base.md`. It does not
include Picori's current TMC-specific tile/object/level reconstruction
pipeline, and it does not impose Picori's GBA projection on Oracle.
That source is GPL-3.0-or-later, and the notice/license must travel with it.

Picori's TMC-specific room dump parser, tile classifier, height solver,
camera assumptions, reference-room corpus, and output formats are not
automatically portable. Twinrova must supply an Oracle-specific adapter and
prove that any reused numerical assumptions hold for GBC data.

### Four Swords From the Past — comparative 3D reference

Reviewed source: `inputloop/fourSwordsFromThePast:main` at
`e5849ce4ea27d145b512ab373a23b7a675b95b73`.

Use it to study:
- reconstructing visible 3D surfaces from the game's room/map and collision
  classes rather than treating the original picture as a height map;
- separating synchronized game/source capture from a read-only render phase;
- keeping underlying world geometry stable while using camera-dependent
  wall cutaways, fading, and actor visibility as presentation choices;
- preserving original sprite animation as a bounded fallback for uncertain
  actors;
- validating canonical projection separately from turned-view geometry and
  gameplay-state invariance.

The reference's top-level license is MIT, but the repository also carries
third-party components with their own notices. No Four Swords source or asset
is copied into Twinrova by this initial reference exercise.

## Pipeline boundaries

Keep each stage independently inspectable:

1. **Source inventory and decode.** Read the checked-in, decompressed
   `rooms/seasons` layouts and `tileset_layouts/seasons` mappings/collisions;
   resolve the relevant assembly tables and graphics/palette loading state.
2. **Room-state normalization.** Produce a stable state identity before
   creating art or geometry. The identity must preserve every state dimension
   that changes room layout, tileset, graphics, palette, collision, or visible
   tile substitutions.
3. **Original 2D room reconstruction.** Rebuild the room's 8x8 subtiles and
   palette attributes into the exact GBC picture for the chosen state. Check
   tile flips, palette selection, VRAM destinations, overlays, and special
   substitutions independently of voxel fitting.
4. **Semantic classification.** Interpret collision bytes using the actual
   tile-type definitions, tile property tables, active collision set, and
   relevant engine code. Separate walkable floors, holes, water/lava, bridges,
   stairs, raised floors, solid walls, and purely visual overlays.
5. **Semantic and geometric solve.** Classify Oracle tiles, collision
   surfaces, reusable objects, and multi-tile structures from Oracle data.
   Solve their geometry with stable identities and keep measured, source-backed,
   inferred, and unverified properties distinct. Picori's tile/object/template
   architecture is a reference, not a source of Minish Cap-specific rules.
6. **Mesh and review.** Convert accepted Oracle surface fields through the
   game-neutral shared mesh primitive, then review the original GBC view and
   fixed turned views separately.
   
7. **Runtime, later.** Only after static room geometry is reliable should a
   runtime renderer, dynamic actors, camera controls, or VR integration be
   designed.

Do not collapse these stages into one script that silently guesses missing
graphics or room state.

## Shared mesh and optional relief contract

The current reusable code is limited to Picori's
`tools/vox/mesh.py` primitive, vendored as `tools/twinrova/mesh.py` at the
exact reviewed commit/blob recorded in `tools/twinrova/NOTICE.md`. Matching
ROM-free conformance tests live in both repositories; their assertion bodies
must remain identical. See [03 — Shared geometry base](03-shared-geometry-base.md).

The shared schema-v1 object-presentation selector is implemented with a
default-off scene master toggle and independent stable-object opt-ins. It only
selects an already-built relief asset; it does not generate geometry or expose
a UI. Keep the accepted base mesh unchanged and selectable; relief may not
alter collision, traversal, room state, source measurements, or original-image
reconstruction. Twinrova must first pass original 2D room-image parity and
accept Oracle-specific object geometry before generating or enabling any
Oracle relief assets.

## Projection and geometry acceptance

TMC and Four Swords share a related oblique projection convention, but Oracle
must be measured independently. Do not assume that a GBA screen pixel, GBC
metatile, Oracle camera, and world unit have the same scale or offsets.

Establish Oracle's mapping from:
- repeated 8x8 subtile and 16x16 metatile boundaries;
- known sprite feet/ground anchors;
- collision and height transitions whose screen positions are observable;
- representative front-facing walls, raised floors, stairs, and bridges.

A canonical-view image match is a projection constraint, not proof of valid
3D geometry. The same scene must also pass turned-view review, collision/
topology checks, and shared-template consistency. A top surface and a front
face that happen to paint the same original pixels must remain distinguishable
in world space.

## Validation gates

| Gate | Evidence required |
|---|---|
| Source corpus | Exact room/mapping/collision record sizes, complete paired IDs, valid season values, required loader/state sources. |
| 2D reconstruction | Deterministic output matching the selected game's room image and palette state. |
| Geometry | No unsupported/floating surfaces, correct collision and floor levels, connected stairs/bridges/doorways, valid water/hole/void behavior. |
| Projection | Calibrated original-camera alignment, tested separately from geometry validity. |
| Multi-view | Named rooms reviewed from fixed turned views; no camera-match waiver. |
| Runtime invariance | When a renderer exists, toggling presentation cannot mutate simulation state or change deterministic gameplay. |

CI must remain ROM-free. Use checked-in source data and synthetic fixtures;
keep new ROMs, captures, art renders, meshes, atlases, and review images local.

## Non-goals for the initial slice

- Modifying the original game or its assembly.
- Claiming a complete playable 3D game or VR runtime.
- Copying the Four Swords renderer or importing its game-specific world data.
- Reusing TMC's Minish Cap room decoder, collision tables, or camera calibration.
- Treating `notes/seasonsCollisions.txt` as a terrain map. It catalogs enemy
  and part collision modes, not the room's tile collision bytes.
- Supporting Ages, JP, or EU before a separate data/ROM compatibility audit.
