
## Notes copied from Claude memory (2026-12-06)

## project_inkscape_center_selection

Built 2026-10-25 on request ("move the view so the selected object is in the center, keeping the current zoom"; Inkscape 1.4.4 has no such action, checked the window action list). Folder `center-selection/` in the Flatpak extensions dir, id `maps_edge.center_selection`, menu Map's Edge Tools > General > View > Center on Selection, shortcut Ctrl+3 (`app.maps-edge.center-selection` in keys/default.xml; backup in `~/.claude/backups/center-selection-20261025/`). Plain 3 stays Inkscape's zoom to selection.

How: reads `inkscape:zoom` from the namedview, double-forks a helper (Restart Inkscape pattern, [[project-inkscape-restart]]) that waits for the script to exit, then over D-Bus on the window path runs `canvas-zoom-selection` then `canvas-zoom-absolute(zoom)` (namedview zoom and zoom-absolute use the same scale). `save()` outputs nothing, so no undo step and the file is not marked changed. With several windows open it uses the highest-numbered window path. Env CENTER_SELECTION_DEBUG=<file> writes the zoom/cx/cy it read (namedview cy is measured from the bottom).

Tested on an off-screen test copy (INKSCAPE_PROFILE_DIR copy; Xvfb has no WM, so resize the window with xdotool or it comes up tiny): view center landed on the object's center within 0.5 px at 100%, zoom unchanged, title had no "*", Ctrl+3 triggered it. Not yet run in the user's own Inkscape (needed a restart). Not in the Tool Panel, not in git.
