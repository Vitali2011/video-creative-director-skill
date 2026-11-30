#!/usr/bin/env python3
"""previz_place.py: the place from blocks (rooms, landings, stairs, street) and the physics of every rendered frame —
one test class a sentence of the spec's Result (.contracts/previz-blocks.md), no Blender."""
import copy
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import previz  # noqa: E402
import previz_place as pp  # noqa: E402
import test_previz  # noqa: E402

SHOTS = [{"t": a, "end": b, "cam": [0, -5, 1.5], "aim": [0, 0, 1]} for a, b in ((0, 2), (2, 4.6), (4.6, 6), (6, 8))]
HALL = {"name": "hall", "at": [0, 0], "size": [4, 6], "floor": 0, "height": 2.6}
UP = {"name": "up", "at": [0, 0], "size": [4, 6], "floor": 2.8, "height": 2.5}
STAIRS = {"name": "stairs", "from": "hall", "at": [0.6, 1.0], "dir": "n", "width": 0.9, "to": "up"}


def scene(**kw):
    s = {"seconds": 8, "fps": 24, "objects": [], "people": [], "shots": copy.deepcopy(SHOTS)}
    s.update(copy.deepcopy(kw))
    return s


def fails(s, rule=None, level="FAIL"):
    return [why for lvl, r, why in pp.physics(s) if lvl == level and (rule is None or r == pp.RULES[rule])]


def prims(s):
    pl = pp.expand(s)
    assert not pl.errors, pl.errors
    return pl.prims


def named(s, name):
    return next(p for p in prims(s) if p["name"] == name)


def box(p):
    return [a - b / 2 for a, b in zip(p["at"], p["size"])], [a + b / 2 for a, b in zip(p["at"], p["size"])]


def solid_at(ps, x, y, z, kinds=("wall",)):
    """The name of the primitive of these kinds the point is inside, or None."""
    for p in ps:
        if p["kind"] in kinds:
            lo, hi = box(p)
            if all(lo[i] < v < hi[i] for i, v in enumerate((x, y, z))):
                return p["name"]
    return None


def thing(name, size=(0.4, 0.4, 0.4), **kw):
    return dict({"name": name, "shape": "box", "size": list(size), "color": "wood"}, **kw)


class OneList(unittest.TestCase):
    """1. One expansion function turns blocks and legacy objects into one list of box primitives with kind and place;
    check, the Blender build and the tests consume it; boxes, no Booleans."""

    EVERY = dict(
        rooms=[dict(HALL, place="house"), dict(UP, place="house")],
        landings=[{"name": "porch", "at": [5, 0], "size": [1, 1], "level": 0.4, "place": "house"}],
        stairs=[STAIRS],
        street={"name": "main", "axis": "y", "at": -20, "from": -10, "to": 30, "road": 7, "sidewalk": 2,
                "place": "street", "lots": [{"side": "l", "kind": "house", "from": 0, "count": 1, "spacing": 9,
                                             "setback": 1, "size": [8, 6, 4]}]},
        objects=[thing("table", (0.4, 0.6, 0.8), at=[3, 2], on="hall", kind="furniture"),
                 thing("vase", (0.1, 0.1, 0.3), at=[3, 2], on="table"),
                 {"name": "car", "shape": "car", "at": [-20, 0, 0], "color": "maroon", "place": "street"},
                 thing("crate", at=[10, 10, 0.2])])
    KIND_OF = {"ground": "ground", "slab0.0": "floor", "hall.wall_n.0": "wall", "slab5.5.0": "ceiling",
               "stairs.step1": "step", "porch": "landing", "stairs.banister_r.rail": "banister", "main.road": "road",
               "main.walk_l": "sidewalk", "house_l0": "lot", "table": "furniture", "vase": "prop", "car": "vehicle",
               "crate": "legacy"}

    def test_every_kind_is_a_primitive_of_the_one_list(self):
        ps = {p["name"]: p for p in prims(scene(**self.EVERY))}
        for name, kind in self.KIND_OF.items():
            with self.subTest(kind=kind):
                self.assertEqual(ps[name]["kind"], kind)
        self.assertEqual({p["kind"] for p in ps.values()}, set(pp.KINDS))

    def test_each_primitive_carries_its_place(self):
        ps = prims(scene(**self.EVERY))
        for p in ps:
            want = {"hall": "house", "up": "house", "slabs": "house", "porch": "house", "stairs": "house",
                    "main": "street", "car": "street"}.get(p["group"])
            with self.subTest(p=p["name"]):
                self.assertEqual(p["place"], want)

    def test_the_blocks_are_boxes(self):
        for p in prims(scene(**self.EVERY)):
            if p["obj"] is None:
                with self.subTest(p=p["name"]):
                    self.assertIn(p["shape"], ("box", "cone"))           # a tree is the one cone
                    self.assertTrue(p["shape"] == "cone" or (len(p["size"]) == 3 and min(p["size"]) > 0))

    def test_check_reads_the_one_list(self):
        real = pp.expand

        def plus(spec):
            pl = real(spec)
            pl.prims += [pp.prim("probe_a", "furniture", (5, 5, 0), (6, 6, 1), None, "grey", "a", obj={}),
                         pp.prim("probe_b", "furniture", (5.5, 5.5, 0), (6.5, 6.5, 1), None, "grey", "b", obj={})]
            return pl
        with mock.patch.object(pp, "expand", plus):
            bad = previz.check(test_previz.scene())
        self.assertTrue(any("probe_a and probe_b interpenetrate" in b for b in bad), bad)
        self.assertEqual(previz.check(test_previz.scene()), [])


