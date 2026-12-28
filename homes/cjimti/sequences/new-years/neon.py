"""Neon: midnight on an empty road, everything lit up pink.

The house is a drive through a neon city. The porch is the horizon: lines of light start there and rush out along both wings
toward the street, slow, then faster and faster as the car picks up speed, magenta on one side and cyan on the other. Signs
stutter on in the runs, buzz, and hold; a tunnel closes round the porch and opens on an orange sun, striped, sitting on the
horizon; traffic goes by in both directions. In the last chorus the whole street is rushing.

Synths and a big drum, 112 to the minute, in A minor."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import BLUE, CYAN, GOLD, MAGENTA, NAVY, ORANGE, PINK, RED, TEAL, VIOLET, WHITE, YELLOW, Band, Grid, Stage, voice
from pixelhome.sparkle import hash01

CODE = 'NY15'
TITLE = 'Neon'
KIND = 'show'
DESCRIPTION = ('A night drive with the porch for a horizon: neon lines rush out along both wings, signs stutter on, a tunnel '
               'opens on a striped orange sun, and the car keeps getting faster.')

B = Grid(112, 0.5)
SIGNS, TUNNEL, SUN, RUSH, LAST = B.at(8), B.at(16), B.at(24), B.at(32), B.at(42)
END = LAST + 3.5


def speed(t):
    """How far the car has come, in lines passed: it keeps accelerating."""
    pts = [(0, 0.5), (SIGNS, 1.2), (TUNNEL, 1.8), (SUN, 1.5), (RUSH, 2.4), (LAST, 4.0), (END, 4.0)]
    ts = np.arange(0, END + 0.1, 0.05)
    v = np.interp(ts, *zip(*pts))
    return np.interp(t, ts, np.cumsum(v) * 0.05)


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    left = S.side < 0
    here = np.where(left[:, None], MAGENTA, CYAN)
    there = np.where(left[:, None], VIOLET, BLUE)
    depth = np.log(0.06 + S.out) / np.log(1.06)                 # perspective: lines close together at the horizon
    depth = (depth - depth.min()) / np.ptp(depth)
    tile = (S.d // 74).astype(int)
    dist = speed(np.arange(F) * DT)
    for f in range(F):
        t = f * DT
        z = dist[f]
        kick = B.hit(t, 0.18)
        x = (3.6 * depth - z) % 1.0                              # the road
        line = np.exp(-np.minimum(x, 1 - x) / 0.05)
        wake = np.exp(-(1 - x) / 0.35)
        fr = there * perc(0.26 + 0.16 * kick)
        fr = fr * (1 - wake)[:, None] + here * (perc(0.75) * wake)[:, None]
        fr = over(fr, WHITE, line * (0.75 + 0.25 * S.out), 1.0)
        if SIGNS <= t < TUNNEL:                                 # signs: blocks that stutter on, one more every half bar
            k = (t - SIGNS) / (2 * B.beat)
            for i in range(int(k) + 1):
                n = int(hash01(i, 21) * (tile.max() - 5)) + 4
                a = (k - i) * 2 * B.beat
                on = a > 0.5 or hash01(int(a * 26), i, 2) < 0.45
                m = (tile == n) | (tile == n + 1)
                e = np.minimum((S.d % 74), 74 - S.d % 74) < 6
                c = (ORANGE, YELLOW, PINK, TEAL, RED)[i % 5]
                fr = over(fr, c if on else NAVY, m * 1.0, 1.0 if on else 0.4)
                fr = over(fr, WHITE, m * e * on, 0.9)
        elif TUNNEL <= t < SUN:                                 # a tunnel: rings closing on the door, the way out getting nearer
            a = t - TUNNEL
            u = a / (SUN - TUNNEL)
            r = (7 * S.out + 1.1 * B.count(t) + smoothstep(0, 0.12, (t - B.start) % B.beat)) % 2
            fr = np.where((r < 1)[:, None], cycle([VIOLET, MAGENTA, BLUE, CYAN], 3 * S.out + 0.4 * a, 1.0) * perc(0.85), fr * 0.25)
            fr = over(fr, WHITE, np.exp(-(np.abs(r - 1) / 0.06) ** 2), 0.9)
            fr = over(fr, ORANGE, S.out < 0.10 * u ** 2 + 0.01, 1.0)
        elif SUN <= t < RUSH:                                   # the sun on the horizon, striped, with its light down the road
            a = t - SUN
            R = 0.12 + 0.22 * smoothstep(0, 6, a)
            band = (S.out / R)
            sun = S.out < R
            stripe = ((band * 7 + 0.7 * a) % 1.0) < 0.75 - 0.5 * band
            c = cycle([YELLOW, ORANGE, RED, MAGENTA], 3 * np.clip(band, 0, 0.999), 1.0)
            fr = np.where(sun[:, None], np.where(stripe[:, None], c * perc(0.95), c * perc(0.18)), fr * 0.8)
            fr = over(fr, ORANGE, 0.6 * np.exp(-np.clip(S.out - R, 0, None) / 0.12) * ~sun, 0.8)
            for j in range(5):                                  # traffic, both ways
                way = 1 if j % 2 else -1
                p = (hash01(j, 31) + way * a * (0.10 + 0.05 * hash01(j, 32))) % 1.0 * S.L
                q = (S.d - p) * way
                fr = over(fr, WHITE if way > 0 else RED, np.where(q < 0, np.exp(q / 60), np.exp(-(q / 7) ** 2)), 1.0)
        elif t >= RUSH:                                         # flat out
            a = t - RUSH
            k = B.count(t)
            flip = cycle([MAGENTA, CYAN, ORANGE, VIOLET, YELLOW, BLUE], S.runs * 1.0 + k, 0.0)
            hot = (0.35 + 0.65 * kick) * smoothstep(0, 4, a)
            fr = over(fr, flip, hot * ((S.runs + k) % 2 == 0), 0.95)           # every other run, so the colours stay pure
            fr = over(fr, WHITE, line, 1.0)
            fr = S.sparkle(fr, t, 0.05 + 0.14 * a / (LAST - RUSH))
        if t >= LAST:
            a = t - LAST
            fr = over(fr, WHITE, np.exp(-((S.out - 1.3 * a) / 0.08) ** 2), 1.0)
            fr = fr * np.where(S.out < 1.3 * a, np.exp(-(1.3 * a - S.out) / 1.0), 1)[:, None]
        fr = S.sparkle(fr, t, 0.012 + 0.10 * B.hit(t, 0.12, 0.25))
        out[f] = np.clip(fr, 0, 1)
    out[:20] *= np.linspace(0, 1, 20)[:, None, None]
    return finish(out, G, 1.2)


def score(M, G):
    K = Band(M, level=0.95, orchestra=1.4, use=('bass', 'stab', 'pad', 'pluck', 'lead', 'bell'))
    o = K.o
    q = B.beat
    prog = [(45, 'min'), (41, 'maj'), (36, 'maj'), (43, 'maj')]
    hook = [(0, 1.5, 76), (1.5, 1.5, 72), (3, 1, 74), (4, 1.5, 72), (5.5, 1.5, 69), (7, 1, 72), (8, 1.5, 67), (9.5, 1.5, 72), (11, 1, 76),
            (12, 3, 74), (15, 1, 71)]
    hook2 = [(0, 1.5, 76), (1.5, 1.5, 81), (3, 1, 79), (4, 1.5, 77), (5.5, 1.5, 76), (7, 1, 72), (8, 1.5, 76), (9.5, 1.5, 79), (11, 1, 76),
             (12, 4, 74)]
    for bar in range(42):
        t0 = B.at(bar)
        root, kind = prog[bar % 4]
        ch = voice(root, kind, 57)
        full = bar >= 32
        low = 24 <= bar < 28
        for m in ch:
            K.n('pad', m, t0, B.bar * 0.99, 96 if bar < 8 or low else 84)
        for e in range(16):                                     # an arpeggio in sixteenths, all the way down the road
            m = (ch + [ch[0] + 12, ch[1] + 12, ch[0] + 12, ch[2]])[e % (len(ch) + 4)]
            K.n('pluck', m + 12 if m < 65 else m, t0 + e * q / 4, q / 5, 84 + 12 * (e % 4 == 0))
        for e in range(8):
            if bar >= 4 and not low:
                K.n('bass', root + (12 if e % 2 else 0), t0 + e * q / 2, q * 0.4, 104)
        if bar >= 8 and not low:
            for b in range(4):
                K.drum('kick', t0 + b * q, 1.0)
                K.drum('open', t0 + (b + 0.5) * q, 0.6, 0.2)
                if b % 2:                                       # the big snare
                    K.drum('snare', t0 + b * q, 0.95)
                    K.drum('clap', t0 + b * q, 0.8)
        if 16 <= bar < 24 or full:
            for b in (0, 0.75, 1.5, 2.5, 3.25):
                for m in ch:
                    K.n('stab', m, t0 + b * q, 0.18, 100)
        if full:
            for m in ch:
                o.play('violins', m + 12, t0, B.bar, 96, gain=0.8)
        if bar % 8 == 0 and bar:
            o.hit('crash', t0, 112, gain=0.45)
        if bar % 8 == 7:
            for i in range(8):
                K.drum('tom', t0 + 2 * q + i * q / 4, 0.4 + 0.05 * i, -0.6 + 0.17 * i)
            K.riser(t0 - B.bar, t0 + B.bar, 0.8)
    for start in range(8, 40, 4):
        tune = hook if start // 4 % 2 == 0 else hook2
        for b, l, m in tune:
            t = B.at(start, b)
            K.n('bell' if start in (24,) else 'lead', m, t, l * q * 0.92, 100)
            if start >= 32:
                K.n('bell', m, t, l * q * 0.9, 96)
                o.play('violins', m + (12 if m < 77 else 0), t, l * q, 104, gain=0.7)
    for i in range(10):
        K.drum('snare', B.at(41, 2) + i * q / 5, 0.3 + 0.05 * i)
    for b, m in enumerate((69, 72, 76, 81)):
        K.n('lead', m, B.at(40, b), q * 0.9, 104)
    K.drum('kick', LAST, 1.1)
    K.drum('sub', LAST, 0.8)
    o.hit('crash', LAST, 120, gain=0.5)
    for m in voice(45, 'min', 57) + [81]:
        K.n('stab', m, LAST, 2.4, 108)
        K.n('pad', m, LAST, 3.0, 100)
    K.n('bass', 45, LAST, 2.2, 108)
    K.finish()
