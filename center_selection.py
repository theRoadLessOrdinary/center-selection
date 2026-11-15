#!/usr/bin/env python3
"""
Center on Selection
Moves the view so the selection is in the middle of the window, keeping
the current zoom level.

Inkscape has no command for this, so it is done in two steps: zoom to the
selection (which centers it), then set the zoom back to what it was
(setting a zoom keeps the view's center). An extension cannot change the
view while it is running, so a small detached helper sends both commands
to Inkscape over D-Bus right after this script finishes.

The script hands no document back to Inkscape, so nothing in the drawing
changes, no undo step is added and the file is not marked as changed.
"""

import json
import os
import time
import warnings

import inkex

DBUS_BASE = 'org.inkscape.Inkscape'
# For testing: if set, the zoom and view center Inkscape reported are
# written to this file as JSON.
DEBUG_ENV = 'CENTER_SELECTION_DEBUG'


def _proc_stat(pid):
    """(name, parent pid) of a process, from /proc, or None."""
    try:
        with open(f'/proc/{pid}/stat') as f:
            data = f.read()
    except OSError:
        return None
    name = data[data.index('(') + 1:data.rindex(')')]
    return name, int(data[data.rindex(')') + 2:].split()[1])


def find_inkscape_pid():
    """The Inkscape that ran this script: walk up the ancestors, then fall
    back to the lowest-numbered inkscape process."""
    pid = os.getppid()
    while pid > 1:
        stat = _proc_stat(pid)
        if stat is None:
            break
        if stat[0].startswith('inkscape'):
            return pid
        pid = stat[1]
    found = []
    for entry in os.listdir('/proc'):
        if entry.isdigit():
            stat = _proc_stat(int(entry))
            if stat and stat[0].startswith('inkscape'):
                found.append(int(entry))
    return min(found) if found else None


def app_id_tag(pid):
    """The --app-id-tag Inkscape was started with, or None."""
    if pid is None:
        return None
    try:
        with open(f'/proc/{pid}/cmdline', 'rb') as f:
            args = f.read().decode('utf-8', 'replace').split('\0')
    except OSError:
        return None
    for i, arg in enumerate(args):
        if arg.startswith('--app-id-tag='):
            return arg.split('=', 1)[1]
        if arg == '--app-id-tag' and i + 1 < len(args):
            return args[i + 1]
    return None


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


def window_path(conn, name, base_path):
    """D-Bus path of Inkscape's document window. With several windows open
    this picks the most recently opened one."""
    from gi.repository import Gio, GLib
    reply = conn.call_sync(name, base_path + '/window', 'org.freedesktop.DBus.Introspectable',
                           'Introspect', None, GLib.VariantType('(s)'),
                           Gio.DBusCallFlags.NONE, 2000, None)
    info = Gio.DBusNodeInfo.new_for_xml(reply.unpack()[0])
    numbers = sorted(int(n.path) for n in info.nodes if n.path.isdigit())
    if not numbers:
        return None
    return f'{base_path}/window/{numbers[-1]}'


def helper(script_pid, tag, zoom):
    """Runs detached: zoom to the selection, then restore the zoom."""
    while alive(script_pid):
        time.sleep(0.02)
    time.sleep(0.1)   # let Inkscape finish with this extension run
    from gi.repository import Gio, GLib
    name = f'{DBUS_BASE}.{tag}' if tag else DBUS_BASE
    base_path = '/' + name.replace('.', '/')
    try:
        conn = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        path = window_path(conn, name, base_path)
        if path is None:
            return

        def activate(action, params):
            conn.call_sync(name, path, 'org.gtk.Actions', 'Activate',
                           GLib.Variant('(sava{sv})', (action, params, {})),
                           None, Gio.DBusCallFlags.NONE, 5000, None)

        activate('canvas-zoom-selection', [])
        activate('canvas-zoom-absolute', [GLib.Variant('d', zoom)])
    except Exception:
        pass


def spawn_detached(fn, *args):
    """Run fn(*args) in a fully detached grandchild (double fork)."""
    # Python warns about fork() in a multi-threaded process; Inkscape would
    # show that warning in a dialog.
    warnings.simplefilter('ignore')
    pid = os.fork()
    if pid == 0:
        try:
            os.setsid()
            devnull = os.open(os.devnull, os.O_RDWR)
            for fd in (0, 1, 2):
                os.dup2(devnull, fd)
            if os.fork() == 0:
                try:
                    fn(*args)
                finally:
                    os._exit(0)
        finally:
            os._exit(0)
    os.waitpid(pid, 0)


class CenterSelection(inkex.EffectExtension):

    def effect(self):
        if not self.svg.selection:
            raise inkex.AbortExtension('Select something to center on first.')
        namedview = self.svg.namedview
        try:
            zoom = float(namedview.get('inkscape:zoom'))
        except (TypeError, ValueError):
            raise inkex.AbortExtension('Could not read the current zoom level.')

        debug_path = os.environ.get(DEBUG_ENV)
        if debug_path:
            with open(debug_path, 'w') as f:
                json.dump({'zoom': zoom, 'cx': namedview.get('inkscape:cx'),
                           'cy': namedview.get('inkscape:cy')}, f)

        inkscape_pid = find_inkscape_pid()
        spawn_detached(helper, os.getpid(), app_id_tag(inkscape_pid), zoom)

    def save(self, stream):
        # Hand nothing back, so Inkscape leaves the document untouched.
        pass


if __name__ == '__main__':
    CenterSelection().run()
