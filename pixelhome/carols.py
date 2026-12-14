"""Christmas Classics: what the set's pieces share.

The set plays public-domain Christmas songs at their full length, in our own arrangements, each written note by note in
a `<name>.notes` file beside its sequence (scripts/shorthand.py turns it into `<name>.musicxml`, scripts/score_excerpt.py
times that into `<name>.score.json`, which `pixelhome.ring.excerpt()` loads). render() and score() both read the notes,
so every light lands on the note it belongs to.

`House` names the places on the roofline the pieces play: the three runs that face the street (Left, Porch Front,
Right), the two that run back from the street to the porch (Porch Left, Porch Right), Side down the left flank, the
corners between them and the two free ends. Positions are distances along the path, so nothing depends on how many
pixels a run has.

The time helpers work on a vector of frame times: `decay` is a strike that dies away, `held` follows notes while they
sound, `latest` says which note is sounding.

The porch is never dark for long: the house has no other lights, so people need to see their way to the door. Every
piece ends its render with `porch_light()`, which steps in only once the porch has been completely dark for two seconds,
with a dim glow on one porch pixel in five; the rest of the piece plays as composed."""
import numpy as np

from .fx import DT, hexc, perc

PORCH = ('Porch Left', 'Porch Front', 'Porch Right')
WARMWHITE = hexc('#ffd8a8')
RUNS = ['Side', 'Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right']     # path order
FACING = ['Left', 'Porch Front', 'Right']                                           # seen face-on from the street


class House:
    def __init__(self, G):
        self.G, self.N, self.d, self.L = G, G.N, G.pd, G.length
        self.seg = G.seg_of
        self.m = {n: (G.seg_of == n).astype(float) for n in G.seg}
        self.u = np.zeros(G.N)                     # 0..1 along each run, in path order
        self.a, self.b = {}, {}                     # path distance where each run starts and ends
        for n, idx in G.seg.items():
            a, b = G.pd[idx].min(), G.pd[idx].max()
            self.u[idx] = (G.pd[idx] - a) / (b - a)
            self.a[n], self.b[n] = a, b
        z = G.pos[:, 2]
        self.street = (z - z.min()) / (z.max() - z.min())      # 1 nearest the street, 0 at the back of the porch
        x = G.pos[:, 0]
        self.x = 2 * (x - x.min()) / (x.max() - x.min()) - 1    # -1 left .. 1 right, as the street sees it
        self.porch = 0.5 * (self.a['Porch Front'] + self.b['Porch Front'])    # centre of the porch, path distance
        self.porch_half = 0.5 * (self.b['Porch Front'] - self.a['Porch Front'])
        self.end = self.L                           # the free end of Right (the free end of Side is 0)
        order = np.argsort(G.pd)
        self._ds, self._xs = G.pd[order], self.x[order]
        # how far back toward the door: 0 on the wings, 0 to 1 along each porch run from its street end (the two runs are
        # not the same length, and this keeps them in step), 1 on Porch Front; Side by its depth
        self.back = 1 - self.street
        self.back[G.seg['Left']] = self.back[G.seg['Right']] = 0.0
        self.back[G.seg['Porch Left']] = self.u[G.seg['Porch Left']]
        self.back[G.seg['Porch Front']] = 1.0
        self.back[G.seg['Porch Right']] = 1 - self.u[G.seg['Porch Right']]
        # the way in to the door: 0 at the outer end of each wing (where Left meets Side, and the free end of Right),
        # rising along the wing, up the porch run, to 1 at the middle of Porch Front; Side sits below 0
        a0 = self.a['Left']
        self.j = np.where(self.d <= self.porch, (self.d - a0) / (self.porch - a0),
                          (self.L - self.d) / (self.L - self.porch))

    def run(self, name, u0=0.0, u1=1.0):
        """1 on the part of a run from u0 to u1 along it (path order), 0 elsewhere."""
        return self.m[name] * ((self.u >= u0) & (self.u <= u1))

    def mid(self, name):
        return 0.5 * (self.a[name] + self.b[name])

    def pan(self, d):
        """Stereo position (-0.85..0.85) of a point on the roofline at path distance d."""
        return float(0.85 * np.interp(d, self._ds, self._xs))

    def pan_run(self, name):
        return self.pan(self.mid(name))

    def bulbs(self, spacing, width, offset=0.0):
        """Big bulbs along the whole roofline every `spacing` units: (index of the nearest bulb by pixel, how lit the
        pixel is by it, 0..1), each bulb a soft spot `width` units across."""
        k = np.round((self.d - offset) / spacing)
        off = self.d - offset - k * spacing
        return k.astype(int), np.exp(-(off / (0.5 * width)) ** 2)


def onsets(notes):
    return np.array(sorted({round(n[0], 4) for n in notes}))


def _last(t, times):
    i = np.searchsorted(times, t + 1e-6, side='right') - 1
    return i


def decay(t, ons, tau, attack=0.0):
    """A strike at each onset that dies away over tau seconds (0 before the first)."""
    ons = np.asarray(ons, float)
    if not len(ons):
        return np.zeros_like(t)
    i = _last(t, ons)
    a = t - ons[np.clip(i, 0, None)]
    e = np.exp(-np.maximum(a, 0) / tau)
    if attack:
        e = e * np.clip(a / attack, 0, 1)
    return np.where(i >= 0, e, 0.0)


