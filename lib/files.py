#!/usr/bin/env python3
"""Copies the theme into the home directory, with a backup, and can put everything back.

files.py install | uninstall
"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()


def xdg(name, default):
    return Path(os.environ.get(name) or HOME / default)


CONFIG, DATA, STATE = xdg("XDG_CONFIG_HOME", ".config"), xdg("XDG_DATA_HOME", ".local/share"), xdg("XDG_STATE_HOME", ".local/state")
OURS = STATE / "wired-inverse"       # backup and manifest
SHARE = DATA / "wired-inverse"       # patcher and wallpapers
BACKUP, MANIFEST = OURS / "backup", OURS / "manifest.json"
GSETTINGS = {"color-scheme": "prefer-dark", "icon-theme": "wired-inverse",
             "cursor-theme": "Bibata-Modern-Classic", "cursor-size": "24"}


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None


def slot(path):
    return BACKUP / path.relative_to("/")


class Installer:
    def __init__(self):
        self.old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
        self.files = dict(self.old.get("files", {}))      # path -> had the user this file before
        self.trees = list(self.old.get("trees", []))      # generated directories
        self.gsettings = dict(self.old.get("gsettings", {}))
        self.again = bool(self.old)
        self.edited = OURS / time.strftime("edited-%Y%m%d-%H%M%S")

    def save_manifest(self):
        OURS.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps({"files": self.files, "trees": self.trees, "gsettings": self.gsettings}, indent=1))

    def keep(self, path):
        """Remember the original once; on later runs set aside the current version."""
        key = str(path)
        exists = path.exists() or path.is_symlink()
        if key not in self.files:
            if exists:
                slot(path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, slot(path), follow_symlinks=False)
            self.files[key] = exists
            self.save_manifest()
        elif path.is_file():
            copy = self.edited / path.relative_to("/")
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, copy)

    def write(self, path, data):
        data = data.encode() if isinstance(data, str) else data
        if path.is_file() and not path.is_symlink() and path.read_bytes() == data:
            if str(path) not in self.files:
                self.keep(path)
            return
        self.keep(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_symlink():                       # dotfile managers: do not write through the link
            path.unlink()
        path.write_bytes(data)

    def copy(self, source, path, mode=None):
        self.write(path, (REPO / source).read_bytes())
        if mode:
            path.chmod(mode)

    def ini(self, path, changes):
        """Set keys in an INI file and leave the rest as it is."""
        lines = path.read_text(errors="surrogateescape").splitlines() if path.is_file() else []
        for (group, key), value in changes.items():
            header = f"[{group}]"
            if header not in lines:
                lines += ([""] if lines else []) + [header]
            start = lines.index(header) + 1
            end = next((i for i in range(start, len(lines)) if lines[i].startswith("[")), len(lines))
            entry = f"{key}={value}"
            for i in range(start, end):
                if lines[i].split("=", 1)[0].strip() == key:
                    lines[i] = entry
                    break
            else:
                while end > start and not lines[end - 1].strip():
                    end -= 1
                lines.insert(end, entry)
        self.write(path, ("\n".join(lines) + "\n").encode(errors="surrogateescape"))

    def json(self, path, changes):
        try:
            current = json.loads(path.read_text())
        except (OSError, ValueError):
            current = {}
        self.write(path, json.dumps({**current, **changes}, indent=2, ensure_ascii=False) + "\n")


def parse_ini(text):
    changes, group = {}, ""
    for line in text.splitlines():
        if line.startswith("["):
            group = line.strip()[1:-1]
        elif "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            changes[(group, key)] = value
    return changes


def keyboard():
    """Layout from the old Hyprland config, else from the system."""
    found = {}
    for name in ("user.lua", "hyprland.lua", "hyprland.conf"):
        path = CONFIG / "hypr" / name
        text = path.read_text(errors="replace") if path.is_file() else ""
        for key in ("kb_layout", "kb_options"):
            hit = re.search(rf'^\s*{key}\s*=\s*"?([\w,:()\- ]*)', text, re.M)
            if hit and hit[1].strip():
                found.setdefault(key, hit[1].strip())
    if "kb_layout" not in found:
        status = run("localectl", "status")
        text = status.stdout if status else ""
        for key, label in (("kb_layout", "X11 Layout"), ("kb_options", "X11 Options")):
            hit = re.search(rf"{label}:\s*([\w,:()\-]+)", text)
            if hit:
                found.setdefault(key, hit[1])
    return found.get("kb_layout", "us"), found.get("kb_options", "")


def desktop_file(app):
    roots = [DATA, *map(Path, (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")),
             Path("/var/lib/flatpak/exports/share"), Path("/var/lib/snapd/desktop")]
    return any((root / "applications" / f"{app}.desktop").exists() for root in roots)


def install():
    it = Installer()
    layout, options = keyboard()

    # Hyprland
    hypr = CONFIG / "hypr"
    for source in sorted((REPO / "config/hypr").rglob("*")):
        if source.is_dir():
            continue
        name = source.relative_to(REPO / "config/hypr")
        target = hypr / name
        if str(name) == "user.lua":
            if it.again and target.exists():
                continue
            text = source.read_text().replace("@KB_LAYOUT@", layout).replace("@KB_OPTIONS@", options)
            it.write(target, text)
        elif str(name) == "dms/binds-user.lua" and it.again and target.exists():
            continue
        elif str(name) == "dms/outputs.lua" and target.exists():
            continue
        else:
            it.copy(source, target)

    # Dux Shell
    for folder in ("shell", "wallpapers"):
        for source in (REPO / folder).iterdir():
            if source.suffix in (".py", ".png"):
                it.copy(source, SHARE / folder / source.name)
    it.copy("bin/dms-wired", HOME / ".local/bin/dms-wired", 0o755)
    it.copy("bin/wired-open", HOME / ".local/bin/wired-open", 0o755)
    it.copy("config/systemd/dms-wired.conf", CONFIG / "systemd/user/dms.service.d/wired-inverse.conf")
    it.copy("config/dms/themes/wired-inverse.json", CONFIG / "dms/themes/wired-inverse.json")

    # Icons: recolored from the installed Breeze Dark
    icons = DATA / "icons/wired-inverse"
    icon_theme = "wired-inverse"
    if not icons.exists() or str(icons) in it.trees:
        if str(icons) not in it.trees:
            it.trees.append(str(icons))
            it.save_manifest()
        made = run(sys.executable, str(REPO / "shell/icons.py"), str(icons))
        if not made or made.returncode:
            icon_theme = "breeze-dark" if Path("/usr/share/icons/breeze-dark").exists() else ""
            print("  ! folder icons skipped: Breeze Dark icons are not installed")

    settings = json.loads((REPO / "config/dms/settings.json").read_text().replace("@CONFIG@", str(CONFIG)))
    if icon_theme:
        settings["iconThemeDark"] = icon_theme
    else:
        settings.pop("iconThemeDark")
    it.json(CONFIG / "dms/settings.json", settings)
    if not it.again:
        pins = [app for app in ("firefox", "org.mozilla.firefox", "firefox_firefox", "org.kde.dolphin", "org.kde.konsole",
                                "org.kde.gwenview", "org.kde.haruna") if desktop_file(app)]
        session = STATE / "dms/session.json"
        changes = {"wallpaperPath": str(SHARE / "wallpapers/lain-indigo.png")}
        if not session.is_file() or '"dockPins"' not in session.read_text():
            changes["dockPins"] = {"dock": [*pins, "wired-settings"]}
        it.json(session, changes)
    if not (CONFIG / "dms/.firstlaunch").exists():      # the welcome wizard would offer its own look
        it.write(CONFIG / "dms/.firstlaunch", "")
        version = run("dms", "version")
        hit = re.search(r"(\d+\.\d+)", version.stdout if version else "")
        if hit:                                         # and "What's New" is not news on a first start
            it.write(CONFIG / f"dms/.changelog-{hit[1]}", "")
    it.copy("share/icons/wired-settings.svg", DATA / "icons/hicolor/scalable/apps/wired-settings.svg")
    it.copy("share/applications/wired-settings.desktop", DATA / "applications/wired-settings.desktop")

    # Portals, KDE, GTK, terminal
    it.copy("config/xdg-desktop-portal/hyprland-portals.conf", CONFIG / "xdg-desktop-portal/hyprland-portals.conf")
    if not Path("/etc/xdg/menus/applications.menu").exists() and not (CONFIG / "menus/applications.menu").exists():
        it.copy("config/menus/applications.menu", CONFIG / "menus/applications.menu")
    scheme = (REPO / "share/color-schemes/WiredInverse.colors").read_text()
    it.write(DATA / "color-schemes/WiredInverse.colors", scheme)
    kde = {k: v for k, v in parse_ini(scheme).items() if k[0].startswith(("Colors", "ColorEffects", "WM"))}
    kde[("General", "ColorScheme")] = "WiredInverse"
    kde[("General", "AccentColor")] = "112,216,156"
    if icon_theme:
        kde[("Icons", "Theme")] = icon_theme
    it.ini(CONFIG / "kdeglobals", kde)
    for name in ("Signal.profile", "SignalPhosphor.colorscheme"):
        it.copy(f"share/konsole/{name}", DATA / "konsole" / name)
    it.ini(CONFIG / "konsolerc", {("Desktop Entry", "DefaultProfile"): "Signal.profile",
                                  ("KonsoleWindow", "ShowMenuBarByDefault"): "false",
                                  ("MainWindow", "MenuBar"): "Disabled",
                                  ("MainWindow][Toolbar mainToolBar", "Hidden"): "true",
                                  ("MainWindow][Toolbar sessionToolbar", "Hidden"): "true"})
    gtk = {("Settings", "gtk-application-prefer-dark-theme"): "true",
           ("Settings", "gtk-cursor-theme-name"): "Bibata-Modern-Classic", ("Settings", "gtk-cursor-theme-size"): "24"}
    if icon_theme:
        gtk[("Settings", "gtk-icon-theme-name")] = icon_theme
    for version in ("gtk-3.0", "gtk-4.0"):
        folder = CONFIG / version
        it.ini(folder / "settings.ini", gtk)
        it.copy("config/gtk/dank-colors.css", folder / "dank-colors.css")
        css = (folder / "gtk.css").read_text() if (folder / "gtk.css").is_file() else ""
        if "dank-colors.css" not in css:
            it.write(folder / "gtk.css", "@import 'dank-colors.css';\n" + css)     # @import has to come first
    it.copy("config/btop/themes/wired-inverse.theme", CONFIG / "btop/themes/wired-inverse.theme")
    btop = CONFIG / "btop/btop.conf"
    text = btop.read_text() if btop.is_file() else ""
    line = 'color_theme = "wired-inverse"'
    text = re.sub(r"^color_theme\s*=.*$", line, text, flags=re.M) if re.search(r"^color_theme\s*=", text, re.M) else line + "\n" + text
    it.write(btop, text)

    for key, value in GSETTINGS.items():
        if key == "icon-theme" and icon_theme != "wired-inverse":
            continue
        now = run("gsettings", "get", "org.gnome.desktop.interface", key)
        if now and now.returncode == 0:
            it.gsettings.setdefault(key, now.stdout.strip())
            run("gsettings", "set", "org.gnome.desktop.interface", key, value)
    it.save_manifest()
    run("systemctl", "--user", "daemon-reload")
    print(f"  keyboard: {layout} {options}".rstrip())
    print(f"  your previous files: {BACKUP}")
    if it.edited.exists():
        print(f"  files replaced by this update: {it.edited}")


def uninstall():
    if not MANIFEST.exists():
        sys.exit("Nothing to undo: the theme was not installed with this script.")
    data = json.loads(MANIFEST.read_text())
    aside = OURS / time.strftime("removed-%Y%m%d-%H%M%S")
    for name, existed in data["files"].items():
        path = Path(name)
        if path.is_file():                          # nothing is lost, even edits made after the install
            copy = aside / path.relative_to("/")
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, copy)
        if existed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True)
            shutil.copy2(slot(path), path, follow_symlinks=False)
        else:
            path.unlink(missing_ok=True)
            for parent in path.parents:             # only directories left empty
                if parent in (HOME, CONFIG, DATA, STATE):
                    break
                try:
                    parent.rmdir()
                except OSError:
                    break
    for tree in data["trees"]:
        shutil.rmtree(tree, ignore_errors=True)
    for key, value in data["gsettings"].items():
        run("gsettings", "set", "org.gnome.desktop.interface", key, value)
    MANIFEST.unlink()
    BACKUP.rename(aside / "backup") if BACKUP.exists() else None
    run("systemctl", "--user", "daemon-reload")
    print(f"  your previous files are back; the theme's versions are in {aside}")


if __name__ == "__main__":
    {"install": install, "uninstall": uninstall}[sys.argv[1]]()
