"""Cache invalidation from depsgraph / undo / file-load events."""

import bpy
from bpy.app.handlers import persistent

from . import cache


@persistent
def _on_depsgraph_update(scene, depsgraph):
    # Selection / visibility changes affect the count: always refresh it.
    cache.bump()
    for update in depsgraph.updates:
        # Only Mesh ID updates mean the original mesh may have changed. Object
        # geometry updates (armature deform while posing, modifier changes...)
        # only affect the evaluated mesh, which is not used for N-Gons.
        id_eval = update.id
        if not isinstance(id_eval, bpy.types.Mesh):
            continue
        mesh = id_eval.original

        # In edit mode, hide/reveal may not be flagged as a geometry update.
        if update.is_updated_geometry or mesh.is_editmode:
            cache.invalidate(mesh)


@persistent
def _on_reset(*_args):
    cache.clear()


_handlers = (
    (bpy.app.handlers.depsgraph_update_post, _on_depsgraph_update),
    (bpy.app.handlers.undo_post, _on_reset),
    (bpy.app.handlers.redo_post, _on_reset),
    (bpy.app.handlers.load_post, _on_reset),
)


def register():
    for handler_list, func in _handlers:
        handler_list.append(func)


def unregister():
    for handler_list, func in _handlers:
        if func in handler_list:
            handler_list.remove(func)
    cache.clear()