def latest(t, notes):
    """Index into notes (sorted by start) of the latest note started at each time, -1 before the first."""
    starts = np.array([n[0] for n in notes])
    return _last(t, starts)


def held(t, notes, release=0.15):
    """1 while the latest note sounds, falling away over release seconds after it ends."""
    if not notes:
        return np.zeros_like(t)
    i = latest(t, notes)
    s = np.array([n[0] for n in notes])[np.clip(i, 0, None)]
    e = s + np.array([n[1] for n in notes])[np.clip(i, 0, None)]
    v = np.where(t < e, 1.0, np.exp(-(t - e) / release))
    return np.where(i >= 0, v, 0.0)


def part(ex, name):
    return sorted(n for n in ex['notes'] if n[5] == name)


def bar_times(ex):
    out = {}
    for m, t in ex['bars']:
        out.setdefault(int(round(m)), t)
    return out


class Filament:
    """An incandescent bulb's lag: light comes up over rise seconds and dies over fall seconds."""

    def __init__(self, n, rise=0.05, fall=0.12):
        self.y = np.zeros(n)
        self.ku, self.kd = 1 - np.exp(-DT / rise), 1 - np.exp(-DT / fall)

    def __call__(self, x):
        k = np.where(x > self.y, self.ku, self.kd)
        self.y = self.y + (x - self.y) * k
        return self.y


def porch_light(frames, G, colour=WARMWHITE, level=0.3, wait=2.0, every=5):
    """Shorten the porch's long completely dark stretches, and do nothing else. The porch may go dark as the piece has
    it; only once it has been completely dark (every porch pixel off) for `wait` seconds does a dim glow (perceptual
    level) fade in over a second, and it goes again as the piece lights the porch. The glow is on one pixel in `every`,
    evenly spaced along each porch run: enough to see the steps by, without lighting the porch. Dark moments shorter than
    `wait`, and every frame where the porch is lit at all, are left exactly as composed."""
    idx = np.concatenate([G.seg[n] for n in PORCH])
    pts = np.concatenate([G.seg[n][every // 2::every] for n in PORCH])
    glow = perc(level) * np.asarray(colour)
    dark = frames[:, idx].max(axis=(1, 2)) < 2 / 255
    ease = np.zeros(len(frames))
    w, rise, fall = int(wait / DT), int(1.0 / DT), max(1, int(0.25 / DT))
    f = 0
    while f < len(frames):
        if not dark[f]:
            f += 1
            continue
        e = f
        while e < len(frames) and dark[e]:
            e += 1
        k = np.arange(f, e)
        ease[f:e] = np.clip((k - f - w) / rise, 0, 1) * np.clip((e - k) / fall, 0, 1)
        f = e
    frames[:, pts] = np.maximum(frames[:, pts], ease[:, None, None] * glow)
    return frames


def sections(starts, bar):
    """Which section a bar is in: starts is [(name, first bar)], in order. Returns (name, bars since its start)."""
    name, first = starts[0]
    for n, b0 in starts:
        if bar >= b0:
            name, first = n, b0
    return name, bar - first


def by_bar(notes, bar_of):
    """{bar: [notes starting in it]}, in order."""
    out = {}
    for n in notes:
        out.setdefault(bar_of(n[0]), []).append(n)
    return out


def bar_finder(BAR):
    ks = sorted(BAR)
    ts = np.array([BAR[k] for k in ks])

    def bar_of(t):
        i = int(np.searchsorted(ts, t + 1e-6, side='right')) - 1
        return ks[max(i, 0)]
    return bar_of


def organ(M, level=1.0, produced=False):
    """The VSCO2 pipe organ for score(): (manual, pedal) voices on buses 'organ' and 'pedal'. Its samples are numbered,
    every third key, so they need their own mapping. produced=True mixes both buses with the studio preset for organ
    (pixelhome.ring.PRESETS), alongside an Orchestra(produced=True)."""
    import glob
    import os
    import re
    from .audio import SR, VSCO, _Voice, _fade_out, _load

    class Pipes(_Voice):
        def __init__(self, pattern, first):
            self.zones = {}
            for path in sorted(glob.glob(os.path.join(VSCO, pattern))):
                self.zones[first + int(re.search(r'_(\d+)(?:_rr\d+)?\.wav$', path).group(1))] = path
            self.keys = np.array(sorted(self.zones))

        def play(self, n, vel=100, dur=1.0, release=0.3):
            n = self._place(n)
            k = int(self.keys[np.argmin(np.abs(self.keys - n))])
            a = _load(self.zones[k])[:, int(0.04 * SR):]
            idx = np.arange(int((dur + release) * SR)) * 2 ** ((n - k) / 12)
            idx = idx[idx < a.shape[1] - 1]
            res = np.vstack([np.interp(idx, np.arange(a.shape[1]), a[c]) for c in range(2)])
            return _fade_out(res * (vel / 127) ** 1.3, dur, release)

    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    if produced:
        from .ring import PRESETS
        M.bus('organ', gain=0.11 * level, reverb=0.0, **PRESETS['organ'])
        M.bus('pedal', gain=0.15 * level, reverb=0.0, **PRESETS['organ'])
    else:
        M.bus('organ', gain=0.11 * level, reverb=0.45)
        M.bus('pedal', gain=0.15 * level, reverb=0.35)
    return man, ped
