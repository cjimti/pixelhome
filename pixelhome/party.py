"""What the New Year's pieces share: a beat grid, 3-D fireworks for the roofline, and a band.

- `Grid(bpm)`: times of beats and bars, and how long since the last one. At 120 a bar is two seconds, so a countdown
  written in bars keeps time with the clock.
- `Stage`: a `carols.House` with a drawing kit bound to it (`glit`, `twinkle`, `rainbow`, `out`: how far each pixel is
  from the middle of the porch, 0..1).
- `Shells`: fireworks. Each is a sphere of stars growing in 3-D round a point near the roof; the roofline shows the slice
  of it that crosses the pixels, then the embers falling through. Every shell is (time, path distance, colour, size).
- `AULD`: the tune of Auld Lang Syne (traditional, printed 1799), as (beat, beats, semitones above the key note).
- `Band`: a drum kit, bass, synths and the VSCO2 orchestra (`ring.Orchestra`), mixed as one record. The drums and the
  risers are made here in numpy.

Lights lay colour over colour (`oratorio.over`), so it stays saturated instead of adding up to white.
"""
import numpy as np

from .carols import House
from .fx import hexc, perc
from .oratorio import cycle, from_porch
from .sparkle import Glitter, Twinkle, hash01

GOLD, CHAMPAGNE, WHITE = hexc('#ff9a10'), hexc('#ffd070'), hexc('#fff4e4')
RED, ORANGE, YELLOW = hexc('#ff0a10'), hexc('#ff5a00'), hexc('#ffc800')
GREEN, TEAL, CYAN = hexc('#08ff30'), hexc('#00ffb0'), hexc('#00c8ff')
BLUE, VIOLET, MAGENTA, PINK = hexc('#1030ff'), hexc('#7a10ff'), hexc('#ff00b0'), hexc('#ff2070')
NAVY = hexc('#0414a0')
RAINBOW = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, VIOLET, MAGENTA]


class Grid:
    def __init__(self, bpm, start=0.0):
        self.beat, self.bar, self.start = 60.0 / bpm, 240.0 / bpm, start

    def at(self, bar, beat=0.0):
        return self.start + bar * self.bar + beat * self.beat

    def count(self, t, div=1.0):
        """Which beat it is (div 2: which half beat, 0.25: which bar)."""
        return int(np.floor((t - self.start) / self.beat * div + 1e-6))

    def hit(self, t, tau=0.15, div=1.0):
        """1 on each beat, dying away over tau seconds."""
        step = self.beat / div
        return float(np.exp(-((t - self.start + 1e-6) % step) / tau))


class Stage(House):
    def __init__(self, G, seed=0):
        super().__init__(G)
        self.dist, self.out, self.reach = from_porch(self)
        self.pi = G.pi
        self.pos = G.pos
        self.glit = Glitter(G.N, seed + 1, rate=14.0)
        self.fine = Glitter(G.N, seed + 2, rate=22.0)
        self.twinkle = Twinkle(G.N, seed + 3, rate=1.2)
        self.side = np.where(self.d < self.porch, -1.0, 1.0)      # which way out from the porch
        self.runs = np.array([list(G.seg).index(n) for n in self.seg])
        self.wings = self.m['Left'] + self.m['Right'] + self.m['Side']
        self.sides = self.m['Porch Left'] + self.m['Porch Right']

    def rainbow(self, x, soft=1.0):
        return cycle(RAINBOW, np.asarray(x, float) * len(RAINBOW), soft)

    def sparkle(self, fr, t, density, colour=WHITE, level=0.95, sharp=2.5, fine=False):
        """Single pixels flashing over the frame, replacing what's under them. density may be one per pixel."""
        g = (self.fine if fine else self.glit)(t, density, sharp)
        c = np.asarray(colour)
        k = np.clip(g, 0, 1)[:, None]
        return fr * (1 - k) + k * perc(level) * c


