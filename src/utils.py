import bpy


def tag_redraw(area_types=('VIEW_3D', 'STATUSBAR')):
    wm = bpy.context.window_manager
    if wm is None:
        return
    for window in wm.windows:
        for area in window.screen.areas:
            if area.type in area_types:
                area.tag_redraw()
