#!/usr/bin/env python3
"""Simple X11 clipboard history (xsel + rofi).

Usage:
  clipboard.py daemon   # watch the clipboard (xsel) and save history
  clipboard.py menu     # show history in rofi; the chosen entry is copied back

History: ~/.local/state/sxwm-clipboard/history.jsonl (max 100, newest first)
"""
import json
import os
import subprocess
import sys
import time

STATE = os.path.expanduser("~/.local/state/sxwm-clipboard")
HIST = os.path.join(STATE, "history.jsonl")
PIDFILE = os.path.join(STATE, "daemon.pid")
MAX_ENTRIES = 100
MAX_BYTES = 100_000


def xsel_get():
    try:
        r = subprocess.run(["xsel", "--clipboard", "--output"],
                           capture_output=True, timeout=5)
        return r.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def xsel_set(text):
    subprocess.run(["xsel", "--clipboard", "--input"],
                   input=text.encode(), check=False)


def load():
    entries = []
    try:
        with open(HIST, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    except FileNotFoundError:
        pass
    return entries


def save(entries):
    os.makedirs(STATE, exist_ok=True)
    tmp = HIST + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for e in entries[:MAX_ENTRIES]:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    os.replace(tmp, HIST)


def daemon():
    os.makedirs(STATE, exist_ok=True)
    # single daemon: exit if the saved pid is still alive
    try:
        with open(PIDFILE) as f:
            old = int(f.read().strip())
        os.kill(old, 0)
        return
    except Exception:
        pass
    with open(PIDFILE, "w") as f:
        f.write(str(os.getpid()))
    entries = load()
    last = xsel_get()
    if last and len(last.encode()) <= MAX_BYTES and last not in entries:
        entries.insert(0, last)
        save(entries)
    while True:
        time.sleep(0.4)
        cur = xsel_get()
        if cur and cur != last and len(cur.encode()) <= MAX_BYTES:
            last = cur
            entries = [e for e in entries if e != cur]
            entries.insert(0, cur)
            save(entries[:MAX_ENTRIES])


def menu():
    entries = load()
    if not entries:
        entries = [xsel_get()] if xsel_get() else []
    display = {}
    lines = []
    for i, e in enumerate(entries):
        label = e.splitlines()[0] if e.splitlines() else e
        label = (label[:120] + "…") if len(label) > 120 else label
        label = f"{label}   ·{i}"
        display[label] = e
        lines.append(label)
    r = subprocess.run(["rofi", "-dmenu", "-i", "-p", "Clipboard"],
                       input="\n".join(lines), capture_output=True, text=True)
    choice = r.stdout.strip()
    if choice in display:
        xsel_set(display[choice])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "menu":
        menu()
    else:
        daemon()
