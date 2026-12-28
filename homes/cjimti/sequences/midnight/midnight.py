"""Midnight: the last five minutes of the year on the clock, zero on the stroke of twelve, and four minutes of everything.

The house is the clock. It starts as a deep blue city with a few gold windows, and each minute a run fills with molten gold
from its outer end: Left and Side in the first, Right in the second, Porch Left, Porch Right, and in the last minute Porch
Front closes on its middle over the door. So anyone walking up can see how long is left. The part that hasn't filled plays,
wilder every minute: a second hand of comets, colour chasing toward the porch, equalizer bars, a marquee running at double
time. At ten the whole house is gold, and every second a slam takes a tenth of it away from the outer ends, each in a hotter
colour, until one spark is left over the door. For the last third of a second there is nothing.

Then midnight: white leaves the porch in both directions, every pixel on the house sparkles, fireworks burst round the roof in
3-D, and gold pours outward. Auld Lang Syne follows on the full orchestra, each note a ring from the door, then again with
the band under it; a party in four rooms (neon panes, a mirror ball, a rainbow vortex, a kaleidoscope); the tune once more a
tone higher with everything on; a barrage; and a last rain of gold that falls out pixel by pixel.

Everything is at 120, so a bar is two seconds and the music keeps time with the clock. The show starts from FPP's schedule on
the second. `LEAD` is the city before the count begins: it takes up what the player needs to get going, so that zero is at
twelve and not after it (homes/cjimti/sequences/midnight/README.md)."""
import numpy as np
from pixelhome.fx import DT, hexc, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import (AULD, AULD_CHORDS, BLUE, CHAMPAGNE, CYAN, GOLD, GREEN, MAGENTA, NAVY, ORANGE, PINK, RED, TEAL,
                             VIOLET, WHITE, YELLOW, Band, Grid, Shells, Stage, spread, voice)
from pixelhome.sparkle import dissolve, hash01, rank

CODE = 'MN01'
TITLE = 'Midnight'
KIND = 'show'
DESCRIPTION = ('The last five minutes of the year. The house fills with gold run by run, a run a minute, then goes out a tenth '
               'at a time through the final ten seconds. At zero every pixel explodes: sparkle, fireworks, Auld Lang Syne and '
               'a party.')

LEAD = 2.0                              # seconds before the count starts (see the README before changing it)
ZERO = 300.0                            # all times below are seconds after LEAD
SONG1, SONG2, PARTY, SONG3, BARRAGE, RAIN, END = 332.0, 364.0, 396.0, 460.0, 492.0, 524.0, 542.0
B = Grid(120)
COUNT = [CYAN, BLUE, VIOLET, MAGENTA, PINK, RED, ORANGE, YELLOW, CHAMPAGNE, WHITE]      # ten .. one
HOT = [MAGENTA, ORANGE, CYAN, YELLOW, VIOLET, GREEN]


def shells(S):
    """Every firework: (time, path distance, colour, size, colour of the stars)."""
    out = []
    pal = [RED, CYAN, GOLD, MAGENTA, GREEN, VIOLET, ORANGE, BLUE]
    at = spread(S, 200, 5)
    k = 0

    def one(t, size, d=None):
        nonlocal k
        out.append((t, at[k] if d is None else d, pal[k % 8], size, pal[(k + 3) % 8]))
        k += 1
    one(ZERO, 2.2, S.porch)
    for i in range(1, 15):                          # after midnight: a big one a second, in pairs on the bar
        one(ZERO + i, 1.15 if i % 2 else 0.9)
        if i % 2 == 0:
            one(ZERO + i, 0.9)
    for i in range(16, 30, 2):
        one(ZERO + i, 1.0)
    for bar in range(3, 16, 4):                     # the song's long notes
        for base in (SONG1, SONG2, SONG3):
            one(base + 2 * bar, 1.1)
            if base == SONG3:
                one(base + 2 * bar + 0.5, 0.9)
    t, gap = BARRAGE, 1.0                           # the barrage, closer and closer together
    while t < RAIN - 2.4:
        one(t, 0.75 + 0.35 * (k % 3 == 0))
        gap = max(0.25, gap * 0.94)
        t += gap
    one(RAIN - 2, 2.2, S.porch)
    one(RAIN - 2, 1.4, S.mid('Left'))
    one(RAIN - 2, 1.4, S.mid('Right'))
    return out


