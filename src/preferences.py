import bpy

from .utils import tag_redraw


def get_preferences():
    return bpy.context.preferences.addons[__package__].preferences


def _redraw(self, context):
    tag_redraw()


class NGON_OVERLAY_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    highlight_color: bpy.props.FloatVectorProperty(
        name="Highlight Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 0.85, 0.0, 0.4),
        update=_redraw,
    )
    count_position: bpy.props.EnumProperty(
        name="N-Gon Count Position",
        description="Corner of the viewport where the N-Gon count is shown",
        items=(
            ('TOP_LEFT', "Top Left", ""),
            ('BOTTOM_LEFT', "Bottom Left", ""),
        ),
        default='TOP_LEFT',
        update=_redraw,
    )
    count_offset: bpy.props.IntVectorProperty(
        name="N-Gon Count Offset",
        description="Offset of the N-Gon count from the corner, in pixels "
                    "(X: to the right, Y: vertically away from the corner)",
        size=2,
        # Y=40 places the count below the default viewport text info.
        default=(0, 40),
        update=_redraw,
    )

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "highlight_color")
        layout.prop(self, "count_position")
        layout.prop(self, "count_offset")


classes = (NGON_OVERLAY_Preferences,)
