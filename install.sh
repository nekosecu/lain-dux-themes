#!/usr/bin/env bash
# Installs the lain-style command, wallpapers and launcher entries for the current user.
#   ./install.sh                     install only
#   ./install.sh wired [--layout]    install and apply a style
#   ./install.sh --uninstall         restore the previous look and remove everything
set -euo pipefail
REPO="https://github.com/nekosecu/lain-dux-themes"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"; DEST="$DATA/lain-styles"; APPS="$DATA/applications"; BIN="$HOME/.local/bin"
STYLES=(wired overexposed protocol7 layer01)

if [[ "${1:-}" == --uninstall ]]; then
    if [[ -f "$DEST/lain-style" ]]; then python3 "$DEST/lain-style" restore; fi
    for s in "${STYLES[@]}"; do rm -f "$APPS/lain-style-$s.desktop"; done
    if [[ "$(readlink "$BIN/lain-style" 2>/dev/null)" == "$DEST/lain-style" ]]; then rm -f "$BIN/lain-style"; fi
    rm -rf "$DEST"; echo "Removed."; exit 0
fi

[[ $EUID -ne 0 ]] || { echo "Run it as your user, without sudo." >&2; exit 1; }
for c in python3 dms; do command -v "$c" >/dev/null || { echo "Missing: $c" >&2; exit 1; }; done
python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' || { echo "Python 3.11 or newer is needed." >&2; exit 1; }

SRC="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" && pwd)"
if [[ ! -f "$SRC/styles.json" || ! -f "$SRC/lain-style" ]]; then      # started through curl | bash
    TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
    git clone --quiet --depth 1 "$REPO" "$TMP/repo"; SRC="$TMP/repo"
fi

mkdir -p "$DEST/wallpapers" "$APPS" "$BIN"
cp "$SRC/styles.json" "$DEST/"; install -m 755 "$SRC/lain-style" "$DEST/lain-style"
cp "$SRC"/wallpapers/*.png "$DEST/wallpapers/"
ln -sfn "$DEST/lain-style" "$BIN/lain-style"
for s in "${STYLES[@]}"; do
    title="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]]["title"])' "$DEST/styles.json" "$s")"
    cat > "$APPS/lain-style-$s.desktop" <<D
[Desktop Entry]
Type=Application
Name=Lain: $title
Exec="$DEST/lain-style" apply $s
Icon=preferences-desktop-theme
Categories=Settings;
Keywords=lain;style;theme;
D
done
echo "Installed. Type \"lain\" in the launcher or run: lain-style apply wired"
case ":$PATH:" in *":$BIN:"*) ;; *) echo "Note: $BIN is not in PATH, use $DEST/lain-style";; esac
if [[ $# -gt 0 ]]; then python3 "$DEST/lain-style" apply "$@"; fi
