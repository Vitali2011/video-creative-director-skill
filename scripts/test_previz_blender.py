#!/usr/bin/env python3
"""previz.blender_main in a fake Blender: the build's side of the blocks — it draws the one list of primitives as boxes,
keys at the exact second, holds before a cut, hides the other places at the cuts, passes a hidden place with its rays
and writes each person's box on screen. The CI runner has no Blender; the real one was run by hand.

The fake: A stand-in for Blender's Python modules (bpy, mathutils, bpy_extras) — enough of them for previz.blender_main to run
on a runner without Blender and to record what it asks Blender for: the objects it draws, the keys it inserts (frame,
value, the interpolation the preference gave them), the markers, the hide keys, the ray casts. Rotation is not
modelled (matrix_world is translation and scale); a ray cast hits every object on its way, hidden or not — the worst
Blender, so the build's own guard is what the test sees."""
import contextlib
import copy
import io
import json
import math
import os
import sys
import tempfile
import types
import unittest
from unittest import mock


class Vector:
    def __init__(self, v=(0.0, 0.0, 0.0)):
        self.v = [float(x) for x in v]

    x = property(lambda s: s.v[0], lambda s, a: s.v.__setitem__(0, a))
    y = property(lambda s: s.v[1], lambda s, a: s.v.__setitem__(1, a))
    z = property(lambda s: s.v[2], lambda s, a: s.v.__setitem__(2, a))

    def __iter__(self):
        return iter(self.v)

    def __getitem__(self, i):
        return self.v[i]

    def __len__(self):
        return 3

    def __add__(self, o):
        return Vector(a + b for a, b in zip(self.v, o))

    def __sub__(self, o):
        return Vector(a - b for a, b in zip(self.v, o))

    def __mul__(self, k):
        return Vector(a * k for a in self.v)

    __rmul__ = __mul__

    def dot(self, o):
        return sum(a * b for a, b in zip(self.v, o))

    @property
    def length(self):
        return math.sqrt(self.dot(self))

    def normalized(self):
        n = self.length or 1.0
        return Vector(a / n for a in self.v)


class Matrix:
    def __init__(self, t=(0, 0, 0), s=(1, 1, 1)):
        self.t, self.s = Vector(t), Vector(s)

    @property
    def translation(self):
        return Vector(self.t)

    def __matmul__(self, o):
        if isinstance(o, Matrix):
            return Matrix(Vector(a * b for a, b in zip(self.s, o.t)) + self.t, [a * b for a, b in zip(self.s, o.s)])
        return Vector(a * b for a, b in zip(self.s, o)) + self.t

    def inverted(self):
        inv = [1 / a for a in self.s]
        return Matrix(Vector(-a * b for a, b in zip(inv, self.t)), inv)

    def to_3x3(self):
        return Matrix((0, 0, 0), self.s)

    @staticmethod
    def Rotation(*a):
        return Matrix()

    @staticmethod
    def Translation(*a):
        return Matrix()


