#!/bin/sh
# Settings menu (rofi): shortcuts to common system tools.
choice=$(printf '%s\n' "Audio" "Display" "Network" "Wallpaper" "Keybinds" "sxwm config" \
  | rofi -dmenu -i -p "Settings")
case "$choice" in
    Audio)         pavucontrol & ;;
    Display)       arandr & ;;
    Network)       alacritty -e nmtui ;;
    Wallpaper)     "$HOME/.config/sxwm/scripts/wallpaper.sh" ;;
    Keybinds)      "$HOME/.config/sxwm/cheatsheet.sh" ;;
    "sxwm config") alacritty -e nano "$HOME/.config/sxwmrc" ;;
esac