class Rooms(unittest.TestCase):
    """2. rooms: footprint, floor, height, wall thickness, sides solid / open / openings, ceiling on or off, one slab
    between a room and the room on it."""

    def test_the_footprint_floor_and_height(self):
        s = scene(rooms=[dict(HALL, at=[1, 2], floor=0.5, height=2.4)])
        ps = prims(s)
        floor = [p for p in ps if p["kind"] == "floor"]
        lo = [min(box(p)[0][i] for p in floor) for i in range(3)]
        hi = [max(box(p)[1][i] for p in floor) for i in range(3)]
        self.assertEqual([round(v, 6) for v in lo[:2] + hi[:2]], [1, 2, 5, 8])           # the footprint
        self.assertAlmostEqual(hi[2], 0.5)                                              # the floor level
        walls = [p for p in ps if p["kind"] == "wall"]
        self.assertEqual({round(box(p)[0][2], 6) for p in walls}, {0.5})                # walls stand on the floor
        self.assertEqual({round(box(p)[1][2], 6) for p in walls}, {2.9})                # … up to floor + height
        ceil = [p for p in ps if p["kind"] == "ceiling"]
        self.assertEqual({round(box(p)[0][2], 6) for p in ceil}, {2.9})

    def test_the_wall_thickness(self):
        ps = prims(scene(rooms=[dict(HALL, wall=0.25)]))
        n = next(p for p in ps if p["name"] == "hall.wall_n.0")
        self.assertEqual([round(v, 6) for v in (box(n)[0][1], box(n)[1][1])], [5.75, 6])
        e = next(p for p in ps if p["name"] == "hall.wall_e.0")
        self.assertEqual([round(v, 6) for v in (box(e)[0][0], box(e)[1][0])], [3.75, 4])

    def test_a_solid_side_and_an_open_side(self):
        ps = prims(scene(rooms=[dict(HALL, sides={"s": "open", "n": "solid"})]))
        self.assertIsNotNone(solid_at(ps, 2, 5.95, 1.0))                                # n: solid, the whole length
        self.assertIsNotNone(solid_at(ps, 0.2, 5.95, 2.5))
        self.assertIsNone(solid_at(ps, 2, 0.05, 1.0))                                   # s: open, no wall
        self.assertFalse(any(p.get("side") == "s" for p in ps))
        self.assertTrue(any(p.get("side") == "w" for p in ps))                          # unnamed sides are solid

    def test_a_door_is_a_hole_from_the_floor(self):
        ps = prims(scene(rooms=[dict(HALL, sides={"n": [{"kind": "door", "offset": 1.0, "width": 0.9, "height": 2.1}]})]))
        y = 5.95
        self.assertIsNone(solid_at(ps, 1.45, y, 1.0))                                   # nothing inside the hole
        self.assertIsNone(solid_at(ps, 1.45, y, 0.05))                                  # down to the floor
        self.assertIsNotNone(solid_at(ps, 0.95, y, 1.0))                                # the offset: wall before it
        self.assertIsNone(solid_at(ps, 1.05, y, 1.0))
        self.assertIsNone(solid_at(ps, 1.85, y, 1.0))                                   # the width: wall after it
        self.assertIsNotNone(solid_at(ps, 1.95, y, 1.0))
        self.assertIsNone(solid_at(ps, 1.45, y, 2.05))                                  # the height: wall above it
        self.assertIsNotNone(solid_at(ps, 1.45, y, 2.15))

    def test_a_window_has_a_sill(self):
        ps = prims(scene(rooms=[dict(HALL, sides={"e": [{"kind": "window", "offset": 2, "width": 1, "sill": 0.9,
                                                          "height": 1.0}]})]))
        x = 3.95
        self.assertIsNotNone(solid_at(ps, x, 2.5, 0.85))                                # below the sill: wall
        self.assertIsNone(solid_at(ps, x, 2.5, 0.95))
        self.assertIsNone(solid_at(ps, x, 2.5, 1.85))
        self.assertIsNotNone(solid_at(ps, x, 2.5, 1.95))                                # sill + height: wall
        self.assertIsNotNone(solid_at(ps, x, 1.95, 1.4))
        self.assertIsNotNone(solid_at(ps, x, 3.05, 1.4))

    def test_an_arch(self):
        ps = prims(scene(rooms=[dict(HALL, sides={"w": [{"kind": "arch", "offset": 1, "width": 1.2, "height": 2.3}]})]))
        self.assertIsNone(solid_at(ps, 0.05, 1.6, 2.25))
        self.assertIsNone(solid_at(ps, 0.05, 1.6, 0.05))
        self.assertIsNotNone(solid_at(ps, 0.05, 1.6, 2.35))
        self.assertEqual(sum(p.get("side") == "w" for p in ps), 3)                      # before, above, after

    def test_an_opening_that_cannot_be_is_refused(self):
        for op, why in (({"kind": "window", "offset": 1, "width": 1, "sill": 0, "height": 1}, "its sill above"),
                        ({"kind": "door", "offset": 5.5, "width": 0.9, "height": 2.1}, "inside the"),
                        ({"kind": "door", "offset": 1, "width": 0.9, "height": 2.8}, "over the room"),
                        ({"kind": "hatch", "offset": 1, "width": 0.9, "height": 2}, "one of door")):
            with self.subTest(why=why):
                errs = pp.expand(scene(rooms=[dict(HALL, sides={"e": [op]})])).errors
                self.assertTrue(any(why in e for e in errs), errs)

    def test_a_ceiling_on_or_off(self):
        on = [p for p in prims(scene(rooms=[HALL])) if p["kind"] == "ceiling"]
        self.assertEqual([round(v, 6) for v in box(on[0])[0] + box(on[0])[1]], [0, 0, 2.6, 4, 6, 2.8])
        self.assertEqual([p for p in prims(scene(rooms=[dict(HALL, ceiling=False)])) if p["kind"] == "ceiling"], [])

    def test_a_room_on_another_shares_one_slab(self):
        ps = prims(scene(rooms=[HALL, UP]))
        at = [p for p in ps if p["kind"] in ("floor", "ceiling") and abs(box(p)[1][2] - 2.8) < 0.01]
        self.assertEqual(len(at), 1)                                                    # one slab, not two
        self.assertEqual((at[0]["kind"], at[0]["floor_of"]), ("floor", ["up"]))         # the hall's ceiling is its floor
        self.assertEqual([round(v, 6) for v in box(at[0])[0] + box(at[0])[1]], [0, 0, 2.6, 4, 6, 2.8])
        errs = pp.expand(scene(rooms=[HALL, dict(UP, floor=2.7)])).errors
        self.assertTrue(any("one slab between them" in e for e in errs), errs)


