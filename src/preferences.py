import bpy

from .utils import tag_redraw


def get_preferences():
    return bpy.context.preferences.addons[__package__].preferences


class NGON_OVERLAY_Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    highlight_color: bpy.props.FloatVectorProperty(
        name="Highlight Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 0.85, 0.0, 0.4),
        update=lambda self, context: tag_redraw(),
    )

    def draw(self, context):
        self.layout.prop(self, "highlight_color")


classes = (NGON_OVERLAY_Preferences,)
