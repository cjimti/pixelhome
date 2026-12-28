"""Auld Lang Syne: the song everyone knows one verse of, for the end of the set.

It starts with almost nothing: one candle of light on the porch and a single fiddle, and each note lights its own piece of the
roof, low notes by the door and high ones out along the wings, so the tune draws itself on the house and stays there, glowing.
The second time through a hand reaches for the next one: chains of light link along the wings and sway together with the bar,
the way people do with their arms crossed. The third time is up a tone with everything lit: every note throws rings from the
door to both ends, shells burst on the long ones, and the last "syne" is held under all the sparkle the house has.

The tune is the traditional one printed in 1799, the words are Burns's (1788); the arrangement is ours."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import (AULD, AULD_CHORDS, BLUE, CHAMPAGNE, CYAN, GOLD, GREEN, MAGENTA, ORANGE, PINK, RED, VIOLET, WHITE, YELLOW,
                             Band, Grid, Shells, Stage, voice)
from pixelhome.sparkle import dissolve, hash01, rank

CODE = 'NY17'
TITLE = 'Auld Lang Syne'
KIND = 'show'
DESCRIPTION = ('One fiddle and one light on the porch, and every note lights its own piece of the roof. Then the whole street '
               'links arms, and the last time through the house lets go of everything.')

B1, B2 = Grid(92, 2.4), None
V1 = B1.at(0)
V2 = B1.at(16) + 0.0
V3 = B1.at(32) + B1.bar                 # a bar to turn the key
LAST = V3 + 60 * B1.beat
END = LAST + 7.5
KEYS = (65, 65, 67)
Q = B1.beat
WARM = [GOLD, ORANGE, RED, PINK, CHAMPAGNE]


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    tune = [[(v + b * Q, l * Q, n) for b, l, n in AULD] for v in (V1, V2, V3)]
    rk = rank(S.N, 5)
    share = lambda n: (n + 5) / 14.0                            # a note's place: 0 by the door, 1 at the ends
    pal = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, VIOLET, MAGENTA]
    bursts = [(V3 + 2 * k * 2 * Q, S.mid(n), pal[(3 * i) % 8], 1.3, pal[(3 * i + 4) % 8])
              for i, (k, n) in enumerate(((3, 'Left'), (3, 'Right'), (7, 'Porch Left'), (7, 'Right'), (11, 'Left'), (11, 'Porch Right')))]
    bursts += [(LAST, S.porch, WHITE, 2.4, GOLD)] + [(LAST + 0.5 * (i + 1), S.mid(n), pal[(3 * i + 1) % 8], 1.2, GOLD)
                                                     for i, n in enumerate(('Left', 'Right', 'Porch Left', 'Porch Right', 'Left', 'Right'))]
    sky = Shells(S, bursts, seed)
    warm = np.zeros(S.N)                                        # how lit the first verse has left each pixel
    tint = np.zeros((S.N, 3))
    link = 150.0
    for f in range(F):
        t = f * DT
        bed = 0.10 + 0.32 * S.twinkle(t, 0.35)
        if t < V2 - 0.02:                                       # the tune draws itself
            fr = light(VIOLET, 0.16 + bed * 0.8)
            for k, (tn, ln, n) in enumerate(tune[0]):
                a = t - tn
                if 0 <= a < 0.6:
                    p = share(n)
                    reach = 0.10 * smoothstep(0, 0.5, a)
                    m = np.abs(S.out - p) < reach
                    warm[m] = 1.0
                    tint[m] = WARM[int(n + 5) % 5]
            warm *= np.exp(-DT / 7.0)
            fr = fr * (1 - warm)[:, None] + tint * perc(0.35 + 0.35 * warm + 0.12 * np.sin(5 * t + 9 * rk))[:, None] * np.clip(1.5 * warm, 0, 1)[:, None]
            for tn, ln, n in tune[0]:
                a = t - tn
                if 0 <= a < ln + 0.5:
                    e = np.exp(-a / (0.6 + ln))
                    k = np.exp(-((S.out - share(n)) / 0.035) ** 2)
                    fr = over(fr, CHAMPAGNE, np.clip(1.5 * k * e, 0, 1), 1.0)
                    fr = S.sparkle(fr, t, 0.8 * np.exp(-(np.abs(S.out - share(n)) / 0.09)) * e, WHITE, 1.0, 1.8)
            flick = 0.75 + 0.15 * np.sin(11 * t) + 0.10 * np.sin(17.3 * t)
            fr = over(fr, ORANGE, np.exp(-(S.dist / 26) ** 2), flick)
            fr = over(fr, YELLOW, np.exp(-(S.dist / 11) ** 2), 1.0)
        elif t < V3 - Q - 0.02:                                 # arms linked, swaying
            a = t - V2
            sway = 46 * np.sin(np.pi * a / (2 * Q))
            u = (S.dist - sway * S.side * np.where(S.wings > 0, 1, 0.6)) / link
            i = np.floor(u).astype(int)
            arch = 1 - np.abs(2 * (u - np.floor(u)) - 1)
            c = cycle(pal, i * 1.0 + np.floor(a / (4 * B1.bar)) * 3, 0.0)
            fr = c * perc(0.28 + 0.55 * arch)[:, None]
            fr = over(fr, WHITE, np.exp(-(np.minimum(u - np.floor(u), 1 - u + np.floor(u)) / 0.05) ** 2), 1.0)    # the hands
            for tn, ln, n in tune[1]:
                b = t - tn
                if 0 <= b < 1.6:
                    fr = over(fr, CHAMPAGNE, 0.8 * np.exp(-((S.out - 0.85 * b) / 0.03) ** 2) * np.exp(-b / 0.8), 1.0)
            fr = S.sparkle(fr, t, 0.05 + 0.10 * a / (V3 - V2))
        elif t < LAST:
            a = t - V3
            bar = int(max(a, 0) // B1.bar)
            fr = S.rainbow(0.9 * S.out - 0.22 * a + 0.125 * bar, 0.4) * perc(0.48 + 0.10 * B1.hit(t, 0.2))
            for j, (tn, ln, n) in enumerate(tune[2]):
                b = t - tn
                if 0 <= b < 1.6:
                    c = pal[(j * 3) % 8]
                    for way in (S.out, 1 - S.out) if bar >= 8 else (S.out,):
                        wake = (way < b) * np.exp(-(b - way) / 0.12) * np.exp(-b / 0.7)
                        fr = over(fr, c, 0.9 * wake, 1.0)
                        fr = over(fr, WHITE, np.exp(-((way - b) / 0.035) ** 2) * np.exp(-b / 1.0), 1.0)
            fr = sky(fr, t)
            fr = S.sparkle(fr, t, 0.10 + 0.14 * np.clip(a / (LAST - V3), 0, 1))
        else:
            a = t - LAST
            front = 1.5 * a
            flow = 0.45 + 0.4 * np.clip(np.sin(S.dist / 32 - 7 * a), 0, 1)
            fr = cycle([GOLD, ORANGE, GOLD, CHAMPAGNE], S.out * 3 - a, 1.0) * perc(flow)[:, None]
            fr = sky(fr, t)
            fr = S.sparkle(fr, t, 0.10 + 0.75 * np.exp(-a / 2.2), WHITE, 1.0, 1.7)
            fr = over(fr, WHITE, np.exp(-((S.out - front) / 0.06) ** 2), 1.0)
            fr = fr * dissolve(rk, 1 - smoothstep(3.2, END - LAST - 0.6, a), 0.08)[:, None]
        out[f] = np.clip(fr, 0, 1)
    out[:30] *= np.linspace(0, 1, 30)[:, None, None]
    return finish(out, G, 0.6)


def score(M, G):
    S = Stage(G)
    K = Band(M, level=1.0, orchestra=2.2, use=('pad',))
    o = K.o
    fiddle = M.sampler('Strings/Solo Violin/Arco Vib/*.wav', tune=-12)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('fiddle', 0.60, 'strings')
    o.bus('piano', 0.50, 'keys')
    for vi, v0 in enumerate((V1, V2, V3)):
        key = KEYS[vi]
        for b, l, n in AULD:
            t, d, m = v0 + b * Q, l * Q, key + n
            if vi == 2 and b == 60:
                continue
            v = 96 + 8 * vi + (6 if b % 4 == 0 else 0)
            if vi == 0:
                M.add('fiddle', fiddle.play(m, v, dur=d + 0.05, release=0.2), t, 0.9, 0.05)
                if b >= 31:                                     # the chorus: a cello under the fiddle
                    o.play('cellos', m - 12, t, d + 0.05, 92, gain=0.8)
            elif vi == 1:
                o.play('violins', m, t, d + 0.05, v, gain=0.9)
                o.play('clarinets', m, t, d, 94, gain=0.7)
                o.play('flutes', m + 12, t, d, 88, gain=0.6 if b >= 31 else 0.3)
                if b >= 31:
                    o.play('horns', m, t, d + 0.04, 96, gain=0.6)
            else:
                o.play('violins', m + 12, t, d + 0.05, v, gain=1.0)
                o.play('violins', m, t, d + 0.05, v, gain=0.7)
                o.play('trumpets', m, t, d * 0.96, v, gain=0.7)
                o.play('horns', m - 12 if m > 70 else m, t, d + 0.03, v, gain=0.6)
                o.play('flutes', m + 12, t, d, 98, gain=0.6)
                o.play('glock', m + 12, t, d, 78, gain=0.25)
        for bar, pair in enumerate(AULD_CHORDS):
            for h, (root, kind) in enumerate(pair):
                t = v0 + (bar * 4 + 2 * h) * Q
                if vi == 2 and bar == 15:
                    continue
                low = 36 + (key + root - 36) % 12
                ch = voice(key + root, kind, 55)
                if vi == 0:                                     # the piano, rolled and quiet
                    if bar >= 4:
                        for e, m in enumerate([low + 12] + ch[:3]):
                            M.add('piano', piano.play(m, 74 + bar, dur=2 * Q), t + e * Q / 2, 0.75, -0.15)
                    for m in ch:
                        K.n('pad', m, t, 2 * Q, 58 + bar)
                    continue
                o.play('basses', low, t, 2 * Q, 96, gain=0.8)
                for m in ch:
                    o.play('violas', m, t, 2 * Q, 84 + 10 * (vi - 1), gain=0.5)
                    o.play('cellos', m - 12, t, 2 * Q, 84, gain=0.4)
                    K.n('pad', m, t, 2 * Q, 76)
                for e in range(4):                              # harp all through the swaying
                    o.play('harp', (ch + [ch[0] + 12])[(e * (1 if h == 0 else 3)) % 4], t + e * Q / 2, 0.4, 86, gain=0.7)
                if vi == 2:
                    K.chord([low + 12] + ch, t, 1.9 * Q, 100, gain=0.42)
                    o.play('tuba', low, t, 1.9 * Q, 100, gain=0.6)
                    for b in range(2):
                        K.drum('kick', t + b * Q, 0.7)
                        K.drum('snare', t + (b + 0.5) * Q, 0.35)
                        K.drum('open', t + (b + 0.5) * Q, 0.4)
            if vi and bar % 4 == 0:
                o.hit('timpani', v0 + bar * 4 * Q, 100 + 8 * vi, pitch=(key + 7 - 50) % 12 - 12, gain=0.4)
                o.hit('crash', v0 + bar * 4 * Q, 84 + 12 * vi, gain=0.18 * vi)
                K.bell(key, v0 + bar * 4 * Q, 90, 0.5 * vi)
    turn = V3 - 1.0 * Q                                         # the bar that turns the key
    for m in voice(38, 'dom', 55):
        o.play('violins trem', m + 12, turn - 3 * Q, 3.9 * Q, 100, gain=0.8)
        o.play('trombones', m - 12, turn - 3 * Q, 2.8 * Q, 96, gain=0.5)
    o.hit('timpani roll', turn - 2.5 * Q, 108, pitch=0, gain=0.45)
    o.hit('cymbal swell', V3 - 1.7, 108, gain=0.45)
    for m in (43, 55, 59, 62, 67, 71, 74, 79):                  # the last "syne"
        o.play('trombones' if m < 60 else 'trumpets', m if m < 78 else 67, LAST, 4.0, 114, gain=0.42)
        o.play('cellos' if m < 58 else 'violins', m, LAST, 6.4, 106, gain=0.65)
        K.n('pad', m, LAST, 6.5, 92)
    o.play('tuba', 43, LAST, 4.0, 110, gain=0.8)
    K.drum('sub', LAST, 0.9)
    for i in range(3):
        o.hit('crash', LAST + 0.01 * i, 122, gain=0.45, pan=(i - 1) * 0.6)
    o.hit('timpani roll', LAST, 114, pitch=-7, gain=0.4)
    for i in range(8):
        K.bell((67, 74, 71, 79)[i % 4] - (12 if i % 4 == 3 else 0), LAST + i * Q, 108 - 6 * i, 0.8)
        o.play('harp', (79, 74, 71, 67)[i % 4], LAST + i * Q / 2, 0.6, 96 - 4 * i, gain=0.7)
    pal = (('Left', 'Right'), ('Porch Left', 'Right'), ('Left', 'Porch Right'))
    for i, k in enumerate((3, 7, 11)):
        for n in pal[i]:
            K.boom(V3 + 4 * k * Q, 0.45, S.pan_run(n))
            K.crackle(V3 + 4 * k * Q + 0.2, 1.4, 0.8, S.pan_run(n))
    for i, n in enumerate(('Left', 'Right', 'Porch Left', 'Porch Right', 'Left', 'Right')):
        K.boom(LAST + 0.5 * (i + 1), 0.5, S.pan_run(n))
        K.crackle(LAST + 0.5 * (i + 1) + 0.2, 1.6, 0.9, S.pan_run(n))
    K.finish()