class Stairs(unittest.TestCase):
    """3. stairs: n = ceil(rise / 0.19), riser = rise / n, tread 0.27, the top tread on the upper floor; refused when the
    run does not fit or the flight does not reach; a hole in every slab with less than 2.03 m over a step; a
    banister."""

    def flight(self, **kw):
        return [p for p in prims(scene(rooms=[HALL, UP], stairs=[dict(STAIRS, **kw)])) if p["kind"] == "step"]

    def test_the_count_the_riser_and_the_tread(self):
        steps = self.flight()
        self.assertEqual(len(steps), 15)                                                # ceil(2.8 / 0.19) = 15
        for k, p in enumerate(steps, 1):
            lo, hi = box(p)
            with self.subTest(step=k):
                self.assertAlmostEqual(hi[2], k * 2.8 / 15)                             # riser = rise / n
                self.assertAlmostEqual(lo[1], 1.0 + (k - 1) * 0.27)                     # tread 0.27
                self.assertAlmostEqual(hi[1] - lo[1], 0.27)
        low = [p for p in prims(scene(rooms=[dict(HALL, height=2.5), dict(UP, floor=2.7)], stairs=[STAIRS]))
               if p["kind"] == "step"]
        self.assertEqual(len(low), 15)                                                  # ceil(14.2) = 15, not 14
        self.assertAlmostEqual(box(low[0])[1][2], 0.18)

    def test_the_top_tread_lands_on_the_upper_floor(self):
        top = box(self.flight()[-1])[1][2]
        self.assertAlmostEqual(top, UP["floor"])
        s = scene(rooms=[HALL], landings=[{"name": "mid", "at": [0.15, 2.89], "size": [0.9, 1], "level": 1.33}],
                  stairs=[dict(STAIRS, to="mid")])
        steps = [p for p in prims(s) if p["kind"] == "step"]
        self.assertEqual(len(steps), 7)                                                  # to a landing: 1.33 / 0.19
        self.assertAlmostEqual(box(steps[-1])[1][2], 1.33)

    def test_the_direction_and_the_width(self):
        s = scene(rooms=[HALL], landings=[{"name": "mid", "at": [2.39, 2], "size": [1, 1.5], "level": 1.33}],
                  stairs=[dict(STAIRS, at=[0.5, 2.6], dir="e", width=1.1, to="mid")])
        steps = [p for p in prims(s) if p["kind"] == "step"]
        self.assertAlmostEqual(box(steps[1])[0][0] - box(steps[0])[0][0], 0.27)         # up the flight along +x
        self.assertAlmostEqual(box(steps[0])[1][1] - box(steps[0])[0][1], 1.1)           # the width across it
        self.assertAlmostEqual(box(self.flight(width=1.0)[0])[1][0] - box(self.flight(width=1.0)[0])[0][0], 1.0)

    def test_a_run_that_does_not_fit_the_room_is_refused(self):
        errs = pp.expand(scene(rooms=[HALL, UP], stairs=[dict(STAIRS, at=[0.6, 2.0])])).errors   # 2 + 4.05 > 5.9
        self.assertTrue(any("does not fit hall inside its walls" in e for e in errs), errs)
        errs = pp.expand(scene(rooms=[HALL, UP], stairs=[dict(STAIRS, at=[0.5, 1.0])])).errors   # 0.05 < the wall
        self.assertTrue(any("does not fit" in e for e in errs), errs)

    def test_a_flight_that_does_not_reach_the_upper_floor_is_refused(self):
        s = scene(rooms=[HALL], landings=[{"name": "mid", "at": [0.15, 3.2], "size": [0.9, 1], "level": 1.33}],
                  stairs=[dict(STAIRS, to="mid")])
        errs = pp.expand(s).errors
        self.assertTrue(any("does not reach the upper floor" in e for e in errs), errs)

    def test_the_slab_over_the_flight_opens_where_the_headroom_is_short(self):
        ps = prims(scene(rooms=[HALL, UP], stairs=[STAIRS]))
        steps = [p for p in ps if p["kind"] == "step"]
        slabs = [p for p in ps if p["kind"] in ("floor", "ceiling") and box(p)[1][2] > 1]
        for k, st in enumerate(steps, 1):
            (sx0, sy0, _), (sx1, sy1, top) = box(st)
            over = [p for p in slabs if min(sx1, box(p)[1][0]) - max(sx0, box(p)[0][0]) > 0.01 and
                    min(sy1, box(p)[1][1]) - max(sy0, box(p)[0][1]) > 0.01 and box(p)[1][2] > top + 0.02]
            with self.subTest(step=k):
                self.assertTrue(all(box(p)[0][2] - top >= 2.03 for p in over), [p["name"] for p in over])
        over1 = [p for p in slabs if solid_at([p], 0.6, 1.1, 2.7, kinds=("floor",))]
        self.assertEqual(len(over1), 1)                                                 # over step 1: 2.41 m — kept
        self.assertIsNone(solid_at(slabs, 0.6, 3.0, 2.7, kinds=("floor",)))             # over step 8: the hole
        self.assertEqual(fails(scene(rooms=[HALL, UP], stairs=[STAIRS]), "headroom"), [])

    def test_the_slab_is_boxes_around_the_hole(self):
        ps = prims(scene(rooms=[HALL, UP], stairs=[STAIRS]))
        level = [p for p in ps if abs(box(p)[1][2] - 2.8) < 1e-6 and p["kind"] in ("floor", "ceiling")]
        self.assertGreater(len(level), 1)
        hole = [p for p in ps if p["kind"] == "step"][3:14]                             # steps 4–14 under the hole
        area = sum(p["size"][0] * p["size"][1] for p in level)
        self.assertAlmostEqual(area, 4 * 6 - 0.9 * 0.27 * len(hole))
        for a in level:
            for b in level:
                if a is not b:
                    self.assertLessEqual(pp.depth(pp.world_static(a), pp.world_static(b)), 1e-9)   # no overlap

    def test_a_banister_on_the_open_side(self):
        ps = prims(scene(rooms=[HALL, UP], stairs=[STAIRS]))
        rails = [p for p in ps if p["kind"] == "banister"]
        self.assertTrue(rails)
        self.assertTrue(all(abs(p["at"][0] - 1.0) < 0.06 for p in rails))             # the right side, x 1.05 − 0.05
        rail = next(p for p in rails if p["name"].endswith("rail"))
        self.assertAlmostEqual(rail["rot"][0], pp.math.degrees(pp.math.atan2(2.8 / 15, 0.27)))
        both = [p for p in prims(scene(rooms=[HALL, UP], stairs=[dict(STAIRS, at=[2, 1])])) if p["kind"] == "banister"]
        self.assertEqual({round(p["at"][0], 2) for p in both if p["name"].endswith("rail")}, {1.6, 2.4})


STREET = {"name": "main", "axis": "y", "at": 0, "from": -20, "to": 60, "road": 7, "sidewalk": 3,
          "lots": [{"side": "r", "kind": "shop", "from": -10, "count": 3, "spacing": 10, "setback": 2, "size": [8, 6, 4]},
                   {"side": "l", "kind": "house", "from": -5, "count": 2, "spacing": 12, "setback": 4,
                    "size": [9, 8, 5]},
                   {"side": "l", "kind": "tree", "from": 1, "count": 2, "spacing": 12, "setback": 0.5,
                    "size": [1.6, 1.6, 4]}]}


class Street(unittest.TestCase):
    """4. street: a road along an axis, sidewalks, rows of lots with setback and spacing; nothing static on the road;
    the ground a half-space at z = 0."""

    def test_the_road_and_the_sidewalks(self):
        ps = {p["name"]: p for p in prims(scene(street=STREET))}
        self.assertEqual([round(v, 6) for v in box(ps["main.road"])[0][:2] + box(ps["main.road"])[1][:2]],
                         [-3.5, -20, 3.5, 60])
        self.assertEqual([round(v, 6) for v in (box(ps["main.walk_l"])[0][0], box(ps["main.walk_l"])[1][0])], [-6.5, -3.5])
        self.assertEqual([round(v, 6) for v in (box(ps["main.walk_r"])[0][0], box(ps["main.walk_r"])[1][0])], [3.5, 6.5])
        across = {p["name"]: p for p in prims(scene(street=dict(STREET, axis="x", lots=[])))}
        self.assertEqual([round(v, 6) for v in box(across["main.road"])[0][:2] + box(across["main.road"])[1][:2]],
                         [-20, -3.5, 60, 3.5])

    def test_the_lots_house_shop_tree_by_setback_and_spacing(self):
        ps = {p["name"]: p for p in prims(scene(street=STREET))}
        self.assertEqual(sorted(n for n, p in ps.items() if p["kind"] == "lot"),
                         ["house_l0", "house_l1", "shop_r0", "shop_r1", "shop_r2", "tree_l0", "tree_l1"])
        self.assertEqual({ps[n]["lot"] for n in ("house_l0", "shop_r0", "tree_l0")}, {"house", "shop", "tree"})
        self.assertEqual(ps["tree_l0"]["shape"], "cone")
        self.assertEqual([round(v, 6) for v in (box(ps["shop_r0"])[0][0], box(ps["shop_r0"])[1][0])], [8.5, 14.5])
        self.assertEqual([round(v, 6) for v in (box(ps["house_l0"])[0][0], box(ps["house_l0"])[1][0])], [-18.5, -10.5])
        self.assertEqual([round(ps[f"shop_r{i}"]["at"][1], 6) for i in range(3)], [-10, 0, 10])
        self.assertEqual([round(ps[f"house_l{i}"]["at"][1], 6) for i in range(2)], [-5, 7])
        self.assertAlmostEqual(box(ps["shop_r0"])[0][2], 0)                             # on the ground
        errs = pp.expand(scene(street=dict(STREET, lots=[dict(STREET["lots"][0], spacing=7)]))).errors
        self.assertTrue(any("spacing at least" in e for e in errs), errs)

    def test_a_static_thing_on_the_road_is_refused(self):
        crate = thing("crate", at=[0, 10], on="ground")
        self.assertTrue(any("crate stands on main.road" in w for w in fails(scene(street=STREET, objects=[crate]),
                                                                              "road")))
        rolling = dict(crate, keys=[{"t": 0, "at": [0, 10, 0.2]}, {"t": 8, "at": [0, 20, 0.2]}], at=[0, 10, 0.2])
        rolling.pop("on")
        self.assertEqual(fails(scene(street=STREET, objects=[rolling]), "road"), [])
        aside = thing("crate", at=[5, 10], on="main.walk_r")                            # on the sidewalk
        self.assertEqual(fails(scene(street=STREET, objects=[aside])), [])

    def test_the_ground_is_a_half_space_at_zero(self):
        far = thing("crate", at=[1000, 1000], on="ground")                              # past the drawn ground
        self.assertEqual(fails(scene(street=STREET, objects=[far])), [])
        self.assertAlmostEqual(named(scene(street=STREET, objects=[far]), "crate")["at"][2], 0.2)
        ground = named(scene(street=STREET), "ground")
        self.assertLessEqual(box(ground)[1][2], 0)
        hover = thing("crate", at=[1000, 1000, 0.25])
        self.assertTrue(fails(scene(street=STREET, objects=[hover], rooms=[HALL]), "support"))

    def test_anything_may_go_below_the_ground(self):
        sunk = [thing("a", (2, 2, 1), at=[20, 20, -1], kind="furniture"),               # wholly under: no support asked
                thing("b", (2, 2, 1.01), at=[20.5, 20.5, -0.495], kind="furniture"),    # meets a below the ground
                thing("c", (2, 2, 1.01), at=[21, 21, 0.0], kind="furniture", keys=[{"t": 0, "at": [21, 21, -0.6]},
                                                                                   {"t": 8, "at": [21, 21, -0.6]}])]
        self.assertEqual(fails(scene(street=STREET, objects=sunk)), [])
        post = [thing("post", (0.2, 0.2, 2.0), at=[22, 22, 0.5], kind="furniture")]   # half in, half out
        pit = [{"name": "Ann", "at": [25, 25, -0.3]}]                                   # feet under the ground
        self.assertEqual(pp.physics(scene(street=STREET, objects=post, people=pit)), [])


