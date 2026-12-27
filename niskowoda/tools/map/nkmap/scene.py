"""World -> renderable scene, cameras, images."""
import ctypes as C, math
import numpy as np
from . import native
from .assets import Assets
from .world import X0, Y0, Z0, SX, SY, SZ

LOOKS = {   # sky top, horizon, fog colour, fog start, fog end, brightness, ambient
    'day': ((.42, .60, .78), (.78, .87, .88), (.76, .85, .86), 96, 260, 1.0, .03),
    'dawn': ((.50, .60, .74), (.93, .86, .80), (.86, .84, .82), 80, 240, .92, .03),
    'crypt': ((.05, .09, .12), (.06, .11, .14), (.06, .11, .14), 24, 60, .9, .10),
    'storm': ((.20, .28, .30), (.42, .50, .48), (.40, .49, .47), 60, 200, .72, .03),
}


class Scene:
    def __init__(self, w):
        self.w = w
        pal = w.pal
        self.assets = Assets()
        self.baked = self.assets.bake_palette(pal)
        self.op = pal.occludes()[w.a].astype(np.uint8)
        self.sky, self.blk = native.light(self.op, pal.light()[w.a])
        self.a = np.ascontiguousarray(w.a, np.uint16)
        self.boxes = np.zeros((0, 10), np.float32)

    def _struct(self, look, sun):
        L = LOOKS[look]
        b = self.baked
        s = native.Scene()
        s.sx, s.sy, s.sz, s.x0, s.y0, s.z0 = SX, SY, SZ, X0, Y0, Z0
        self._keep = [self.a, b['vstart'], b['vcount'], b['m'], b['q'], b['tex'], self.op, self.sky, self.blk]
        for k, arr in zip(('a', 'vstart', 'vcount', 'm', 'q', 'tex', 'op', 'sky', 'blk'), self._keep):
            setattr(s, k, arr.ctypes.data)
        s.sky_top[:], s.sky_hor[:], s.fog[:] = L[0], L[1], L[2]
        s.fog0, s.fog1, s.bright, s.ambient = L[3], L[4], L[5], L[6]
        v = np.array([-.35, .80, .45])
        s.sun[:] = v / np.linalg.norm(v)
        s.sun_amt = sun
        bx = np.ascontiguousarray(self.boxes, np.float32).copy()
        bx[:, [0, 3]] -= X0
        bx[:, [1, 4]] -= Y0
        bx[:, [2, 5]] -= Z0
        self._keep.append(bx)
        s.nbox, s.box = len(bx), bx.ctypes.data
        return s

    def shot(self, pos, target, size=(1280, 720), fov=70, look='day', sun=0.0, ss=1, ortho=None, up=(0, 1, 0)):
        """Perspective picture (fov = vertical degrees, vanilla default 70). ortho = half height in blocks."""
        W, H = size
        p, t = np.array(pos, float), np.array(target, float)
        f = t - p
        f /= np.linalg.norm(f)
        r = np.cross(f, np.array(up, float))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        cam = np.concatenate([p, r, u, f]).astype(np.float32)
        out = np.zeros((H, W, 3), np.uint8)
        s = self._struct(look, sun)
        native.lib.render(C.byref(s), W, H, native.ptr(cam), C.c_float(math.tan(math.radians(fov / 2)) if ortho is None else ortho), int(ortho is not None), ss, native.ptr(out), None)
        return out
