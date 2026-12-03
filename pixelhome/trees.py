"""The living room trees: a model of each string's pixels, read from homes/<id>/trees.json, plus test patterns.

Each tree's string starts at the bottom and spirals up to the tip. Until the trees are scanned and mapped, a tree is a
cone (its width at the bottom, the heights of its lowest pixel and its tip) and its pixels sit evenly along a spiral
on that cone, `turns` times round from the bottom up. Node index k is the k-th pixel in WLED's order: the trees one
after another as trees.json lists them, each from the bottom of its string.

Coordinates: x across the room as the camera sees it, y up from the floor, +z toward the camera. A pixel's angle
round its tree is 0 facing the camera; spin 1 turns from there toward +x (the camera's right).
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from .fx import DT, nframes, hexc, light, perc
from .sparkle import Twinkle


def spiral(n, bottom, top, width, turns, start=0.0, spin=1):
    """n points evenly spaced along a spiral on a cone, from the bottom up -> (pos (n,3) about the axis, u (n,), angle (n,)).
    u is each point's distance along the spiral as a fraction of its length."""
    s = np.linspace(0, 1, 20000)
    y = bottom + s * (top - bottom)
    r = width / 2 * (1 - s)
    a = np.radians(start) + spin * 2 * np.pi * turns * s
    p = np.stack([r * np.sin(a), y, r * np.cos(a)], 1)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u = np.linspace(0, 1, n)
    at = np.interp(u * d[-1], d, s)
    ya, ra = bottom + at * (top - bottom), width / 2 * (1 - at)
    aa = np.radians(start) + spin * 2 * np.pi * turns * at
    return np.stack([ra * np.sin(aa), ya, ra * np.cos(aa)], 1), u, aa


class Trees:
    def __init__(self, directory):
        self.dir = os.path.abspath(directory)
        with open(os.path.join(self.dir, 'trees.json')) as f:
            self.spec = json.load(f)
        self.name = self.spec['name']
        self.controller = self.spec['controller']
        self.names = [t['name'] for t in self.spec['trees']]
        self.seg, pos, u, ang, tree, hn = {}, [], [], [], [], []
        first = 0
        for i, t in enumerate(self.spec['trees']):
            n = t['pixels']
            p, uu, aa = spiral(n, t['bottom'], t['top'], t['width'], t['turns'], t.get('start', 0), t.get('spin', 1))
            p[:, 0] += t['centre'][0]
            p[:, 2] += t['centre'][1]
            self.seg[t['name']] = np.arange(first, first + n)
            pos.append(p); u.append(uu); ang.append(aa); tree.append(np.full(n, i))
            hn.append((p[:, 1] - t['bottom']) / (t['top'] - t['bottom']))
            first += n
        self.N = first
        self.channels = self.N * 3
        self.pos = np.concatenate(pos)
        self.u = np.concatenate(u)           # 0..1 along its own string, bottom to tip
        self.ang = np.concatenate(ang)       # radians round its tree, 0 facing the camera
        self.tree = np.concatenate(tree)     # which tree, as an index into names
        self.hn = np.concatenate(hn)         # 0..1 up its own tree
        self.top = max(t['top'] for t in self.spec['trees'])
        self.y = self.pos[:, 1] / self.top   # 0..1 up the room, the same scale for every tree

    def facing(self):
        """How much each pixel faces the camera, 0 (back) .. 1 (front)."""
        return (1 + np.cos(self.ang)) / 2


# ---------------------------------------------------------------------------
# A picture of the model: front view (as the camera sees it) beside a top view (the camera at the bottom).