class Places(unittest.TestCase):
    """5. places: each shot names its place; per shot the primitives of its place and of no place."""

    def scene(self):
        shots = copy.deepcopy(SHOTS)
        for s, p in zip(shots, ("house", "street", "house", "street")):
            s["place"] = p
        return scene(shots=shots, rooms=[dict(HALL, place="house")], street=dict(STREET, at=-30, place="street"),
                     objects=[thing("lamp", at=[-30, 70], on="ground")])

    def test_each_shot_names_its_place(self):
        s = self.scene()
        self.assertEqual(fails(s, "places"), [])
        del s["shots"][1]["place"]
        self.assertTrue(any("shot 2: `place` None" in w for w in fails(s, "places")))
        s["shots"][1]["place"] = "mall"
        self.assertTrue(any("shot 2: `place` 'mall'" in w for w in fails(s, "places")))

    def test_a_shot_sees_its_place_and_no_place(self):
        s = self.scene()
        per = pp.shot_prims(s)
        names = [{p["name"] for p in ps} for ps in per]
        self.assertIn("hall.wall_n.0", names[0])                                        # its own place
        self.assertNotIn("main.road", names[0])                                         # not another's
        self.assertIn("main.road", names[1])
        self.assertNotIn("hall.wall_n.0", names[1])
        for n in names:
            self.assertIn("ground", n)                                                  # no place: every shot
            self.assertIn("lamp", n)

    def test_the_hide_keys_follow_the_cuts(self):
        s = self.scene()
        keys = pp.place_keys(s, pp.expand(s))
        self.assertEqual(sorted(keys), sorted([(1, "house", False), (1, "street", True), (49, "house", True),
                                               (49, "street", False), (111, "house", False), (111, "street", True),
                                               (145, "house", True), (145, "street", False)]))


class Supports(unittest.TestCase):
    """6. `on`: a room's floor, stairs:<n>, a landing, an object, a car seat — z from the support; `hang` on a wall."""

    def test_on_a_floor_a_step_a_landing_a_thing(self):
        s = scene(rooms=[dict(HALL, floor=0.5), dict(UP, floor=3.3)], stairs=[STAIRS],
                  landings=[{"name": "porch", "at": [5, 0], "size": [1, 1], "level": 0.4}],
                  objects=[thing("table", (0.4, 0.6, 0.8), at=[3, 2], on="hall"),
                           thing("vase", (0.1, 0.1, 0.3), at=[3, 2], on="table"),
                           thing("pot", (0.2, 0.2, 0.2), at=[0.6, 1.9], on="stairs:4"),
                           thing("mat", (0.5, 0.5, 0.02), at=[5.5, 0.5], on="porch")])
        z = {n: named(s, n)["at"][2] for n in ("table", "vase", "pot", "mat")}
        self.assertAlmostEqual(z["table"], 0.5 + 0.4)
        self.assertAlmostEqual(z["vase"], 0.5 + 0.8 + 0.15)
        self.assertAlmostEqual(z["pot"], 0.5 + 4 * 2.8 / 15 + 0.1)
        self.assertAlmostEqual(z["mat"], 0.4 + 0.01)
        self.assertEqual(named(s, "vase")["support"], ["table"])
        self.assertEqual(named(s, "pot")["support"], ["stairs.step4"])
        pl = pp.expand(scene(rooms=[HALL], people=[{"name": "Ann", "at": [1, 1], "on": "hall"}]))
        self.assertEqual(pl.people["Ann"]["at"], [1, 1, 0])

    def test_on_a_car_seat(self):
        s = scene(objects=[{"name": "car", "shape": "car", "at": [0, 0, 0], "color": "maroon"},
                           thing("bag", (0.3, 0.2, 0.2), on="car.seat_r")],
                  people=[{"name": "Bob", "pose": "sit", "on": "car.seat_l"}])
        bag = named(s, "bag")
        self.assertEqual((bag["parent"], [round(v, 6) for v in bag["at"]]), ("car", [0.37, 0, 0.59]))
        self.assertEqual(pp.expand(s).people["Bob"], {"at": "car.seat_l", "parent": "car", "support": ["car"]})
        self.assertEqual(fails(s), [])

    def test_z_comes_from_the_support(self):
        errs = pp.expand(scene(rooms=[HALL], objects=[thing("t", at=[1, 1, 0.7], on="hall")])).errors
        self.assertTrue(any("z comes from the support" in e for e in errs), errs)
        errs = pp.expand(scene(rooms=[HALL], objects=[thing("t", at=[1, 1], on="stairs:99")])).errors
        self.assertTrue(any("stairs:<step 1–n>" in e for e in errs), errs)

    def test_hang_sits_on_a_walls_face(self):
        s = scene(rooms=[HALL], objects=[thing("photo", (0.04, 0.4, 0.5), at=[0, 3, 1.6], hang="hall:e"),
                                         thing("clock", (0.3, 0.06, 0.3), at=[1, 9, 2], hang="hall:n")])
        self.assertEqual([round(v, 6) for v in named(s, "photo")["at"]], [3.88, 3, 1.6])     # 4 − 0.1 − 0.02
        self.assertEqual([round(v, 6) for v in named(s, "clock")["at"]], [1, 5.87, 2])       # 6 − 0.1 − 0.03
        self.assertEqual(fails(s), [])
        door = scene(rooms=[dict(HALL, sides={"e": [{"kind": "door", "offset": 2.5, "width": 1, "height": 2.1}]})],
                     objects=[thing("photo", (0.04, 0.4, 0.5), at=[0, 3, 1.6], hang="hall:e")])
        self.assertTrue(any("hangs in an opening" in e for e in pp.expand(door).errors))


