#!/usr/bin/env python3
"""Real mouse and keyboard events for the game under Xvfb (needs python-xlib). Called by the script command `real`.
click fx fy [button 1|3]   move to a place given as fractions of the screen and click
hold button seconds        keep a mouse button pressed
turn dx dy                 move the mouse by pixels (looks around in a match)
key name [seconds]         press a key by its X name: e, b, Escape, space, Shift_L"""
import sys, time
from Xlib import X, XK, display
from Xlib.ext import xtest
d = display.Display(); r = d.screen(); a = sys.argv[1:]
def ev(kind, detail=0, **k): xtest.fake_input(d, kind, detail, **k); d.sync()
if a[0] == 'click':
    x, y = int(float(a[1]) * r.width_in_pixels), int(float(a[2]) * r.height_in_pixels); b = int(a[3]) if len(a) > 3 else 1
    ev(X.MotionNotify, x=x - 3, y=y - 2); time.sleep(.15); ev(X.MotionNotify, x=x, y=y); time.sleep(.4); ev(X.ButtonPress, b); time.sleep(.15); ev(X.ButtonRelease, b)
elif a[0] == 'hold':
    ev(X.ButtonPress, int(a[1])); time.sleep(float(a[2])); ev(X.ButtonRelease, int(a[1]))
elif a[0] == 'turn':
    for i in range(8): ev(X.MotionNotify, 1, x=int(a[1]) // 8, y=int(a[2]) // 8); time.sleep(.04)
elif a[0] == 'key':
    c = d.keysym_to_keycode(XK.string_to_keysym(a[1])); ev(X.KeyPress, c); time.sleep(float(a[2]) if len(a) > 2 else .15); ev(X.KeyRelease, c)
