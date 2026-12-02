"""Per-mesh caches of N-Gon triangles (GPU batches) and counts.

Entries are keyed by the mesh ``session_uid`` and the edit-mode flag, and are
invalidated from the depsgraph update handler.
"""

import bmesh

from . import ngon_logic

_batches = {}
_counts = {}
# Per-viewport count text, valid while the generation is unchanged.
_count_texts = {}
_generation = 0


def _key(mesh):
    return (mesh.session_uid, mesh.is_editmode)


def bump():
    """Mark derived per-viewport values (count texts) as stale."""
    global _generation
    _generation += 1


def invalidate(mesh):
    bump()
    uid = mesh.session_uid
    for store in (_batches, _counts):
        for key in [k for k in store if k[0] == uid]:
            del store[key]


def clear():
    bump()
    _batches.clear()
    _counts.clear()
    _count_texts.clear()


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


def get_count_text(view_layer, space):
    """Count text for a viewport, recomputed only after a depsgraph update."""
    # View layer switches do not trigger a depsgraph update: key on it too.
    key = (space.as_pointer(), space.local_view is not None, view_layer.as_pointer())
    cached = _count_texts.get(key)
    if cached is not None and cached[0] == _generation:
        return cached[1]

    targets = ngon_logic.count_target_objects(view_layer)
    visible = ngon_logic.visible_mesh_objects(view_layer, space)
    text = ngon_logic.format_count(
        [get_count(o.data) for o in targets],
        sum(get_count(o.data) for o in visible),
    )
    _count_texts[key] = (_generation, text)
    return text
