# Lain themes for Dux Shell (DMS) and niri

Two complete desktop looks inspired by *Serial Experiments Lain*, for [Dux Shell](https://github.com/duxlabs-dev/dux-shell) (DankMaterialShell) on [niri](https://github.com/YaLTeR/niri). Each one sets the shell colours, bar, dock, corner radius, window borders and terminal colours, over a glitched 4K wallpaper.

| Theme | Mood |
|---|---|
| **Cyberia** (default) | warm amber, a street lamp at night |
| **Protocol 7** | old green terminal |

![Cyberia](screenshots/cyberia.jpg)

| | |
|---|---|
| ![Desktop](screenshots/desktop.jpg) | ![Terminal](screenshots/terminal.jpg) |
| ![Wallpaper settings](screenshots/settings.jpg) | ![Protocol 7](screenshots/protocol7.jpg) |

## Install

```bash
git clone https://github.com/nekosecu/lain-dux-themes
cd lain-dux-themes
./install.sh apply --layout
```

No root needed. Later, from the launcher (type `lain`) or the terminal:

```bash
lain-style apply                     # Cyberia
lain-style apply protocol7
lain-style apply cyberia --wide      # the wide-lens wallpaper
lain-style apply cyberia --layout    # also arranges the bar as in the screenshots
lain-style restore                   # your previous look
```

Without `--layout` your bar widgets stay where they are.

## Bar widgets

`--layout` adds two small plugins from [`plugins/`](plugins):

- **lainStack**: workspaces stacked top to bottom, as niri arranges them. Click or scroll to switch.
- **lainColumns**: the focused app with one dot per window on the workspace, so you can see how far you can scroll left and right.

## Optional tweaks

Not applied by the installer:

- Firefox: if the orange address-bar links are hard to read, put `.urlbar, .urlbarView { --link-color: color-mix(in srgb, AccentColor 30%, FieldText) !important; }` in `chrome/userChrome.css` and enable `toolkit.legacyUserProfileCustomizations.stylesheets`.
- Dolphin: folders with previews stay blue. Turn off **Folders** in Configure Dolphin → Interface → Previews.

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

Both variants are dark: the light/dark switch keeps the same colours.

## What it changes

- `~/.config/dms/settings.json`: only the appearance keys
- `~/.config/niri/config.kdl`: one `include` line, checked with `niri validate` and taken out if niri rejects it
- `~/.config/alacritty/alacritty.toml`: one more file in `import`
- the KDE colour scheme, if Dux generates one

The old values are saved before the first change. `lain-style restore` puts them back, and `./install.sh --uninstall` also removes the files.

## Wallpapers

Both are 3840x2160 and made from two real photographs of Japanese streets by 運転太郎 and Max Braun. Sources and changes are in [CREDITS](wallpapers/CREDITS.md).

- [`lain.png`](wallpapers/lain.png): the default
- [`lain-wide.png`](wallpapers/lain-wide.png): the same scene through a wider lens, with a smaller moon

## Older styles

Version 1 also had Wired, Overexposed and Layer 01. They are still in the [history](https://github.com/nekosecu/lain-dux-themes/tree/aaf8eb9).

## License

Code and colours: [MIT](LICENSE). The wallpapers, and the screenshots that show them: [CC BY-SA 4.0](wallpapers/CREDITS.md). Made with the help of Claude Code. A fan project, not affiliated with the creators of *Serial Experiments Lain*.
