"""Overture for Fireworks: an orchestra, a barge, and more gunpowder than was agreed.

Every shell bursts as a sphere in three dimensions round the house; the roofline is a slice through it, so a burst over the
garage closes round the corner onto Porch Left, and one over the lawn catches both sides of the porch at once. Rockets climb
the runs first, so you can see them coming. It starts with single shells over a midnight sky, a big one to each phrase of the
tune, then pairs, then fountains that stand on the five corners and pour while shells go off over them, and for the last sixteen
bars there is no gap at all.

The music is a ceremonial overture in D for the whole orchestra, trumpets and drums to the front, in the manner of the
fireworks music of the 1740s but written for this. The shells are fired on its beats and are part of its percussion."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import (BLUE, CHAMPAGNE, CYAN, GOLD, GREEN, MAGENTA, NAVY, ORANGE, RED, TEAL, VIOLET, WHITE, YELLOW, Band,
                             Grid, Shells, Stage, spread, voice)

CODE = 'NY16'
TITLE = 'Overture for Fireworks'
KIND = 'show'
DESCRIPTION = ('Shells burst in three dimensions round the house, fired on the beat of a grand overture for trumpets, drums and '
               'gunpowder. Singles, pairs, fountains on every corner, then everything they had left.')

B = Grid(104, 0.8)
FOUNTAIN, FINALE, LAST = B.at(16), B.at(24), B.at(38)
END = LAST + 6.0
RISE = 0.9
PAL = [GOLD, RED, CYAN, MAGENTA, GREEN, VIOLET, ORANGE, BLUE]


def shells(S):
    at, out, k = spread(S, 240, 31), [], 0

    def one(bar, beat, size, d=None, c=None):
        nonlocal k
        out.append((B.at(bar, beat), at[k] if d is None else d, PAL[k % 8] if c is None else c, size, PAL[(k + 3) % 8]))
        k += 1
    for bar in range(1, 8):                                     # singles, on the bar
        one(bar, 0, 1.25)
        if bar > 3:
            one(bar, 2, 0.8)
    for bar in range(8, 16):                                    # pairs, mirrored across the porch
        for b in (0, 2):
            u = (0.75, 0.35, 0.55, 0.9)[(2 * bar + b // 2) % 4]
            c = PAL[k % 8]
            one(bar, b, 1.0, S.porch - u * (S.porch - S.a['Left']), c)
            one(bar, b, 1.0, S.porch + u * (S.L - S.porch), c)
    for bar in range(16, 24):
        one(bar, 0, 1.4)
        one(bar, 2, 0.9)
        one(bar, 3, 0.7)
    for bar in range(24, 38):                                   # no gap at all
        for e in range(4 if bar < 32 else 8):
            one(bar, e * (1 if bar < 32 else 0.5), (1.3, 0.8, 0.9, 0.8)[e % 4])
    for n in ('Left', 'Porch Front', 'Right'):
        out.append((LAST, S.mid(n), GOLD, 2.3, ORANGE))
    return out


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    all_shells = shells(S)
    sky = Shells(S, all_shells, seed)
    rockets = [(s[0] - RISE, s[1], s[2]) for s in all_shells if s[0] < FINALE]
    corner = np.array([S.b[n] for n in ('Side', 'Left', 'Porch Left', 'Porch Front', 'Porch Right')])
    near = np.abs(S.d[:, None] - corner).min(1)
    for f in range(F):
        t = f * DT
        u = np.clip(t / LAST, 0, 1)
        fr = cycle([NAVY, BLUE, VIOLET, NAVY], S.out * 2 - 0.12 * t, 1.0) * perc(0.34 + 0.14 * u + 0.12 * S.twinkle(t, 0.4))[:, None]
        for ts, d1, c in rockets:                               # the climb, a spitting comet from a hundred units off
            a = (t - ts) / RISE
            if 0 <= a < 1:
                way = 1 if d1 < S.porch else -1
                p = d1 - way * 330 * (1 - a) ** 1.6
                q = (S.d - p) * way
                fr = over(fr, ORANGE, np.where(q < 0, np.exp(q / 55), np.exp(-(q / 6) ** 2)), 0.9)
                fr = S.sparkle(fr, t, 0.6 * np.where(q < 0, np.exp(q / 90), 0), CHAMPAGNE, 1.0, 1.6, fine=True)
        if FOUNTAIN <= t < FINALE:                              # fountains on the corners, higher on every bar
            a = t - FOUNTAIN
            h = 70 + 90 * min(1, a / 12) + 60 * B.hit(t, 0.5, 0.25)
            pour = np.clip(1 - near / h, 0, 1)
            fr = over(fr, GOLD, np.clip(1.6 * pour, 0, 1) * (0.6 + 0.4 * np.sin(near / 9 - 22 * t)), 0.9)
            fr = S.sparkle(fr, t, 0.75 * pour, WHITE, 1.0, 1.5, fine=True)
        fr = sky(fr, t)
        if t >= FINALE:
            fr = S.sparkle(fr, t, 0.05 + 0.18 * np.clip((t - FINALE) / (LAST - FINALE), 0, 1))
        if t >= LAST:
            a = t - LAST
            w = 0.42 + 0.35 * np.clip(np.sin(S.dist / 30 - 5 * a), 0, 1)
            gold = GOLD * perc(w)[:, None]
            g = 0.75 * smoothstep(0.6, 1.6, a)
            fr = fr * (1 - g) + gold * g
            fr = S.sparkle(fr, t, 0.75 * np.exp(-a / 2.0), WHITE, 1.0, 1.7)
            if a < 1:
                fr = over(fr, WHITE, np.full(S.N, np.exp(-a / 0.18)), 1.0)
        out[f] = np.clip(fr, 0, 1)
    out[:20] *= np.linspace(0, 1, 20)[:, None, None]
    return finish(out, G, 2.6)


def score(M, G):
    S = Stage(G)
    K = Band(M, level=1.0, orchestra=2.3)
    o = K.o
    q = B.beat
    prog = [[(38, 'maj')], [(45, 'maj')], [(47, 'min')], [(42, 'min')], [(43, 'maj')], [(38, 'maj')], [(43, 'maj'), (45, 'maj')], [(38, 'maj')]]
    A = [(0, 1.5, 74), (1.5, .5, 74), (2, 1, 78), (3, 1, 81), (4, 1.5, 79), (5.5, .5, 78), (6, 2, 76), (8, 1.5, 78), (9.5, .5, 79), (10, 1, 78),
         (11, 1, 74), (12, 1, 73), (13, .5, 74), (13.5, .5, 76), (14, 2, 73), (16, 1.5, 71), (17.5, .5, 74), (18, 1, 79), (19, 1, 78),
         (20, 1.5, 78), (21.5, .5, 76), (22, 2, 74), (24, 1, 79), (25, 1, 78), (26, 1, 76), (27, .5, 78), (27.5, .5, 76), (28, 4, 74)]
    C = [(0, .5, 78), (.5, .5, 79), (1, 1, 81), (2, 1, 81), (3, 1, 78), (4, .5, 76), (4.5, .5, 78), (5, 1, 79), (6, 2, 76), (8, .5, 74),
         (8.5, .5, 76), (9, 1, 78), (10, 1, 78), (11, 1, 74), (12, .5, 73), (12.5, .5, 74), (13, 1, 76), (14, 2, 73), (16, .5, 71), (16.5, .5, 73),
         (17, 1, 74), (18, 1, 79), (19, 1, 83), (20, 1.5, 81), (21.5, .5, 79), (22, 2, 78), (24, 1, 76), (25, 1, 79), (26, 1, 78), (27, 1, 76),
         (28, 4, 74)]
    for bar in range(38):
        t0 = B.at(bar)
        full = bar >= 24
        pair = prog[bar % 8]
        for h, (root, kind) in enumerate(pair):
            t = t0 + h * 2 * q
            d = B.bar / len(pair)
            ch = voice(root, kind, 55)
            low = root if root >= 40 else root
            for e in range(int(8 / len(pair))):                 # the strings bustle in eighths under everything
                o.play('cellos', low + (12 if e % 2 else 0), t + e * q / 2, 0.12, 96, gain=0.8)
                o.play('violas', ch[e % len(ch)], t + e * q / 2, 0.12, 88, gain=0.7)
                if full:
                    for z in range(2):
                        o.play('violins', ch[(e + z) % len(ch)] + 12, t + (e + z / 2) * q / 2, 0.1, 96, gain=0.6)
            o.play('basses', low, t, d * 0.95, 100, gain=0.9)
            o.play('tuba', low, t, d * 0.9, 96, gain=0.5 + 0.2 * full)
            for m in ch:
                o.play('horns', m, t, d * 0.95, 88 + 12 * full, gain=0.35 + 0.1 * full)
                if full:
                    o.play('trombones', m - 12, t, d * 0.95, 100, gain=0.35)
        for b, v in ((0, 116), (1.5, 88), (2, 108), (3, 98), (3.5, 92)) if bar % 2 == 0 or full else ((0, 112), (2, 100)):
            o.hit('timpani', t0 + b * q, v, pitch=0 if pair[0][0] in (38, 43, 47) else -5, gain=0.45)
        if bar % 4 == 0:
            o.hit('crash', t0, 108, gain=0.35)
        if full:
            for e in range(8):
                K.drum('snare', t0 + e * q / 2, 0.25 + 0.012 * (bar - 24))
                K.drum('snare', t0 + (e + 0.5) * q / 2, 0.12 + 0.012 * (bar - 24))
    for start, tune in ((0, A), (8, C), (16, A), (24, C), (32, A)):
        for b, l, m in tune:
            if start == 32 and b >= 24:
                continue
            t, d = B.at(start, b), l * q
            sh = min(d * 0.9, 0.22) if l < 1 else d * 0.95
            if start != 16:
                o.play('trumpets', m, t, sh, 110, gain=0.8)
                o.play('violins', m, t, d, 100, gain=0.7)
            else:                                               # the fountains: winds have it
                o.play('flutes', m, t, d, 104, gain=1.1)
                o.play('oboes', m, t, d, 100, gain=0.8)
                o.play('glock', m, t, d, 88, gain=0.35)
            if start >= 24:
                o.play('violins', m + 12, t, d, 110, gain=0.9)
                o.play('horns', m - 12, t, d, 108, gain=0.7)
                K.bell(m - 12, t, 84, 0.35) if b % 4 == 0 else None
    for b, m in enumerate((74, 78, 81, 81, 83, 81, 79, 76)):    # into the last chord
        o.play('trumpets', m, B.at(38) - (8 - b) * q / 2, 0.2, 116, gain=0.8)
    o.hit('timpani roll', LAST - 2.2, 116, pitch=0, gain=0.45)
    for m in (38, 50, 57, 62, 66, 69, 74, 78):
        o.play('trombones' if m < 60 else 'trumpets', m, LAST, 3.4, 116, gain=0.45)
        o.play('cellos' if m < 58 else 'violins', m, LAST, 4.6, 108, gain=0.6)
    o.play('tuba', 38, LAST, 3.4, 114, gain=0.8)
    for i in range(3):
        o.hit('crash', LAST + 0.01 * i, 124, gain=0.45, pan=(i - 1) * 0.6)
    o.hit('timpani roll', LAST, 116, pitch=0, gain=0.4)
    for s in shells(S):
        p = S.pan(s[1])
        K.boom(s[0], 0.50 * s[3] * (0.6 if s[0] >= FINALE else 1), p)
        K.crackle(s[0] + 0.25, 1.2, 0.8, p)
    K.finish()