class Motion(unittest.TestCase):
    """7. Keys at their exact time, frame = t * fps + 1; markers on whole frames; a jump only at a cut; keys of one
    property under a frame apart refused."""

    def test_a_key_at_its_exact_time(self):
        ch = pp.channel([{"t": 16.58, "at": [0, 0, 0]}, {"t": 16.6, "at": [1, 0, 0]}], "at", 24)
        self.assertEqual([round(f, 6) for f, _, _ in ch], [398.92, 399.4])                # two frames, not one
        for t in (0, 1, 2.5, 16.58):
            self.assertAlmostEqual(pp.key_frame(t, 24), t * 24 + 1)

    def test_a_marker_on_a_whole_frame(self):
        self.assertEqual([pp.marker_frame(t, 24) for t in (0, 2, 4.6, 16.6)], [1, 49, 111, 399])
        self.assertTrue(all(isinstance(pp.marker_frame(t, 24), int) for t in (0, 4.6)))

    def test_a_cut_jumps_the_key_before_holds(self):
        keys = [{"t": 0, "at": [0, 0, 0]}, {"t": 2.0, "at": [0, 5, 0]}, {"t": 4.6, "at": [9, 30, 0], "cut": True}]
        ch = pp.channel(keys, "at", 24)
        self.assertEqual([(round(f, 6), c) for f, _, c in ch], [(1, False), (49, True), (111, False)])
        self.assertEqual(pp.at_frame(ch, 110, None), [0, 5, 0])                        # held up to the cut's frame
        self.assertEqual(pp.at_frame(ch, 111, None), [9, 30, 0])
        first = pp.channel([{"t": 4.6, "at": [9, 30, 0], "cut": True}], "at", 24, [1, 1, 0])
        self.assertEqual(pp.at_frame(first, 50, None), [1, 1, 0])                       # its own place until the cut

    def test_the_rules_of_keys(self):
        car = {"name": "car", "shape": "car", "at": [0, 0, 0]}
        cases = (([{"t": 4.58, "at": [0, 0, 0]}, {"t": 4.6, "at": [5, 0, 0]}], "under one frame"),
                 ([{"t": 3.0, "at": [0, 0, 0]}, {"t": 3.5, "at": [5, 0, 0], "cut": True}], "no shot starts there"),
                 ([{"t": 4.59, "at": [0, 0, 0]}, {"t": 4.6, "at": [5, 0, 0], "cut": True}], "on or after the frame"),
                 ([{"t": 4.58, "at": [0, 0, 0]}, {"t": 4.6, "at": [5, 0, 0], "cut": True}], None),
                 ([{"t": 4.6, "at": [0, 0, 0]}, {"t": 4.6, "rot": [0, 0, 90]}], None))
        for keys, why in cases:
            with self.subTest(keys=keys):
                bad = pp.key_errors(scene(objects=[dict(car, keys=keys)]))
                if why:
                    self.assertTrue(any(why in b for b in bad), bad)
                else:
                    self.assertEqual(bad, [])
        person = {"name": "Ann", "keys": [{"t": 2.2, "hand_r": [0, 0, 1]}, {"t": 2.2, "head": [10, 0]},
                                          {"t": 5.0, "head": [0, 0]}, {"t": 5.02, "head": [9, 0]}]}
        bad = pp.key_errors(scene(people=[person]))
        self.assertEqual(len(bad), 1)
        self.assertIn("Ann: `head` keyed at 5 s and 5.02 s", bad[0])


def room_scene(**kw):
    return scene(rooms=[HALL], **kw)


