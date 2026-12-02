import bpy

from . import draw, handlers, preferences, translations, ui

_classes = (*preferences.classes, *ui.classes)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    ui.register()
    handlers.register()
    draw.register()
    bpy.app.translations.register(__package__, translations.translations_dict)


def unregister():
    bpy.app.translations.unregister(__package__)
    draw.unregister()
    handlers.unregister()
    ui.unregister()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
