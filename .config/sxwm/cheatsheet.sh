#!/bin/sh
# Keybind cheatsheet: reads bind/call/workspace lines from ~/.config/sxwmrc
# and shows them in rofi.
cfg="$HOME/.config/sxwmrc"
grep -E '^[[:space:]]*(bind|call|workspace)[[:space:]]*:' "$cfg" \
  | sed -E 's/^[[:space:]]*[a-z]+[[:space:]]*:[[:space:]]*//; s/[[:space:]]*:[[:space:]]*/  ->  /' \
  | rofi -dmenu -i -p "sxwm keybinds (Esc to close)" >/dev/null 2>&1
