#!/bin/sh
# Launch polybar (bottom bar) with the sxwm config, killing any old instance.
# Uses internal/xworkspaces (EWMH _NET_CURRENT_DESKTOP), which sxwm supports.
# Optional: MONITOR=<output> to pick a monitor (default: first one).
killall polybar 2>/dev/null
sleep 0.3
polybar -c "$HOME/.config/polybar/config-sxwm.ini" main >/tmp/polybar.log 2>&1 &
