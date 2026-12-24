# Project Twinrova third-party source notices

SPDX-License-Identifier: GPL-3.0-or-later

`mesh.py` is vendored from Project Picori:

- Repository: https://github.com/HelaFaye/tmc
- Source branch: `vr`
- Source commit: `c9427e0ac4266cf7944666989dd3587943e4fbe2`
- Original path: `tools/vox/mesh.py`
- Original blob: `f7c8aa9283a95f8bbe58dde815984d2d36584aec`
- Copyright: Copyright (C) 2026 Project Picori contributors
- License: GNU General Public License v3.0 or later; see [COPYING](COPYING)

Only the generic pixel-surface-to-quad mesh builder is vendored. Picori's
Minish Cap ROM parser, tile solver, game-state model, room definitions, and
rendering pipeline are not copied. Project Twinrova owns its Oracle of Seasons
source adapter, state expansion, projection calibration, and geometry semantics.

The module keeps its original function contract and is tested with synthetic
arrays. Changes to the vendored implementation must be marked as local
modifications and checked against the source revision above.

`object_model.py` is vendored from Project Picori:

- Repository: https://github.com/HelaFaye/tmc
- Source branch: `vr`
- Source commit: `72d19e038dfb55255522d9cfed26f7520546ded3`
- Original path: `tools/vox/object_model.py`
- Original blob: `5c8b72b040a179ea9b35a506072a706f34c0e4af`
- Copyright: Copyright (C) 2026 Project Picori contributors
- License: GNU General Public License v3.0 or later; see [COPYING](COPYING)

This module defines stable adapter-namespaced object presentation records,
a versioned JSON manifest, and default-off relief asset selection. It does not
identify game objects, generate meshes, or interpret collision. Keep the
implementation aligned with the pinned source and its mirrored tests.

The ROM-free shared-mesh assertions are mirrored by Picori in
`tools/tests/test_vox_mesh_contract.py`; Twinrova's copy is
`tools/twinrova/test_mesh_contract.py`. The schema-v1 object-presentation
assertions are mirrored in Picori's
`tools/tests/test_vox_object_model.py` and Twinrova's
`tools/twinrova/test_object_model.py`. Keep both assertion bodies and both
canonical/vendor implementation pairs synchronized. These tests do not alter
the source pins or imply a runtime dependency.
