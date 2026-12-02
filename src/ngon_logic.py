"""Pure N-Gon detection and counting logic.

This module has no dependency on drawing, UI or add-on state so that it can be
unit-tested in background Blender (``blender -b``).
"""

import numpy as np
from mathutils.geometry import tessellate_polygon

# A face is an N-Gon when it has at least this many vertices.
NGON_MIN_VERTS = 5


def _is_ngon_mask(loop_totals):
    return loop_totals >= NGON_MIN_VERTS


def _polygon_loop_totals(mesh):
    totals = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_total", totals)
    return totals


def count_ngons_mesh(mesh):
    """Count N-Gon faces of a mesh in object mode (original data)."""
    if not mesh.polygons:
        return 0
    return int(np.count_nonzero(_is_ngon_mask(_polygon_loop_totals(mesh))))


def count_ngons_bmesh(bm):
    """Count N-Gon faces of a BMesh. Hidden faces are included."""
    return sum(1 for f in bm.faces if len(f.verts) >= NGON_MIN_VERTS)


def ngon_triangles_mesh(mesh):
    """Triangulated N-Gon faces of a mesh as an ``(N * 3, 3)`` float32 array
    of local-space vertex positions (3 rows per triangle)."""
    if not mesh.polygons:
        return np.empty((0, 3), dtype=np.float32)

    mesh.calc_loop_triangles()
    tri_count = len(mesh.loop_triangles)

    tri_polys = np.empty(tri_count, dtype=np.int32)
    mesh.loop_triangle_polygons.foreach_get("value", tri_polys)

    mask = _is_ngon_mask(_polygon_loop_totals(mesh))[tri_polys]
    if not mask.any():
        return np.empty((0, 3), dtype=np.float32)

    tri_verts = np.empty(tri_count * 3, dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", tri_verts)
    tri_verts = tri_verts.reshape(-1, 3)[mask].ravel()

    co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)[tri_verts]


def ngon_triangles_bmesh(bm):
    """Triangulated N-Gon faces of a BMesh, same layout as
    :func:`ngon_triangles_mesh`. Hidden faces are excluded."""
    # Only N-Gon faces are tessellated, instead of building Python tuples for
    # every loop triangle of the mesh.
    coords = []
    extend = coords.extend
    for face in bm.faces:
        verts = face.verts
        if len(verts) < NGON_MIN_VERTS or face.hide:
            continue
        cos = [v.co for v in verts]
        for tri in tessellate_polygon((cos,)):
            extend(cos[i][:] for i in tri)
    if not coords:
        return np.empty((0, 3), dtype=np.float32)
    return np.asarray(coords, dtype=np.float32)


def visible_mesh_objects(view_layer, viewport=None):
    """Mesh objects visible in the view layer. With ``viewport`` (a
    ``SpaceView3D``), local view is taken into account as well."""
    return [
        o for o in view_layer.objects
        if o.type == 'MESH' and o.visible_get(view_layer=view_layer, viewport=viewport)
    ]


def count_target_objects(view_layer):
    """Objects whose N-Gons are counted as the "selected" part of the count,
    following Blender's statistics rules.

    - If any mesh is in edit mode: the meshes being edited.
    - Otherwise: the selected mesh objects. Linked duplicates are listed once
      per object (so they are counted once per object).
    """
    meshes = [o for o in view_layer.objects if o.type == 'MESH']
    editing = [o for o in meshes if o.mode == 'EDIT']
    if editing:
        return editing
    return [o for o in meshes if o.select_get(view_layer=view_layer)]


def format_count(target_counts, total):
    """Text for the count display: ``"<targets> / <total>"``.

    With no target objects (nothing selected in object mode) only the total is
    shown.
    """
    if not target_counts:
        return str(total)
    return f"{sum(target_counts)} / {total}"
