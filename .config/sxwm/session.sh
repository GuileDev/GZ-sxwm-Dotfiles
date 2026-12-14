#!/bin/sh
# Session menu (rofi): lock, suspend, quit sxwm, reboot, power off.
choice=$(printf '%s\n' "Lock" "Suspend" "Quit sxwm" "Reboot" "Power off" \
  | rofi -dmenu -i -p "Session")
case "$choice" in
    Lock)        i3lock ;;
    Suspend)     systemctl suspend ;;
    "Quit sxwm") pkill -x sxwm ;;
    Reboot)      systemctl reboot ;;
    "Power off") systemctl poweroff ;;
esac
