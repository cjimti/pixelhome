"""Sparkle: per-pixel texture for a roofline, so a run is never just a flat wash of one colour.

Every effect here is deterministic (hashed from the pixel, the time slot and a seed, never from a running random
generator), vectorised over pixels, and evaluated at one time `t` at a time, so a piece can call it in any order.

- `Glitter`: random pixels flash and die away, like tinsel or snow catching the light. `density` (a number or one per
  pixel) is the share of pixels that flash in each slot; `pick()` gives each flash one of n colours.
- `Twinkle`: slow, soft swells on random pixels, like old bulbs or stars.
- `comet()`: a bright head with a fading tail along the path. `ring()`: a ring of light spreading from a point.
- `Firework`: a shell that climbs to a point and bursts into a ring that falls away as glitter.
- `rank()`: a random order of the pixels, for dissolves (`dissolve()`). `marquee()`: a theatre chase, every nth pixel.
- `flame()`: a flickering fire, hot at the base, licking upwards along a coordinate.
"""
import numpy as np

_M1, _M2, _M3 = np.uint64(0x9E3779B97F4A7C15), np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)


def hash01(*keys):
    """A deterministic 0..1 for each combination of integer keys (arrays broadcast)."""
    with np.errstate(over='ignore'):
        h = np.zeros(np.broadcast(*[np.asarray(k) for k in keys]).shape, np.uint64) + np.uint64(0x2545F4914F6CDD1D)
        for k in keys:
            h = h ^ (np.asarray(k).astype(np.int64).astype(np.uint64) * _M1)
            h = (h ^ (h >> np.uint64(30))) * _M2
            h = (h ^ (h >> np.uint64(27))) * _M3
            h = h ^ (h >> np.uint64(31))
    return (h >> np.uint64(11)).astype(float) / float(1 << 53)


class Glitter:
    """Random pixels flash and die away. Each pixel gets `rate` chances a second (its own phase, so they don't flash in
    step); in each, it flashes with probability `density` and dies away over the slot, sharply for a high `sharp`."""

    def __init__(self, n, seed=0, rate=6.0):
        self.k = np.arange(n)
        self.seed, self.rate = seed, rate
        self.ph = hash01(self.k, seed, 101)

    def _slot(self, t, rate):
        x = t * rate + self.ph
        s = np.floor(x)
        return s, x - s

    def __call__(self, t, density, sharp=3.0, rate=None):
        s, frac = self._slot(t, rate or self.rate)
        on = hash01(self.k, s, self.seed) < density
        return on * (1 - frac) ** sharp

    def pick(self, t, n, rate=None):
        """Which of n colours each pixel's flash in this slot is."""
        s, _ = self._slot(t, rate or self.rate)
        return np.minimum((hash01(self.k, s, self.seed + 7) * n).astype(int), n - 1)


class Twinkle:
    """Slow swells: in each slot of 1/rate seconds a pixel swells up and back down with probability `density`."""

    def __init__(self, n, seed=0, rate=0.6):
        self.k = np.arange(n)
        self.seed, self.rate = seed, rate
        self.ph = hash01(self.k, seed, 202)
        self.r = rate * (0.7 + 0.6 * hash01(self.k, seed, 203))

    def __call__(self, t, density):
        x = t * self.r + self.ph
        s = np.floor(x)
        on = hash01(self.k, s, self.seed) < density
        return on * np.sin(np.pi * (x - s)) ** 2


def comet(d, head, length, way=1, width=3.0):
    """A comet at path distance `head` moving in direction `way` (+1 or -1): (core, tail), each 0..1 per pixel."""
    ahead = (np.asarray(d) - head) * way
    core = np.exp(-(ahead / width) ** 2)
    tail = np.where(ahead <= 0, np.exp(ahead / max(length, 1e-6)), 0.0)
    return core, tail


def ring(d, centre, radius, width=6.0):
    """A ring of light at `radius` from `centre` along the path (both ways)."""
    return np.exp(-((np.abs(np.asarray(d) - centre) - radius) / width) ** 2)


def rank(n, seed=0):
    """A random order of the pixels, as 0..1 per pixel."""
    r = np.argsort(np.argsort(hash01(np.arange(n), seed, 303)))
    return r / max(n - 1, 1)


def dissolve(order, u, soft=0.04):
    """How lit each pixel is when a fraction u of them (in `order`) have come on, each fading up over `soft`."""
    return np.clip((u - order) / soft + 1, 0, 1) * (u > 0)


def marquee(pi, step, n=3, on=1):
    """A theatre chase: `on` pixels lit in every n along the path, moved one along per `step` (path index pi)."""
    return (((np.asarray(pi) - int(np.floor(step))) % n) < on).astype(float)


class Firework:
    """A shell launched at t0 from path distance `start`, climbing along the path to `at` in `rise` seconds, then
    bursting: a ring spreading out to `reach` that falls away as glitter. Returns (shell, ring, embers) per pixel:
    shell and ring are 0..1 levels, embers a glitter density for a `Glitter`."""

    def __init__(self, t0, start, at, rise=0.5, reach=150.0, speed=320.0, life=1.6):
        self.t0, self.start, self.at, self.rise = t0, start, at, rise
        self.reach, self.speed, self.life = reach, speed, life
        self.way = 1 if at >= start else -1

    @property
    def burst(self):
        return self.t0 + self.rise

    def __call__(self, d, t):
        z = np.zeros_like(d, dtype=float)
        a = t - self.t0
        if a < 0 or a > self.rise + self.life:
            return z, z, z
        if a < self.rise:
            head = self.start + (self.at - self.start) * (1 - (1 - a / self.rise) ** 2)
            core, tail = comet(d, head, 25.0, self.way, 2.5)
            return core + 0.5 * tail, z, z
        b = a - self.rise
        r = min(self.reach, self.speed * b * (1 - 0.35 * b))
        fade = np.exp(-b / (0.3 * self.life))
        inside = np.abs(d - self.at) <= r
        rg = ring(d, self.at, r, 5.0 + 10 * b) * fade
        flash = np.exp(-(np.abs(d - self.at) / 25.0) ** 2) * np.exp(-b / 0.08)
        return z, rg + flash, inside * 0.5 * np.exp(-b / (0.45 * self.life))


def flame(x, t, seed=0, height=1.0):
    """A fire along a coordinate x (0 at its base, 1 at the top of its reach): 0..1 heat per pixel, flickering, tongues
    licking higher at random. Times `height` lowers or raises the flames."""
    k = np.arange(len(x))
    n = 0.0
    for o, (r, w) in enumerate([(3.1, 0.5), (7.3, 0.3), (13.7, 0.2)]):
        s = t * r + hash01(k // (2 + o), seed, 400 + o)
        a, b = hash01(k // (2 + o), np.floor(s), seed + o), hash01(k // (2 + o), np.floor(s) + 1, seed + o)
        f = s - np.floor(s)
        n = n + w * (a + (b - a) * (f * f * (3 - 2 * f)))
    reach = height * (0.35 + 0.9 * n)
    return np.clip(1 - np.asarray(x) / np.maximum(reach, 1e-3), 0, 1) ** 1.3