class Stub:
    """Anything: attributes stick, unknown ones are stubs, calls return stubs."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        s = Stub()
        self.__dict__[name] = s
        return s

    def __call__(self, *a, **kw):
        return Stub()


class Obj:
    def __init__(self, world, name, half=(0, 0, 0), data=None, loc=(0, 0, 0)):
        self.world, self.name, self.half, self.data = world, name, half, data if data is not None else Stub()
        self.location, self.rotation_euler, self.scale = list(loc), [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]
        self.color, self.parent, self.hide_render, self.hide_viewport = (1, 1, 1, 1), None, False, False
        self.constraints = Stub(new=lambda kind: Stub(kind=kind))
        self.modifiers = Stub(new=lambda name, kind: world.modifiers.append((self.name, kind)) or Stub())
        world.objects.append(self)

    @property
    def children(self):
        return tuple(o for o in self.world.objects if o.parent is self)

    @property
    def children_recursive(self):
        out = []
        for c in self.children:
            out += [c] + list(c.children_recursive)
        return out

    @property
    def matrix_world(self):
        local = Matrix(self.location, self.scale)
        return self.parent.matrix_world @ local if self.parent is not None else local

    @property
    def bound_box(self):
        h = self.half
        return [(sx * h[0], sy * h[1], sz * h[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]

    def keyframe_insert(self, path, frame):
        value = getattr(self, path)
        value = tuple(value) if isinstance(value, (list, tuple, Vector)) else value
        self.world.keys.append({"obj": self.name, "path": path, "frame": frame, "value": value,
                                "interp": self.world.prefs.keyframe_new_interpolation_type})
        return True

    def __setattr__(self, name, value):
        if name in ("location", "rotation_euler", "scale") and not isinstance(value, list):
            value = list(value)
        object.__setattr__(self, name, value)


class World:
    """One fake Blender session: what the build drew and keyed."""

    def __init__(self):
        self.objects, self.keys, self.markers, self.modifiers, self.casts, self.adds = [], [], [], [], [], []
        self.prefs = Stub(keyframe_new_interpolation_type="LINEAR")
        self.scene, self.targets = Stub(objects=self.objects), set()
        self.scene.collection = Stub(objects=Stub(link=lambda o: None))
        self.scene.frame_set = self.frame_set
        self.scene.ray_cast = self.ray_cast
        self.context = Stub(scene=self.scene, preferences=Stub(edit=self.prefs), object=None,
                            view_layer=Stub(update=lambda: None), evaluated_depsgraph_get=lambda: Stub())

    def obj(self, name):
        return next(o for o in self.objects if o.name == name)

    def add(self, kind, half, location=(0, 0, 0), **kw):
        o = Obj(self, kind, half, loc=location)
        self.adds.append(kind)
        self.context.object = o
        return o

    def frame_set(self, f, subframe=0.0):
        f = f + subframe
        by = {}
        for k in self.keys:
            by.setdefault((k["obj"], k["path"]), []).append(k)
        for (name, path), ks in by.items():
            ks = sorted(ks, key=lambda k: k["frame"])
            v = ks[0]["value"]
            for a, b in zip(ks, ks[1:]):
                if a["frame"] <= f < b["frame"]:
                    if a["interp"] == "CONSTANT" or isinstance(a["value"], bool):
                        v = a["value"]
                    else:
                        u = (f - a["frame"]) / (b["frame"] - a["frame"])
                        v = tuple(x + (y - x) * u for x, y in zip(a["value"], b["value"]))
                    break
            else:
                if f >= ks[-1]["frame"]:
                    v = ks[-1]["value"]
            for o in self.objects:
                if o.name == name:
                    setattr(o, path, list(v) if isinstance(v, tuple) else v)

    def ray_cast(self, dg, origin, direction, distance=1e9):
        """The nearest object whose centre lies on the ray within `distance`, hidden or not."""
        self.casts.append((tuple(origin), distance))
        best = None
        for o in self.objects:
            if o.name in self.targets:
                along = (o.matrix_world.translation - Vector(origin)).dot(Vector(direction))
                if 0 < along < distance and (best is None or along < best[0]):
                    best = (along, o)
        if best is None:
            return (False, None, None, None, None, None)
        return (True, Vector(origin) + Vector(direction) * best[0], Vector((0, 0, 1)), 0, best[1], None)


def modules(world):
    bpy = types.ModuleType("bpy")
    w = world
    bpy.context = w.context
    bpy.ops = Stub(
        wm=Stub(read_factory_settings=lambda **kw: None, save_as_mainfile=lambda **kw: None),
        render=Stub(render=lambda **kw: None),
        mesh=Stub(primitive_cube_add=lambda size=1, location=(0, 0, 0), rotation=(0, 0, 0):
                  w.add("cube", (0.5 * size,) * 3, location),
                  primitive_uv_sphere_add=lambda radius=1, location=(0, 0, 0), **kw: w.add("sphere", (radius,) * 3, location),
                  primitive_cylinder_add=lambda radius=1, depth=2, location=(0, 0, 0), **kw:
                  w.add("cylinder", (radius, radius, depth / 2), location),
                  primitive_cone_add=lambda radius1=1, depth=2, location=(0, 0, 0), **kw:
                  w.add("cone", (radius1, radius1, depth / 2), location),
                  primitive_torus_add=lambda major_radius=1, minor_radius=0.25, location=(0, 0, 0), **kw:
                  w.add("torus", (major_radius,) * 3, location)))
    bpy.data = Stub(worlds=Stub(new=lambda name: Stub(name=name)), cameras=Stub(new=lambda name: Stub(name=name)),
                    objects=Stub(new=lambda name, data: Obj(w, name, data=data)))
    w.scene.timeline_markers = MarkerList(w)
    mu = types.ModuleType("mathutils")
    mu.Vector, mu.Matrix = Vector, Matrix
    bx = types.ModuleType("bpy_extras")
    ou = types.ModuleType("bpy_extras.object_utils")

    def world_to_camera_view(scene, cam, p):
        d = Vector(p) - cam.matrix_world.translation
        depth = d.y if abs(d.y) > 1e-6 else 1e-6
        return Vector((0.5 + d.x / abs(depth), 0.5 + d.z / abs(depth), depth))

    ou.world_to_camera_view = world_to_camera_view
    bx.object_utils = ou
    return {"bpy": bpy, "mathutils": mu, "bpy_extras": bx, "bpy_extras.object_utils": ou}


class MarkerList(list):
    def __init__(self, world):
        super().__init__()
        self.world = world

    def new(self, name, frame):
        m = Stub(name=name, frame=frame, camera=None)
        self.append(m)
        self.world.markers.append(m)
        return m


@contextlib.contextmanager
def blender():
    """with blender() as world: previz.blender_main(...) — the session's record in `world`."""
    w = World()
    with mock.patch.dict(sys.modules, modules(w)):
        yield w


