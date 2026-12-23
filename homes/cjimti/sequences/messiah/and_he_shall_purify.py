"""And He Shall Purify: molten rock from end to end, washed bright by four racing voices until the whole house shines.

The house starts as a crucible: molten rock, red and orange, with a black crust that cracks and churns. The chorus
sings in running semiquavers, and every voice is a racer on the roofline with its own colour, sopranos pink, altos
gold, tenors green, basses blue, with a long flaming tail: each note carries it on along the house, farther up or back
with the interval sung, turning at the ends. Wherever one passes, the crust burns off in a shower of sparks and
leaves clean, glittering metal, aqua and silver and violet; but the heat creeps back, so it takes all of them.

First the sopranos alone, then the basses, the altos, the tenors, and at last everyone together with the strings, the
racers crossing and the metal winning. Then the close, "that they may offer unto the Lord", fortissimo: on the first
chord the last of the crust goes up in one white flash, and the whole house is clean, stripes of aqua, gold and
violet jumping a step on every chord, the violins' semiquavers racing across them. "In righteousness": a blaze of
gold and white running out from the porch, and it keeps running to the last bar.

The music is Handel's own: Messiah No. 7, the opening to the full chorus's "and He shall purify" (bars 1-16) and the
close from "of Levi" to the end (51-58), transcribed from Prout's full score (Novello, 1902) into
and_he_shall_purify.musicxml and timed by scripts/score_excerpt.py at Prout's Allegro. Handel's strings and the
chorus; the chorus sung on strings with oboes and a bassoon doubling, the organ under the close.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, hash01

CODE = 'MS06'
TITLE = 'And He Shall Purify'
KIND = 'show'
DESCRIPTION = ("Molten rock churns along the roofline, and the four voices of the choir race over it in pink, gold, green "
               "and blue, burning off the crust until the whole house shines.")
VOICEOVER = 'And He shall purify the sons of Levi.'

EX = excerpt(__file__)
BAR = {}
for _m, _t in EX['bars']:
    BAR.setdefault(int(_m), _t)
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
VOICES = ('S', 'A', 'T', 'B')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in VOICES + ('Vn1', 'Vn2', 'Va', 'Bassi')}
T_CLOSE = EX['segments'][1]['start']        # "of Levi", then the close
T_CLEAN = BAR[52] + (BAR[53] - BAR[52]) / 8  # "that they may offer", fortissimo: the last dross burns off
T_NESS = BAR[56]                            # "righteousness."
BEAT = (BAR[2] - BAR[1]) / 4

CRUST = hexc('#240200')
LAVA = [hexc('#ff1400'), hexc('#ff5000'), hexc('#c80800'), hexc('#ff8c00')]
AQUA = hexc('#00d8c0')
BLUE = hexc('#0850ff')
VIOLET = hexc('#8820ff')
SILVER = hexc('#c0e4ff')
SUN = hexc('#ffe6a0')
GOLD = hexc('#ffb010')
PINK = hexc('#ff2090')
GREEN = hexc('#10e040')
METAL = [AQUA, BLUE, SILVER, VIOLET]
COLOUR = {'S': PINK, 'A': GOLD, 'T': GREEN, 'B': BLUE, 'Vn1': SUN}
START = {'S': 0.55, 'A': 0.85, 'T': 0.3, 'B': 0.12, 'Vn1': 0.7}       # where each racer sets out, 0..1 along the house
DIR = {'S': 1, 'A': -1, 'T': 1, 'B': 1, 'Vn1': -1}


def track(p, F):
    """Voice p's racer, frame by frame: (place 0..1 along the house, which way it is going, how lit). Every note carries
    it on, farther for a longer note, up or back with the interval sung; it turns at the ends."""
    ns = PART[p]
    xs, ways, x, s = [], [], START[p], DIR[p]
    for k, n in enumerate(ns):
        if k:
            x += s * (0.022 + 0.11 * min(ns[k - 1][1], 0.6)) + 0.007 * (n[2] - ns[k - 1][2])
            if x > 1.0:
                s, x = -1, 2 - x
            elif x < 0.0:
                s, x = 1, -x
        xs.append(x)
        ways.append(s)
    on = np.array([n[0] for n in ns])
    pos, way, lit = np.zeros(F), np.ones(F), np.zeros(F)
    for f in range(F):
        t = f * DT
        k = int(np.searchsorted(on, t + 1e-6, side='right')) - 1
        if k < 0:
            continue
        a = t - on[k]
        prev = xs[k - 1] if k else xs[0]
        u = min(1.0, a / min(0.14, max(0.05, ns[k][1])))
        pos[f] = prev + (xs[k] - prev) * u
        way[f] = ways[k]
        lit[f] = 1.0 if a < ns[k][1] + 0.05 else np.exp(-(a - ns[k][1] - 0.05) / 0.3)
    return pos, way, lit


RACE = {p: track(p, nframes(D)) for p in START}                # the lights run on these and the score pans by them


# Crucibles. The balls are molten, and as each voice races it washes its own: sopranos pink on the tree, altos gold on the porch,
# basses blue on Right, until all three are clean, bright metal, turning.
BALL_GLOW = [LAVA[1], LAVA[0]]
_first = {p: min(n[0] for n in PART[p]) for p in 'SATB'}
_lava = lambda lv=0.75, who='tpr': balls.fire(LAVA, lv, 0.9, who=who)
_race = lambda p, w: balls.climb(p, [COLOUR[p], SUN], width=0.4, fill=0.45, who=w)
BALLS = [(0, _lava(), balls.glitter(SUN, 0.03)), (_first['S'], _race('S', 't'), _lava(0.7), balls.shower('S', SILVER, 0.25, who='t')),
         (_first['B'], _race('B', 'r'), _race('S', 't'), _lava(0.65), balls.shower('B', SILVER, 0.25, who='r')),
         (_first['A'], _race('A', 'p'), _race('B', 'r'), _race('S', 't'), _lava(0.6), balls.shower('A', SILVER, 0.25, who='p')),
         (_first['T'], _race('T', 'p'), _race('B', 'r'), _race('S', 't'), balls.stars(METAL, 0.4, 0.7), _lava(0.5), balls.glitter(SILVER, 0.06)),
         (T_CLOSE, balls.burst('S', [SILVER, AQUA], 0.6), balls.stars(METAL, 0.55, 0.85), balls.glitter(SILVER, 0.10)),
         (T_CLEAN, balls.burst([T_CLEAN], [SILVER], 0.9), balls.spin([AQUA, GOLD, VIOLET], 'S', 6, 0.5), balls.shower('Vn1', SILVER, 0.25)),
         (T_NESS, balls.burst('S', [SUN, GOLD], 0.7), balls.glow([GOLD, SUN], 0.85), balls.glitter(SUN, 0.14))]


def render(G, seed=6):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 8.0)
    tr = RACE
    on = {p: Onsets(PART[p]) for p in PART}
    bass = Onsets(PART['Bassi'])
    clean = np.zeros(G.N)                                           # how clean each pixel is
    heat = np.zeros(G.N)                                            # sparks still flying where a racer passed
    lattice = hash01(np.arange(400), seed)
    for f in range(F):
        t = f * DT
        # ---- the molten rock: plates of crust drifting and cracking, pushed by the basses ----
        shove = 0.25 * bass.step(t, 0.2)
        x = d / 24.0 + 1.4 * np.sin(d / 140.0 + 0.4 * t) + 0.15 * shove
        i0 = np.floor(x).astype(int)
        w = x - i0
        w = w * w * (3 - 2 * w)
        n = lattice[i0 % 400] * (1 - w) + lattice[(i0 + 1) % 400] * w
        crack = smoothstep(0.30, 0.62, n + 0.16 * np.sin(1.7 * t + d / 60.0) + 0.16 * bass.hit(t, 0.25))
        lava = light(cycle(LAVA, d / 150.0 + 0.35 * t, 1.0), 0.16 + 0.78 * crack)
        # ---- the clean metal: aqua, blue, silver and violet, sliding and glinting ----
        shine = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 105.0 - 0.9 * t))
        metal = light(cycle(METAL, d / 130.0 - 0.5 * t, 1.0), 0.34 + 0.4 * shine)
        metal += light(SILVER, 0.95 * glit(t, 0.07, 1.6))
        # ---- the racers wash it ----
        racers = []
        if t < T_CLEAN:
            clean *= np.exp(-DT / 5.5)
            heat *= np.exp(-DT / 0.45)
            for p in VOICES + ('Vn1',):
                pos, way, lit = tr[p][0][f], tr[p][1][f], tr[p][2][f]
                if lit < 0.02 or (p == 'Vn1' and t < BAR[15]):
                    continue
                head = pos * H.L
                prev = tr[p][0][max(0, f - 1)] * H.L
                lo, hi = min(head, prev) - 16, max(head, prev) + 16
                hit = ((d > lo) & (d < hi)) * lit
                clean = np.maximum(clean, hit)
                heat = np.maximum(heat, hit)
                racers.append((p, head, way, lit))
        fr = lava * (1 - clean)[:, None] + metal * clean[:, None]
        fr += light(SUN, 1.0 * sparks(t, 0.75 * heat, 1.3))
        for p, head, way, lit in racers:
            behind = (head - d) * way
            tail = np.where(behind > 0, np.exp(-behind / (130.0 if p != 'Vn1' else 60.0)), 0.0)
            fr = over(fr, COLOUR[p], lit * tail, 1.0)
            fr = over(fr, SUN, lit * np.exp(-(behind / 12.0) ** 2), 1.0)
        if t >= T_CLEAN:
            # ---- the close: all clean, a step on every chord, the violins racing over it ----
            a = t - T_CLEAN
            q = on['S'].step(t, 0.1) if t < T_NESS + 1.5 else on['S'].step(T_NESS + 1.5, 0.1) + (t - T_NESS - 1.5) / BEAT * 1.0
            e = max(on['S'].hit(t, 0.22), 0.6 * on['Vn1'].hit(t, 0.12))
            col = cycle([AQUA, GOLD, VIOLET, GOLD], dist / 62.0 - q, 0.15)
            gap = smoothstep(0.0, 0.1, (dist / 62.0 - q) % 1)
            fr = light(col, (0.45 + 0.45 * e) * (0.35 + 0.65 * gap))
            pos, way, lit = (z[f] for z in tr['Vn1'])
            for flip in (0, 1):
                head = (pos if not flip else 1 - pos) * H.L
                behind = (head - d) * (way if not flip else -way)
                fr = over(fr, SUN, lit * np.where(behind > -10, np.exp(-np.abs(behind) / 45.0), 0.0), 1.0)
            fr += light(SILVER, 1.0 * glit(t, 0.06 + 0.25 * e, 1.6))
            if t >= T_NESS:
                b = t - T_NESS
                r = b / 0.8
                inside = smoothstep(r + 0.02, r - 0.02, far)
                ph = dist / 120.0 - 1.3 * t
                ray = 0.5 + 0.5 * np.sin(2 * np.pi * 2 * ph)
                fr = over(fr, cycle([GOLD, SUN, hexc('#ff7000'), AQUA], ph, 0.6), inside, 0.45 + 0.35 * ray + 0.2 * e)
                fr = over(fr, SUN, np.exp(-((far - r) / 0.06) ** 2), 1.0)
                fr += light(SUN, 1.0 * glit(t, inside * (0.1 + 0.3 * np.exp(-b / 1.5) + 0.15 * e), 1.6))
            if a < 0.9:
                fr = over(fr, SILVER, np.exp(-a / 0.18) * np.ones(G.N), 1.0)
                fr += light(GOLD, 1.0 * sparks(t, 0.6 * np.exp(-a / 0.5), 1.4))
        out[f] = np.clip(fr, 0, 1)
    out *= smoothstep(0, 0.4, np.arange(F) * DT)[:, None, None]
    return finish(out, G)


def score(M, G):
    """Handel's strings as written, first violins left to basses right; the chorus on strings with oboes doubling the
    upper voices and a bassoon the bass, each voice panned to where its tracer runs; the organ under the close; a soft
    cymbal swell into it and a timpani stroke on its first chord."""
    import glob
    import os
    import re
    from pixelhome.audio import SR, VSCO, _Voice, _load, _fade_out

    class Pipes(_Voice):
        """The VSCO2 pipe organ: samples are numbered, every third key."""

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

    o = Orchestra(M, level=2.8)

    def last(t, dd):
        return dd + HOLD if abs(t + dd - END) < 0.05 else dd

    order = np.argsort(G.pd)
    xs, ds = G.pos[order, 0], G.pd[order]
    d0, d1 = float(G.pd[G.seg['Left']].min()), float(G.length)
    x0, x1 = xs.min(), xs.max()

    def pan_at(p, t):                                      # where the line's racer is on the house
        pos = RACE[p][0][min(int((t + 0.06) / DT), len(RACE[p][0]) - 1)]
        x = np.interp(d0 + pos * (d1 - d0), ds, xs)
        return float(0.8 * (2 * (x - x0) / (x1 - x0) - 1))
    span = {'Vn1': -0.45, 'Vn2': -0.2, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            vel = v - 8 - (4 if dd < 0.2 else 0)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.1), vel, span[p], 0.36)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.1), vel - 2, span[p], 0.32)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.1), vel, span[p], 0.36)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.12), vel + 2, span[p], 0.45)
                o.play('basses', m - 12 if m >= 48 else m, t, max(dd, 0.15), vel - 6, span[p], 0.35)
    sec = {'S': [('violins', 0, -2, 0.5), ('oboes', 0, -10, 0.3)],
           'A': [('violins', 0, -6, 0.42), ('oboes', 0, -14, 0.2)],
           'T': [('violas', 0, -2, 0.48), ('cellos', 0, -10, 0.22)],
           'B': [('cellos', 0, -2, 0.48), ('bassoons', 0, -8, 0.32), ('basses', -12, -10, 0.28)]}
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            for s, tr, dv, g in sec[p]:
                o.play(s, m + tr, t, max(dd * 0.97, 0.11), v + dv, pan_at(p, t + 0.07), g)
    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    M.bus('organ', gain=0.084, reverb=0.45)
    M.bus('pedal', gain=0.118, reverb=0.35)
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            if t >= T_CLOSE - 0.01:
                dd = last(t, dd)
                if p == 'B':
                    M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
                else:
                    M.add('organ', man.play(m, v - 10, dd), t - 0.03, 1.0, pan_at(p, t + 0.07) * 0.5)
    o.hit('cymbal swell', T_CLEAN - 1.5, 80, gain=0.16, pan=0.0)
    o.hit('timpani', T_CLEAN, 108, pitch=-5, gain=0.3, pan=0.1)
    o.hit('timpani roll', BAR[58] - 0.2, 70, pitch=-5, gain=0.16, pan=0.1)
