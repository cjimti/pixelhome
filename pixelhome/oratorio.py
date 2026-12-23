"""What the Messiah pieces share: saturated colour that moves with the notes, over the whole house.

- `cycle()`: a palette wrapped round a coordinate, as panes with soft or hard edges, or as a smooth gradient.
- `over()`: lay a colour over a frame by how much it covers, so colours replace each other and stay saturated; adding
  them, as `light()` is usually used, turns everything white.
- `Onsets`: a part's notes as a clock: which note is sounding, how long since it began, how many have begun.
- `from_porch()`: how far every pixel is from the middle of Porch Front. `finish()`: no strobing
  (`steady()`), the fade at the end, and the porch light.
- `rings()`: a ring of light leaving a point for every note. `shake()`: blocks of pixels swapping places on every note.
"""
import numpy as np

from .carols import porch_light
from .fx import DT, perc, smoothstep


def cycle(colours, x, soft=1.0):
    """The colour at position x of a palette that repeats every len(colours): soft 1 is a smooth gradient, 0 hard panes."""
    pal = np.asarray(colours, float)
    x = np.asarray(x, float)
    k = np.floor(x).astype(int)
    f = x - k
    w = np.clip((f - 0.5) / max(soft, 1e-3) + 0.5, 0, 1)
    w = (w * w * (3 - 2 * w))[..., None]
    n = len(pal)
    return pal[k % n] * (1 - w) + pal[(k + 1) % n] * w


def over(frame, colour, cover, level=1.0):
    """The frame with `colour` at perceptual `level` laid over it where `cover` is 1 (0 leaves the frame as it was)."""
    c = np.clip(np.asarray(cover, float), 0, 1)[..., None]
    lv = perc(np.asarray(level, float))
    return frame * (1 - c) + (lv[..., None] if lv.ndim else lv) * np.asarray(colour) * c


def from_porch(H):
    """For a `carols.House`: (distance along the path from the middle of Porch Front, the same as 0..1 out to each free
    end, the length of each pixel's way)."""
    reach = np.where(H.d < H.porch, H.porch, H.L - H.porch)
    dist = np.abs(H.d - H.porch)
    return dist, dist / reach, reach


def flashes(y, step=0.08):
    """The frames where the brightness y turns round by more than `step`: two to a flash."""
    lo = hi = y[0]
    way, turns = 0, []
    for i, v in enumerate(y):
        lo, hi = min(lo, v), max(hi, v)
        if way >= 0 and hi - v > step:
            way, lo, hi = -1, v, v
            turns.append(i)
        elif way <= 0 and v - lo > step:
            way, lo, hi = 1, v, v
            turns.append(i)
    return np.array(turns, int)


def steady(out, most=2.0, step=0.08):
    """No strobing. Where the whole house's brightness flashes more than `most` times a second, even it out over about
    a third of a second; the colours, the steps and everything moving stay as they are, and slower beats aren't touched.
    `step` is how far the brightness has to swing to count as a flash."""
    out = np.clip(out, 0, 1)
    for _ in range(3):
        y = (out @ np.array([0.2126, 0.7152, 0.0722])).mean(1)
        hits = np.zeros(len(y))
        hits[flashes(y, step)] = 0.5
        rate = np.convolve(hits, np.ones(40), 'same')                    # flashes in the second around each frame
        need = np.convolve(np.pad(rate > most, 10, mode='edge'), np.ones(21) / 21, 'valid')
        if not need.any():
            break
        k = np.exp(-0.5 * (np.arange(-24, 25) / 8.0) ** 2)
        calm = np.convolve(np.pad(y, 24, mode='edge'), k / k.sum(), 'valid')
        gain = np.clip(calm / np.maximum(y, 1e-3), 0.4, 1.6)
        out = np.clip(out * (1 + (gain - 1) * np.clip(1.5 * need, 0, 1))[:, None, None], 0, 1)
    return out


def finish(out, G, fade=0.85):
    """Clip, keep it from strobing, fade the last `fade` seconds to black and keep the porch from a long full dark."""
    t = np.arange(len(out)) * DT
    end = len(out) * DT
    return porch_light(steady(out) * smoothstep(end - 0.05, end - fade, t)[:, None, None], G)


class Onsets:
    """The starts of some notes (or a list of times), as a clock."""

    def __init__(self, notes, t0=-1e9, t1=1e9):
        ts = [n[0] if np.ndim(n) else n for n in notes]
        self.t = np.array(sorted({round(float(x), 3) for x in ts if t0 - 0.01 <= x < t1 - 0.01}))

    def count(self, t):
        """How many have begun by t."""
        return int(np.searchsorted(self.t, t + 1e-6, side='right'))

    def age(self, t):
        """Seconds since the latest one began (a large number before the first)."""
        k = self.count(t)
        return t - self.t[k - 1] if k else 1e3

    def hit(self, t, tau=0.2):
        """1 on each onset, dying away over tau seconds."""
        return float(np.exp(-self.age(t) / tau))

    def step(self, t, ease=0.15):
        """The count, moved on smoothly over `ease` seconds at each onset: a position that steps with the music."""
        k = self.count(t)
        if not k:
            return 0.0
        u = min(1.0, (t - self.t[k - 1]) / ease)
        return k - 1 + u * u * (3 - 2 * u)

    def recent(self, t, life):
        """(index, age) of every onset in the last `life` seconds."""
        hi = self.count(t)
        lo = int(np.searchsorted(self.t, t - life))
        return [(i, t - self.t[i]) for i in range(lo, hi)]


def rings(dist, t, ons, speed=700.0, width=30.0, life=2.0, tau=0.9, tail=0.0):
    """A ring for every onset, spreading from distance 0 at `speed`: how lit each pixel is, 0..1. `tail` (units) leaves a
    wake behind the ring."""
    out = np.zeros_like(dist)
    for _, a in ons.recent(t, life):
        r = speed * a
        v = np.exp(-((dist - r) / width) ** 2)
        if tail:
            v = np.maximum(v, 0.7 * (dist < r) * np.exp(-(r - dist) / tail))
        out = np.maximum(out, v * np.exp(-a / tau))
    return out


def shake(d, n, size=60.0):
    """Blocks of `size` units along the path, every other one lit, swapping places as n goes up."""
    return ((np.floor(np.asarray(d) / size) + n) % 2).astype(float)
