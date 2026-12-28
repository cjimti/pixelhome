"""Clockwork: eleven sparks, eleven speeds, one house, and the moment they all come back together.

Eleven coloured sparks leave the door together and swing between the two free ends of the roofline. The first makes 12
swings in the piece, the next 13, and so on to 22, so they start as one, fan out, and drift through every pattern the numbers
hold: a comb, a pair of waves crossing, thirds, halves, chaos, and back again, until on the last beat all eleven meet at
the door and the house goes up in light. Nothing is animated by hand; it is only arithmetic.

It writes its own music too. Each spark rings a note every time it passes the door, the slow ones low and the fast ones high,
on a pentatonic scale, so the tune comes apart and together exactly as the lights do. Strings hold the harmony under it
and a drum joins for the last third, when the patterns start to close."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import (BLUE, CHAMPAGNE, CYAN, GOLD, GREEN, MAGENTA, NAVY, ORANGE, PINK, RED, TEAL, VIOLET, WHITE,
                             YELLOW, Band, Grid, Shells, Stage)

CODE = 'NY11'
TITLE = 'Clockwork'
KIND = 'show'
DESCRIPTION = ('Eleven sparks swing across the roof at eleven speeds. They start as one, scatter into every pattern the '
               'numbers hold, ring a bell each time they pass the door, and all come home on the same beat.')

SWING = 92.0                    # seconds from together to together
LEAD, TAIL = 2.0, 9.0
MEET = LEAD + SWING
N = 11
FIRST = 12                      # swings of the slowest
COL = [RED, ORANGE, GOLD, YELLOW, GREEN, TEAL, CYAN, BLUE, VIOLET, MAGENTA, PINK]
NOTES = [53, 57, 60, 62, 65, 69, 72, 74, 77, 81, 84]              # F major with a sixth, low to high
B = Grid(120, LEAD)


def phase(k, t):
    """Where spark k is, -1 (outer end of Left's side) .. 1 (the end of Right), 0 the door."""
    return np.sin(2 * np.pi * (FIRST + k) * (t - LEAD) / SWING)


def passes(k):
    """When spark k passes the door."""
    n = np.arange(0, 2 * (FIRST + k) + 1)
    return LEAD + n * SWING / (2 * (FIRST + k))


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(MEET + TAIL)
    out = np.zeros((F, S.N, 3), np.float32)
    pos = S.side * S.out                                        # -1..1, the door at 0
    ps = [passes(k) for k in range(N)]
    sky = Shells(S, [(MEET, S.porch, WHITE, 2.2, GOLD)] + [(MEET + 0.6 * (i + 1), d, COL[(3 * i) % N], 1.0, COL[(3 * i + 5) % N])
                     for i, d in enumerate((S.mid('Left'), S.mid('Right'), S.mid('Porch Left'), S.L * 0.92, S.a['Left'] + 60,
                                            S.mid('Porch Right'), S.mid('Right')))], seed)
    trail = np.zeros((S.N, 3))
    for f in range(F):
        t = f * DT
        trail *= np.exp(-DT / 0.42)                             # every spark leaves light behind it
        if t < MEET:
            c = max(t, LEAD)
            for k in range(N):
                p0, p1 = phase(k, max(c - DT, LEAD)), phase(k, c)
                lo, hi = min(p0, p1) - 0.008, max(p0, p1) + 0.008
                on = (pos >= lo) & (pos <= hi)
                trail[on] = COL[k]
            fr = light(NAVY, 0.22 + 0.25 * S.twinkle(t, 0.4))
            m = trail.max(1)
            fr = fr * (1 - np.clip(3 * m, 0, 1))[:, None] + trail * (0.25 + 0.75 * m)[:, None]
            for k in range(N):                                  # the spark itself, and a ripple from the door as it rings
                fr = over(fr, WHITE if t > LEAD else CHAMPAGNE, np.exp(-((pos - phase(k, c)) / 0.007) ** 2), 1.0)
                a = t - ps[k][max(0, np.searchsorted(ps[k], t, side='right') - 1)]
                if t >= LEAD and a < 0.9:
                    r = 0.9 * a
                    fr = over(fr, COL[k], 0.75 * np.exp(-((S.out - r) / 0.018) ** 2) * np.exp(-a / 0.35), 0.9)
            u = (t - LEAD) / SWING
            if u > 0.62:                                        # the last third: the house starts to glow with the drum
                g = smoothstep(0.62, 1.0, u)
                fr = np.maximum(fr, S.rainbow(S.out * 0.8 - t * 0.12, 1.0) * perc(0.42 * g * (0.5 + 0.5 * B.hit(t, 0.2))))
            fr = S.sparkle(fr, t, 0.015 + 0.09 * max(0, u - 0.5) ** 2 * 4)
        else:
            a = t - MEET
            front = 1.7 * a
            fr = S.rainbow(0.6 * S.out - 0.4 * a, 0.5) * perc(0.65)
            fr = fr * smoothstep(front, front - 0.05, S.out)[:, None]
            fr = sky(fr, t)
            fr = S.sparkle(fr, t, (0.12 + 0.6 * np.exp(-a / 1.8)) * (S.out < front), WHITE, 1.0, 1.7)
            fr = over(fr, WHITE, np.exp(-((S.out - front) / 0.05) ** 2), 1.0)
            fr = fr * (1 - smoothstep(TAIL - 3.0, TAIL - 0.3, a))
        out[f] = np.clip(fr, 0, 1)
    out[:20] *= np.linspace(0, 1, 20)[:, None, None]
    return finish(out, G)


def score(M, G):
    S = Stage(G)
    K = Band(M, level=0.9, use=('pad', 'bass', 'bell'))
    o = K.o
    mar = M.sampler('Percussion/Marimba/*.wav', tune=-12)
    o.bus('mallets', 0.60, 'bells')
    for k in range(N):
        for i, t in enumerate(passes(k)):
            if t >= MEET - 0.01:
                continue
            v = 104 if i % 2 == 0 else 92
            pan = 0.5 * (k / (N - 1) * 2 - 1) * (1 if i % 2 else -1)
            M.add('mallets', mar.play(NOTES[k], v), t, 0.9, pan)
            if k >= 4:
                o.play('glock', NOTES[k], t, 0.3, v - 18, pan, 0.30)
            else:
                o.play('harp', NOTES[k], t, 0.6, v, pan, 0.8)
    prog = [(41, 'maj'), (38, 'min'), (34, 'maj'), (36, 'sus'), (41, 'maj'), (45, 'min'), (34, 'maj'), (36, 'maj')]
    from pixelhome.party import voice
    bars = int(SWING // 4)
    for b in range(bars):                                       # a chord every two bars, growing
        t, (root, q) = LEAD + 4 * b, prog[b % 8]
        v = 62 + int(44 * b / bars)
        ch = voice(root, q, 57)
        o.play('cellos', root + 12, t, 4.0, v, gain=0.8)
        for m in ch:
            K.n('pad', m, t, 3.95, v)
            if b >= bars // 3:
                o.play('violas', m, t, 4.0, v, gain=0.6)
            if b >= 2 * bars // 3:
                o.play('violins', m + 12, t, 4.0, v, gain=0.7)
                o.play('horns', m, t, 3.9, v, gain=0.35)
        if b >= int(0.62 * bars):
            for e in range(8):
                K.drum('kick', t + e / 2, 0.75)
                K.drum('open', t + e / 2 + 0.25, 0.6)
                K.n('bass', root + 12, t + e / 2 + 0.25, 0.2, 96)
                if e % 2:
                    K.drum('clap', t + e / 2, 0.7)
    K.riser(MEET - 6, MEET, 1.0)
    for i in range(24):
        K.drum('snare', MEET - 3 + i / 8, 0.15 + 0.025 * i)
    K.drum('sub', MEET, 1.1)
    K.boom(MEET, 1.0)
    for i in range(2):
        o.hit('crash', MEET + 0.01 * i, 122, gain=0.5, pan=i - 0.5)
    for m in NOTES:                                             # every note at once
        M.add('mallets', mar.play(m, 118), MEET, 0.7)
        o.play('harp', m, MEET, 2.0, 112, gain=0.6)
    K.chord([41, 60, 65, 69, 72], MEET, 5.0, 112, gain=0.7)
    for m in (65, 69, 72, 77):
        o.play('violins', m, MEET, 6.0, 104, gain=0.7)
        K.n('pad', m, MEET, 6.0, 96)
    o.play('tuba', 41, MEET, 4.0, 108, gain=0.7)
    for i in range(7):
        K.boom(MEET + 0.6 * (i + 1), 0.5, (-0.6, 0.6, -0.3, 0.8, -0.8, 0.3, 0.5)[i])
        K.crackle(MEET + 0.6 * (i + 1) + 0.2, 1.4, 0.7)
        o.play('glock', NOTES[(3 * i) % N], MEET + 0.6 * (i + 1), 0.4, 92, gain=0.4)
    K.finish()