# ---------------------------------------------------------------- the tests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import previz  # noqa: E402
import previz_place  # noqa: E402

SHOTS = [{"t": a, "end": b, "size": "medium shot", "angle": "eye level", "move": "locked-off camera", "event": "x",
          "cam": [0, -5, 1.5], "aim": [0, 0, 1.2], "lens": 28} for a, b in ((0, 2), (2, 4.6), (4.6, 6), (6, 8))]


def loaded(scene):
    """A scene dict through previz.load (its defaults), as the build reads it."""
    d = tempfile.mkdtemp()
    path = os.path.join(d, "scene.json")
    json.dump(scene, open(path, "w"))
    return previz.load(path)


def build(scene, targets=()):
    """previz.blender_main on the scene in the fake Blender → (world, report.json)."""
    d = tempfile.mkdtemp()
    path = os.path.join(d, "scene.json")
    full = {"seconds": 8, "shots": copy.deepcopy(SHOTS), "objects": [], "people": [], **scene}
    json.dump(full, open(path, "w"))
    with blender() as world, contextlib.redirect_stdout(io.StringIO()):
        world.targets = set(targets)
        previz.blender_main(path, d)
    return world, json.load(open(os.path.join(d, "report.json")))


def keyed(world, obj, path):
    return sorted(((k["frame"], k["value"], k["interp"]) for k in world.keys if k["obj"] == obj and k["path"] == path),
                  key=lambda k: k[0])


HALL = {"name": "hall", "at": [-2, -1], "size": [4, 6], "floor": 0, "height": 2.6,
        "sides": {"s": "open", "n": [{"kind": "door", "offset": 1.5, "width": 0.9, "height": 2.1}]}}