class Physics(unittest.TestCase):
    """8. The physics of every rendered frame."""

    def test_every_rendered_frame_is_measured(self):
        # a box crosses a thin static board between two keys and overlaps it on one frame only: frame 14 (0.54 s),
        # which a measure every 2nd, 3rd or 6th frame (0.25 s) passes over
        board = thing("board", (0.04, 2, 2), at=[2.0, 3, 1.0], kind="furniture")
        x0 = 2.0 - 3.2 * 13 / 24
        mover = thing("cart", (0.2, 0.4, 0.4), at=[0, 3, 0.2], kind="furniture",
                      keys=[{"t": 0, "at": [x0, 3, 0.2]}, {"t": 1.0, "at": [x0 + 3.2, 3, 0.2]}])
        s = room_scene(objects=[board, mover])
        sweep = fails(s, "sweep")
        self.assertEqual(sweep, ["cart enters board at 0.54 s"])
        self.assertEqual(pp.last_frame(s), 192)

    def test_interpenetration_over_2_cm(self):
        def two(gap):
            return room_scene(objects=[thing("a", (1, 1, 1), at=[1, 1], on="hall", kind="furniture"),
                                       thing("b", (1, 1, 1), at=[2 - gap, 1], on="hall", kind="furniture")])
        self.assertEqual(fails(two(0.019), "overlap"), [])
        self.assertTrue(any("a and b interpenetrate 0.03 m" in w for w in fails(two(0.03), "overlap")))
        self.assertEqual(pp.TOL, 0.02)

    def test_the_exemptions(self):
        # generated joints: the hall's corner walls overlap by the wall's thickness, by construction
        n, e = named(room_scene(), "hall.wall_n.0"), named(room_scene(), "hall.wall_e.0")
        self.assertGreater(pp.depth(pp.world_static(n), pp.world_static(e)), pp.TOL)
        self.assertEqual(fails(room_scene()), [])
        # parent and child (both moving); a held thing (its holder walks it into the table)
        car = {"name": "car", "shape": "car", "at": [0, -10, 0], "color": "maroon",
               "keys": [{"t": 0, "at": [0, -10, 0]}, {"t": 8, "at": [0, -20, 0]}]}
        s = room_scene(objects=[car, thing("box", (1, 1, 1), parent="car", at=[0, 0, 0.7])])
        self.assertEqual(fails(s, "overlap"), [])
        s = room_scene(objects=[thing("box", (1, 1, 1), parent="car", at=[0, 0, 0.7]), car])   # the child first
        self.assertEqual(fails(s, "overlap"), [])
        s = room_scene(objects=[thing("table", (1, 1, 0.8), at=[1, 1], on="hall", kind="furniture"),
                                thing("cup", (0.3, 0.3, 0.3), held_by="Ann.hand_r", at=[0, 0, 0.3])],
                       people=[{"name": "Ann", "at": [1.8, 1.0], "on": "hall",
                                "keys": [{"t": 0, "at": [1.8, 1.0, 0]}, {"t": 8, "at": [1.2, 1.0, 0]}]}])
        self.assertFalse(any("cup" in w for w in fails(s)))
        # a thing and its support: a person sitting on a bench reaches into it; a box keyed into its table
        s = room_scene(objects=[thing("bench", (1.2, 0.5, 0.45), at=[2, 3], on="hall", kind="furniture")],
                       people=[{"name": "Ann", "pose": "sit", "at": [2, 2.9], "on": "bench", "facing": 180}])
        self.assertEqual(fails(s, "people"), [])
        s = room_scene(objects=[thing("table", (1, 1, 0.8), at=[1, 1], on="hall", kind="furniture"),
                                thing("box", (0.3, 0.3, 0.3), at=[1, 1], on="table",
                                      keys=[{"t": 0, "at": [1, 1, 0.95]}, {"t": 8, "at": [1, 1, 0.9]}])])
        self.assertEqual(fails(s, "sweep"), [])
        s = room_scene(objects=[thing("table", (1, 1, 0.8), at=[1, 1], on="hall", kind="furniture",      # the
                                      keys=[{"t": 0, "at": [1, 1, 0.4]}, {"t": 8, "at": [2, 1, 0.4]}]),  # support
                                thing("box", (0.3, 0.3, 0.3), at=[1, 1], on="table",                   # first,
                                      keys=[{"t": 0, "at": [1, 1, 0.95]}, {"t": 8, "at": [2, 1, 0.9]}])])
        self.assertEqual(fails(s, "overlap"), [])                                     # both moving, it sinks in

    def test_a_thing_rests_on_a_support(self):
        def at(z):
            return room_scene(objects=[thing("table", (1, 1, 0.8), at=[1, 1], on="hall", kind="furniture"),
                                       thing("box", (0.4, 0.4, 0.4), at=[1, 1, 1.0 + z], kind="furniture")])
        self.assertEqual(fails(at(0.019), "support"), [])                              # ±2 cm of the table's top
        self.assertEqual(fails(at(-0.019), "support"), [])
        self.assertTrue(any("box rests on nothing" in w for w in fails(at(0.03), "support")))
        self.assertTrue(any("box rests on nothing" in w for w in fails(at(-0.03), "support")))
        hung = room_scene(objects=[thing("photo", (0.04, 0.4, 0.5), at=[0, 3, 1.6], hang="hall:e")])
        self.assertEqual(fails(hung, "support"), [])
        held = room_scene(objects=[thing("cup", (0.1, 0.1, 0.1), held_by="Ann.hand_r", at=[0, 0, 1.0])],
                          people=[{"name": "Ann", "at": [1, 1], "on": "hall"}])
        self.assertEqual(fails(held, "support"), [])
        carried = room_scene(objects=[{"name": "car", "shape": "car", "at": [0, -10, 0], "color": "maroon"},
                                      thing("hat", (0.2, 0.2, 0.2), parent="car", at=[0, 0, 1.0])])
        self.assertEqual(fails(carried, "support"), [])

    def test_headroom_over_a_step_a_landing_and_a_person(self):
        low = thing("beam", (4, 0.4, 0.2), at=[2, 2.0, 2.2], kind="furniture")        # 2.1 m over the floor
        s = scene(rooms=[HALL, UP], stairs=[STAIRS], objects=[low])
        self.assertTrue(any(w.startswith("over stairs.step4: ") for w in fails(s, "headroom")), fails(s, "headroom"))
        s = scene(rooms=[HALL], landings=[{"name": "porch", "at": [1, 4], "size": [1, 1], "level": 0.4}],
                  objects=[thing("shelf", (1, 1, 0.1), at=[1.5, 4.5, 2.3], kind="furniture")])
        self.assertTrue(any(w.startswith("over porch: 1.85 m to shelf") for w in fails(s, "headroom")))
        s = room_scene(objects=[thing("lamp", (0.5, 0.5, 0.1), at=[2, 3, 2.05], kind="furniture")],
                       people=[{"name": "Ann", "at": [2, 3], "on": "hall"}])
        self.assertTrue(any(w.startswith("over Ann: 2.00 m to lamp") for w in fails(s, "headroom")))
        s["objects"][0]["at"] = [2, 3, 2.07]
        self.assertTrue(any(w.startswith("over Ann: 2.02 m to lamp") for w in fails(s, "headroom")))   # 2.03 bound
        s["objects"][0]["at"] = [2, 3, 2.09]
        self.assertFalse(any("over Ann" in w for w in fails(s, "headroom")))

    def test_a_moving_thing_enters_no_solid(self):
        s = room_scene(objects=[thing("table", (1, 1, 0.8), at=[2, 3], on="hall", kind="furniture"),
                                thing("cart", (0.4, 0.4, 0.4), at=[0.5, 3, 0.2], kind="furniture",
                                      keys=[{"t": 0, "at": [0.5, 3, 0.2]}, {"t": 8, "at": [3.5, 3, 0.2]}])])
        self.assertTrue(any(w.startswith("cart enters table at 2.") for w in fails(s, "sweep")), fails(s, "sweep"))

    def test_a_vehicle_drives_along_its_axis_under_its_limit(self):
        def drive(to, t=8.0, **kw):
            return scene(objects=[dict({"name": "car", "shape": "car", "at": [0, 0, 0], "color": "maroon",
                                        "keys": [{"t": 0, "at": [0, 0, 0]}, {"t": t, "at": to}]}, **kw)])
        self.assertEqual(fails(drive([0, 80, 0]), "vehicle"), [])                       # 10 m/s ahead
        self.assertTrue(any("moves sideways" in w for w in fails(drive([8, 80, 0]), "vehicle")))
        self.assertTrue(any("faster than 25 mph" in w for w in fails(drive([0, 90, 0]), "vehicle")))   # 11.25 m/s
        self.assertEqual(fails(drive([0, 89, 0]), "vehicle"), [])                       # 11.125 m/s
        self.assertEqual(fails(drive([0, 120, 0], limit_mph=35), "vehicle"), [])         # its own limit
        self.assertEqual(pp.VEHICLE_MPH, 25)
        turned = drive([-80, 0, 0], rot=[0, 0, 90])
        turned["objects"][0]["keys"] = [{"t": 0, "at": [0, 0, 0]}, {"t": 8, "at": [-80, 0, 0]}]
        self.assertEqual(fails(turned, "vehicle"), [])                                   # its own +Y, turned to −X

    def test_people(self):
        def two(x):
            return room_scene(people=[{"name": "Ann", "at": [1, 3], "on": "hall"},
                                      {"name": "Bob", "at": [x, 3], "on": "hall", "facing": 180}])
        self.assertTrue(any("Ann and Bob stand 0.05 m apart" in w for w in fails(two(1 + 0.38 + 0.05), "people")))
        self.assertEqual(fails(two(1 + 0.38 + 0.11), "people"), [])
        inside = room_scene(objects=[thing("table", (1, 1, 0.8), at=[2, 3], on="hall", kind="furniture")],
                            people=[{"name": "Ann", "at": [2.3, 3], "on": "hall"}])
        self.assertTrue(any("Ann's body is inside table" in w for w in fails(inside, "people")))
        floating = room_scene(people=[{"name": "Ann", "at": [2, 3, 0.5]}])
        self.assertTrue(any("Ann's feet are off a support (at 0.50 m)" in w for w in fails(floating, "people")))
        self.assertEqual(fails(room_scene(people=[{"name": "Ann", "at": [2, 3, 0.01]}]), "people"), [])

    def test_the_camera(self):
        def shot(cam, place=None, parent=None):
            shots = copy.deepcopy(SHOTS)
            shots[1]["cam"] = cam
            if place:
                for s in shots:
                    s["place"] = place
            s = room_scene(shots=shots, objects=[thing("table", (1, 1, 0.8), at=[2, 3], on="hall", kind="furniture")])
            if place:
                s["rooms"][0]["place"] = place
                for s_ in s["shots"]:
                    s_["cam"] = [2, 1, 1.5] if s_ is not s["shots"][1] else cam
            return s
        self.assertTrue(any("shot 2: the camera is inside table" in w for w in fails(shot([2, 3, 0.5]), "camera")))
        self.assertTrue(any("shot 2: the camera is inside hall.wall_e.0" in w
                            for w in fails(shot([3.95, 3, 1.5]), "camera")))
        self.assertTrue(any("shot 2: the camera is under the floor" in w for w in fails(shot([2, 3, -0.5]), "camera")))
        upper = scene(rooms=[dict(HALL, floor=3.0)], shots=copy.deepcopy(SHOTS))
        upper["shots"][1]["cam"] = [2, 3, 2.0]
        self.assertTrue(any("under the floor (2.00 m, the floor at 3 m)" in w for w in fails(upper, "camera")))
        self.assertTrue(any("shot 2: the camera stands outside its place «house»" in w
                            for w in fails(shot([2, -5, 1.5], place="house"), "camera")))
        self.assertEqual(fails(shot([2, 1, 1.5], place="house"), "camera"), [])


