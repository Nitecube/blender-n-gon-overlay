"""Per-mesh caches of N-Gon triangles (GPU batches) and counts.

Entries are keyed by the mesh ``session_uid`` and the edit-mode flag, and are
invalidated from the depsgraph update handler.
"""

import bmesh

from . import ngon_logic

_batches = {}
_counts = {}


def _key(mesh):
    return (mesh.session_uid, mesh.is_editmode)


def invalidate(mesh):
    uid = mesh.session_uid
    for store in (_batches, _counts):
        for key in [k for k in store if k[0] == uid]:
            del store[key]


def clear():
    _batches.clear()
    _counts.clear()


def get_batch(mesh, shader):
    """GPU batch of the mesh's N-Gon triangles, or ``None`` if it has none."""
    key = _key(mesh)
    if key in _batches:
        return _batches[key]

    from gpu_extras.batch import batch_for_shader

    if mesh.is_editmode:
        coords = ngon_logic.ngon_triangles_bmesh(bmesh.from_edit_mesh(mesh))
    else:
        coords = ngon_logic.ngon_triangles_mesh(mesh)

    batch = batch_for_shader(shader, 'TRIS', {"pos": coords}) if len(coords) else None
    _batches[key] = batch
    return batch


def get_count(mesh):
    key = _key(mesh)
    count = _counts.get(key)
    if count is None:
        if mesh.is_editmode:
            count = ngon_logic.count_ngons_bmesh(bmesh.from_edit_mesh(mesh))
        else:
            count = ngon_logic.count_ngons_mesh(mesh)
        _counts[key] = count
    return count
