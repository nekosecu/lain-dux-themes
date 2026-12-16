# Lain themes for Dux Shell (DMS) and niri

Four complete desktop styles inspired by *Serial Experiments Lain*, for [Dux Shell](https://github.com/duxlabs-dev/dux-shell) (DankMaterialShell) on [niri](https://github.com/YaLTeR/niri). Each one sets the shell colours, bar, dock, corner radius, window borders, terminal colours and its own 4K wallpaper.

![All four styles](screenshots/all.jpg)

| Style | Mood | Mode |
|---|---|---|
| **Wired** | blue night | dark |
| **Overexposed** | washed-out daylight | light |
| **Protocol 7** | old green terminal | dark |
| **Layer 01** | beige paper and ink | light |

Text contrast is WCAG AA or better in all four.

## Install

```bash
git clone https://github.com/nekosecu/lain-dux-themes
cd lain-dux-themes
./install.sh wired
```

No root needed. Switch later from the launcher (type `lain`) or the terminal:

```bash
lain-style list
lain-style apply protocol7
lain-style apply layer01 --layout   # also arranges the bar widgets
lain-style restore                  # your previous look
```

Without `--layout` your bar widgets stay where they are.

**Needs:** Dux Shell / DMS 2.x and Python 3.11+. niri, Alacritty and KDE apps are themed when present. Fonts: Adwaita Sans, Adwaita Mono, Noto Serif; a missing font is skipped.

## Colours only

Add this repository as a DMS registry, then pick **Lain** in the theme browser in Settings:

```bash
dms registry add lain https://github.com/nekosecu/lain-dux-themes
```

Each variant follows the light/dark switch: Wired / Overexposed, and Protocol 7 / Layer 01.

## What it changes

- `~/.config/dms/settings.json`: only the appearance keys
- `~/.config/niri/config.kdl`: one `include` line, checked with `niri validate` and taken out if niri rejects it
- `~/.config/alacritty/alacritty.toml`: one more file in `import`
- the KDE colour scheme, if Dux generates one

The old values are saved before the first change. `lain-style restore` puts them back, and `./install.sh --uninstall` also removes the files.

## Wallpapers

Drawn by [`draw-wallpaper.py`](draw-wallpaper.py), so you can change the colours in `styles.json` and render your own. `--clean` leaves out grain and scanlines, which helps if you stream your desktop.

| | |
|---|---|
| ![Wired](screenshots/wired.jpg) | ![Overexposed](screenshots/overexposed.jpg) |
| ![Protocol 7](screenshots/protocol7.jpg) | ![Layer 01](screenshots/layer01.jpg) |

## По-русски

Четыре стиля по мотивам «Экспериментов Лэйн» для Dux Shell и niri. Установка: `./install.sh wired`, переключение: `lain` в меню запуска, вернуть как было: `lain-style restore`.

## License

[MIT](LICENSE), wallpapers included. Made with the help of Claude Code. A fan project, not affiliated with the creators of *Serial Experiments Lain*.