class BlenderDrawsTheList(unittest.TestCase):
    """Result 1: the Blender build draws the one list of primitives, boxes only."""

    def test_the_blender_build_draws_every_primitive_of_the_list(self):
        real = previz_place.expand

        def plus_one(spec):
            pl = real(spec)
            pl.prims.append(previz_place.prim("probe.box", "floor", (5, 5, 0), (6, 6, 0.1), None, "grey", "probe"))
            return pl
        with mock.patch.object(previz_place, "expand", plus_one):
            world, _ = build({"rooms": [HALL]})
        names = {o.name for o in world.objects}
        self.assertIn("probe.box", names)
        for p in real(loaded({"rooms": [HALL], "seconds": 8, "shots": SHOTS})).prims:
            self.assertIn(p["name"], names)

    def test_the_place_is_boxes_and_no_boolean(self):
        world, _ = build({"rooms": [HALL]})
        self.assertEqual(world.modifiers, [])
        arch = [p for p in previz_place.expand(loaded({"rooms": [HALL], "seconds": 8, "shots": SHOTS})).prims
                if p["obj"] is None]
        drawn = {o.name: o for o in world.objects}
        for p in arch:
            o = drawn[p["name"]]
            self.assertEqual([round(v, 6) for v in o.scale], [round(v, 6) for v in p["size"]], p["name"])
            self.assertEqual([round(v, 6) for v in o.location], [round(v, 6) for v in p["at"]], p["name"])
            self.assertEqual(o.half, (0.5, 0.5, 0.5), p["name"])          # a unit cube scaled to the box


class BlenderKeys(unittest.TestCase):
    """Result 7: keys at their exact time, markers on whole frames, a jump only at a cut."""

    CAR = {"name": "car", "shape": "car", "color": "maroon", "at": [0, 0, 0],
           "keys": [{"t": 0, "at": [0, 0, 0]}, {"t": 2.0, "at": [0, 5, 0]}, {"t": 4.58, "at": [0, 5, 0]},
                    {"t": 4.6, "at": [9, 30, 0], "cut": True}]}

    def test_a_key_goes_on_its_exact_time_and_a_marker_on_a_whole_frame(self):
        shots = copy.deepcopy(SHOTS)
        shots[1]["cam_end"] = [0, -4, 1.5]                        # a push-in from 2 s to 4.6 s
        world, _ = build({"objects": [self.CAR], "shots": shots})
        frames = [f for f, _, _ in keyed(world, "car", "location")]
        self.assertIn(4.58 * 24 + 1, frames)                      # 110.92: the subframe kept
        self.assertIn(2.0 * 24 + 1, frames)
        self.assertEqual([round(f, 6) for f, _, _ in keyed(world, "shot2", "location")], [49, 111.4])
        self.assertEqual([m.frame for m in world.markers], [1, 49, 111, 145])   # round(t * 24) + 1, whole
        self.assertTrue(all(isinstance(m.frame, int) for m in world.markers))

    def test_the_key_before_a_cut_holds_and_the_cut_sits_on_the_marker(self):
        world, _ = build({"objects": [self.CAR]})
        ks = keyed(world, "car", "location")
        self.assertEqual(ks[-1][:2], (111, (9.0, 30.0, 0.0)))     # the cut key on shot 3's marker
        self.assertEqual(ks[-2][2], "CONSTANT")                   # the key before it holds: the car jumps at the cut
        self.assertEqual({i for f, v, i in ks[:-2]}, {"LINEAR"})
        world.frame_set(110)
        self.assertEqual(world.obj("car").location, [0, 5, 0])
        world.frame_set(111)
        self.assertEqual(world.obj("car").location, [9, 30, 0])