def bodies(t, **who):
    return {"t": t, "heads": {}, "objects": {}, "bodies": who}


class Ghost(unittest.TestCase):
    """9. judge FAILs a shot where a third person's screen box sits in the gap of two who move toward each other."""

    def report(self, third):
        smps = [bodies(17.0 + 0.25 * k, Grace=[0.10 + 0.02 * k, 0.3, 0.30 + 0.02 * k, 0.9],
                       Tom=[0.60, 0.25, 0.80, 0.95], Lucy=third) for k in range(6)]
        return {"shots": [{"shot": 1, "samples": smps}]}

    def test_a_third_in_the_gap_of_two_who_come_together(self):
        self.assertEqual(pp.ghosts(self.report([0.42, 0.35, 0.52, 0.85])), [(1, "Lucy", "Grace", "Tom", 17.0)])
        self.assertEqual(pp.ghosts(self.report([0.0, 0.35, 0.06, 0.85])), [])         # beside, not between
        still = self.report([0.42, 0.35, 0.52, 0.85])
        for k, smp in enumerate(still["shots"][0]["samples"]):
            smp["bodies"]["Grace"] = [0.10, 0.3, 0.30, 0.9]
        self.assertEqual(pp.ghosts(still), [])                                           # they do not come together

    def test_the_judge_row(self):
        s = test_previz.scene()
        rep = test_previz.report({"Ivy": test_previz.head(0.4, 0.12)}, {"Ted": test_previz.head(0.4, 0.12)})
        for row in rep["shots"]:
            for k, smp in enumerate(row["samples"]):
                smp["bodies"] = {"Ted": [0.1 + 0.01 * k, 0.3, 0.3 + 0.01 * k, 0.9], "Ivy": [0.6, 0.3, 0.8, 0.9],
                                 "Bob": [0.45, 0.3, 0.5, 0.9]}
        rows = {name: (lvl, why) for lvl, name, why in previz.judge(s, rep)}
        lvl, why = rows["nobody in the gap of two who come together"]
        self.assertEqual(lvl, "FAIL")
        self.assertIn("shot 1: Bob between Ivy and Ted at 0.12 s", why)


OTIS = {"seconds": 8, "fps": 24, "people": [], "shots": copy.deepcopy(SHOTS), "objects": [
    {"name": "ground", "shape": "box", "size": [60, 140, 0.1], "at": [0, 30, -0.05], "color": "road"},
    {"name": "shop_r5", "shape": "box", "size": [6, 9, 3.2], "at": [8, 31, 1.6], "color": "house"},
    {"name": "car", "shape": "car", "color": "maroon", "at": [0, 0, 0],
     "keys": [{"t": 0, "at": [0, 20, 0]}, {"t": 2.0, "at": [0, 29.5, 0]}, {"t": 6.0, "at": [20, 40, 0]}]}]}


