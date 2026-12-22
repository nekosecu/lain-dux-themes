#!/usr/bin/env bash
# Wired Inverse for Hyprland and Dux Shell. Run as your normal user: ./install.sh
set -euo pipefail
{   # bash reads the whole block first, so updating this file mid-run is safe

BIBATA_URL=https://github.com/ful1e5/Bibata_Cursor/releases/download/v2.0.7/Bibata-Modern-Classic.tar.xz
BIBATA_SHA=7d3495864e5bbef02f5e77de760b2905903b63c71495a78ef6306d19a3b556d8

usage() {
    cat <<'T'
Usage: ./install.sh [options]

  (no options)     install packages, back up your configs, set up the theme
  --no-packages    only the configs; you install Hyprland and Dux Shell yourself
  --minimal        skip the recommended apps (browser, viewer, player...)
  -y, --yes        do not ask questions
  --uninstall      put your previous configs back (packages stay)

Run it again after `git pull` to update. user.lua and your keybinds are kept.
T
}

PACKAGES=1 APPS=1 YES=0 ACTION=install
for arg in "$@"; do
    case $arg in
        --no-packages) PACKAGES=0 ;;
        --minimal) APPS=0 ;;
        -y|--yes) YES=1 ;;
        --uninstall) ACTION=uninstall ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done

say() { printf '\033[1;32m::\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die() { printf '\033[1;31mxx\033[0m %s\n' "$*" >&2; exit 1; }
has() { command -v "$1" >/dev/null 2>&1; }
ask() {
    [ "$YES" = 1 ] && return 0
    [ -t 0 ] || die "No terminal to ask in. Add -y to accept."
    local reply
    read -rp "$1 [Y/n] " reply
    [[ ${reply:-y} =~ ^[Yy] ]]
}

cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" != 0 ] || die "Run this as your normal user. It asks for sudo only to install packages."

if [ "$ACTION" = uninstall ]; then
    has python3 || die "python3 is needed"
    ask "Put your previous configs back?" || exit 0
    python3 lib/files.py uninstall
    say "Done. Log out and back in. Packages were left installed."
    exit 0
fi

# ---------------------------------------------------------------- packages

# shellcheck source=/dev/null
. /etc/os-release
FAMILY=other
for id in ${ID:-} ${ID_LIKE:-}; do
    case $id in
        arch) FAMILY=arch ;;
        fedora) FAMILY=fedora ;;
        opensuse-tumbleweed) FAMILY=opensuse ;;
        ubuntu) FAMILY=ubuntu ;;
        *) continue ;;
    esac
    break
done
[ "${ID:-}" = cachyos ] && FAMILY=arch
# RHEL and clones say ID_LIKE=fedora but have no Hyprland
case " ${ID:-} ${ID_LIKE:-} " in *" rhel "*|*" centos "*) FAMILY=other ;; esac
[ -e /run/ostree-booted ] && FAMILY=atomic

# read a list from packages/<family>: [core] and [apps] sections
list() { sed -n "/^\[$1\]/,/^\[/{/^\[/d;s/#.*//;p}" "packages/$FAMILY" | tr -s ' \n' ' '; }

# keep only packages the enabled repositories have
available() {
    local p names
    case $FAMILY in
        arch) names=$(pacman -Slq) ;;
        fedora) names=$(dnf -q repoquery --qf '%{name}\n' "$@") ;;
        opensuse) names=$(zypper -n search -x "$@" | sed -n 's/^[^|]*| *\([^ |]*\).*/\1/p') || true ;;
        ubuntu) names=$(apt-cache policy "$@" | sed -n '/^[^ ]/{s/:$//;h}; /Candidate: [^(]/{g;p}') ;;
    esac
    for p in "$@"; do
        if grep -qxF -- "$p" <<<"$names"; then echo "$p"; else warn "not in your repositories, skipped: $p"; fi
    done
    grep -qxF hyprland <<<"$names" || warn "Hyprland itself was not found in the repositories"
}

