import unittest

import bmesh
import bpy

import ngon_logic


def _make_mesh(name, polygons):
    """Create a mesh with one disjoint polygon per entry of vertex counts."""
    import math

    verts, faces = [], []
    for i, n in enumerate(polygons):
        start = len(verts)
        for k in range(n):
            a = 2.0 * math.pi * k / n
            verts.append((math.cos(a) + i * 3.0, math.sin(a), 0.0))
        faces.append(list(range(start, start + n)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return mesh


def _make_object(name, mesh):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


class _CleanSceneCase(unittest.TestCase):
    def setUp(self):
        if bpy.context.object and bpy.context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj)
        for mesh in list(bpy.data.meshes):
            bpy.data.meshes.remove(mesh)

    def tearDown(self):
        if bpy.context.object and bpy.context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')


class TestMesh(_CleanSceneCase):
    def test_count_only_faces_with_5_or_more_verts(self):
        mesh = _make_mesh("m", [3, 4, 5, 6, 8])
        self.assertEqual(ngon_logic.count_ngons_mesh(mesh), 3)

    def test_count_empty_mesh(self):
        self.assertEqual(ngon_logic.count_ngons_mesh(bpy.data.meshes.new("e")), 0)

    def test_triangles_cover_only_ngons(self):
        # 5-gon -> 3 tris, 6-gon -> 4 tris; tri and quad are excluded.
        mesh = _make_mesh("m", [3, 4, 5, 6])
        coords = ngon_logic.ngon_triangles_mesh(mesh)
        self.assertEqual(coords.shape, ((3 + 4) * 3, 3))
        # Every triangle vertex lies on the 5-gon (x≈6) or 6-gon (x≈9) ring.
        self.assertTrue(((coords[:, 0] > 4.5)).all())

    def test_triangles_none(self):
        mesh = _make_mesh("m", [3, 4])
        self.assertEqual(ngon_logic.ngon_triangles_mesh(mesh).shape, (0, 3))


class TestBMesh(_CleanSceneCase):
    def _edit_bmesh(self, polygons, hide_face_index=None):
        obj = _make_object("o", _make_mesh("m", polygons))
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        bm = bmesh.from_edit_mesh(obj.data)
        if hide_face_index is not None:
            bm.faces.ensure_lookup_table()
            bm.faces[hide_face_index].hide_set(True)
        return bm

    def test_count(self):
        bm = self._edit_bmesh([3, 4, 5, 7])
        self.assertEqual(ngon_logic.count_ngons_bmesh(bm), 2)

    def test_hidden_faces_are_counted(self):
        bm = self._edit_bmesh([5, 6], hide_face_index=0)
        self.assertEqual(ngon_logic.count_ngons_bmesh(bm), 2)

    def test_hidden_faces_are_not_triangulated(self):
        bm = self._edit_bmesh([5, 6], hide_face_index=0)
        coords = ngon_logic.ngon_triangles_bmesh(bm)
        self.assertEqual(coords.shape, (4 * 3, 3))

    def test_concave_ngon_is_triangulated_without_overlap(self):
        # L-shaped hexagon (area 3). A naive fan would cover a wrong area.
        mesh = bpy.data.meshes.new("l")
        mesh.from_pydata(
            [(0, 0, 0), (2, 0, 0), (2, 1, 0), (1, 1, 0), (1, 2, 0), (0, 2, 0)],
            [], [[0, 1, 2, 3, 4, 5]],
        )
        obj = _make_object("o", mesh)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        coords = ngon_logic.ngon_triangles_bmesh(bmesh.from_edit_mesh(mesh))
        self.assertEqual(coords.shape, (4 * 3, 3))
        tris = coords.reshape(-1, 3, 3)
        area = sum(
            abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
            for a, b, c in tris
        )
        self.assertAlmostEqual(area, 3.0, places=5)

    def test_triangles_exclude_tris_and_quads(self):
        bm = self._edit_bmesh([3, 4, 5])
        self.assertEqual(ngon_logic.ngon_triangles_bmesh(bm).shape, (3 * 3, 3))


class TestCountTargets(_CleanSceneCase):
    def test_object_mode_counts_selected_meshes(self):
        a = _make_object("a", _make_mesh("ma", [5]))
        b = _make_object("b", _make_mesh("mb", [5]))
        a.select_set(True)
        b.select_set(False)
        targets = ngon_logic.count_target_objects(bpy.context.view_layer)
        self.assertEqual(targets, [a])

    def test_linked_duplicates_are_listed_per_object(self):
        mesh = _make_mesh("shared", [5, 6])
        a = _make_object("a", mesh)
        b = _make_object("b", mesh)
        a.select_set(True)
        b.select_set(True)
        targets = ngon_logic.count_target_objects(bpy.context.view_layer)
        self.assertEqual(sorted(o.name for o in targets), ["a", "b"])
        self.assertEqual(sum(ngon_logic.count_ngons_mesh(o.data) for o in targets), 4)

    def test_edit_mode_counts_only_edited_meshes(self):
        a = _make_object("a", _make_mesh("ma", [5]))
        b = _make_object("b", _make_mesh("mb", [5]))
        b.select_set(True)
        a.select_set(True)
        bpy.context.view_layer.objects.active = a
        b.select_set(False)
        bpy.ops.object.mode_set(mode='EDIT')
        targets = ngon_logic.count_target_objects(bpy.context.view_layer)
        self.assertEqual(targets, [a])


class TestFormatCount(unittest.TestCase):
    def test_no_targets_shows_total_only(self):
        self.assertEqual(ngon_logic.format_count([], 120), "120")

    def test_targets_and_total(self):
        self.assertEqual(ngon_logic.format_count([2, 1], 120), "3 / 120")

    def test_targets_without_ngons(self):
        self.assertEqual(ngon_logic.format_count([0], 5), "0 / 5")


class TestVisibleObjects(_CleanSceneCase):
    def test_hidden_and_non_mesh_objects_are_excluded(self):
        a = _make_object("a", _make_mesh("ma", [5]))
        b = _make_object("b", _make_mesh("mb", [5]))
        b.hide_set(True)
        empty = bpy.data.objects.new("empty", None)
        bpy.context.scene.collection.objects.link(empty)
        self.assertEqual(ngon_logic.visible_mesh_objects(bpy.context.view_layer), [a])

    def test_count_text_example(self):
        # Selected: a (1 N-Gon). Visible: a, b (1 + 2 N-Gons).
        a = _make_object("a", _make_mesh("ma", [5, 4]))
        b = _make_object("b", _make_mesh("mb", [6, 7]))
        a.select_set(True)
        b.select_set(False)
        vl = bpy.context.view_layer
        targets = ngon_logic.count_target_objects(vl)
        visible = ngon_logic.visible_mesh_objects(vl)
        text = ngon_logic.format_count(
            [ngon_logic.count_ngons_mesh(o.data) for o in targets],
            sum(ngon_logic.count_ngons_mesh(o.data) for o in visible),
        )
        self.assertEqual(text, "1 / 3")

    def test_nothing_selected_shows_total_only(self):
        a = _make_object("a", _make_mesh("ma", [5]))
        a.select_set(False)
        vl = bpy.context.view_layer
        targets = ngon_logic.count_target_objects(vl)
        visible = ngon_logic.visible_mesh_objects(vl)
        text = ngon_logic.format_count(
            [ngon_logic.count_ngons_mesh(o.data) for o in targets],
            sum(ngon_logic.count_ngons_mesh(o.data) for o in visible),
        )
        self.assertEqual(text, "1")


if __name__ == "__main__":
    unittest.main()
