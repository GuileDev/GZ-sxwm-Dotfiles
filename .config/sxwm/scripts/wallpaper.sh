#!/bin/sh
# Wallpaper picker: choose an image from your Pictures folder in rofi,
# then apply it with feh.
dir="$(xdg-user-dir PICTURES 2>/dev/null || echo "$HOME/Pictures")"
sel=$(cd "$dir" && ls *.png *.jpg *.jpeg *.webp 2>/dev/null \
  | rofi -dmenu -i -p "Wallpaper")
[ -n "$sel" ] && feh --bg-fill "$dir/$sel"