install_packages() {
    local yes=() want got
    has sudo || die "sudo is needed to install packages (or use --no-packages)"
    want=$(list core)
    [ "$APPS" = 1 ] && want+=" $(list apps)"
    # keep an existing dms (for example a -git build)
    has dms && want=" $want " && want=${want/ dux-shell / } && want=${want/ dms / }
    say "Packages for $PRETTY_NAME:"
    echo "$want" | fmt -w 90 | sed 's/^/   /'
    case $FAMILY in
        arch) echo "   This also updates the system (pacman -Syu)." ;;
        fedora) echo "   COPR repositories to add: lionheartp/Hyprland, duxlabs/dux-repo, duxlabs/dms" ;;
        opensuse) echo "   OBS repositories to add: home:duxlabs-dev:dux-repo, home:duxlabs-dev:dms" ;;
        ubuntu) echo "   PPAs to add: cppiber/hyprland, duxlabs/dux-repo, duxlabs/dms" ;;
    esac
    ask "Install?" || die "Stopped, nothing was changed. Use --no-packages to set up only the configs."

    case $FAMILY in
        arch)
            [ "$YES" = 1 ] && yes=(--noconfirm)
            sudo pacman -Syu "${yes[@]}"
            mapfile -t got < <(available $want)
            sudo pacman -S --needed "${yes[@]}" "${got[@]}" ;;
        fedora)
            [ "$YES" = 1 ] && yes=(-y)
            dnf copr --help >/dev/null 2>&1 || sudo dnf install "${yes[@]}" dnf-plugins-core
            for repo in lionheartp/Hyprland duxlabs/dux-repo duxlabs/dms; do
                sudo dnf copr enable "${yes[@]}" "$repo"
            done
            mapfile -t got < <(available $want)
            # without weak dependencies: they pull in the whole Plasma desktop
            sudo dnf install --setopt=install_weak_deps=False "${yes[@]}" "${got[@]}" ;;
        opensuse)
            local keys=()
            [ "$YES" = 1 ] && yes=(-y) && keys=(--gpg-auto-import-keys)
            for repo in dux-repo dms; do
                zypper lr "home_duxlabs-dev_$repo" >/dev/null 2>&1 ||
                    sudo zypper addrepo "https://download.opensuse.org/repositories/home:duxlabs-dev:$repo/openSUSE_Tumbleweed/" "home_duxlabs-dev_$repo"
            done
            sudo zypper "${keys[@]}" refresh
            mapfile -t got < <(available $want)
            sudo zypper install "${yes[@]}" "${got[@]}" ;;
        ubuntu)
            [ "$YES" = 1 ] && yes=(-y)
            sudo apt-get update
            has add-apt-repository || sudo apt-get install "${yes[@]}" software-properties-common
            for repo in cppiber/hyprland duxlabs/dux-repo duxlabs/dms; do
                sudo add-apt-repository "${yes[@]}" "ppa:$repo"
            done
            sudo apt-get update
            mapfile -t got < <(available $want)
            sudo apt-get install "${yes[@]}" "${got[@]}" ;;
    esac
}

if [ "$PACKAGES" = 1 ]; then
    if [ -f "packages/$FAMILY" ]; then
        install_packages
    else
        warn "$PRETTY_NAME: automatic package install is not supported here."
        echo "   Install Hyprland 0.55+ and Dux Shell 2.2+ first:"
        echo "   https://wiki.hypr.land/Getting-Started/Installation/"
        echo "   https://duxlabs.dev/docs/dms/installation"
        echo "   Then run: ./install.sh --no-packages"
        exit 1
    fi
fi

# ---------------------------------------------------------------- checks, before touching any file

has python3 || die "python3 is needed"
has Hyprland || die "Hyprland is not installed"
has dms || die "Dux Shell (dms) is not installed"
version=$(Hyprland --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n1)
[ "$(printf '%s\n' 0.55 "${version:-0}" | sort -V | head -n1)" = 0.55 ] || die "Hyprland $version is too old: 0.55 or newer is needed (Lua configs)."
shell_version=$(dms version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n1)
[ "$(printf '%s\n' 2.2 "${shell_version:-0}" | sort -V | head -n1)" = 2.2 ] || warn "Dux Shell ${shell_version:-?}: made for 2.2, some details may look different."
say "Hyprland $version, Dux Shell ${shell_version:-?}"

# ---------------------------------------------------------------- cursor and configs

icons_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
cursor=
for dir in /usr/share/icons "$icons_dir" ~/.icons; do
    [ -d "$dir/Bibata-Modern-Classic" ] && cursor=$dir
done
if [ -z "$cursor" ]; then
    say "Bibata cursor (from its GitHub release)"
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    if has curl && curl -fsSL -o "$tmp/cursor.tar.xz" "$BIBATA_URL" &&
        echo "$BIBATA_SHA  $tmp/cursor.tar.xz" | sha256sum -c --quiet; then
        mkdir -p "$icons_dir"
        tar -xJf "$tmp/cursor.tar.xz" -C "$icons_dir"
    else
        warn "could not download the cursor, the default one stays"
    fi
fi

say "Configs"
python3 lib/files.py install

# ---------------------------------------------------------------- result

config="${XDG_CONFIG_HOME:-$HOME/.config}/hypr/hyprland.lua"
if [ -d "${XDG_RUNTIME_DIR:-/nonexistent}" ]; then runtime=$XDG_RUNTIME_DIR; else runtime=$(mktemp -d); fi
if check=$(XDG_RUNTIME_DIR=$runtime Hyprland --verify-config --config "$config" 2>&1) && grep -q "config ok" <<<"$check"; then
    say "Hyprland accepts the config"
else
    warn "Hyprland reports a problem in the config:"
    tail -n 15 <<<"$check" >&2
fi
say "Done. Log out and pick Hyprland on the login screen (or run start-hyprland from a TTY)."
echo "   Super+F1 shows all keybinds. Your own settings: ~/.config/hypr/user.lua"
echo "   Undo: ./install.sh --uninstall"
exit 0
}
