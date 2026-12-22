# Wired Inverse

A dark green theme for [Hyprland](https://hypr.land) and [Dux Shell](https://github.com/duxlabs-dev/dux-shell), inspired by *Serial Experiments Lain*. Made for everyday use, not just for screenshots.

![Desktop](screenshots/desktop.jpg)

| | |
|---|---|
| ![Windows](screenshots/windows.jpg) | ![Launcher](screenshots/launcher.jpg) |
| ![Quick settings](screenshots/quick-settings.jpg) | ![Settings](screenshots/settings.jpg) |

## Install

```bash
git clone https://github.com/nekosecu/lain-dux-themes
cd lain-dux-themes
./install.sh
```

Then log out and pick **Hyprland** on the login screen.

The script installs the packages, backs up your configs, copies the theme and checks that Hyprland accepts it. It shows the package list and asks before installing.

| System | |
|---|---|
| Arch, CachyOS, EndeavourOS, Manjaro | everything is installed for you |
| Fedora | same, adds 3 COPR repositories |
| openSUSE Tumbleweed | same, adds 2 OBS repositories |
| Ubuntu 26.04+ | same, adds 3 PPAs |
| Anything else | install Hyprland 0.55+ and Dux Shell 2.2+ yourself, then `./install.sh --no-packages` |

Options: `--minimal` skips the recommended apps, `--no-packages` sets up only the configs.

**Update:** `git pull && ./install.sh`. Your `user.lua` and keybinds are kept.

**Undo:** `./install.sh --uninstall` puts your previous configs back. Packages stay.

## What you get

- Windows on an endless strip: left and right are windows, up and down are workspaces. Arrows, wheel and touchpad all follow this rule.
- Bar, dock, launcher, notifications, lock screen, clipboard history and screenshots in one style.
- The dock hides when a window needs the space.
- Konsole, Dolphin, btop, GTK and KDE apps in the same colors, with readable folder icons.
- Three wallpapers: indigo, blue and mono.

## Keys

| | |
|---|---|
| `Super+F1` | all keybinds |
| `Super+Space` | launcher |
| `Super+T` / `E` / `B` | terminal / files / browser |
| `Super+←` `→` | previous / next window |
| `Super+↑` `↓` | previous / next workspace |
| `Super+Shift+arrows` | move the window |
| `Super+R` | window width: 1/3, 1/2, 2/3, full |
| `Super+F` | maximize |
| `Super+Q` | close |
| `Super+Tab` | overview |
| `Super+A` | quick settings |
| `Super+V` | clipboard history |
| `Super+Shift+S` | screenshot of an area |

## Your settings

Keyboard layout, monitors, autostart and any overrides go in `~/.config/hypr/user.lua`. Everything else is in Settings (`Super+,`).

Konsole, Dolphin and Firefox are the defaults. If you do not have them, the keybinds open what you have.

## Packages

The full lists are in [`packages/`](packages). The main ones:

- **Needed:** hyprland, dux-shell (`dms` outside Arch), xdg-desktop-portal-hyprland, python
- **For the full look:** konsole, dolphin, breeze-icons, plasma-integration, matugen, btop, Adwaita Sans, IBM Plex Mono, Bibata cursor
- **Recommended apps:** firefox, gwenview, okular, haruna, ark, cava

## If something is off

- **The shell looks like plain Dux:** the theme patches Dux's interface at start. After a big Dux update some patches may stop fitting; those are skipped and the rest still works. `git pull && ./install.sh` gets the fixes.
- **KDE Plasma changed colors too:** Plasma and Dolphin share one color setting. Pick another scheme in System Settings, or undo the install.
- **Anything else:** open an issue with the output of `dms doctor` and `hyprctl configerrors`.

## Credits

Code and colors: [MIT](LICENSE). Wallpapers and the screenshots showing them: [CC BY-SA 4.0](wallpapers/CREDITS.md), made from photos by 運転太郎 and Max Braun. Made with the help of Claude Code. A fan project, not affiliated with the creators of *Serial Experiments Lain*.

The older themes for niri are [in the history](https://github.com/nekosecu/lain-dux-themes/tree/1292fe5).

That's it. If you like it, use it. Thanks!
