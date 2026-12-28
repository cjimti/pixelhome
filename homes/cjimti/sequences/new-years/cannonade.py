"""Cannonade: confetti cannons at every corner of the house, and by the end nobody can see the house.

Five cannons sit at the corners of the roofline and two at its ends. Each fires on the beat: a flash, a jet of paper flung both
ways along the roof that slows, tumbles (every piece shows its colour only as it turns to the light) and settles where it lands.
What lands stays, so the house slowly turns into a mosaic, piece by piece, in eight colours. Twice a gust comes through and
sweeps the lot off the end of Right, and the cannons start again, faster: in turn round the house, then in pairs, then all
seven at once.

A marching band that has had too much sugar: drum line, trumpets and trombones, a tuba, piccolos on top, 132 to the minute."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import finish, over
from pixelhome.party import (BLUE, CYAN, GOLD, GREEN, MAGENTA, NAVY, ORANGE, RAINBOW, RED, VIOLET, WHITE, YELLOW, Band, Grid,
                             Stage, voice)
from pixelhome.sparkle import hash01

CODE = 'NY14'
TITLE = 'Cannonade'
KIND = 'show'
DESCRIPTION = ('Confetti cannons at every corner, fired on the beat by a marching band. The paper tumbles, lands and stays until '
               'the roof is a mosaic; a gust takes it all, and they reload.')

B = Grid(132, 0.6)
BARS = 44
GUSTS = (B.at(16), B.at(30))
END = B.at(BARS) + 3.0
PAL = np.array(RAINBOW)
SPREAD = 120                                # pieces of paper a shot


def shots():
    """(time, cannon 0..6 along the path, size)."""
    out = []
    for bar in range(2, 15):                # one a bar, then two, going round the house
        for b in ((0,) if bar < 6 else (0, 2) if bar < 11 else (0, 1, 2, 3)):
            out.append((B.at(bar, b), (3, 1, 5, 2, 4, 6, 1)[len(out) % 7], 1.0))
    for bar in range(18, 29):               # in pairs, left and right together
        for b in ((0, 2) if bar < 24 else (0, 1, 2, 3)):
            i = len(out) % 3
            out += [(B.at(bar, b), (1, 2, 3)[i], 1.0), (B.at(bar, b), (6, 5, 4)[i], 1.0)]
    for bar in range(32, 43, 2):            # all of them
        out += [(B.at(bar), c, 1.4) for c in range(7)]
        if bar > 35:
            out += [(B.at(bar + 1, b), c, 0.9) for b in (0, 1, 2, 3) for c in ((1, 5), (2, 6), (3, 4), (0, 5))[b]]
    out += [(B.at(BARS), c, 2.0) for c in range(7)]
    return sorted(out)


def cannons(S):
    e = [S.b[n] for n in ('Side', 'Left', 'Porch Left', 'Porch Front', 'Porch Right')]
    return [12.0] + e + [S.L - 12.0]


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    rng = np.random.default_rng(seed)
    at = cannons(S)
    path = G.path
    pd = S.d[path]
    fire = shots()
    parts = []
    for t0, c, size in fire:
        n = int(SPREAD * size)
        way = np.where(rng.random(n) < 0.5, -1, 1)
        parts.append(np.stack([np.full(n, t0), np.full(n, at[c]), way * rng.gamma(2.2, 85, n) * size, rng.uniform(1.3, 3.0, n),
                               rng.uniform(2.5, 6.5, n), rng.uniform(0, 6.28, n), rng.integers(0, 8, n)], 1))
    P = np.concatenate(parts)
    P = P[np.argsort(P[:, 0], kind='stable')]
    t0, x0, reach, land, spin, ph, col = P.T
    col = col.astype(int)
    down = t0 + land
    rest = x0 + reach
    ok = (rest > 0) & (rest < S.L)
    order = np.argsort(down)
    lying = np.full(S.N, -1)                                    # the colour lying on each pixel, by path order
    nxt = 0
    wall = [B.at(0)] + list(GUSTS)
    for f in range(F):
        t = f * DT
        while nxt < len(order) and down[order[nxt]] <= t:
            j = order[nxt]
            nxt += 1
            if ok[j]:
                i = int(np.argmin(np.abs(pd - rest[j])))
                lying[max(i - 1, 0):i + 3] = col[j]               # a piece is four pixels: smaller ones blur to grey from the street
        fr = light(NAVY, 0.30 + 0.12 * np.sin(pd / 60 - 4 * t) + 0.20 * B.hit(t, 0.2) + 0.25 * S.twinkle(t, 0.3))
        for g in GUSTS:                                         # the gust: everything lifts and goes, left to right
            a = t - (g - 0.3)
            if 0 <= a < 2.6:
                w = -200 + 1250 * a
                gone = pd < w
                lying[gone] = -1
                k = np.exp(-np.abs(pd - w) / 170)
                blown = PAL[(hash01(np.floor(pd / 14 - 60 * a), 3) * 8).astype(int) % 8]
                fr = np.where((k > 0.12)[:, None] & (hash01(np.arange(S.N), f // 2) < 1.2 * k)[:, None], blown, fr)
                fr = over(fr, WHITE, np.exp(-((pd - w) / 22) ** 2), 1.0)
        m = lying >= 0
        shimmer = 0.62 + 0.30 * (hash01(np.arange(S.N), 6) < 0.5) * np.sin(3 * t + 9 * hash01(np.arange(S.N), 7)) + 0.12 * B.hit(t, 0.15)
        fr[m] = PAL[lying[m]] * perc(shimmer[m])[:, None]
        live = np.flatnonzero((t0 <= t) & (down > t))           # paper in the air
        if len(live):
            a = t - t0[live]
            x = x0[live] + reach[live] * (1 - np.exp(-3.2 * a)) + 7 * np.sin(3 * a + ph[live])
            face = np.abs(np.sin(spin[live] * a + ph[live]))
            i = np.searchsorted(pd, x).clip(0, S.N - 1)
            good = (x > 0) & (x < S.L)
            for o in (-1, 0, 1):
                fr[(i[good] + o).clip(0, S.N - 1)] = PAL[col[live][good]] * perc(0.15 + 0.85 * face[good])[:, None]
        for ts, c, size in fire:                                # the muzzle flashes
            a = t - ts
            if 0 <= a < 0.6:
                r = np.abs(pd - at[c])
                fr = over(fr, YELLOW, np.exp(-(r / (70 * size)) ** 2) * np.exp(-a / 0.12), 1.0)
                fr = over(fr, WHITE, np.exp(-(r / (34 * size)) ** 2) * np.exp(-a / 0.09), 1.0)
                fr = over(fr, WHITE, np.exp(-((r - 900 * a) / 14) ** 2) * np.exp(-a / 0.15), 1.0)
        if t >= B.at(32):                                       # all in: silver over everything
            fr = S.sparkle(fr, t, 0.05 + 0.25 * B.hit(t - 0, 0.3, 0.125))
        out[f][path] = np.clip(fr, 0, 1)
    out[:20] *= np.linspace(0, 1, 20)[:, None, None]
    return finish(out, G, 1.8)


def score(M, G):
    from pixelhome.audio import whoosh
    S = Stage(G)
    K = Band(M, level=0.95, use=('bass',))
    o = K.o
    side = M.hits('VSCO 1 Percussion/drums/snare/drum3_marching/*.wav')
    beat = B.beat
    prog = [(46, 'maj'), (46, 'maj'), (51, 'maj'), (46, 'maj'), (43, 'min'), (48, 'dom'), (41, 'dom'), (41, 'dom')]           # B flat
    A = [(0, 1, 70), (1, 1, 74), (2, .5, 77), (2.5, .5, 75), (3, 1, 74), (4, .5, 75), (4.5, .5, 77), (5, 1, 79), (6, 2, 77),
         (8, 1, 75), (9, 1, 79), (10, .5, 82), (10.5, .5, 81), (11, 1, 79), (12, .5, 77), (12.5, .5, 75), (13, 1, 74), (14, 2, 70),
         (16, 1, 67), (17, 1, 70), (18, .5, 74), (18.5, .5, 72), (19, 1, 70), (20, 1, 72), (21, 1, 76), (22, 2, 79),
         (24, .5, 77), (24.5, .5, 77), (25, 1, 75), (26, .5, 74), (26.5, .5, 74), (27, 1, 72), (28, 1, 74), (29, 1, 75), (30, 2, 77)]
    holes = [(g - 0.3, g + 2 * B.bar - 0.05) for g in GUSTS]
    quiet = lambda t: any(a <= t < b for a, b in holes)
    for bar in range(BARS):
        t0 = B.at(bar)
        lvl = 0.8 + 0.3 * bar / BARS
        for e in range(16):                                     # the drum line never stops, except for the wind
            t = t0 + e * beat / 4
            if quiet(t):
                continue
            v = (118, 60, 82, 66, 104, 60, 90, 70)[e % 8] if bar >= 2 else (110 if e % 4 == 0 else 70)
            M.add('tops', side.play(v), t, 0.8 * lvl, 0.15)
        if quiet(t0 + 0.01) or bar < 2:
            continue
        root, q = prog[(bar - 2) % 8]
        ch = voice(root, q, 58)
        for b in range(4):
            t = t0 + b * beat
            o.hit('bass drum', t, 112, gain=0.55)
            K.drum('kick', t, 0.55)
            m = root if b % 2 == 0 else root - 5
            o.play('tuba', m, t, 0.2, 112, gain=1.0)
            K.n('bass', m, t, 0.18, 92)
            for m in ch:                                        # off the beat, as horns in a march do
                o.play('horns', m, t + beat / 2, 0.15, 100, gain=0.45)
        if bar % 8 == 2:
            o.hit('crash', t0, 112, gain=0.4)
    for start in (2, 10, 18, 26, 34):
        for b, l, m in A:
            t, d = B.at(start, b), l * beat * 0.92
            if quiet(t) or t >= B.at(BARS) - 0.05:
                continue
            o.play('trumpets', m, t, min(d, 0.24) if l <= 1 else d, 114, gain=0.9)
            if start >= 10:
                o.play('trombones', m - 12, t, min(d, 0.24) if l <= 1 else d, 110, gain=0.7)
            if start >= 18:
                for s in range(2):
                    o.play('piccolo', m + 12 + (0 if s == 0 else 2), t + s * d / 2, 0.12, 96, gain=0.5)
            if start >= 34:
                o.play('violins', m + 12, t, d, 110, gain=0.8)
                o.play('glock', m + 12, t, 0.2, 88, gain=0.3)
    for g in GUSTS:
        M.add('tops', whoosh(3.0, 250, 4200, 1.0, 5), g - 0.4, 2.2, 0.2)
        o.hit('cymbal swell', g + 0.4, 104, gain=0.4)
        for i in range(12):
            K.drum('snare', B.at(0) * 0 + g + B.bar + i * B.bar / 12, 0.12 + 0.03 * i)
    for t, c, size in shots():
        p = S.pan(cannons(S)[c])
        K.boom(t, 0.42 * size / (1.6 if size > 1.2 else 1), p)
    last = B.at(BARS)
    K.chord([46, 62, 65, 70, 74], last, 1.6, 120, gain=0.9)
    o.play('tuba', 46, last, 1.4, 116, gain=1.0)
    o.play('piccolo', 82, last, 1.4, 100, gain=0.5)
    for i in range(2):
        o.hit('crash', last + 0.01 * i, 122, gain=0.5, pan=i - 0.5)
    K.crackle(last + 0.2, 2.2, 1.2)
    K.finish()
