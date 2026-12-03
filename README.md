# Simple N-Gon Overlay

[日本語](./README.ja.md)

<p align="center">
    <img src="./docs/screen.png" width="1010" alt="Simple N-Gon Overlay screenshot" />
</p>

A simple extension that highlights N-Gons (faces with 5 or more vertices) in the viewport overlay.

## Requirements

- Blender 4.2 or later

## Installation

1. Download `simple_ngon_overlay-x.y.z.zip` from the releases.
2. Drag and drop the zip into the Blender viewport, or select it via **Preferences → Get Extensions → Install from Disk**.

## Usage

An **N-Gon** section is added to the Viewport Overlays popover, with **Highlight N-Gons** and **N-Gon Count** items.
These settings are stored per scene, not per viewport.

### Highlight N-Gons

When enabled, N-Gon faces in the viewport are highlighted in the overlay.
The highlight color can be changed with **Highlight Color** in the add-on preferences.

- Shown in both Object Mode and Edit Mode.
- Modifiers are ignored; detection and drawing use the original mesh. If a modifier such as Subdivision Surface changes the shape, the highlight may not line up with what you see.
- When X-Ray is enabled, hidden faces are highlighted as well.
- Faces hidden in Edit Mode are not highlighted.
- Hiding the viewport overlays also hides the highlight.

### N-Gon Count

When enabled, the viewport shows the number of N-Gon faces in the currently selected objects and in all objects visible in the viewport, e.g. `N-Gons: 3 / 120`.
The position can be changed with **N-Gon Count Position** (Top Left / Bottom Left) and **N-Gon Count Offset** in the add-on preferences.

- In Edit Mode, the count covers the meshes being edited.
- If nothing is selected in Object Mode, only the count for all visible objects is shown (e.g. `N-Gons: 120`).
- In Local View, only objects in the local view are counted.
- Hiding the viewport overlays also hides the count.
- Faces hidden in Edit Mode are included in the count.
- Objects sharing a mesh (linked duplicates) are counted once per object.

## Tips

**This extension has no feature to select N-Gon faces, but Blender already provides one: in Edit Mode, use "Select → Select All by Trait → Faces by Sides" with the following settings to select all N-Gons at once.**

- Number of Vertices: 4
- Type: Greater Than

## Development

Set the `BLENDER_EXE` environment variable to the path of the Blender executable.

```Bash
export BLENDER_EXE="/path/to/blender"
```

```Powershell
$env:BLENDER_EXE = "C:\path\to\blender.exe"
```

### Build

The extension zip is generated in `dist/`.

#### Bash

```Bash
mkdir -p dist && "$BLENDER_EXE" --factory-startup --command extension build --source-dir src --output-dir dist
```

#### Powershell

```Powershell
New-Item -ItemType Directory -Force dist | Out-Null; & $env:BLENDER_EXE --factory-startup --command extension build --source-dir src --output-dir dist
```

### Test

#### Bash

```Bash
"$BLENDER_EXE" -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

#### Powershell

```Powershell
& $env:BLENDER_EXE -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

## License

[GPL-3.0-or-later](./LICENSE)
