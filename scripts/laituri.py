# SPDX-License-Identifier: GPL-3.0-or-later

"""The kit of the timber docks of props/shore/ (CLAUDE.md, Shore pieces).

A dock is a deck of boards laid across the walkway, a timber frame under it,
piles in the water and perhaps a bathing ladder. What describes one dock (its
plan, frame, colours, worn path and parts per tier) stays with the asset; what
the docks share lives here, on top of scripts/yard_timber.py.

Build frame: metres, the shore line y = 0, the water toward +Y, z = 0 the
ground at the shore edge. On every deck, atlas U is y itself, from the shore
line, so boards, board ends and joints stay in register round the edge and
from tier to tier.

    Dock     one dock's numbers and its atlas sheet:
        strips  "deck"   the deck from above, its whole plan width, which
                         wraps in U on the board pitch
                "edge"   the boards' ends along a side, on the same pitch
                "far"    a far tier's side: the edge over the shaded frame
                "frame"  the frame timber; "steel" the ladder
        rects   "pile0", "pile1"  a pile from its foot (u = 0) up, opened out
        texture half: paint(), weather(), problems()
        mesh half (inside Blender): deck(), framing(), tray(), beam(),
        sliver(), pile(), spike(), ladder(), rail_spikes()
    prop()   the yard_timber.Prop of a shore piece: four tiers, the pivot on
             the shore line, the preview's floor at the piles' feet

numpy only at import. Material ids 1-8 are the kit's (DECK .. CAP); an asset
adds its own from 9 up.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

DECK, WORN, FRAME, FRAME_FAR, PILE, STEEL, DARK, CAP = range(1, 9)
WET = (-0.32, -0.08)           # the stain on a pile: full below, none above
ALGAE_AT = -0.24               # its green film's middle, 0.4 m under the deck
STEEL_W = 0.125                # girth of the ladder's strip


def surface(steel_piles=False):
    """The kit ids' (roughness, metallic)."""
    return {DECK: (0.88, 0.0), WORN: (0.92, 0.0), FRAME: (0.86, 0.0), FRAME_FAR: (0.92, 0.0),
            PILE: (0.50, 0.7) if steel_piles else (0.88, 0.0), STEEL: (0.34, 0.8),
            DARK: (0.95, 0.0), CAP: (0.60, 0.0)}


