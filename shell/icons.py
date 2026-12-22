#!/usr/bin/env python3
"""Builds the Wired Inverse icon set: Breeze Dark with readable green folders.

KDE paints folders with the selection background, which is almost black in this theme (#22402E).
Here those parts get a fixed color. Everything else links to the installed breeze-dark.
Safe to run again after a Breeze update.
"""
import configparser, os, re, shutil, sys
from pathlib import Path

ACCENT = os.environ.get("WIRED_ICON_ACCENT", "#46A873")
SOURCE = Path("/usr/share/icons/breeze-dark")
TARGET = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".local/share/icons/wired-inverse")
MARK = re.compile(r"ColorScheme-(?:Accent|Highlight)\b")
TAG = re.compile(r"<[a-zA-Z][^<>]*?class=\"ColorScheme-(?:Accent|Highlight)\"[^<>]*>", re.S)

def paint(match):
    tag = re.sub(r"\s*class=\"ColorScheme-(?:Accent|Highlight)\"", "", match[0])
    if "currentColor" in tag:
        return tag.replace("currentColor", ACCENT)
    end = "/>" if tag.endswith("/>") else ">"          # children inherit the color
    return tag[:-len(end)].rstrip() + f' color="{ACCENT}" fill="{ACCENT}"' + end

build = TARGET.with_name(TARGET.name + ".new")
shutil.rmtree(build, ignore_errors=True)
index = configparser.ConfigParser(interpolation=None, strict=False)
index.optionxform = str
index.read(SOURCE / "index.theme", encoding="utf-8")
painted, links, folders = {}, 0, set()

for path in SOURCE.rglob("*.svg"):
    if path.is_symlink():
        continue
    text = path.read_text(encoding="utf-8")
    if not TAG.search(text):
        continue
    relative = path.relative_to(SOURCE)
    out = build / relative
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(TAG.sub(paint, text), encoding="utf-8")
    painted[path.resolve()] = relative

# Alias names (folder-documents -> ...) must point at the recolored files.
for path in SOURCE.rglob("*.svg"):
    if path.is_symlink() and path.resolve() in painted:
        relative = path.relative_to(SOURCE)
        out = build / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            out.symlink_to(os.path.relpath(build / painted[path.resolve()], out.parent))
            links += 1

# KDE searches this whole set before breeze-dark, so it has to be complete: otherwise the sidebar
# gets a scaled-down 64px folder instead of the thin 22px icon.
index_dirs = [d for key in ("Directories", "ScaledDirectories") for d in index["Icon Theme"].get(key, "").split(",") if d]
present = set()
for name in index_dirs:
    source, out = SOURCE / name, build / name
    if not source.is_dir():
        continue
    present.add(name)
    if source.is_symlink():                              # @2x and @3x are links to the normal size in Breeze
        out.parent.mkdir(parents=True, exist_ok=True)
        out.symlink_to(os.readlink(source))
    elif not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        out.symlink_to(source)
    else:
        for path in source.iterdir():
            if not (out / path.name).exists():
                (out / path.name).symlink_to(path)

keep = {key: [d for d in index["Icon Theme"].get(key, "").split(",") if d in present] for key in ("Directories", "ScaledDirectories")}
with open(build / "index.theme", "w", encoding="utf-8") as file:
    file.write("[Icon Theme]\nName=Wired Inverse\nComment=Breeze Dark with readable folders\nInherits=breeze-dark,breeze,hicolor\n"
               "FollowsColorScheme=true\nKDE-Extensions=.svg\nExample=folder\n")
    for key, names in keep.items():
        if names:
            file.write(f"{key}={','.join(names)}\n")
    for name in dict.fromkeys(keep["Directories"] + keep["ScaledDirectories"]):
        file.write(f"\n[{name}]\n" + "".join(f"{k}={v}\n" for k, v in index[name].items()))
shutil.rmtree(TARGET, ignore_errors=True)
build.rename(TARGET)
print(f"{TARGET}: {len(painted)} icons recolored")
