# Center on Selection

An Inkscape extension that moves the view so the selected objects sit in the middle of the window, without changing the zoom.

Inkscape's own "Zoom Selection" (key 3) centers the selection too, but it also zooms in or out to fit it. Center on Selection keeps the zoom you are working at.

![Center on Selection demo](docs/demo.gif)

## Using it

1. Select one or more objects, on the canvas or in the Objects list.
2. Press **Ctrl+3**, or pick **Extensions > Map's Edge Tools > General > View > Center on Selection**.

The view scrolls so the selection is centered. Nothing in the drawing changes, so no undo step is added and the file is not marked as changed.

## Install

1. Copy this folder into Inkscape's user extensions folder. To find it, open **Edit > Preferences > System** and look at **User extensions**.
2. Restart Inkscape.
3. Optional: to use Ctrl+3, open **Edit > Preferences > Interface > Keyboard**, search for "Center on Selection" and assign the key.

## Requirements

- Inkscape 1.x. Built and tested on Inkscape 1.4 (Flatpak) on Linux.
- Python 3 with D-Bus (`gi`). Inkscape cannot change the view from inside an extension, so a small helper tells the running Inkscape to move the view over D-Bus after the extension finishes. That makes it Linux only.
