# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hautakynttila, the grave candle, all four tiers.

    python3 hautakynttila_atlas.py export
    blender --background --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone.

A cylindrical candle in a milky cover under a pierced metal lid. Every tier is
one closed solid of revolution, its corners on the plan's axes so that each
keeps LOD0's plan bounds:

    LOD0  twelve sides, the lid standing out over the cover
    LOD1  eight sides, one wall widening from the foot to the lid's rim
    LOD2  six sides, the same
    LOD3  four sides, the same

The pivot is on the ground on the candle's axis. It has no front.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hautakynttila_atlas as L  # noqa: E402
importlib.reload(L)              # an interactive session must not keep a stale layout
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
# the mask holds the light's own colour, so the reference factor is white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=(1.0, 1.0, 1.0))
SIDES = (12, 8, 6, 4)


def corners(n):
    """The section's unit corners, anticlockwise from +X. A hexagon is drawn
    out along Y to reach the same bounds as the others."""
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    far = max(y for _x, y in ring)
    return [(x, y / far) for x, y in ring]


def build_lod(level):
    n = SIDES[level]
    unit = corners(n)
    foot, under = SB.uv_patch(L.PATCHES["foot"]), SB.uv_patch(L.PATCHES["under"])
    B = SB.Builder(L.SIZE, digits=6)

    def ring(r, z):
        return [(r * x, r * y, z) for x, y in unit]
    rings = [(L.R_FOOT, 0.0), (L.R_FOOT, L.Z_LID), (L.R_LID, L.Z_LID), (L.R_LID, L.Z_RIM)]
    if level:
        rings = [rings[0], rings[-1]]
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        a, b = ring(r0, z0), ring(r1, z1)
        for k in range(n):
            j = (k + 1) % n
            t0, t1 = k / n, (k + 1) / n
            uv = under if z0 == z1 else [L.wrap(t0, z0), L.wrap(t1, z0), L.wrap(t1, z1), L.wrap(t0, z1)]
            B.face([a[k], a[j], b[j], b[k]], uv, smooth=z0 != z1)
    rim = ring(*rings[-1])
    for k in range(n):
        B.face([rim[k], rim[(k + 1) % n], (0.0, 0.0, L.Z_TOP)], L.crown, smooth=True)
    B.face(list(reversed(ring(*rings[0]))), foot)
    MB.Kit._round(B)                            # round about the axis, sharp at the rings
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B])


def build_all():
    return BUILD.build_all(L.check_layout, build_lod)


def facts():
    """The sidecar's per-asset half: no storeys, dwellings or doors; the
    footprint is the foot's outline on the ground."""
    return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
            "footprint": [(L.R_FOOT * x, L.R_FOOT * y) for x, y in corners(SIDES[0])]}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
