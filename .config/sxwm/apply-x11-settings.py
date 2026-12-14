#!/usr/bin/env python3
"""Apply monitor mode + flat mouse acceleration on X11.

  - Sets OUTPUT to WIDTH x HEIGHT at the mode closest to REFRESH Hz.
  - Sets every libinput pointer to the "flat" accel profile (1:1, no accel).

Talks to libXrandr/libXi/libX11 directly (no xrandr/xset needed).
Idempotent: safe to run on every login / WM reload.

EDIT THE VALUES BELOW FOR YOUR MONITOR (see `xrandr` for output names).
"""
import ctypes

OUTPUT = b"HDMI-0"   # output name, as shown by `xrandr`
WIDTH = 1920
HEIGHT = 1080
REFRESH = 143.999    # target refresh rate in Hz

U = ctypes.c_ulong
I = ctypes.c_int
L = ctypes.c_long
UI = ctypes.c_uint

xr = ctypes.CDLL("libXrandr.so.2")
x11 = ctypes.CDLL("libX11.so.6")
xi = ctypes.CDLL("libXi.so.6")

x11.XOpenDisplay.restype = ctypes.c_void_p
x11.XInternAtom.restype = U
x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
x11.XDefaultRootWindow.restype = U
xr.XRRGetScreenResources.restype = ctypes.c_void_p
xr.XRRGetScreenResources.argtypes = [ctypes.c_void_p, U]
xr.XRRGetOutputInfo.restype = ctypes.c_void_p
xr.XRRGetOutputInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, U]
xr.XRRGetCrtcInfo.restype = ctypes.c_void_p
xr.XRRGetCrtcInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, U]
xr.XRRSetCrtcConfig.argtypes = [ctypes.c_void_p, ctypes.c_void_p, U, U, I, I, U, I,
                                 ctypes.POINTER(U), I]
xr.XRRSetCrtcConfig.restype = I
x11.XChangePointerControl.argtypes = [ctypes.c_void_p, I, I, I, I, I]
x11.XGetPointerControl.argtypes = [ctypes.c_void_p, ctypes.POINTER(I),
                                    ctypes.POINTER(I), ctypes.POINTER(I)]
x11.XSync.argtypes = [ctypes.c_void_p, I]

x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
d = ctypes.c_void_p(x11.XOpenDisplay(None))  # uses $DISPLAY
if not d:
    raise SystemExit("cannot open X display")
root = x11.XDefaultRootWindow(d)


class ModeInfo(ctypes.Structure):
    _fields_ = [('id', U), ('width', UI), ('height', UI), ('dotClock', U),
                ('hSyncStart', UI), ('hSyncEnd', UI), ('hTotal', UI), ('hSkew', UI),
                ('vSyncStart', UI), ('vSyncEnd', UI), ('vTotal', UI),
                ('name', ctypes.c_char_p), ('nameLength', UI), ('flags', U)]


class Res(ctypes.Structure):
    _fields_ = [('timestamp', U), ('configTimestamp', U), ('ncrtc', I),
                ('crtcs', ctypes.POINTER(U)), ('noutput', I),
                ('outputs', ctypes.POINTER(U)), ('nmode', I),
                ('modes', ctypes.POINTER(ModeInfo))]


class OI(ctypes.Structure):
    _fields_ = [('timestamp', U), ('crtc', U), ('name', ctypes.c_char_p),
                ('nameLen', I), ('mm_width', U), ('mm_height', U),
                ('connection', I), ('subpixel', I), ('ncrtc', I),
                ('crtcs', ctypes.POINTER(U)), ('nclone', I),
                ('clones', ctypes.POINTER(U)), ('nmode', I),
                ('npreferred', I), ('modes', ctypes.POINTER(U))]


class CrtcInfo(ctypes.Structure):
    _fields_ = [('timestamp', U), ('x', I), ('y', I), ('width', UI), ('height', UI),
                ('mode', U), ('rotation', I), ('noutput', I),
                ('outputs', ctypes.POINTER(U)), ('rotations', I),
                ('npossible', I), ('possible', ctypes.POINTER(U))]


def hz(m):
    return m.dotClock / (m.hTotal * m.vTotal)


# --- Monitor: OUTPUT at WIDTHxHEIGHT@REFRESH -----------------------------------
# Verifies at the end that the CRTC is in the target mode: if OUTPUT is
# missing or the mode didn't apply, exit 1 so the caller (retry loop in
# ~/.xprofile) tries again.
def find_output(resp):
    rr = ctypes.cast(resp, ctypes.POINTER(Res)).contents
    for i in range(rr.noutput):
        oi = ctypes.cast(xr.XRRGetOutputInfo(d, ctypes.c_void_p(resp), U(rr.outputs[i])),
                         ctypes.POINTER(OI)).contents
        if oi.name == OUTPUT and oi.crtc:
            ci = ctypes.cast(xr.XRRGetCrtcInfo(d, ctypes.c_void_p(resp), U(oi.crtc)),
                             ctypes.POINTER(CrtcInfo)).contents
            return oi, ci
    return None, None


resp = xr.XRRGetScreenResources(d, U(root))
r = ctypes.cast(resp, ctypes.POINTER(Res)).contents
modes = [r.modes[k] for k in range(r.nmode)]
name = OUTPUT.decode()
target = min((m for m in modes if m.width == WIDTH and m.height == HEIGHT),
             key=lambda m: abs(hz(m) - REFRESH))