def still(T, frame, path, label=''):
    """frame: (N,3) PWM. Pixels facing away from the camera are drawn dimmer in the front view."""
    pad, scale = 24, 6
    x, y, z = T.pos[:, 0], T.pos[:, 1], T.pos[:, 2]
    x0, x1 = x.min() - 6, x.max() + 6
    z0, z1 = z.min() - 6, z.max() + 6
    fw, fh = int((x1 - x0) * scale) + 2 * pad, int((T.top + 8) * scale) + 2 * pad
    th = int((z1 - z0) * scale) + 2 * pad
    front = _splat(fw, fh, pad + (x - x0) * scale, fh - pad - y * scale, frame * (0.35 + 0.65 * T.facing())[:, None])
    top = _splat(fw, th, pad + (x - x0) * scale, pad + (z - z0) * scale, frame)
    sheet = Image.new('RGB', (2 * fw, max(fh, th)))
    sheet.paste(front, (0, 0))
    sheet.paste(top, (fw, 0))
    d = ImageDraw.Draw(sheet)
    for t in T.spec['trees']:
        cx, cz = pad + (t['centre'][0] - x0) * scale, pad + (t['centre'][1] - z0) * scale
        r = t['width'] / 2 * scale
        yb, yt = fh - pad - t['bottom'] * scale, fh - pad - t['top'] * scale
        d.line([(cx - r, yb), (cx, yt), (cx + r, yb)], fill=(40, 40, 46))
        d.ellipse([fw + cx - r, cz - r, fw + cx + r, cz + r], outline=(40, 40, 46))
        d.text((cx - 18, yb + 6), t['name'], fill=(150, 140, 130))
    d.text((8, 6), f'front: {label}' if label else 'front', fill=(160, 150, 140))
    d.text((fw + 8, 6), 'from above, camera at the bottom', fill=(160, 150, 140))
    sheet.save(path)


def _splat(w, h, sx, sy, rgb):
    img = np.zeros((h, w, 3))
    r = 14
    oy, ox = np.mgrid[-r:r + 1, -r:r + 1]
    for k in np.argsort(-rgb.sum(1)):
        cx, cy = int(round(sx[k])), int(round(sy[k]))
        d2 = (ox + cx - sx[k]) ** 2 + (oy + cy - sy[k]) ** 2
        g = np.exp(-d2 / (2 * 1.4 ** 2)) + 0.15 * np.exp(-d2 / (2 * 4 ** 2))
        ys, xs = oy + cy, ox + cx
        ok = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
        img[ys[ok], xs[ok]] += g[ok][:, None] * rgb[k]
    return Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))


def model_frame(T):
    """Each tree in its own colour, dim at the bottom of its string and bright at the tip: shows the spiral's order."""
    cols = [hexc('#ff3b2f'), hexc('#2fd05a'), hexc('#ffb02e')]
    out = np.zeros((T.N, 3))
    for i in range(len(T.names)):
        k = T.tree == i
        out[k] = light(cols[i % 3], 0.25 + 0.75 * T.u[k])
    return out


# ---------------------------------------------------------------------------
# Test patterns, (F, N, 3) PWM like a sequence's render(), for checking the model against the real trees.

def pattern_trees(T, seconds=20, seed=1):
    """Each tree its own colour (red, green, gold in trees.json order), with a slow twinkle."""
    cols = [hexc('#ff2a1a'), hexc('#18c040'), hexc('#ffa020')]
    base = np.array([cols[i % 3] for i in T.tree])
    tw = Twinkle(T.N, seed, rate=0.5)
    return np.array([base * perc(0.55 + 0.45 * tw(f * DT, 0.35))[:, None] for f in range(nframes(seconds))])


def pattern_sweep(T, seconds=24, seed=1):
    """A band climbing all three trees together by height above the floor, a new colour each pass. If the model is
    right, the band is level across the trees and climbs each one evenly."""
    cols = [hexc('#ff2a1a'), hexc('#18c040'), hexc('#2f6bff'), hexc('#ffa020')]
    period = 4.0
    out = []
    for f in range(nframes(seconds)):
        t = f * DT
        k, ph = int(t // period), (t % period) / period
        c = ph * 1.3 - 0.15
        band = np.exp(-((T.y - c) / 0.07) ** 2)
        out.append(light(cols[k % 4], 0.12 + 0.88 * band))
    return np.array(out)


def pattern_chase(T, seconds=24, seed=1):
    """A comet up each string from the bottom to the tip, every tree in the same time: watch it go round to count the
    turns and see which way the string winds."""
    period = 6.0
    out = []
    for f in range(nframes(seconds)):
        head = (f * DT % period) / period
        tail = np.clip(1 - (head - T.u) / 0.06, 0, 1) * (T.u <= head)
        frame = light(hexc('#fff4e0'), 0.06 + 0.94 * tail ** 2)
        frame[T.u == 0] = light(hexc('#ff2a1a'), 1.0)      # each string's first pixel, red
        out.append(frame)
    return np.array(out)


def pattern_off(T, seconds=1, seed=1):
    """Black, then WLED goes back to its own effects 2.5 s later."""
    return np.zeros((nframes(seconds), T.N, 3))


PATTERNS = {'trees': pattern_trees, 'sweep': pattern_sweep, 'chase': pattern_chase, 'off': pattern_off}
