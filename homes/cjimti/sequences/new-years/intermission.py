"""Intermission: five minutes of violet house filling with champagne before the New Year's set.

The shared countdown (pixelhome/intermission.py) does the telling: a violet bed holds the house while champagne gold fills it
from the outer ends to the middle of Porch Front. What has filled fizzes: bubbles run through it toward the door, and glitter
catches the light. On the violet part, slow coloured glints drift like people arriving. A toast is rung on a glass every minute,
once for each minute left.

The music is the band warming up in a hotel lounge: piano, plucked bass, brushes, a clarinet and then a horn taking the tune.
At the full house the glass is tapped, and brass calls everyone back outside."""
import numpy as np
from pixelhome.fx import DT, hexc, light, smoothstep
from pixelhome.intermission import MARKS, SECONDS, countdown, order, reach
from pixelhome.oratorio import over
from pixelhome.party import CYAN, MAGENTA, PINK, TEAL, WHITE, Band, Grid, Stage, voice

CODE = 'NY18'
TITLE = 'Intermission'
KIND = 'intermission'
DESCRIPTION = ('The house glows violet and fills with champagne toward the porch over five minutes, bubbles rising through it. '
               'A glass is rung once for every minute left. When it is full, somebody makes a toast and the show begins.')
BED, FILL = hexc('#5a10ff'), hexc('#ff9a18')
FULL = MARKS['full']
CHIMES = [(m, 4 - i) for i, m in enumerate(MARKS['minutes'])]
B = Grid(96)                                    # a bar is 2.5 s, so a minute is 24 bars


def render(G, seed=1):
    out = countdown(G, bed=BED, fill=FILL, seed=seed)
    S = Stage(G, seed)
    v = order(G)
    for f in range(len(out)):
        t = f * DT
        r = reach(t)
        filled = smoothstep(-0.012, 0.012, v - r) * (1 - smoothstep(FULL + 12, FULL + 15, t))
        fr = out[f].astype(float)
        rise = (v * 5.5 + 0.22 * t * (1 + t / 300)) % 1.0         # bubbles, toward the door
        fr = over(fr, WHITE, 0.8 * np.exp(-((rise - 0.5) / 0.035) ** 2) * filled * (S.pi % 3 > 0), 0.85)
        g = S.twinkle(t, 0.22) * (1 - filled)
        for i, c in enumerate((MAGENTA, CYAN, PINK, TEAL)):
            fr = over(fr, c, g * (S.pi * 7 % 4 == i), 0.75)
        ring = sum(np.exp(-(t - m - k * 1.25) / 0.4) for m, n in CHIMES for k in range(n) if 0 <= t - m - k * 1.25 < 2)
        fr = S.sparkle(fr, t, 0.02 * filled + 0.25 * min(ring, 1) * filled + 0.3 * (FULL <= t) * np.exp(-max(t - FULL, 0) / 5))
        out[f] = np.clip(fr, 0, 1)
    return out


def score(M, G):
    K = Band(M, level=0.5, orchestra=1.6)
    o = K.o
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    pizz = M.sampler('Strings/Solo Contrabass/Pizz/*.wav', tune=-12)
    tri = M.hits('Percussion/Triangle3-Hit*.wav')
    o.bus('piano', 0.42, 'keys')
    o.bus('pizz', 0.15, 'low')
    q = B.beat
    prog = [(41, 'maj7'), (38, 'min7'), (43, 'min7'), (36, 'dom'), (45, 'min7'), (38, 'min7'), (43, 'min7'), (36, 'dom')]     # F, I vi ii V
    tune = [(0, 2, 69), (2, 1, 72), (3, 1.5, 76), (4.67, 1.3, 74), (6, 2, 72), (8, 1.67, 70), (9.67, 1.3, 74), (11, 1, 77), (12, 3, 76),
            (15.67, .33, 72), (16, 2, 72), (18, 1, 69), (19, 1, 72), (20, 1.67, 74), (21.67, 2, 65), (24, 1.67, 67), (25.67, 1.3, 70),
            (27, 1, 74), (28, 3, 72)]
    for bar in range(int(FULL / B.bar)):
        t0 = B.at(bar)
        root, kind = prog[bar % 8]
        ch = voice(root, kind, 56)
        for b, iv in enumerate((0, 7, 12, 7) if kind != 'min7' else (0, 3, 7, 10)):
            M.add('pizz', pizz.play(root + iv, 92), t0 + b * q, 0.9)
            if bar >= 8:
                K.drum('open', t0 + b * q, 0.35 if b % 2 else 0.22, 0.25)
                if b % 2:
                    K.drum('hat', t0 + (b + 0.67) * q, 0.4, 0.25)
        for b in ((0.67, 2.67) if bar % 2 else (0, 2.67)):
            for m in ch:
                M.add('piano', piano.play(m, 74, dur=1.2 * q), t0 + b * q, 0.55, -0.2)
        if bar >= 48:
            for m in ch[1:]:
                o.play('violas', m, t0, B.bar, 66, gain=0.5)
    who = ['piano', 'clarinets', 'horns', 'violins', 'flutes', 'clarinets', 'piano', 'horns', 'violins', 'clarinets', 'flutes', 'violins', 'horns']
    for k, name in enumerate(who):
        for b, l, m in tune:
            t = B.at(8 * k + 4, b)
            if t > FULL - 1.5 or k == 0:
                continue
            m = m - 12 if name == 'horns' else m
            if name == 'piano':
                M.add('piano', piano.play(m + 12, 90, dur=l * q), t, 0.8, 0.1)
            else:
                o.play(name, m, t, l * q * 0.97, 88, gain=0.8)
    for m, n in CHIMES:
        for i in range(n):
            M.add('piano', tri.play(112), m + 1.25 * i, 1.0, 0.0)
            o.play('glock', 84, m + 1.25 * i, 0.5, 90, gain=0.5)
    o.hit('timpani roll', FULL - 2.4, 92, pitch=-9, gain=0.35)
    for i in range(6):
        M.add('piano', tri.play(118), FULL - 1.2 + 0.2 * i, 0.8)
    o.hit('crash', FULL, 108, gain=0.35)
    for b, l, m in [(0, .75, 65), (.75, .25, 65), (1, 1, 69), (2, 1, 72), (3, 2, 77), (5, 1, 76), (6, .75, 74), (6.75, .25, 72), (7, 1, 70), (8, 4, 72),
                    (12, 1, 74), (13, 1, 76), (14, 4, 77)]:
        o.play('trumpets', m, FULL + b * q, l * q * 0.95, 106, gain=0.9)
        o.play('horns', m - 12, FULL + b * q, l * q * 0.95, 100, gain=0.7)
    for b, r, kind in ((0, 41, 'maj'), (4, 46, 'maj'), (8, 36, 'dom'), (12, 36, 'dom'), (14, 41, 'maj')):
        for m in voice(r, kind, 56):
            o.play('trombones', m - 12 if m > 64 else m, FULL + b * q, (4 if b < 12 else 2) * q, 92, gain=0.4)
            o.play('violins', m + 12, FULL + b * q, (4 if b != 12 else 2) * q, 88, gain=0.5)
        o.play('tuba', r, FULL + b * q, 2 * q, 96, gain=0.6)
    K.finish()
