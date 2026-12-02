"""Cache invalidation from depsgraph / undo / file-load events."""

import bpy
from bpy.app.handlers import persistent

from . import cache


@persistent
def _on_depsgraph_update(scene, depsgraph):
    # Selection / visibility changes affect the count: always refresh it.
    cache.bump()
    for update in depsgraph.updates:
        id_eval = update.id
        if isinstance(id_eval, bpy.types.Mesh):
            # The original mesh may have changed. Selection-only updates (also
            # in edit mode) are not flagged as geometry and keep the cache;
            # hide / reveal in edit mode are flagged as geometry.
            if update.is_updated_geometry:
                cache.invalidate(id_eval.original)
        elif isinstance(id_eval, bpy.types.Object):
            # Object-only updates normally come from evaluated-mesh changes
            # (armature deform while posing, modifier changes...), which are
            # not used for N-Gons. Sculpt mode is the exception: it writes the
            # original mesh positions but only tags the object.
            obj = id_eval.original
            if obj.type == 'MESH' and obj.mode == 'SCULPT':
                cache.invalidate(obj.data)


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