class Shells:
    """Fireworks as spheres in 3-D. shells: [(time, path distance, colour, size[, second colour])]; size 1 opens to about
    the width of a wing. The centre sits a little in front of the roof, so the ring closes round corners as well as along."""

    def __init__(self, S, shells, seed=0):
        self.S, self.list = S, sorted(shells, key=lambda s: s[0])
        self.t = np.array([s[0] for s in self.list])
        rng = np.random.default_rng(seed)
        order = np.argsort(S.d)
        self.near = []
        for s in self.list:
            c = np.array([np.interp(s[1], S.d[order], S.pos[order, k]) for k in range(3)])
            c += [rng.uniform(-12, 12), rng.uniform(-25, 25), rng.uniform(0, 30)]
            self.near.append(np.linalg.norm(S.pos - c, axis=1))
        self.life = 2.6

    def __call__(self, fr, t, level=1.0):
        S = self.S
        for i in range(int(np.searchsorted(self.t, t - self.life)), int(np.searchsorted(self.t, t + 1e-6, side='right'))):
            s, r = self.list[i], self.near[i]
            a, size = t - s[0], s[3]
            c, c2 = np.asarray(s[2]), np.asarray(s[4] if len(s) > 4 else s[2])
            R = 330 * size * (1 - np.exp(-3.2 * a))
            fade = np.exp(-a / (0.55 + 0.3 * size)) * min(1.0, (self.life - a) / 0.9)       # gone by the end, not cut off
            shell = np.exp(-((r - R) / (16 + 26 * a)) ** 2) * fade
            inside = (r < R) * np.exp(-(R - r) / (150 * size))
            fr = fr * (1 - 0.85 * np.clip(inside * fade, 0, 1))[:, None] + (perc(0.5 * inside * fade * level))[:, None] * c2
            k = np.clip(1.3 * shell, 0, 1)[:, None]
            fr = fr * (1 - k) + k * c * perc(level)
            flash = np.exp(-(r / (70 * size)) ** 2) * np.exp(-a / 0.09)
            fr = fr + flash[:, None] * WHITE * level
            g = S.fine(t, 0.55 * inside * np.exp(-a / 1.1) * min(1.0, (self.life - a) / 0.9), 2.0)                       # the stars, crackling as they fall
            fr = fr * (1 - g)[:, None] + g[:, None] * (WHITE if a < 0.5 else CHAMPAGNE) * perc(0.95 * level)
        return fr


# (beat, beats, semitones above the key note); beat 0 is the first downbeat, the pickup is at -1. Verse then chorus, 16 bars.
_V = [(-1, 1, -5), (0, 1.5, 0), (1.5, .5, 0), (2, 1, 0), (3, 1, 4), (4, 1.5, 2), (5.5, .5, 0), (6, 1, 2), (7, 1, 4),
      (8, 1.5, 0), (9.5, .5, 0), (10, 1, 4), (11, 1, 7), (12, 3, 9), (15, 1, 9),
      (16, 1.5, 7), (17.5, .5, 4), (18, 1, 4), (19, 1, 0), (20, 1.5, 2), (21.5, .5, 0), (22, 1, 2), (23, 1, 4),
      (24, 1.5, 0), (25.5, .5, -3), (26, 1, -3), (27, 1, -5), (28, 3, 0)]
_C = [(31, 1, 9), (32, 1.5, 7), (33.5, .5, 4), (34, 1, 4), (35, 1, 0), (36, 1.5, 2), (37.5, .5, 0), (38, 1, 2), (39, 1, 9),
      (40, 1.5, 7), (41.5, .5, 4), (42, 1, 4), (43, 1, 7), (44, 3, 9), (47, 1, 9),
      (48, 1.5, 7), (49.5, .5, 4), (50, 1, 4), (51, 1, 0), (52, 1.5, 2), (53.5, .5, 0), (54, 1, 2), (55, 1, 4),
      (56, 1.5, 0), (57.5, .5, -3), (58, 1, -3), (59, 1, -5), (60, 3, 0)]
AULD = _V + _C
# two chords a bar, over the 16 bars: (root above the key note, quality)
_I, _IV, _V7, _vi, _ii = (0, 'maj'), (5, 'maj'), (7, 'dom'), (9, 'min'), (2, 'min')
AULD_CHORDS = [(_I, _I), (_V7, _V7), (_I, _I), (_IV, _IV), (_I, _I), (_V7, _V7), (_ii, _V7), (_I, _I),
               (_I, _vi), (_V7, _V7), (_I, _vi), (_IV, _IV), (_I, _vi), (_V7, _V7), (_ii, _V7), (_I, _I)]
TRIAD = {'maj': (0, 4, 7), 'min': (0, 3, 7), 'dom': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'min7': (0, 3, 7, 10),
         'sus': (0, 5, 7), 'add9': (0, 4, 7, 14)}