class BlenderPlaces(unittest.TestCase):
    """Result 5: a place shows on its own shots' seconds; the report's rays pass a hidden place."""

    def scene(self):
        shots = copy.deepcopy(SHOTS)
        for s, place in zip(shots, ("hall", "yard", "hall", "yard")):
            s["place"] = place
        return {"shots": shots, "rooms": [dict(HALL, place="hall")],
                "objects": [{"name": "screen", "shape": "box", "size": [3, 0.1, 3], "at": [0, -2.5, 1.5],
                             "place": "yard", "color": "grey"}],
                "people": [{"name": "Ann", "color": "teal", "at": [0, 0, 0], "facing": 180}]}

    def test_the_other_places_hide_at_every_cut_from_render_and_viewport(self):
        world, _ = build(self.scene())
        for path in ("hide_render", "hide_viewport"):
            for obj in ("screen", "screen_mesh"):
                self.assertEqual([(f, v) for f, v, _ in keyed(world, obj, path)],
                                 [(1, True), (49, False), (111, True), (145, False)], (obj, path))
            self.assertEqual([(f, v) for f, v, _ in keyed(world, "hall.wall_e.0", path)],
                             [(1, False), (49, True), (111, False), (145, True)], path)

    def test_a_ray_of_the_report_passes_an_object_hidden_on_its_frame(self):
        _, rep = build(self.scene(), targets={"screen_mesh"})
        seen = {r["shot"]: {s["heads"]["Ann"]["seen"] for s in r["samples"]} for r in rep["shots"]}
        self.assertEqual(seen, {1: {True}, 2: {False}, 3: {True}, 4: {False}})


class BlenderReport(unittest.TestCase):
    """Result 9: report.json carries each person's box on screen, every sample."""

    def test_each_person_has_a_screen_box_per_sample(self):
        _, rep = build({"people": [{"name": "Ann", "color": "teal", "at": [-1, 0, 0]},
                                   {"name": "Bob", "color": "orange", "at": [1, 0, 0]}]})
        for row in rep["shots"]:
            for smp in row["samples"]:
                self.assertEqual(set(smp["bodies"]), {"Ann", "Bob"})
                for box in smp["bodies"].values():
                    self.assertEqual(len(box), 4)
                    self.assertLess(box[0], box[2])
                    self.assertLess(box[1], box[3])
                self.assertLess(smp["bodies"]["Ann"][2], smp["bodies"]["Bob"][0])   # Ann left of Bob, apart


class BlenderLegacyAndSupports(unittest.TestCase):
    """Result 10: a scene of raw objects still builds; Result 6: z from the support reaches Blender."""

    def test_a_legacy_scene_builds(self):
        world, rep = build({"objects": [{"name": "car", "shape": "car", "color": "maroon", "at": [0, 0, 0]},
                                        {"name": "truck", "shape": "box", "size": [1.8, 4.6, 1.6], "at": [1.7, -20, 0.8],
                                         "color": "blue", "role": "a truck"}],
                            "people": [{"name": "Ted", "color": "orange", "pose": "sit", "parent": "car",
                                        "at": "car.seat_l"}]})
        self.assertEqual(world.obj("truck").location, [1.7, -20, 0.8])
        self.assertEqual(world.obj("Ted").parent.name, "car")
        self.assertEqual(world.obj("Ted").location, [-0.37, 0.0, 0.49])
        self.assertEqual(len(rep["shots"]), 4)

    def test_the_people_and_things_stand_where_their_support_puts_them(self):
        world, _ = build({"rooms": [HALL], "stairs": [{"name": "stairs", "from": "hall", "at": [-1.4, 0.5], "dir": "n",
                                                        "width": 0.9, "to": "up"}],
                          "landings": [{"name": "up", "at": [-1.9, 2.39], "size": [1, 0.9], "level": 1.33}],
                          "objects": [{"name": "car", "shape": "car", "color": "maroon", "at": [0, -20, 0]},
                                      {"name": "box", "shape": "box", "size": [0.4, 0.4, 0.4], "at": [1, 1],
                                       "on": "hall", "color": "wood"}],
                          "people": [{"name": "Ann", "color": "teal", "on": "stairs:3", "at": [-1.4, 1.1]},
                                     {"name": "Bob", "color": "orange", "pose": "sit", "on": "car.seat_r"}]})
        self.assertAlmostEqual(world.obj("Ann").location[2], 3 * 1.33 / 7)
        self.assertEqual(world.obj("Bob").parent.name, "car")
        self.assertEqual(world.obj("Bob").location, [0.37, 0.0, 0.49])
        self.assertAlmostEqual(world.obj("box").location[2], 0.2)


if __name__ == "__main__":
    unittest.main()