class Legacy(unittest.TestCase):
    """10. A scene of raw objects loads and builds; its sweeps, keys, people, camera and support FAIL as anyone's; a raw
    overlap and a raw piece of architecture are WARN."""

    def test_a_legacy_scene_loads_and_its_motion_fails_as_anyones(self):
        d = tempfile.mkdtemp()
        json.dump(OTIS, open(os.path.join(d, "scene.json"), "w"))
        s = previz.load(os.path.join(d, "scene.json"))
        self.assertEqual(pp.expand(s).errors, [])
        self.assertTrue(any(w.startswith("car enters shop_r5 at ") for w in fails(s, "sweep")))
        s["objects"][2]["keys"] = [{"t": 0, "at": [0, 0, 0]}, {"t": 4.58, "at": [0, 1, 0]}, {"t": 4.6, "at": [0, 2, 0]}]
        self.assertTrue(any("under one frame" in w for w in fails(s, "keys")))

    def test_legacy_people_and_camera_fail(self):
        s = copy.deepcopy(OTIS)
        s["people"] = [{"name": "Ann", "at": [-10, 0, 0]}, {"name": "Bob", "at": [-9.7, 0, 0]}]
        s["shots"][2]["cam"] = [8, 31, 1.5]
        self.assertTrue(any("Ann and Bob stand" in w for w in fails(s, "people")))
        self.assertTrue(any("shot 3: the camera is inside shop_r5" in w for w in fails(s, "camera")))

    def test_a_raw_overlap_is_a_warning(self):
        s = copy.deepcopy(OTIS)
        s["objects"].append({"name": "sign", "shape": "box", "size": [1, 1, 1], "at": [5.2, 31, 0.5], "color": "red"})
        self.assertEqual(fails(s, "overlap"), [])
        self.assertTrue(any("shop_r5 and sign interpenetrate" in w for w in fails(s, "overlap", level="WARN")))
        s["objects"][-1]["kind"] = s["objects"][1]["kind"] = "furniture"                # neither raw: FAIL
        self.assertTrue(any("shop_r5 and sign interpenetrate" in w for w in fails(s, "overlap")))

    def test_a_floating_raw_box_fails(self):
        # a raw box in the air is a FAIL as anyone's
        still = room_scene(objects=[thing("crate", at=[1, 1, 0.5])])
        self.assertEqual(named(still, "crate")["kind"], "legacy")
        self.assertTrue(any("crate rests on nothing" in w for w in fails(still, "support")))
        self.assertEqual(fails(still, "support", level="WARN"), [])
        flying = room_scene(objects=[thing("drone", at=[1, 1, 1.0],
                                           keys=[{"t": 0, "at": [1, 1, 1.0]}, {"t": 8, "at": [1, 2, 1.0]}])])
        self.assertEqual(named(flying, "drone")["kind"], "legacy")
        self.assertTrue(any(w.startswith("drone rests on nothing") and " at " in w for w in fails(flying, "support")))
        self.assertEqual(fails(flying, "support", level="WARN"), [])

        def stacked(z):                                                       # a raw crate on a raw crate, by `at`
            return room_scene(objects=[thing("base", at=[1, 1, 0.2]), thing("top", at=[1, 1, 0.6 + z])])
        self.assertEqual([named(stacked(0), n)["kind"] for n in ("base", "top")], ["legacy", "legacy"])
        for z in (0, 0.019, -0.019):                                          # ±2 cm of the base's top
            with self.subTest(z=z):
                self.assertEqual([r for r in pp.physics(stacked(z)) if r[1] == pp.RULES["support"]], [])
        for z in (0.03, -0.03):
            with self.subTest(z=z):
                self.assertTrue(any("top rests on nothing" in w for w in fails(stacked(z), "support")))
        # written without `kind`, a box that hangs, is held or is parented (a prop, previz_place.objects): no row
        hung = room_scene(objects=[thing("photo", (0.04, 0.4, 0.5), at=[0, 3, 1.6], hang="hall:e")])
        held = room_scene(objects=[thing("cup", (0.1, 0.1, 0.1), held_by="Ann.hand_r", at=[0, 0, 1.0])],
                          people=[{"name": "Ann", "at": [1, 1], "on": "hall"}])
        carried = room_scene(objects=[{"name": "car", "shape": "car", "at": [0, -10, 0], "color": "maroon"},
                                      thing("hat", (0.2, 0.2, 0.2), parent="car", at=[0, 0, 1.0])])
        for s in (hung, held, carried):
            with self.subTest(objects=[o["name"] for o in s["objects"]]):
                self.assertEqual([r for r in pp.physics(s) if r[1] == pp.RULES["support"]], [])

    def test_a_raw_box_over_a_block_is_a_warning(self):
        wall = box(named(room_scene(), "hall.wall_n.0"))
        y = (wall[0][1] + wall[1][1]) / 2                                     # the crate's middle in the wall's

        def into_wall(**kw):
            return room_scene(objects=[thing("crate", at=[1, y, 0.2], **kw)])
        raw = into_wall()
        self.assertEqual(named(raw, "crate")["kind"], "legacy")
        self.assertEqual(fails(raw, "overlap"), [])
        self.assertTrue(any(w.startswith("hall.wall_n.0 and crate interpenetrate") or
                            w.startswith("crate and hall.wall_n.0 interpenetrate")
                            for w in fails(raw, "overlap", level="WARN")), pp.physics(raw))
        built = into_wall(kind="furniture")                                   # the same box, block-built: FAIL
        self.assertTrue(any("hall.wall_n.0" in w and "crate" in w for w in fails(built, "overlap")))
        self.assertEqual(fails(built, "overlap", level="WARN"), [])

        def pair(kind=None):
            k = {"kind": kind} if kind else {}
            return room_scene(objects=[thing("a", (1, 1, 1), at=[1, 1, 0.5], **k),
                                       thing("b", (1, 1, 1), at=[1.9, 1, 0.5], **k)])
        self.assertEqual(fails(pair(), "overlap"), [])                        # raw with raw: WARN
        self.assertTrue(any("a and b interpenetrate" in w for w in fails(pair(), "overlap", level="WARN")))
        self.assertTrue(any("a and b interpenetrate" in w for w in fails(pair("furniture"), "overlap")))
        self.assertEqual(fails(pair("furniture"), "overlap", level="WARN"), [])

    def test_a_raw_piece_of_architecture_is_a_warning(self):
        def raw(size):
            s = copy.deepcopy(OTIS)
            s["objects"] = [{"name": "wall", "shape": "box", "size": size, "at": [20, 20, size[2] / 2]}]
            return [w for w in fails(s, "raw", level="WARN") if "«wall»" in w]
        self.assertEqual(raw([4.9, 0.2, 2.3]), [])
        self.assertTrue(raw([5.0, 0.2, 2.3]))
        self.assertTrue(raw([0.2, 5.0, 2.3]))
        self.assertTrue(raw([0.2, 1, 2.4]))
        self.assertIn("build it as a room / street", raw([5.0, 0.2, 2.3])[0])
        self.assertEqual((pp.ARCH_LONG, pp.ARCH_TALL), (5.0, 2.4))


class Docs(unittest.TestCase):
    """13–14. The format docstring and SKILL.md step 6 say what the code does."""

    def read(self, *path):
        return " ".join(open(os.path.join(HERE, "..", *path), encoding="utf-8").read().split())

    def test_the_docstring_describes_every_block_and_rule(self):
        doc = previz.__doc__
        for block in ("rooms [{", "landings [{", "stairs [{", "street {", "places:", "objects [{", "people [{", "Motion:"):
            with self.subTest(block=block):
                self.assertIn("\n    " + block, doc)                        # each block its own entry of the format
        for word in ("rooms", "landings", "stairs", "street", "places", "`on`", "`hang`", "`cut`", "sides", "openings",
                     "lots", "setback", "spacing", "ceiling", "kind", "furniture", "limit_mph"):
            with self.subTest(word=word):
                self.assertIn(word, doc)
        for rule in pp.RULES.values():
            with self.subTest(rule=rule):
                self.assertIn(rule, doc)
        for number in ("0.19", "0.27", "2.03", "2 cm", "0.1 m", "25 mph", "5 m", "2.4 m"):
            with self.subTest(number=number):
                self.assertIn(number, doc)

    def test_skill_md_step_6_builds_the_place_from_blocks_and_the_look_photo(self):
        md = self.read("SKILL.md")
        step6 = md[md.index("## 6. 3D draft"):md.index("## 7.")]
        self.assertIn("build it from the look photo: ceiling, openings, doors, windows, and every staircase leads somewhere", step6)
        for word in ("`rooms`", "`stairs`", "`street`", "`places`", "`on`", "`hang`", "`cut: true`"):
            with self.subTest(word=word):
                self.assertIn(word, step6)
        for rule in list(pp.RULES.values()) + ["nobody in the gap of two who come together"]:
            with self.subTest(rule=rule):
                self.assertIn(f"`{rule}`", step6)

    def test_the_docs_call_a_box_in_the_air_a_fail(self):
        # a raw box that rests on nothing is a FAIL as anyone's; its WARNs are an overlap and a box as big as a wall
        doc = " ".join(previz.__doc__.split())
        support = doc[doc.index("`every thing rests on a support`"):doc.index("`headroom over steps")]
        self.assertIn("a raw box too, as anyone's", support)
        self.assertNotIn("WARN", support)
        warn = " ".join(previz.warnings.__doc__.split())
        self.assertIn("a raw box of a scene written before the blocks in another solid, a raw box as big as "
                      "architecture", warn)
        md = self.read("SKILL.md")
        row = md[md.index("`every thing rests on a support`"):md.index("A thing hanging in the air")]
        self.assertIn("not hung and not held; a raw box of an old scene too", row)
        self.assertNotIn("WARN", row)

    def test_no_stairs_heuristic(self):
        # an earlier version guessed stairs from 3+ raw boxes rising 0.1–0.3 m; here stairs are a block, the guess is not taken
        for name in ("stairs_errors", "STAIR_RISE", "STAIR_HEADROOM"):
            with self.subTest(name=name):
                self.assertFalse(hasattr(previz, name) or hasattr(pp, name))
        md = self.read("SKILL.md")
        self.assertNotIn("less than 2 m over a step to an object with `roof`", md)


class Fixtures(unittest.TestCase):
    """11. The incidents' fixtures are embedded in the test files: the CI runner has no copy of the scenes."""

    def test_no_test_reads_a_file_outside_the_repository(self):
        words = ["/" + "Users/", "~" + "/work", "expand" + "user"]    # split: not found here
        for name in ("test_previz.py", "test_previz_place.py", "test_previz_blender.py"):
            src = open(os.path.join(HERE, name), encoding="utf-8").read()
            for word in words:
                with self.subTest(file=name, word=word):
                    self.assertNotIn(word, src)

if __name__ == "__main__":
    unittest.main()
