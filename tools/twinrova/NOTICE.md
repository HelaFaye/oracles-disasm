# Project Twinrova third-party source notice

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

The ROM-free shared-contract assertions are mirrored by Picori in
`tools/tests/test_vox_mesh_contract.py`; Twinrova's copy is
`tools/twinrova/test_mesh_contract.py`. These tests do not alter the source
pin or imply a runtime dependency. Keep the assertion bodies synchronized.
