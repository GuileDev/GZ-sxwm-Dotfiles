# GZ-sxwm-Dotfiles

sxwm + picom + polybar setup (X11).

```
.xprofile                         autostart: monitor mode, wallpaper, clipboard daemon, picom
.config/sxwmrc                    sxwm config
.config/sxwm/                     helper scripts (rofi menus, polybar launcher, monitor/mouse setup)
.config/picom/picom.conf          picom config (egl, vsync, original animations)
.config/polybar/config-sxwm.ini   bottom bar
sxwm-tiled-resize.patch           sxwm patch (see below)
```

## Install

```sh
cp -r .config/* ~/.config/
cp .xprofile ~/
```

### sxwm patch

The config uses tiled resize/move features that are not in upstream sxwm:

- `mod + right-drag` on a tiled window resizes inside the layout (the
  master/stack divider follows the pointer) instead of floating it.
- `resize_win_*` on tiled windows changes the master width / stack heights.
- `move_win_*` on tiled windows swaps them with their layout neighbor.

```sh
git clone https://github.com/uint23/sxwm && cd sxwm
git apply /path/to/GZ-sxwm-Dotfiles/sxwm-tiled-resize.patch
make && sudo make install
```

## Things to adjust

- `.config/sxwm/apply-x11-settings.py`: set `OUTPUT`, `WIDTH`, `HEIGHT`,
  `REFRESH` at the top for your monitor (`xrandr` lists output names).
  It also sets a flat (1:1) mouse acceleration profile.
- `sxwmrc`: `motion_throttle` should be >= your refresh rate, or mouse
  drags look choppy. `setxkbmap latam` sets a Latin American keyboard layout.
- Polybar uses the first monitor; set `MONITOR=<output>` to change it.
  For Wi-Fi, change `interface-type = wired` to `wireless`.
- Wallpaper is `<Pictures>/WALLPAPER.png` (`xdg-user-dir PICTURES`).

## Dependencies

sxwm, picom, polybar, rofi, feh, kitty, alacritty, thunar, flameshot,
pavucontrol, arandr, i3lock, xsel, playerctl, brightnessctl, pactl
(PulseAudio/PipeWire), python3, xdg-user-dirs,
a Nerd Font (MesloLGS Nerd Font Mono).
