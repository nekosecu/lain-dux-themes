# Lain: a green terminal theme for Dux Shell (DMS) and niri

A complete desktop look inspired by *Serial Experiments Lain*, for [Dux Shell](https://github.com/duxlabs-dev/dux-shell) (DankMaterialShell) on [niri](https://github.com/YaLTeR/niri). It sets the shell colours, bar, dock, corner radius, window borders, terminal colours and a glitched 4K wallpaper.

![Desktop](screenshots/desktop.jpg)

| | |
|---|---|
| ![Terminal](screenshots/terminal.jpg) | ![Wallpaper settings](screenshots/settings.jpg) |

## Install

```bash
git clone https://github.com/nekosecu/lain-dux-themes
cd lain-dux-themes
./install.sh apply
```

No root needed. Later, from the launcher (type `lain`) or the terminal:

```bash
lain-style apply
lain-style apply --layout   # also arranges the bar widgets
lain-style restore          # your previous look
```

Without `--layout` your bar widgets stay where they are.

**Needs:** Dux Shell / DMS 2.x and Python 3.11+. niri, Alacritty and KDE apps are themed when present. Font: IBM Plex Mono; if it is missing, yours is kept. On Arch:

```sh
sudo pacman -S --needed ttf-ibm-plex
```

Text is scaled with Dux's own font scale (1.15), so it follows any display scale.

## Colours only

Add this repository as a DMS registry, then pick **Lain** in the theme browser in Settings:

```bash
dms registry add lain https://github.com/nekosecu/lain-dux-themes
```

It is a dark theme: the light/dark switch keeps the same colours.

## What it changes

- `~/.config/dms/settings.json`: only the appearance keys
- `~/.config/niri/config.kdl`: one `include` line, checked with `niri validate` and taken out if niri rejects it
- `~/.config/alacritty/alacritty.toml`: one more file in `import`
- the KDE colour scheme, if Dux generates one

The old values are saved before the first change. `lain-style restore` puts them back, and `./install.sh --uninstall` also removes the files.

## Wallpaper

[`protocol7.png`](wallpapers/protocol7.png), 3840x2160, made from two real photographs of Japanese streets by 運転太郎 and Max Braun. Sources and changes are in [CREDITS](wallpapers/CREDITS.md).

## Older styles

Version 1 also had Wired, Overexposed and Layer 01. They are still in the [history](https://github.com/nekosecu/lain-dux-themes/tree/aaf8eb9).

## License

Code and colours: [MIT](LICENSE). The wallpaper, and the screenshots that show it: [CC BY-SA 4.0](wallpapers/CREDITS.md). Made with the help of Claude Code. A fan project, not affiliated with the creators of *Serial Experiments Lain*.