def voice(root, quality, low=57):
    """A chord's notes in close position, every one at or above `low` and within the octave over it."""
    return sorted(low + (root + k - low) % 12 for k in TRIAD[quality])


class Band:
    """Kit, bass, synths and orchestra. Synth notes are collected as the score is written and rendered by `finish()`."""

    PATCH = {'bass': ('Basses/Saw Lo-Fi', 0.20), 'sub': ('Basses/Sub 1', 0.08), 'stab': ('Polysynths/Jupiter-8', 0.26),
             'pad': ('Pads/MKS-70 Warm Pad', 0.34), 'pluck': ('Plucks/Nice Pluck 1', 0.42), 'bell': ('Plucks/Bell 1', 0.30),
             'lead': ('Leads/Saw Octaves', 0.20)}

    def __init__(self, M, level=1.0, orchestra=2.0, use=()):
        from .audio import SR
        from .ring import Orchestra
        self.M, self.SR, self.level = M, SR, level
        self.o = Orchestra(M, level=orchestra * level, produced=True)
        self.o.bus('drums', 0.36 * level, 'fx')
        self.o.bus('tops', 0.30 * level, 'kit')
        self.o.bus('booms', 0.42 * level, 'fx')
        self.o.bus('bells', 0.32 * level, 'bells')
        self.synths, self.notes = {}, {}
        for name in use:
            patch, gain = self.PATCH[name]
            self.synths[name] = M.synth(patch, ceiling=None if name in ('bass', 'sub') else 'auto')
            self.o.bus(name, gain * level, 'low' if name in ('bass', 'sub') else 'keys')
            self.notes[name] = []
        self.tb = M.sampler('Percussion/TB_hit*.wav', tune=-12)
        self._k = {}
        for seed, (name, make) in enumerate((('kick', self._kick), ('clap', self._clap), ('hat', self._hat), ('open', self._open),
                                             ('snare', self._snare), ('tom', self._tom), ('sub', self._subdrop))):
            self._k[name] = make(np.random.default_rng(100 + seed))

    # ---- sounds
    def _t(self, s):
        return np.arange(int(s * self.SR)) / self.SR

    def _band(self, rng, n, lo, hi):
        f = np.fft.rfftfreq(n, 1 / self.SR)
        y = np.fft.irfft(np.fft.rfft(rng.normal(0, 1, n)) * ((f > lo) & (f < hi)), n)
        return y / (np.abs(y).max() + 1e-9)

    def _kick(self, rng):
        t = self._t(0.42)
        ph = 2 * np.pi * np.cumsum(56 + 150 * np.exp(-t / 0.028)) / self.SR
        return np.sin(ph) * np.exp(-t / 0.095) + 0.35 * self._band(rng, len(t), 1500, 7000) * np.exp(-t / 0.004)

    def _clap(self, rng):
        t = self._t(0.3)
        env = sum(np.where(t >= d, np.exp(-(t - d) / tau), 0) for d, tau in ((0, .006), (.011, .006), (.022, .07)))
        return 0.8 * self._band(rng, len(t), 900, 5500) * env

    def _hat(self, rng):
        t = self._t(0.07)
        return 0.5 * self._band(rng, len(t), 6500, 13000) * np.exp(-t / 0.014)

    def _open(self, rng):
        t = self._t(0.3)
        return 0.45 * self._band(rng, len(t), 6000, 12500) * np.exp(-t / 0.075)

    def _snare(self, rng):
        t = self._t(0.28)
        return (0.7 * self._band(rng, len(t), 700, 7500) * np.exp(-t / 0.07)
                + 0.6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.045))

    def _tom(self, rng):
        t = self._t(0.9)
        ph = 2 * np.pi * np.cumsum(82 + 90 * np.exp(-t / 0.05)) / self.SR
        return np.sin(ph) * np.exp(-t / 0.22) + 0.45 * self._band(rng, len(t), 150, 1600) * np.exp(-t / 0.03)

    def _subdrop(self, rng):
        t = self._t(3.5)
        ph = 2 * np.pi * np.cumsum(30 + 60 * np.exp(-t / 0.5)) / self.SR
        return np.sin(ph) * np.exp(-t / 1.1)

    def drum(self, name, t, gain=1.0, pan=0.0):
        s = self._k[name]
        bus = 'drums' if name in ('kick', 'tom') else 'booms' if name == 'sub' else 'tops'
        self.M.add(bus, np.vstack([s, s]), t, gain, pan)

    def boom(self, t, gain=1.0, pan=0.0):
        """A shell going off overhead: a crack, a thump and a rumble."""
        rng = np.random.default_rng(int(t * 1000) + 11)
        tt = self._t(1.6)
        y = (0.7 * self._band(rng, len(tt), 60, 2600) * np.exp(-tt / 0.05) + np.sin(2 * np.pi * (38 + 45 * np.exp(-tt / 0.06)) * tt)
             * np.exp(-tt / 0.3) + 0.5 * self._band(rng, len(tt), 40, 260) * np.exp(-tt / 0.5))
        self.M.add('booms', np.vstack([y, y]), t, 0.8 * gain, pan)

    def crackle(self, t, seconds, gain=1.0, pan=0.0, rate=45):
        """The stars crackling as they fall."""
        rng = np.random.default_rng(int(t * 1000) + 13)
        tt = self._t(seconds)
        y = np.zeros(len(tt))
        for s in rng.uniform(0, seconds, int(rate * seconds)):
            i, n = int(s * self.SR), int(rng.uniform(0.002, 0.007) * self.SR)
            if i + n < len(y):
                y[i:i + n] += rng.uniform(0.3, 1) * (1 - s / seconds) * rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.3 * n))
        self.M.add('tops', np.vstack([y, y]), t, 0.22 * gain, pan)

    def riser(self, t0, t1, gain=1.0):
        """Noise and a tone climbing to t1, cut dead there."""
        rng = np.random.default_rng(int(t0 * 1000) + 17)
        tt = self._t(t1 - t0)
        u = tt / tt[-1]
        y = np.zeros(len(tt))
        edges = np.geomspace(300, 9000, 9)
        for i in range(8):                                                  # bands of noise coming in one above another
            y += self._band(rng, len(tt), edges[i], edges[i + 1]) * np.exp(-((u - (i + 1) / 8) / 0.2) ** 2)
        tone = np.sin(2 * np.pi * np.cumsum(180 * 4 ** u) / self.SR)
        y = (0.5 * y + 0.16 * tone) * u ** 2 * np.clip((1 - u) * len(u) / 400, 0, 1)
        self.M.add('tops', np.vstack([y, y]), t0, 0.9 * gain)

    # ---- parts
    def n(self, synth, m, t, d, v=96):
        self.notes[synth].append((t, int(m), int(np.clip(v, 1, 127)), d))

    def groove(self, t0, bars, beat, kick=1.0, clap=1.0, hats=1.0, fill=True):
        """Four on the floor from t0, claps on two and four, hats on the off-beats, a roll into the next section."""
        for b in range(4 * bars):
            t = t0 + b * beat
            last = fill and b >= 4 * bars - 2
            if kick and not last:
                self.drum('kick', t, kick)
            if clap and b % 2 and not last:
                self.drum('clap', t, clap)
            if hats:
                self.drum('open', t + beat / 2, 0.9 * hats, 0.2)
                for q in (0, 0.25, 0.75):
                    self.drum('hat', t + q * beat, hats * (0.8 if q else 0.5), -0.2)
            if last:
                for q in range(4):
                    self.drum('snare', t + q * beat / 4, 0.45 + 0.07 * (q + 4 * (b % 2)))

    def bell(self, m, t, v=100, gain=1.0, pan=0.0):
        self.M.add('bells', self.tb.play(m, v), t, 0.6 * gain, pan)

    def chord(self, notes, t, d, v=100, sections=('trumpets', 'trombones', 'horns'), gain=0.5):
        """The brass on a chord: low notes to the trombones, the middle to the horns, the top to the trumpets."""
        notes = sorted(notes)
        for i, m in enumerate(notes):
            self.o.play(sections[2 if i == 1 else 1 if i == 0 else 0], m - (12 if i == 0 else 0), t, d, v, gain=gain)

    def finish(self):
        for name, notes in self.notes.items():
            if notes:
                self.M.add(name, self.synths[name].render(sorted(notes), self.M.seconds), 0.0)


def spread(S, n, seed, inside=(0.06, 0.96)):
    """n path distances scattered over the street-facing roofline, never two neighbours close together, none on Side."""
    lo, span = S.a['Left'], S.L - S.a['Left']
    u = (0.31 + 0.6180339887 * np.arange(n) + float(hash01(seed, 5))) % 1.0
    return lo + span * (inside[0] + (inside[1] - inside[0]) * u)