oi, ci = find_output(resp)
if oi is None:
    raise SystemExit(f"{name} not found/connected")
if ci.mode != target.id:
    outs = (U * ci.noutput)(*[ci.outputs[j] for j in range(ci.noutput)])
    st = xr.XRRSetCrtcConfig(d, ctypes.c_void_p(resp), U(oi.crtc),
                             U(r.timestamp), I(ci.x), I(ci.y),
                             U(target.id), I(ci.rotation), outs, I(ci.noutput))
    print(f"{name} -> {WIDTH}x{HEIGHT}@{hz(target):.3f}Hz pos={ci.x},{ci.y} status={st}")
else:
    print(f"{name} already at {WIDTH}x{HEIGHT}@{hz(target):.3f}Hz")

resp2 = xr.XRRGetScreenResources(d, U(root))
r2 = ctypes.cast(resp2, ctypes.POINTER(Res)).contents
_, ci2 = find_output(resp2)
cur_mode = next((m for m in (r2.modes[k] for k in range(r2.nmode))
                 if m.id == ci2.mode), None)
if cur_mode is None:
    raise SystemExit(f"{name}: no active mode after applying")
if abs(hz(cur_mode) - REFRESH) > 1:
    raise SystemExit(f"{name} is not at {REFRESH:.0f}Hz (current: "
                     f"{cur_mode.width}x{cur_mode.height}@{hz(cur_mode):.3f}Hz)")
print(f"verified: {name} @ {hz(cur_mode):.3f}Hz OK")

# --- Legacy X pointer: accel 1/1, threshold 0 (= 1:1, no acceleration) -------
# Note: a literal 0/0 (as in `xset m 0 0`) is invalid in X11 (BadValue).
x11.XChangePointerControl(d, 1, 1, 1, 1, 0)
a, b, t = I(), I(), I()
x11.XGetPointerControl(d, ctypes.byref(a), ctypes.byref(b), ctypes.byref(t))
print(f"pointer control accel={a.value}/{b.value} threshold={t.value}")

# --- libinput: flat accel profile, speed 0.0 ----------------------------------
# X11 property "libinput Accel Profile Enabled", values
# (adaptive, flat, custom) = (0, 1, 0). Accel Speed is already 0.0 by default.
class DevInfo(ctypes.Structure):
    _fields_ = [('deviceid', I), ('name', ctypes.c_char_p), ('use', I),
                ('attachment', I), ('enabled', I), ('num_classes', I),
                ('classes', ctypes.POINTER(ctypes.c_void_p))]


xi.XIQueryDevice.restype = ctypes.POINTER(DevInfo)
xi.XIQueryDevice.argtypes = [ctypes.c_void_p, I, ctypes.POINTER(I)]
xi.XIListProperties.restype = ctypes.POINTER(U)
xi.XIListProperties.argtypes = [ctypes.c_void_p, I, ctypes.POINTER(I)]
xi.XIGetProperty.argtypes = [ctypes.c_void_p, I, U, L, L, I, U, ctypes.POINTER(U),
                              ctypes.POINTER(I), ctypes.POINTER(U), ctypes.POINTER(U),
                              ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte))]
xi.XIGetProperty.restype = I
xi.XIChangeProperty.argtypes = [ctypes.c_void_p, I, U, U, I, I,
                                 ctypes.POINTER(ctypes.c_ubyte), I]
x11.XGetAtomName.restype = ctypes.c_char_p
x11.XGetAtomName.argtypes = [ctypes.c_void_p, U]

PROFILE = b"libinput Accel Profile Enabled"
atom_profile = x11.XInternAtom(d, PROFILE, 0)
n = I()
devs = xi.XIQueryDevice(d, 0, ctypes.byref(n))  # 0 = XIAllDevices
for i in range(n.value):
    dev = devs[i]
    if dev.use not in (1, 3):  # XIMasterPointer / XISlavePointer
        continue
    np_ = I()
    props = xi.XIListProperties(d, dev.deviceid, ctypes.byref(np_))
    if not props or atom_profile not in [props[j] for j in range(np_.value)]:
        continue
    atype, fmt, nitems = U(), I(), U()
    bafter = U()
    data = ctypes.POINTER(ctypes.c_ubyte)()
    st = xi.XIGetProperty(d, dev.deviceid, atom_profile, 0, 16, 0, U(0),
                          ctypes.byref(atype), ctypes.byref(fmt),
                          ctypes.byref(nitems), ctypes.byref(bafter),
                          ctypes.byref(data))
    cur = [data[j] for j in range(nitems.value)] if data else []
    if data:
        x11.XFree(ctypes.c_void_p(ctypes.cast(data, ctypes.c_void_p).value))
    want = ([0, 1, 0] + [0] * max(0, nitems.value - 3))[:nitems.value] or [0, 1]
    if cur != want:
        buf = (ctypes.c_ubyte * len(want))(*want)
        xi.XIChangeProperty(d, dev.deviceid, atom_profile, U(atype.value),
                            fmt.value, 0, buf, len(want))
        print(f"dev {dev.deviceid} ({dev.name.decode() if dev.name else '?'}): "
              f"accel profile {cur} -> {want} (flat)")
    else:
        print(f"dev {dev.deviceid}: accel profile already flat {cur}")

x11.XSync(d, 0)
