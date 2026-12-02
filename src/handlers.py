"""Cache invalidation from depsgraph / undo / file-load events."""

import bpy
from bpy.app.handlers import persistent

from . import cache
from .utils import tag_redraw


@persistent
def _on_depsgraph_update(scene, depsgraph):
    changed = False
    for update in depsgraph.updates:
        id_eval = update.id
        if isinstance(id_eval, bpy.types.Object):
            if id_eval.type != 'MESH':
                continue
            mesh = id_eval.original.data
        elif isinstance(id_eval, bpy.types.Mesh):
            mesh = id_eval.original
        else:
            # Selection changes come in as scene updates: refresh the count.
            changed = True
            continue

        # In edit mode, hide/reveal may not be flagged as a geometry update.
        if update.is_updated_geometry or mesh.is_editmode:
            cache.invalidate(mesh)
            changed = True

    if changed:
        tag_redraw(('STATUSBAR',))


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
