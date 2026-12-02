"""Settings, the overlay popover section and the status bar count."""

import bpy

from . import cache, ngon_logic
from .utils import tag_redraw


class NGON_OVERLAY_Settings(bpy.types.PropertyGroup):
    # Stored per scene: SpaceView3D cannot hold custom properties, and there is
    # no stable identifier to persist per-viewport settings (see features.md).
    show_highlight: bpy.props.BoolProperty(
        name="Highlight nGons",
        description="Highlight faces with 5 or more vertices in the viewport",
        default=False,
        update=lambda self, context: tag_redraw(('VIEW_3D',)),
    )
    show_count: bpy.props.BoolProperty(
        name="nGon Count",
        description="Show the number of faces with 5 or more vertices in the status bar",
        default=False,
        update=lambda self, context: tag_redraw(('STATUSBAR',)),
    )


class VIEW3D_PT_overlay_ngon(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'HEADER'
    bl_parent_id = 'VIEW3D_PT_overlay'
    bl_label = "nGon"

    def draw(self, context):
        layout = self.layout
        layout.active = context.space_data.overlay.show_overlays
        settings = context.scene.ngon_overlay
        col = layout.column(align=True)
        col.prop(settings, "show_highlight")
        col.prop(settings, "show_count")


def draw_statusbar(self, context):
    scene = context.scene
    if scene is None or not scene.ngon_overlay.show_count:
        return
    objects = ngon_logic.count_target_objects(context.view_layer)
    text = ngon_logic.format_count([cache.get_count(o.data) for o in objects])
    self.layout.label(text=f"nGons: {text}", translate=False)


classes = (NGON_OVERLAY_Settings, VIEW3D_PT_overlay_ngon)


def register():
    bpy.types.Scene.ngon_overlay = bpy.props.PointerProperty(type=NGON_OVERLAY_Settings)
    bpy.types.STATUSBAR_HT_header.append(draw_statusbar)


def unregister():
    bpy.types.STATUSBAR_HT_header.remove(draw_statusbar)
    del bpy.types.Scene.ngon_overlay
