# Wired Inverse

My everyday [Hyprland](https://hypr.land) setup on top of [Dux Shell](https://github.com/duxlabs-dev/dux-shell). Dark, green, a bit of *Serial Experiments Lain*.

![Desktop](screenshots/desktop.jpg)

Windows sit side by side on an endless strip, and workspaces are stacked above and below it. So left and right is always a window, up and down is always a workspace, whether you use arrows, the wheel or a touchpad. The dock moves out of the way when a window needs the space.

![Windows](screenshots/windows.jpg)

The bar, launcher, notifications and settings share one look, and so do Konsole, Dolphin, btop and other KDE and GTK apps.

| | |
|---|---|
| ![Launcher](screenshots/launcher.jpg) | ![Quick settings](screenshots/quick-settings.jpg) |

## Install

```bash
git clone https://github.com/nekosecu/lain-dux-themes
cd lain-dux-themes
./install.sh
```

Log out, pick Hyprland on the login screen, done.

The script shows what it is going to install and asks first. Your current configs are backed up, and `./install.sh --uninstall` brings them back. To update, run `git pull && ./install.sh`.

It can install everything by itself on Arch, Fedora, openSUSE Tumbleweed, Ubuntu 26.04 and most distros based on them. Anywhere else, install Hyprland 0.55+ and Dux Shell 2.2+ yourself and run `./install.sh --no-packages`.

If you only want the essentials, `--minimal` skips Firefox, the image viewer, the video player and other extras. The full lists are in [`packages/`](packages).

## Keys

`Super+F1` shows all of them. These are enough to start:

| | |
|---|---|
| `Super+Space` | launcher |
| `Super+T` / `E` / `B` | terminal, files, browser |
| `Super+arrows` | move around |
| `Super+Shift+arrows` | move the window |
| `Super+R` | change window width |
| `Super+F` / `Q` | maximize, close |
| `Super+Tab` | see all workspaces |
| `Super+Shift+S` | screenshot |

## Make it yours

Most things can be changed in Settings (`Super+,`). There are two wallpapers, [indigo](wallpapers/lain-indigo.png) and [green](wallpapers/lain-green.png); press `Super+Y` to switch. Keyboard layout, monitors and autostart go in `~/.config/hypr/user.lua`, which updates never touch. If you use another terminal, browser or file manager, the keys will open that one when the default is missing.

## Good to know

- The theme patches the Dux interface at startup. After a big Dux update some details may look stock until the theme catches up, but nothing should break.
- If you also use KDE Plasma, its colors will change too, because KDE apps share one color scheme.
- Something not working? Open an issue and attach the output of `dms doctor` and `hyprctl configerrors`.

## Credits

The wallpapers are made from photos by 運転太郎 and Max Braun. They and the screenshots are [CC BY-SA 4.0](wallpapers/CREDITS.md), the rest is [MIT](LICENSE). Made with the help of Claude Code. This is a fan project, not affiliated with the creators of the anime. The older niri themes are [in the history](https://github.com/nekosecu/lain-dux-themes/tree/1292fe5).

If you like it, use it. Thanks!