class Dock:
    """*x0*, *x1* and *length* are the deck's plan extent, *boards* the number
    of board pitches in the 8 m the sheet wraps over, *gap* metres between
    boards of *deck_t* thickness. *frame* is the frame timber's (height,
    thickness), *lip* the boards' overhang over it, which the far tiers paint.
    *piles* are (x, y, top) and *pile_r* their radius, *foot* the height they
    end at. *steel* piles are smooth pipes with a dark cap on those that rise
    over the deck, else round timber. *strips*, *rects* and *patches* add an
    asset's own regions."""

    SIZE = 512

    def __init__(self, x0, x1, length, z_deck, deck_t, boards, gap, frame, lip, piles, pile_r,
                 foot, steel=False, ladder=False, strips=None, rects=None, patches=()):
        self.x0, self.x1, self.length = x0, x1, length
        self.z_deck, self.deck_t, self.gap = z_deck, deck_t, gap
        self.pitch = self.SIZE / 64.0 / boards
        self.frame_h, self.frame_t = frame
        self.lip = lip
        self.piles, self.pile_r, self.foot, self.steel = tuple(piles), pile_r, foot, steel
        self.zb = z_deck - deck_t                       # the boards' underside
        self.zf = self.zb - self.frame_h + 0.005        # the frame's, 5 mm into the boards
        self.pile_len = max(p[2] for p in piles) - foot
        st = {"deck": (x1 - x0, 0.0, DECK), "edge": (deck_t, 0.0, DECK),
              "far": (z_deck - self.zf, 0.0, DECK),
              "frame": (self.frame_h, self.frame_t, FRAME)}
        if ladder:
            st["steel"] = (STEEL_W, 0.0, STEEL)
        st.update(strips or {})
        girth = 2.0 * math.pi * pile_r
        rc = {"pile0": (self.pile_len, girth), "pile1": (self.pile_len, girth)}
        rc.update(rects or {})
        self.sheet = YT.Sheet(strips=st, rects=rc, patches=("end", "dark", "pile_end") + patches,
                              size=self.SIZE)
        self.own = set(strips or ())

    # ------------------------------------------------------------- texture
    def paint(self, c, screws, seed=31, tone=0.16):
        """Every region of the kit's; *screws* are the frame lines, in x,
        the boards are nailed to."""
        S, n = self.sheet, self.SIZE
        width = self.pitch - self.gap
        YT.strips(c, S, plain=("deck", "edge", "far", "steel"))
        y, _ = S.rows["deck"]
        YT.boards(c, (0, y, n, S.m(self.x1 - self.x0)), DECK, width, self.gap, along="v",
                  seed=seed, gap_mid=DARK, tone=tone, screws=[x - self.x0 for x in screws])
        for name, base in (("edge", 0.0), ("far", self.zb - self.zf)):
            y, h = S.rows[name]
            c.paint(0, n, y, y + h, mid=FRAME_FAR, shade=0.95, ao=0.55 if self.lip > 0.1 else 0.85,
                    height=0.0)
            YT.boards(c, (0, y + S.m(base), n, h - S.m(base)), DECK, width, self.gap, along="v",
                      seed=seed, gap_mid=DARK, tone=tone, knots=0.0)
        if "steel" in S.strips:
            YT.strip(c, S, "steel", seed + 5, tone=0.0, grain=0.03, knots=0.0, arris=0.0)
        for k in (0, 1):
            self._pile(c, "pile%d" % k, seed + 60 + 9 * k)
        atlas.paint_patches(c, S.patches, {
            "end": (FRAME, 0.80, 0.9), "dark": (DARK, 1.0, 0.6),
            "pile_end": (CAP if self.steel else PILE, 1.0 if self.steel else 1.12, 1.0)})

    def _pile(self, c, name, seed):
        S = self.sheet
        x, y, w, h = S.rects[name]
        sy, sx, Y, X = c.field(x, x + w, y, y + h)
        z = self.foot + (X - x) / c.ppm
        wet = 1.0 - atlas.smoothstep(WET[0], WET[1], z)
        if self.steel:
            s = 1.0 + 0.03 * atlas.noise(c, seed, 8.0, 1.0)[sy, sx]
            s = s * (1.0 - 0.22 * wet)
            top = z > self.z_deck + 0.02
            hgt = np.zeros(Y.shape)
        else:
            s = 1.0 + 0.09 * atlas.noise(c, seed, 16.0, 0.45)[sy, sx]
            # drying cracks along the log
            crack = atlas.noise(c, seed + 1, 22.0, 0.35)[sy, sx] > 1.9
            s = np.where(crack, s * 0.72, s) * (1.0 - 0.30 * wet)
            top, hgt = np.zeros(Y.shape, bool), np.where(crack, -0.004, 0.0)
        c.mid[sy, sx] = np.where(top & (z > self.foot + self.pile_len - 0.045), CAP, PILE)
        c.shade[sy, sx] = s.astype(np.float32)
        c.ao[sy, sx] = 1.0
        c.height[sy, sx] = hgt.astype(np.float32)

    def weather(self, c, path, wear=0.4, clean=()):
        """Moderate weather and the stain. *path(x, y)* in metres is 1 where
        people walk and 0 at the edges: there the boards are bleached and
        their stain worn off, elsewhere a little dirt and green stays."""
        S, n = self.sheet, self.SIZE
        w = weathering.Weather(c, clean=(DARK,) + tuple(clean), steel=(STEEL,))
        w.grime(0.03)
        y, _ = S.rows["deck"]
        top = y + S.m(self.x1 - self.x0)

        def at(Y, X):
            return np.clip(path(self.x0 + (Y - y) / c.ppm, X / c.ppm), 0.0, 1.0)

        # worn streaks run along the boards, across the walkway
        sy, sx, Y, X = c.field(0, n, y, top)
        k = (atlas.noise(c, 911, 0.45, 7.0) + 0.6 * atlas.noise(c, 912, 0.3, 1.4))[sy, sx]
        hit = (k > 3.0 - 2.3 * wear * at(Y, X)) & (c.mid[sy, sx] == DECK)
        c.mid[sy, sx][hit] = WORN
        ids = (DECK, WORN)
        w.add("F", 0, n, y, top, lambda Y, X, nz: 0.03 + 0.46 * at(Y, X)
              * (0.65 + 0.35 * nz("blotch")), ids)
        w.add("D", 0, n, y, top, lambda Y, X, nz: 0.04 + 0.24 * (1.0 - at(Y, X))
              * (0.35 + 0.65 * nz("blotch")), ids)
        w.add("G", 0, n, y, top, lambda Y, X, nz: 0.18 * (1.0 - at(Y, X)) * nz("big"), ids)
        a, b = S.faces("frame")[0]
        w.add("G", 0, n, a, b, lambda Y, X, nz: 0.18 * np.exp(-(Y - a) / S.m(0.05))
              * (0.4 + 0.6 * nz("blotch")), (FRAME,))
        for name in ("pile0", "pile1"):
            x, y1, rw, h = S.rects[name]

            def z(X):
                return self.foot + (X - x) / c.ppm
            w.add("G", x, x + rw, y1, y1 + h, lambda Y, X, nz: (0.26 * np.exp(
                -((z(X) - ALGAE_AT) / 0.10) ** 2) + 0.14 * (z(X) < ALGAE_AT))
                * (0.6 + 0.4 * nz("blotch")), (PILE,))
            w.add("D", x, x + rw, y1, y1 + h, lambda Y, X, nz: 0.16 * (1.0 - atlas.smoothstep(
                WET[0], WET[1], z(X))) + 0.04 * nz("blotch"), (PILE,))
        YT.weather_strips(w, S, names=["frame"] + sorted(self.own), sun=0.08, dirt=0.05)
        return w

    def problems(self, outline):
        """Layout messages: the sheet, the class's limits, the piles inside
        the deck's plan *outline* (rects as (x0, x1, y0, y1))."""
        out = self.sheet.problems()
        if not 6.0 <= self.length <= 10.0:
            out.append("the dock reaches %.2f m" % self.length)
        if not -2.5 <= self.foot <= -1.0:
            out.append("the piles end at %.2f" % self.foot)
        r = self.pile_r
        for x, y, _ in self.piles:
            if not any(a <= x - r and x + r <= b and p <= y - r and y + r <= q
                       for a, b, p, q in outline):
                out.append("the pile at (%.2f, %.2f) leaves the deck" % (x, y))
        return out

    # ---------------------------------------------------------------- mesh
    def bind(self, kit):
        """Give the mesh half its yard_timber.Kit."""
        self.K = kit
        return self

    def _strip(self, name, u, v):
        return self.sheet.strip_uv(name, u, v)

    def _top(self):
        return self._strip("deck", lambda co: co[1], lambda co: co[0] - self.x0)

    def _end(self, y):
        """An end's long board edge: a band inside the last whole board."""
        u = math.floor((y - 0.09) / self.pitch) * self.pitch if y > 0.1 else 0.0
        return self._strip("deck", lambda co: max(u, 0.0) + 0.03 + 0.3 * (co[2] - self.zb),
                           lambda co: co[0] - self.x0)

    @staticmethod
    def _along(ring):
        """Per edge of the plan *ring*, whether it runs along x."""
        n = len(ring)
        return [abs(ring[(i + 1) % n][1] - ring[i][1]) < 1e-6 for i in range(n)]

    def deck(self, ring, far=None):
        """The boards as one slab over the plan *ring* (counter-clockwise).
        *far*, for LOD3, takes in the frame: how far its foot stands inside
        the boards' edge on the (long sides, ends). The sides then slope in
        under the edge, painted with the frame in its shade, so from above
        the frame stays hidden and from the water it shows."""
        z0, B = self.zb if far is None else self.zf, self.K.new()
        along = self._along(ring)
        dark = self.K.patch("dark")
        if far is None:
            edge = self._strip("edge", lambda co: co[1], lambda co: co[2] - z0)
            side = [self._end(ring[i][1]) if x else edge for i, x in enumerate(along)]
            return self.K.SB.prism(B, ring, z0, self.z_deck, side, self._top(), dark)
        n = len(ring)
        inward = []
        for i, x in enumerate(along):
            (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
            inward.append((0.0, math.copysign(far[1], bx - ax)) if x
                          else (math.copysign(far[0], ay - by), 0.0))
        foot = [(p[0] + inward[i - 1][0] + inward[i][0], p[1] + inward[i - 1][1] + inward[i][1])
                for i, p in enumerate(ring)]
        side = {x: self._strip("far", (lambda co: co[0]) if x else (lambda co: co[1]),
                               lambda co: co[2] - z0) for x in (True, False)}
        for i, x in enumerate(along):
            a, b = i, (i + 1) % n
            B.face([foot[a] + (z0,), foot[b] + (z0,), ring[b] + (self.z_deck,),
                    ring[a] + (self.z_deck,)], side[x])
        B.face([p + (self.z_deck,) for p in ring], self._top())
        B.face([p + (z0,) for p in reversed(foot)], dark)
        return B

    def tray(self, ring):
        """The frame as one solid under the boards."""
        v = lambda co: co[2] - self.zf                               # noqa: E731
        side = [self._strip("frame", (lambda co: co[0] + 0.7) if x else (lambda co: co[1]), v)
                for x in self._along(ring)]
        dark = self.K.patch("dark")
        return self.K.SB.prism(self.K.new(), ring, self.zf, self.zb + 0.005, side, dark, dark)

    def beam(self, a, b, face, z=None):
        """One frame timber on edge between the plan points *a* and *b*, its
        wide face toward *face*; *z* its middle, else under the boards."""
        z = self.zf + self.frame_h / 2.0 if z is None else z
        return self.K.board("frame", tuple(a) + (z,), tuple(b) + (z,), face)

    def sliver(self, x0, x1, y, z):
        """A cross-beam for LOD3 in four triangles: a twisted tetrahedron
        whose outline, seen from the water or the shore, is the beam's."""
        h, t = self.frame_h / 2.0, self.frame_t / 2.0
        p = [(x0, y - t, z + h), (x1, y + t, z + h), (x1, y - t, z - h), (x0, y + t, z - h)]
        uv = self._strip("frame", lambda co: co[0] + 0.7, lambda co: co[2] - z + h)
        B = self.K.new()
        for tri in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)):
            B.face([p[i] for i in tri], uv)
        return B

    def framing(self, x0, x1, y0, y1, joists):
        """The frame of a rectangular deck as timbers on edge: two across its
        ends, one along each side, the lip inside its edges, and one along
        it at each x of *joists*."""
        i, t = self.lip, self.frame_t
        a = i + t / 2.0
        out = [self.beam((x0 + i, y), (x1 - i, y), (0, face, 0))
               for y, face in ((y0 + a, -1), (y1 - a, 1))]
        ends = (y0 + i + t - 0.004, y1 - i - t + 0.004)
        return out + [self.beam((x, ends[0]), (x, ends[1]), (face, 0, 0))
                      for x, face in [(x0 + a, -1), (x1 - a, 1)] + [(x, 1) for x in joists]]

    def _pile_uv(self, i, z, turn):
        x, y, _, h = self.sheet.rects["pile%d" % (i % 2)]
        return x + self.sheet.m(z - self.foot), y + 0.5 + (h - 1.0) * turn

    def pile(self, i, n, r=None, phase=0.5, chamfer=0.0):
        """Pile *i* as an *n*-sided bar, foot and top closed."""
        x, y, top = self.piles[i]
        r = r or self.pile_r
        rings = [(r, self.foot), (r, top)]
        if chamfer:
            rings = [(r, self.foot), (r, top - chamfer), (r - chamfer, top)]
        B = self.K.new()

        def at(q, rad, z):
            a = (q + phase) * 2.0 * math.pi / n
            return (x + rad * math.cos(a), y + rad * math.sin(a), z)
        for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
            for q in range(n):
                B.face([at(q, r0, z0), at(q + 1, r0, z0), at(q + 1, r1, z1), at(q, r1, z1)],
                       [self._pile_uv(i, z, (q + d) / n) for z, d in
                        ((z0, 0), (z0, 1), (z1, 1), (z1, 0))], smooth=n > 4)
        end = self.K.patch("pile_end")
        B.face([at(q, rings[-1][0], top) for q in range(n)], end)
        B.face([at(-q, r, self.foot) for q in range(n)], end)
        return B

    def spike(self, i, r, phase=0.5):
        """Pile *i* in four triangles for LOD3: a three-sided bar run out to
        a point at the pile's foot, so its foot, top and the short length
        over the water stay. *r* is its corners' radius at the top."""
        x, y, top = self.piles[i]
        B = self.K.new()
        p = [(x + r * math.cos((q + phase) * math.tau / 3.0),
              y + r * math.sin((q + phase) * math.tau / 3.0), top) for q in range(3)]
        foot = (x, y, self.foot)
        for q in range(3):
            B.face([p[q], foot, p[(q + 1) % 3]],
                   [self._pile_uv(i, z, (q + d) / 3.0) for z, d in
                    ((top, 0), (self.foot, 0.5), (top, 1))])
        B.face(p, self.K.patch("pile_end"))
        return B

    def ladder(self, x, y, out, width, path, treads, n=6, r=0.02):
        """A steel ladder: two rails *width* apart about *x* along *path*,
        (distance outward from the plan line *y*, z) points, *out* +1 or -1
        in y; *treads* are the heights of flat steps between them, whose
        outer edge, r beyond the rails' axis, is the ladder's outermost.
        Three-sided rails (*n* 3) reach that plane with a corner."""
        rr = r / math.sin(math.pi / 3.0) if n == 3 else r
        rails = [self.K.tube("steel", [(x + s * width / 2.0, y + out * d, z) for d, z in path],
                             rr, n=n, end="dark", smooth=n > 4, side=(1.0, 0.0, 0.0),
                             phase=0.5 if n == 6 else 0.0) for s in (-1, 1)]
        d = path[-1][0]
        a, b = sorted((y + out * (d + r), y + out * (d + r - 0.08)))
        half = width / 2.0
        flat = self._strip("steel", lambda co: co[0], lambda co: 0.02 + 0.5 * (co[1] - a))
        side = self._strip("steel", lambda co: co[0] + co[1], lambda co: 0.08)
        return rails + [self.K.box(x - half, x + half, a, b, z - 0.03, z, side, flat, flat)
                        for z in treads]

    def rail_spikes(self, x, y, out, width, d, z0, z1, r=0.02, wide=0.06):
        """The ladder's rails in four triangles each: thin bars run out to a
        point at *z0*, flush with the treads' outer edge, *wide* enough to
        stand in for a hoop's two legs."""
        rails = []
        for s in (-1, 1):
            cx, ye = x + s * width / 2.0, y + out * (d + r)
            p = [(cx - wide / 2.0, ye, z1), (cx + wide / 2.0, ye, z1),
                 (cx, ye - out * wide, z1)]
            foot = (cx, ye - out * 0.01, z0)
            B = self.K.new()
            uv = self._strip("steel", lambda co: co[2], lambda co: 0.06 + co[0] - cx)
            for q in range(3):
                B.face([p[q], foot, p[(q + 1) % 3]], uv)
            B.face(p, uv)
            rails.append(B)
        return rails


def rect(x0, x1, y0, y1):
    """A plan ring, counter-clockwise."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def prop(here, L, dock, parts, footprint):
    """The Prop of a shore piece: four tiers, its pivot on the shore line at
    the middle of the root, the previews' floor at the piles' feet."""
    P = YT.Prop(here, L, parts, footprint, levels=(0, 1, 2, 3), pivot=(0.0, 0.0, 0.0),
                ground=dock.foot)
    dock.bind(P.kit)
    return P
