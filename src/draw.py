"""Viewport drawing of the N-Gon highlight."""

import bpy
import gpu

from . import cache, ngon_logic
from .preferences import get_preferences

# Pull the highlight slightly toward the viewer so that it does not z-fight
# with the mesh surface drawn by Blender. Subtracted in clip space (not scaled
# by w), so in perspective the offset stays proportional to the view distance
# instead of growing with its square.
_DEPTH_OFFSET = 2e-5

_shader = None
_handle = None


def _get_shader():
    global _shader
    if _shader is None:
        info = gpu.types.GPUShaderCreateInfo()
        info.push_constant('MAT4', "mvp")
        info.push_constant('VEC4', "color")
        info.push_constant('FLOAT', "depthOffset")
        info.vertex_in(0, 'VEC3', "pos")
        info.fragment_out(0, 'VEC4', "fragColor")
        info.vertex_source(
            "void main() {\n"
            "  gl_Position = mvp * vec4(pos, 1.0);\n"
            "  gl_Position.z -= depthOffset;\n"
            "}\n"
        )
        info.fragment_source("void main() { fragColor = color; }\n")
        _shader = gpu.shader.create_from_info(info)
    return _shader


def _is_xray(shading):
    if shading.type == 'WIREFRAME':
        return shading.show_xray_wireframe
    if shading.type == 'SOLID':
        return shading.show_xray
    return False


def _draw():
    context = bpy.context
    space = context.space_data
    settings = context.scene.ngon_overlay
    if not settings.show_highlight or not space.overlay.show_overlays:
        return

    objects = ngon_logic.visible_mesh_objects(context.view_layer, space)
    if not objects:
        return

    shader = _get_shader()
    view_proj = context.region_data.perspective_matrix
    prefs = get_preferences()

    gpu.state.blend_set('ALPHA')
    gpu.state.depth_mask_set(False)
    gpu.state.depth_test_set('ALWAYS' if _is_xray(space.shading) else 'LESS_EQUAL')

    shader.bind()
    shader.uniform_float("color", tuple(prefs.highlight_color))
    shader.uniform_float("depthOffset", _DEPTH_OFFSET)
    for obj in objects:
        batch = cache.get_batch(obj.data, shader)
        if batch is None:
            continue
        shader.uniform_float("mvp", view_proj @ obj.matrix_world)
        batch.draw(shader)

    gpu.state.depth_test_set('NONE')
    gpu.state.depth_mask_set(True)
    gpu.state.blend_set('NONE')


def register():
    global _handle
    _handle = bpy.types.SpaceView3D.draw_handler_add(_draw, (), 'WINDOW', 'POST_VIEW')


def unregister():
    global _handle, _shader
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
    _shader = None
