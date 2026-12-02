"""Settings and the overlay popover section."""

import bpy

from .utils import tag_redraw


class NGON_OVERLAY_Settings(bpy.types.PropertyGroup):
    # Stored per scene: SpaceView3D cannot hold custom properties, and there is
    # no stable identifier to persist per-viewport settings (see features.md).
    show_highlight: bpy.props.BoolProperty(
        name="Highlight N-Gons",
        description="Highlight N-Gons in the viewport overlay",
        default=False,
        update=lambda self, context: tag_redraw(('VIEW_3D',)),
    )
    show_count: bpy.props.BoolProperty(
        name="N-Gon Count",
        description="Show the number of N-Gons in the viewport",
        default=False,
        update=lambda self, context: tag_redraw(('VIEW_3D',)),
    )


class VIEW3D_PT_overlay_ngon(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'HEADER'
    bl_parent_id = 'VIEW3D_PT_overlay'
    bl_label = "N-Gon"

    def draw(self, context):
        layout = self.layout
        layout.active = context.space_data.overlay.show_overlays
        settings = context.scene.ngon_overlay
        col = layout.column(align=True)
        col.prop(settings, "show_highlight")
        col.prop(settings, "show_count")


classes = (NGON_OVERLAY_Settings, VIEW3D_PT_overlay_ngon)


def register():
    bpy.types.Scene.ngon_overlay = bpy.props.PointerProperty(type=NGON_OVERLAY_Settings)


def unregister():
    del bpy.types.Scene.ngon_overlay
