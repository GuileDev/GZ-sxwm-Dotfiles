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
## Dependencies

sxwm, picom, polybar, rofi, feh, kitty, alacritty, thunar, flameshot,
pavucontrol, arandr, i3lock, xsel, playerctl, brightnessctl, pactl
(PulseAudio/PipeWire), python3, xdg-user-dirs,
a Nerd Font (MesloLGS Nerd Font Mono).
