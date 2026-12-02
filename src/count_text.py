"""Viewport text drawing of the N-Gon count (like the Statistics overlay)."""

import blf
import bpy

from . import cache
from .preferences import get_preferences

_FONT_ID = 0
_FONT_SIZE = 11  # Matches Blender's viewport info text at UI scale 1.0.
_MARGIN = 10

_handle = None


def _visible_rect(area, region):
    """Part of ``region`` not covered by overlapping toolbars / headers, as
    ``(xmin, ymin, xmax, ymax)`` in region-local pixels."""
    xmin, ymin = 0, 0
    xmax, ymax = region.width, region.height
    for other in area.regions:
        if other == region or other.width <= 1 or other.height <= 1:
            continue
        # Only regions lying on top of this one (region overlap).
        if (other.x >= region.x + region.width or other.x + other.width <= region.x
                or other.y >= region.y + region.height or other.y + other.height <= region.y):
            continue
        if other.alignment == 'LEFT':
            xmin = max(xmin, other.x + other.width - region.x)
        elif other.alignment == 'TOP':
            ymax = min(ymax, other.y - region.y)
        elif other.alignment == 'BOTTOM':
            ymin = max(ymin, other.y + other.height - region.y)
    return xmin, ymin, xmax, ymax


def _draw():
    context = bpy.context
    space = context.space_data
    if not context.scene.ngon_overlay.show_count or not space.overlay.show_overlays:
        return

    text = "N-Gons: " + cache.get_count_text(context.view_layer, space)

    prefs = get_preferences()
    scale = context.preferences.system.ui_scale
    xmin, ymin, _xmax, ymax = _visible_rect(context.area, context.region)
    offset_x, offset_y = prefs.count_offset

    blf.size(_FONT_ID, _FONT_SIZE * scale)
    x = xmin + (_MARGIN + offset_x) * scale
    if prefs.count_position == 'TOP_LEFT':
        # Fixed reference so the baseline does not move with the text content.
        _w, h = blf.dimensions(_FONT_ID, "N-Gons:")
        y = ymax - (_MARGIN + offset_y) * scale - h
    else:
        y = ymin + (_MARGIN + offset_y) * scale

    blf.enable(_FONT_ID, blf.SHADOW)
    blf.shadow(_FONT_ID, 5, 0.0, 0.0, 0.0, 1.0)
    blf.shadow_offset(_FONT_ID, 1, -1)
    blf.color(_FONT_ID, 1.0, 1.0, 1.0, 1.0)
    blf.position(_FONT_ID, x, y, 0)
    blf.draw(_FONT_ID, text)
    blf.disable(_FONT_ID, blf.SHADOW)


def register():
    global _handle
    _handle = bpy.types.SpaceView3D.draw_handler_add(_draw, (), 'WINDOW', 'POST_PIXEL')


def unregister():
    global _handle
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