def charge(S):
    """When each pixel turns to gold: a run a minute from its outer end, Porch Front last, both ends to the middle."""
    w = np.zeros(S.N)
    u = S.u
    left = S.m['Left'] > 0
    w[left] = 58 * u[left]
    side = S.m['Side'] > 0
    w[side] = 58 * (1 - u[side])                    # with Left, from the corner they share
    for name, t0, v in (('Right', 60, 1 - u), ('Porch Left', 120, u), ('Porch Right', 180, 1 - u)):
        m = S.m[name] > 0
        w[m] = t0 + 58 * v[m]
    m = S.m['Porch Front'] > 0
    w[m] = 240 + 48 * (1 - np.abs(2 * u[m] - 1))
    return w


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(LEAD + END)
    out = np.zeros((F, S.N, 3), np.float32)
    d, L, x = S.d, S.L, S.x
    full = charge(S)
    sky = Shells(S, shells(S), seed)
    wind = hash01(np.arange(S.N) // 3, 77)
    order = rank(S.N, seed + 9)
    tenth = np.minimum((10 * (1 - S.out)).astype(int), 9)       # 0 goes out on "ten", at the outer ends; 9 is the door
    inward = -S.side                                               # the way to the porch along the path
    lead = d * inward
    song = np.array([(b * B.beat, n, l * B.beat) for b, l, n in AULD])
    block = (d // 58).astype(int)
    height = np.where(S.sides > 0, S.back, np.where(S.m['Porch Front'] > 0, 1 - np.abs(2 * S.u - 1),
                      np.where(S.m['Left'] > 0, S.u, 1 - S.u)))    # 0..1 up each run, for the equalizer
    pan_x = 0.5 + 0.5 * x

    def city(t, c):
        fr = light(NAVY, 0.30 + 0.35 * S.twinkle(t, 0.5))
        lit = (wind + 0.02 * np.floor(c / 7)) % 1 < 0.13
        fr = over(fr, GOLD, lit * 1.0, 0.65)
        # the second hand: a comet round the house, its trail in ice
        p = (c * L / 10.0) % (L + 300)
        a = p - d
        k = np.where(a >= 0, np.exp(-a / 130), np.exp(-(a / 7) ** 2))
        fr = over(fr, CYAN, k, 0.95)
        return over(fr, WHITE, np.exp(-(a / 9) ** 2), 1.0)

    def chase(t, c):
        ph = lead / 330 - c / 1.0                                  # panes of colour running to the porch, a step a beat
        fr = cycle([BLUE, VIOLET, MAGENTA, CYAN], ph, 0.25) * perc(0.42 + 0.35 * B.hit(c, 0.2))
        edge = np.exp(-(((ph + 0.5) % 1.0 - 0.5) / 0.05) ** 2)
        return S.sparkle(over(fr, WHITE, 0.8 * edge, 0.9), t, 0.05)

    def equal(t, c):
        k = B.count(c, 2)
        lv = 0.25 + 0.75 * hash01(S.runs * 7 + (block % 3), k, 5) * (0.55 + 0.45 * B.hit(c, 0.25, 2))
        lv = np.maximum(lv, 0.3)
        on = smoothstep(lv + 0.02, lv - 0.02, height)
        fr = light(NAVY, np.full(S.N, 0.4))
        fr = over(fr, cycle([GREEN, YELLOW, ORANGE, RED, MAGENTA], 4.2 * height, 0.4), on, 0.8)
        return over(fr, WHITE, np.exp(-((height - lv) / 0.025) ** 2), 1.0)

    def marquee4(t, c):
        k = B.count(c, 4)
        fr = cycle(HOT, block * 1.0 + B.count(c), 0.0) * perc(0.30)
        on = ((S.pi * inward - k) % 4 == 0)
        fr = over(fr, cycle(HOT, block * 1.0 + B.count(c), 0.0), on, 1.0)
        return S.sparkle(fr, t, 0.04 + 0.10 * B.hit(c, 0.15))

    def before(t, c):
        scene = (city, city, chase, equal, marquee4)[0 if c < 0 else 1 + int(c // 60)] if c < 240 else marquee4
        fr = scene(t, c)
        if 0 <= c < 290:
            sm = c % 60                                             # each minute arrives as a wave from the porch
            if c >= 60 and sm < 2:
                r = np.exp(-((S.out - sm / 1.6) / 0.05) ** 2)
                fr = over(fr, WHITE, r, 1.0)
        # gold where it has filled, molten: slow swells, sparkle, a white-hot front
        g = smoothstep(-0.6, 0.6, c - full)
        heat = 0.52 + 0.16 * np.sin(d / 38 + 2.1 * t) * np.sin(d / 97 - 1.3 * t) + 0.10 * B.hit(c, 0.2) * (c > 120)
        gold = cycle([GOLD, GOLD, ORANGE, RED], d / 210 + 0.35 * t, 1.0) * perc(heat)[:, None]
        if c > 0:                                                   # a surge toward the door on every second, two from the last minute
            gap = 640.0 if c < 120 else 420.0 if c < 240 else 210.0
            surge = (lead / gap - c * (1 if c < 240 else 2)) % 1.0
            gold = over(gold, YELLOW, np.exp(-surge / 0.13), 0.95)
            gold = over(gold, WHITE, np.exp(-(np.minimum(surge, 1 - surge) * gap / 9) ** 2), 1.0)
        gold = S.sparkle(gold, t, 0.05 + 0.10 * (c / 290) ** 2, CHAMPAGNE)
        fr = fr * (1 - g)[:, None] + gold * g[:, None]
        return over(fr, WHITE, np.exp(-((c - full) / 0.9) ** 2) * (c > 0), 1.0)

    def ten(t, c):
        n = min(int(c - 290), 9)                                   # 0 on "ten" .. 9 on "one"
        a = c - 290 - n
        hot = COUNT[n]
        base = GOLD * perc(0.5 + 0.03 * n) * np.ones((S.N, 1))
        base = over(base, hot, np.ones(S.N), 0.35 + 0.65 * np.exp(-a / 0.28))
        fr = S.sparkle(base, t, 0.06 + 0.02 * n)
        gone = tenth < n
        going = tenth == n
        burn = np.where(going, np.exp(-a / 0.16), 0)
        fr = np.where((gone | going)[:, None], 0, fr)
        fr = over(fr, WHITE, burn, 1.0)
        fr = S.sparkle(fr, t, np.where(going, 0.35 * np.exp(-a / 0.35), 0), hot)
        ring = np.exp(-((S.out - (1 - n / 10) * (1 - a)) / 0.02) ** 2) * (~gone) * 0.6       # the slam runs in to the door
        fr = over(fr, WHITE, ring * (n < 9), 0.9)
        if n == 9:                                                  # "one": what's left over the door shrinks to nothing
            w = 0.085 * (1 - smoothstep(0, 0.62, a))
            fr = over(np.zeros_like(fr), WHITE, (S.out < w) * 1.0, 1.0)
        return fr

    def boom(t, c):
        a = c - ZERO
        front = 1.6 * a                                             # the shock leaves the door and passes both ends
        inside = smoothstep(front, front - 0.05, S.out)
        hue = 0.55 * S.out - 0.35 * a
        fr = S.rainbow(hue, 0.6) * perc(0.62 + 0.15 * B.hit(a, 0.25))
        if a > 14:                                                  # gold pours outward from the porch
            g = smoothstep(0, 1, (a - 14) / 2 - S.out * 1.2)
            flow = 0.45 + 0.4 * np.clip(np.sin(S.dist / 34 - 9 * a), 0, 1)
            fr = fr * (1 - g)[:, None] + GOLD * perc(flow)[:, None] * g[:, None]
        fr = fr * inside[:, None]
        fr = sky(fr, c)
        dens = 0.16 + 0.60 * np.exp(-a / 5.0) + 0.25 * np.exp(-((a - 16) / 1.2) ** 2)      # every pixel on the house
        fr = S.sparkle(fr, t, dens * inside, WHITE, 1.0, 1.6)
        fr = S.sparkle(fr, t + 31.7, 0.5 * dens * inside, S.rainbow(hash01(np.arange(S.N), 3), 0), 1.0, 1.6)
        fr = over(fr, WHITE, np.exp(-((S.out - front) / 0.06) ** 2), 1.0)
        return over(fr, WHITE, np.full(S.N, np.exp(-a / 0.22)), 1.0) if a < 1.5 else fr

    def auld(t, c, base, pal, how):
        a = c - base
        bar = int(a // 2)
        fr = cycle(pal, S.out * 2.5 - bar * 1.0 - smoothstep(0, 0.4, a % 2), 0.5) * perc(0.40)
        if how > 0:                                                 # with the band: a chase under the tune
            k = B.count(a, 4)
            on = (S.pi * inward + k) % 5 < 2
            fr = fr * (0.55 + 0.45 * on)[:, None] * (1 + 0.6 * B.hit(a, 0.15))
        i0, i1 = np.searchsorted(song[:, 0], [a - 1.9, a + 1e-6])
        for tn, n, ln in song[i0:i1]:                               # a ring from the door for every note
            b = a - tn
            col = cycle(pal, (n + 5) * 0.8, 0.0)
            col = col if np.ndim(col) == 1 else col.reshape(-1, 3)[0]
            r = 1.05 * b * (1.0 if how < 2 else 1.25)
            for way in ((S.out,), (1 - S.out,), (S.out, 1 - S.out))[how]:      # out from the door, in from the ends, both at once
                k = np.exp(-((way - r) / 0.045) ** 2)
                wake = (way < r) * np.exp(-(r - way) / 0.16) * np.exp(-b / 0.8)
                fr = over(fr, col, 0.85 * wake, 0.95)
                fr = over(fr, WHITE, 0.95 * k * np.exp(-b / 1.2), 1.0)
        fr = sky(fr, c)
        return S.sparkle(fr, t, 0.07 + 0.05 * how + 0.12 * B.hit(a, 0.2, 0.25))

    def party(t, c):
        a = c - PARTY
        room, a = int(a // 16), a % 16
        k = B.count(a)
        if room == 0:                                               # neon panes, jumping round the house on the beat
            fr = cycle(HOT, block * 1.0 + k * 1.0, 0.0) * perc(np.where((block + k) % 2, 0.85, 0.28) * (0.75 + 0.25 * B.hit(a, 0.2)))[:, None]
            fr = over(fr, WHITE, np.exp(-((((lead / 420 - a) % 1) - 0.5) / 0.02) ** 2), 1.0)
            return S.sparkle(fr, t, 0.06)
        if room == 1:                                               # a mirror ball: spots crossing the house both ways
            fr = cycle([VIOLET, BLUE, MAGENTA], pan_x * 2 + a * 0.12, 1.0) * perc(0.34 + 0.12 * B.hit(a, 0.25))
            for j in range(9):
                p = (hash01(j, 9) + a * (0.055 + 0.05 * hash01(j, 10)) * (1 if j % 2 else -1)) % 1.1 - 0.05
                fr = over(fr, (WHITE, CHAMPAGNE, CYAN)[j % 3], np.exp(-((pan_x - p) / 0.022) ** 2), 1.0)
            return S.sparkle(fr, t, 0.12 + 0.16 * B.hit(a, 0.2))
        if room == 2:                                               # a vortex: the rainbow winding into the door, faster and faster
            turn = 0.45 * a + 0.022 * a * a
            ph = 1.6 * S.out * S.side + 1.6 * S.out + turn
            fr = S.rainbow(ph, 0.35) * perc(0.55 + 0.4 * (np.sin(2 * np.pi * (4 * S.out + 2 * turn)) > 0))[:, None]
            return S.sparkle(fr, t, 0.05 + 0.10 * B.hit(a, 0.12))
        q = 0.5 + 0.5 * np.sin(2 * np.pi * (S.out * 3 + 0.25 * a)) * np.sin(2 * np.pi * (S.out * 5 - 0.5 * a))  # a kaleidoscope
        fr = cycle(HOT, 5 * q + k * 1.0 + smoothstep(0, 0.12, a % 0.5), 0.3) * perc(0.4 + 0.5 * q)[:, None]
        fr = over(fr, WHITE, np.exp(-((q - 0.5) / 0.03) ** 2) * 0.7, 0.95)
        return S.sparkle(fr, t, 0.05 + 0.02 * a)

    def barrage(t, c):
        a = c - BARRAGE
        fr = cycle([BLUE, VIOLET, NAVY], S.out * 3 - a * 0.8, 1.0) * perc(0.42)
        fr = sky(fr, c)
        dens = 0.05 + 0.14 * (a / 30) ** 2 + 0.7 * np.exp(-(c - RAIN + 2) / 1.4) * (c >= RAIN - 2)
        fr = S.sparkle(fr, t, dens, WHITE, 1.0, 1.8)
        b = c - (RAIN - 2)
        return over(fr, WHITE, np.full(S.N, np.exp(-b / 0.2)), 1.0) if 0 <= b < 1.2 else fr

    def rain(t, c):
        a = c - RAIN
        fall = 0.40 + 0.35 * np.clip(np.sin(S.dist / 30 - 5 * a + 3 * wind), 0, 1)
        fr = GOLD * perc(fall)[:, None]
        fr = sky(fr, c)
        fr = S.sparkle(fr, t, 0.22 * np.exp(-a / 9), CHAMPAGNE)
        return fr * dissolve(order, 1 - smoothstep(6, END - RAIN - 1.0, a), 0.08)[:, None]

    for f in range(F):
        t = f * DT
        c = t - LEAD
        if c < 290:
            fr = before(t, c)
        elif c < ZERO:
            fr = ten(t, c)
        elif c < SONG1:
            fr = boom(t, c)
        elif c < SONG2:
            fr = auld(t, c, SONG1, [GOLD, RED, GOLD, VIOLET], 0)
        elif c < PARTY:
            fr = auld(t, c, SONG2, [MAGENTA, BLUE, CYAN, VIOLET], 1)
        elif c < SONG3:
            fr = party(t, c)
        elif c < BARRAGE:
            fr = auld(t, c, SONG3, [RED, YELLOW, GREEN, CYAN, VIOLET, MAGENTA], 2)
        elif c < RAIN:
            fr = barrage(t, c)
        else:
            fr = rain(t, c)
        out[f] = np.clip(fr, 0, 1)
    out[:nframes(0.5)] *= smoothstep(0, 0.5, np.arange(nframes(0.5)) * DT)[:, None, None]
    return finish(out, G)


# ---------------------------------------------------------------------------------------------------------- music

DARK = [(38, 'min'), (34, 'maj'), (41, 'maj'), (36, 'maj')]           # Dm Bb F C, a bar each: the count
JOY = [(41, 'maj'), (36, 'maj'), (38, 'min'), (34, 'maj')]            # F C Dm Bb: the party
KEY = 65                                                              # Auld Lang Syne in F; the last time in G


def score(M, G):
    S = Stage(G)
    K = Band(M, level=1.0, orchestra=2.0, use=('bass', 'sub', 'stab', 'pad', 'pluck', 'lead'))
    o = K.o
    T = lambda s: LEAD + s
    porch, left, right = S.pan_run('Porch Front'), S.pan_run('Left'), S.pan_run('Right')

    # ---- five minutes to go: something is added every minute
    for bar in range(145):
        t = 2.0 * bar
        root, q = DARK[bar % 4]
        mi = int(t // 60)
        notes = voice(root, q, 57)
        if bar % 4 == 0:                                              # the clock: a tick a second, all the way
            K.n('sub', root - 0, T(t), 1.9, 84)
        for s in range(2):
            K.drum('hat', T(t + s), 1.1, 0.3 if s else -0.3)
            o.hit('triangle', T(t + s), 60 if s else 74, gain=0.10, pan=0.3 if s else -0.3)
        for m in notes:
            K.n('pad', m, T(t), 1.98, 74 + 6 * mi)
        if mi < 3 and bar % 4 == 0:                                   # low strings under the city, a slow tune over them
            for j, (rr, _) in enumerate(DARK):
                o.play('cellos', rr + 12, T(t + 2 * j), 1.99, 84, gain=0.9)
            for j, m in enumerate(((69, 65, 72, 67), (74, 70, 69, 67))[bar // 4 % 2]):
                o.play('violins' if mi else 'horns', m if mi else m - 12, T(t + 2 * j), 2.0, 82 + 6 * mi, gain=0.8)
        for e in range(4 if mi == 0 else 8):                          # the harp, then plucks, turning the chord over
            m = notes[(e * 2) % len(notes)] + (12 if e % 4 == 3 else 0)
            step = 2.0 / (4 if mi == 0 else 8)
            if mi < 2:
                o.play('harp', m + 12, T(t + e * step), step, 84 + 8 * mi, gain=1.3)
            else:
                K.n('pluck', m + 12, T(t + e * step), step * 0.7, 76 + 6 * mi)
        if mi >= 1:
            for b in range(4):
                K.drum('kick', T(t + b / 2), 0.55 + 0.12 * mi)
                K.n('bass', root + 12, T(t + b / 2 + 0.25), 0.2, 84 + 5 * mi)
        if mi >= 2:
            for b in (1, 3):
                K.drum('clap', T(t + b / 2), 0.5 + 0.1 * mi, 0.1)
            for b in range(4):
                K.drum('open', T(t + b / 2 + 0.25), 0.5 + 0.12 * mi)
        if mi >= 3:                                                   # strings driving in eighths
            for e in range(8):
                o.play('violas', notes[e % len(notes)], T(t + e / 4), 0.12, 78 + (10 if e % 4 == 0 else 0), gain=0.6)
                o.play('cellos', root + 12, T(t + e / 4), 0.12, 84, gain=0.6)
        if mi >= 4:
            for b in (0, 1.5, 3):
                for m in notes:
                    K.n('stab', m, T(t + b / 2), 0.18, 90)
    for m in range(1, 5):                                             # the minutes: a bell for each one left, and a wave
        for i in range(5 - m):
            K.bell(62, T(60 * m + i), 104, 1.0, porch)
        o.hit('crash', T(60 * m), 96, gain=0.35)
        K.riser(T(60 * m - 4), T(60 * m), 0.35 + 0.08 * m)
        o.hit('timpani', T(60 * m), 110, pitch=0, gain=0.4)
    for i in range(80):                                               # the last twenty seconds before ten: a snare roll
        t = 270 + i * 0.25
        K.drum('snare', T(t), 0.12 + 0.35 * i / 80, 0.1)
    K.riser(T(280), T(290), 0.8)
    # a horn call over the last minute, climbing
    for i, (b, l, m) in enumerate([(0, 3, 57), (3, 1, 62), (4, 4, 65), (8, 3, 58), (11, 1, 62), (12, 4, 67), (16, 3, 60),
                                   (19, 1, 65), (20, 4, 69), (24, 3, 60), (27, 1, 64), (28, 4, 70)]):
        for sec, gain in (('horns', 0.6), ('trumpets', 0.35)):
            o.play(sec, m, T(240 + b), l * 0.96, 92 + i, gain=gain)

    # ---- ten seconds: a slam each, the brass a semitone higher every time
    for i in range(10):
        t = 290 + i
        K.drum('tom', T(t), 0.75 + 0.03 * i)
        K.drum('kick', T(t), 1.0)
        K.boom(T(t), 0.30 + 0.03 * i)
        o.hit('timpani', T(t), 116, pitch=(-7 + i) if i < 10 else 0, gain=0.5)
        o.hit('bass drum', T(t), 118, gain=0.5)
        r = 53 + i
        K.chord([r - 5, r, r + 4, r + 7], T(t), 0.45, 100 + 2 * i, gain=1.1)
        for m in (r, r + 4, r + 7):
            K.n('stab', m, T(t), 0.3, 104)
        K.bell(65, T(t), 100, 0.7, porch)
        if i < 9:
            K.drum('tom', T(t + 0.5), 0.45 + 0.04 * i, left)
            K.drum('tom', T(t + 0.75), 0.4 + 0.05 * i, right)
        else:
            continue
    K.riser(T(292), T(299.6), 1.0)

    # ---- midnight
    z = ZERO
    K.drum('sub', T(z), 1.3)
    for g in (0, 0.03, 0.07):
        K.boom(T(z + g), 1.1, (porch, left, right)[int(g * 40) % 3])
    o.hit('gong', T(z), 116, gain=0.5)
    for i in range(3):
        o.hit('crash', T(z + 0.01 * i), 124, gain=0.55, pan=(i - 1) * 0.6)
    for bar in range(16):
        t = z + 2 * bar
        root, q = JOY[bar % 4]
        chord = voice(root, q, 60)
        K.bell(65 if bar % 2 == 0 else 60, T(t), 116, 1.1, porch)                    # the bells of the whole town
        K.bell(69 if bar % 2 == 0 else 67, T(t + 1), 108, 0.9, left)
        if bar % 2:
            K.bell(72, T(t + 0.5), 100, 0.7, right)
        K.chord([root + 12] + chord, T(t), 1.9, 112, gain=0.55)
        for m in chord:
            K.n('stab', m + 12 if m < 65 else m, T(t), 1.7, 100)
            o.play('violins trem', m + 12, T(t), 1.95, 104, gain=0.8)
        o.play('tuba', root, T(t), 1.9, 108, gain=0.7)
        for b in range(4):
            K.n('bass', root, T(t + b / 2), 0.42, 104)
        if bar % 4 == 0:
            o.hit('crash', T(t), 112, gain=0.4)
        for e in range(8):                                            # a cascade of glockenspiel and harp, falling
            m = (chord + [c + 12 for c in chord])[::-1][e % 6]
            o.play('glock', m + 12, T(t + e / 4), 0.2, 84, S.x[int(e * 90) % S.N] * 0.7, 0.4)
            o.play('harp', m, T(t + e / 4), 0.3, 92, gain=0.5)
    fan = [(0, 1.5, 65), (1.5, .5, 65), (2, 1, 69), (3, 1, 72), (4, 3, 77), (7, 1, 76), (8, 1.5, 74), (9.5, .5, 72), (10, 1, 69),
           (11, 1, 74), (12, 4, 72)]
    for rep in range(2):
        for b, l, m in fan:                                           # a fanfare over it
            for sec, sh, gain in (('trumpets', 0, 0.75), ('horns', -12, 0.6)):
                o.play(sec, m + sh, T(z + rep * 16 + b), l * 0.93, 116, gain=gain)
    K.groove(T(z + 16), 8, 0.5, 0.95, 0.8, 0.8)

    # ---- Auld Lang Syne, three times
    def song(base, key, how):
        for b, l, n in AULD:
            t, dur, m = base + b * 0.5, l * 0.5, key + n
            v = 104 + (6 if b % 4 == 0 else 0)
            legato = dur + 0.04
            o.play('violins', m + 12, T(t), legato, v, gain=0.95)
            o.play('violins', m, T(t), legato, v - 6, gain=0.7)
            o.play('horns', m, T(t), legato, v - 8, gain=0.55)
            o.play('flutes', m + 12, T(t), legato, v - 10, gain=0.6)
            if how:
                o.play('trumpets', m, T(t), legato, v + 4, gain=0.7)
                K.n('lead', m, T(t), dur * 0.92, 96)
            if b % 4 == 0:
                K.bell(m, T(t), 92, 0.6, porch)
        for bar, pair in enumerate(AULD_CHORDS):
            for h, (root, q) in enumerate(pair):
                t = base + 2 * bar + h
                r = key + root
                low = 36 + (r - 36) % 12
                ch = voice(r, q, 55)
                o.play('basses', low, T(t), 0.98, 100, gain=0.9)
                o.play('tuba', low, T(t), 0.9, 92, gain=0.5)
                for m in ch:
                    o.play('violas', m, T(t), 0.99, 84, gain=0.45)
                    o.play('cellos', m - 12, T(t), 0.99, 84, gain=0.4)
                    K.n('pad', m, T(t), 0.98, 82)
                K.chord([low + 12] + ch, T(t), 0.9, 88 + 10 * how, gain=0.24 + 0.1 * how)
                if how:
                    for e in range(2):
                        K.n('bass', low + (12 if e else 0), T(t + e / 2 + 0.25), 0.2, 104)
                        for m in ch:
                            K.n('stab', m, T(t + e / 2 + 0.25), 0.16, 92)
                else:
                    for e in range(4):
                        o.play('harp', (ch + [ch[0] + 12])[e % 4], T(t + e / 4), 0.3, 80, gain=0.55)
            if bar % 4 == 3:
                o.hit('timpani roll', T(base + 2 * bar + 0.9), 92, pitch=key - 67, gain=0.3)
            if bar % 4 == 0:
                o.hit('crash', T(base + 2 * bar), 104, gain=0.35)
                o.hit('timpani', T(base + 2 * bar), 112, pitch=key - 62 - 7, gain=0.45)
        if how:
            K.groove(T(base), 16, 0.5, 1.0, 0.9, 0.9)
        else:
            for bar in range(16):                                     # a march under the first
                for b in range(4):
                    K.drum('snare', T(base + 2 * bar + b / 2), 0.22 if b % 2 == 0 else 0.32)
                    if b % 2 == 0:
                        o.hit('bass drum', T(base + 2 * bar + b / 2), 100, gain=0.4)
    song(SONG1, KEY, 0)
    song(SONG2, KEY, 1)
    song(SONG3, KEY + 2, 2)

    # ---- the party: four rooms of eight bars
    hook = [(0, .5, 72), (.75, .5, 72), (1.5, .5, 69), (2, .5, 72), (3, .75, 74), (4, .5, 72), (4.75, .5, 69), (5.5, 1.5, 67),
            (8, .5, 69), (8.75, .5, 69), (9.5, .5, 65), (10, .5, 69), (11, .75, 72), (12, .5, 70), (12.75, .5, 69), (13.5, 2, 65)]
    for room in range(4):
        t0 = PARTY + 16 * room
        thin = room == 1
        K.groove(T(t0), 8, 0.5, 0 if thin else 1.05, 0.95, 0.7 if thin else 1.0)
        o.hit('crash', T(t0), 112, gain=0.45)
        for bar in range(8):
            t = t0 + 2 * bar
            root, q = JOY[bar % 4]
            ch = voice(root, q, 60)
            for e in range(8):
                if e % 2 or not thin:
                    K.n('bass', root + (12 if e % 4 == 3 else 0), T(t + e / 4), 0.19, 106 if e % 2 else 88)
                K.n('pluck', (ch + [ch[0] + 12])[(e * 3) % 4] + 12, T(t + e / 4), 0.16, 92)
            for b in (0, 0.75, 1.5) if not thin else (0,):
                for m in ch:
                    K.n('stab', m, T(t + b), 0.22 if not thin else 1.8, 100)
            for m in ch:
                K.n('pad', m, T(t), 1.96, 84)
                o.play('violins', m + 12, T(t), 1.98, 80, gain=0.5)
        for rep in range(2):
            for b, l, m in hook:
                t = t0 + 8 * rep + b / 2
                if room in (0, 3):
                    K.n('lead', m, T(t), l * 0.45, 104)
                    o.play('trumpets', m, T(t), 0.2, 106, gain=0.7)
                    o.play('trombones', m - 12, T(t), 0.2, 100, gain=0.5)
                elif room == 1:
                    o.play('harp', m, T(t), 0.4, 96, gain=0.9)
                    o.play('glock', m + 12, T(t), 0.3, 80, gain=0.35)
                else:
                    o.play('violins', m + 12, T(t), max(0.26, l * 0.5), 106, gain=0.9)
                    o.play('horns', m, T(t), max(0.26, l * 0.5), 100, gain=0.6)
        K.riser(T(t0 + 12), T(t0 + 16), 0.7)

    # ---- the barrage: the fanfare in G over a roll that never lets up, then one last chord and the rain
    for bar in range(15):
        t = BARRAGE + 2 * bar
        root, q = [(43, 'maj'), (38, 'maj'), (40, 'min'), (36, 'maj')][bar % 4]
        ch = voice(root, q, 60)
        K.chord([root + 12] + ch, T(t), 1.9, 108, gain=0.5)
        for m in ch:
            o.play('violins trem', m + 12, T(t), 1.95, 108, gain=0.8)
            K.n('stab', m, T(t), 1.8, 98)
        for e in range(8):
            K.n('bass', root, T(t + e / 4), 0.19, 104)
            K.drum('snare', T(t + e / 4), 0.22 + 0.02 * bar)
            K.drum('snare', T(t + e / 4 + 0.125), 0.12 + 0.02 * bar)
        for b in range(4):
            K.drum('kick', T(t + b / 2), 0.95)
        o.hit('timpani roll', T(t), 104, pitch=-7, gain=0.35)
    for b, l, m in fan:
        for sec, sh, gain in (('trumpets', 2, 0.75), ('horns', -10, 0.6)):
            o.play(sec, m + sh, T(BARRAGE + b), l * 0.93, 114, gain=gain)
            if b < 12:
                o.play(sec, m + sh, T(BARRAGE + 16 + b), l * 0.93, 120, gain=gain)
    e = RAIN - 2
    for i in range(3):
        o.hit('crash', T(e + 0.01 * i), 124, gain=0.5, pan=(i - 1) * 0.6)
    o.hit('gong', T(e), 112, gain=0.45)
    K.drum('sub', T(e), 1.2)
    for m in (43, 55, 59, 62, 67, 71):
        o.play('trombones' if m < 60 else 'trumpets', m, T(e), 3.6, 116, gain=0.45)
        o.play('violins' if m > 60 else 'cellos', m, T(e), 6.0, 104, gain=0.6)
        K.n('pad', m, T(e), 14, 78)
    for i, b in enumerate(np.arange(0, 14, 0.5)):                     # the gold comes down
        m = [79, 74, 71, 67, 76, 71, 67, 62][i % 8]
        o.play('harp', m, T(RAIN + 0.5 + b), 0.8, 84 - 1.8 * i, gain=0.7)
        o.play('glock', m + 12, T(RAIN + 0.5 + b), 0.5, 70 - 1.6 * i, gain=0.25)
    K.bell(67, T(RAIN + 14.5), 84, 0.8, porch)

    for s in shells(S):                                               # every firework is heard where it bursts
        pan = S.pan(s[1])
        K.boom(T(s[0]), 0.35 * s[3], pan)
        K.crackle(T(s[0] + 0.3), 1.3, 0.7 * s[3], pan)
    K.finish()
