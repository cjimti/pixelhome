"""Fizz: the whole house is a bottle of champagne, and somebody has been shaking it.

Bubbles start at the outer ends of the wings, one at a time, and rise toward the porch, wobbling, catching each other up and
joining. More of them, faster, pink and gold and green, until the roofline is all bubbles and pushing at the cork over the
door. The cork holds. It holds again. On the third push it goes: the cork flies off along Right and out of the end of the
house, and foam roars out of the porch after it, both ways, round every corner. Then the glasses: four runs fill one after
another, clink on the beat, and the whole street gets poured another.

A swing band at 150, brushes and plucked bass first, everything after the cork."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, finish, over
from pixelhome.party import CHAMPAGNE, GOLD, GREEN, MAGENTA, ORANGE, PINK, TEAL, WHITE, YELLOW, Band, Grid, Stage, voice
from pixelhome.sparkle import hash01

CODE = 'NY13'
TITLE = 'Fizz'
KIND = 'show'
DESCRIPTION = ('The house is a shaken bottle: bubbles race up both wings to the door and push at the cork. It holds. It '
               'holds. It does not hold. Foam round every corner, then a glass for everybody.')

B = Grid(150, 1.0)
BAR = B.bar                              # 1.6 s
POP = B.at(24)                          # 39.4 s
POUR = B.at(34)
CLINK = B.at(42)
END = B.at(58) + 2.0
PUSH = (B.at(16), B.at(20))             # two false starts
TINT = [GOLD, PINK, CHAMPAGNE, GREEN, YELLOW, MAGENTA, ORANGE, TEAL]


def bubbles():
    """(start, seconds to rise, which side, size, tint), more and faster until the pop."""
    out, t, k = [], 0.6, 0
    while t < POP - 0.8:
        u = t / POP
        out.append((t, 5.5 - 3.6 * u, 1 if k % 2 else -1, 0.010 + 0.016 * hash01(k, 1), k % 8))
        k += 1
        t += 0.62 * (1 - u) ** 1.3 + 0.045
    return [(float(a), float(b), c, float(s), i) for a, b, c, s, i in out]


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    up = 1 - S.out                                              # 0 at the outer ends, 1 at the door
    bub = bubbles()
    st = np.array([b[0] for b in bub])
    froth = hash01(np.arange(S.N), 4)
    order = ['Left', 'Right', 'Porch Left', 'Porch Right', 'Porch Front', 'Side']
    fill_u = np.where(S.m['Right'] + S.m['Side'] > 0, 1 - S.u, S.u)
    fill_u = np.where(S.sides > 0, 1 - S.back, fill_u)
    fill_u = np.where(S.m['Porch Front'] > 0, np.abs(2 * S.u - 1), fill_u)
    for f in range(F):
        t = f * DT
        if t < POP:
            u = t / POP
            push = max(np.exp(-abs(t - p) / 0.22) for p in PUSH)
            squeeze = smoothstep(POP - 3.2, POP, t)
            wine = GOLD * perc(0.20 + 0.20 * u + 0.10 * np.sin(S.out * 26 + 3 * t) * u)[:, None]
            fr = S.sparkle(wine, t, 0.02 + 0.10 * u + 0.3 * squeeze, CHAMPAGNE)
            shake = 0.012 * np.sin(2 * np.pi * 9 * t) * (squeeze + push)
            for ts, rise, side, size, k in bub[int(np.searchsorted(st, t - 6)):int(np.searchsorted(st, t, side='right'))]:
                a = (t - ts) / rise
                if a > 1:
                    continue
                y = a ** 1.4 * 0.96 + 0.012 * np.sin(9 * a + k) + shake
                g = np.exp(-((up - y) / (size * (1 + a))) ** 2) * (S.side == side)
                fr = over(fr, TINT[k], np.clip(1.4 * g, 0, 1), 0.95)
                fr = over(fr, WHITE, np.exp(-((up - y - size) / 0.005) ** 2) * (S.side == side), 1.0)
            head = 0.03 + 0.05 * u + 0.05 * push + 0.10 * squeeze       # froth pressing on the cork
            fr = over(fr, WHITE, (S.out < head) * (froth < 0.45 + 0.4 * np.sin(17 * t + 40 * froth)), 0.9)
            fr = over(fr, ORANGE, S.out < 0.022 + 0.02 * push * np.sin(60 * t), 1.0)      # the cork
            if push > 0.3:
                fr = over(fr, PINK, np.full(S.N, 0.5 * push), 0.8)
        elif t < POUR:
            a = t - POP
            front = 1.15 * a ** 0.75                            # foam, both ways
            foam = smoothstep(front + 0.01, front - 0.04, S.out)
            churn = 0.5 + 0.5 * np.sin(S.dist / 15 - 16 * a + 5 * froth)
            fr = light(GOLD, np.full(S.N, 0.25))
            body = cycle([CHAMPAGNE, GOLD, PINK, CHAMPAGNE, YELLOW], S.dist / 170 - 2.2 * a, 1.0) * perc(0.40 + 0.45 * churn)[:, None]
            fr = fr * (1 - foam)[:, None] + body * foam[:, None]
            fr = S.sparkle(fr, t, foam * (0.18 + 0.55 * np.exp(-a / 2.5)), WHITE, 1.0, 1.7)
            fr = over(fr, WHITE, np.exp(-((S.out - front) / 0.03) ** 2), 1.0)
            cork = S.porch + 1050 * a                           # the cork, going
            fr = over(fr, ORANGE, np.exp(-((S.d - cork) / 26) ** 2), 1.0)
            fr = S.sparkle(fr, t, 0.8 * np.exp(-np.clip(cork - S.d, 0, None) / 130) * (S.d < cork), WHITE, 1.0, 1.5, fine=True)
            if a < 0.8:
                fr = over(fr, WHITE, np.full(S.N, np.exp(-a / 0.13)), 1.0)
        elif t < CLINK:                                         # the glasses fill, a run every bar and a bit
            a = t - POUR
            fr = light(PINK, 0.30 + 0.12 * np.sin(S.dist / 40 - 3 * t))
            for i, name in enumerate(order):
                lv = np.clip((a - i * 1.35 * BAR) / (1.25 * BAR), 0, 1)
                m = S.m[name] > 0
                g = m * smoothstep(lv + 0.02, lv - 0.02, fill_u) * (lv > 0)
                c = TINT[(0, 1, 7, 5, 4, 3)[i]]
                fizzing = 0.45 + 0.25 * np.sin(fill_u * 34 - 7 * t)
                fr = fr * (1 - g)[:, None] + c * perc(fizzing)[:, None] * g[:, None]
                if 0 < lv < 1:
                    fr = over(fr, WHITE, m * np.exp(-((fill_u - lv) / 0.035) ** 2), 1.0)
            fr = S.sparkle(fr, t, 0.10)
        else:                                                   # clink: runs swing colours in pairs, bubbles rushing over them
            a = t - CLINK
            k = B.count(t, 0.5)
            pair = np.select([S.m['Left'] + S.m['Right'] + S.m['Side'] > 0, S.sides > 0], [0, 1], 2)
            fr = cycle(TINT, pair * 3.0 + k * 1.0, 0.0) * perc(0.45 + 0.30 * B.hit(t, 0.22, 0.5))
            rush = (up * 5.5 - 0.95 * a * (1 + a / 40)) % 1.0
            fr = over(fr, WHITE, np.exp(-((rush - 0.5) / 0.07) ** 2) * (froth < 0.7), 0.95)
            fr = over(fr, CHAMPAGNE, 0.6 * np.exp(-((rush - 0.36) / 0.12) ** 2), 0.8)
            hit = B.hit(t, 0.25, 0.25)
            fr = S.sparkle(fr, t, 0.08 + 0.35 * hit + 0.10 * a / (END - CLINK))
            corner = np.exp(-(np.minimum.reduce([np.abs(S.d - S.b[n]) for n in ('Side', 'Left', 'Porch Left', 'Porch Front', 'Porch Right')]) / 28) ** 2)
            fr = over(fr, WHITE, corner * B.hit(t, 0.3, 0.5), 1.0)
        out[f] = np.clip(fr, 0, 1)
    out[:24] *= np.linspace(0, 1, 24)[:, None, None]
    return finish(out, G, 1.6)


def score(M, G):
    from pixelhome.audio import SR, whoosh
    S = Stage(G)
    K = Band(M, level=0.9, use=('stab', 'bass'))
    o = K.o
    pizz = M.sampler('Strings/Solo Contrabass/Pizz/*.wav', tune=-12)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    tri = M.hits('Percussion/Triangle3-Hit*.wav')
    o.bus('pizz', 0.8, 'low')
    o.bus('piano', 0.45, 'keys')
    o.bus('pop', 0.9, 'fx')
    beat, sw = B.beat, 2 / 3
    prog = [(46, 'maj'), (43, 'min7'), (48, 'min7'), (41, 'dom'), (46, 'maj'), (50, 'min7'), (48, 'min7'), (41, 'dom')]   # Bb: I vi ii V
    line = {'maj': (0, 4, 7, 9), 'min7': (0, 3, 7, 10), 'dom': (0, 4, 7, 10)}
    riff = [(0, .6, 70), (sw, .3, 74), (1 + sw, .9, 77), (3, .6, 75), (3 + sw, 1.2, 74), (5 + sw, .9, 72), (7, .6, 70), (7 + sw, .5, 67)]
    answer = [(0, .6, 72), (sw, .3, 75), (1 + sw, .9, 79), (3, .6, 77), (3 + sw, 1.2, 75), (5, .6, 74), (6, .6, 72), (6 + sw, 1.2, 70)]
    bars = int(round((END - 2.0 - 1.0) / BAR))
    for bar in range(bars):
        t0 = B.at(bar)
        root, q = prog[bar % 8]
        ch = [m for m in voice(root, q, 58)]
        big = t0 >= CLINK - 0.01 or POP - 0.01 <= t0 < POUR
        if POP - 2 * BAR + 0.01 < t0 < POP - 0.01:                # the last two bars before the pop: nothing but the push
            continue
        hush = any(abs(t0 - p) < 0.01 for p in PUSH)
        for b in range(4):                                      # walking bass, ride and brushes
            t = t0 + b * beat
            m = root + line[q][b]
            M.add('pizz', pizz.play(m, 108), t, 1.0, 0.1)
            if big:
                K.n('bass', m, t, beat * 0.8, 92)
            if hush:
                continue
            o.hit('triangle', t, 60, gain=0.08)
            K.drum('open', t, 0.30 if b % 2 == 0 else 0.45, 0.25)
            if b % 2:
                K.drum('hat', t + sw * beat, 0.6, 0.25)
                K.drum('snare', t, 0.45 if big else 0.18)
            if big:
                K.drum('kick', t, 0.75)
        if bar >= 4 and not hush:                               # the piano comping, off the beat
            for b, g in ((sw, 0.7), (2 + sw, 0.9)):
                for m in ch:
                    M.add('piano', piano.play(m, 92, dur=0.22), t0 + b * beat, 0.6 * g, -0.2)
        if big:                                                 # the horn section, short and tight
            for b in (1 + sw, 3):
                for i, m in enumerate(ch):
                    o.play('trombones' if i < 2 else 'trumpets', m, t0 + b * beat, 0.16, 110, gain=0.55)
                    K.n('stab', m, t0 + b * beat, 0.14, 88)
    for sec in range(bars // 2):                                # the tune: clarinet, then clarinet and violins, then the band
        t0 = B.at(2 * sec)
        if POP - 2 * BAR - 0.01 < t0 < POP - 0.01 or any(abs(t0 - p) < 0.01 for p in PUSH) or sec < 2:
            continue
        for b, l, m in (riff if sec % 2 == 0 else answer):
            t, d = t0 + b * beat, l * beat
            o.play('clarinets', m, t, d, 104, gain=1.1)
            if t0 > B.at(8):
                M.add('piano', piano.play(m + 12, 96, dur=d), t, 0.5, 0.15)
            if t0 >= POP - 0.01:
                o.play('trumpets', m, t, min(d, 0.22), 112, gain=0.8)
                o.play('violins', m + 12, t, d, 106, gain=0.9)
                o.play('horns', m - 12, t, d, 100, gain=0.5)
    n = 0
    for ts, rise, side, size, k in bubbles():                   # each bubble blips as it reaches the top
        t = ts + rise
        if t < POP - 0.05:
            tt = np.arange(int(0.07 * SR)) / SR
            f0 = 420 + 900 * hash01(k, n)
            y = np.sin(2 * np.pi * (f0 * tt + f0 * 5 * tt ** 2)) * np.exp(-tt / 0.018) * np.clip(tt / 0.002, 0, 1)
            M.add('pop', np.vstack([y, y]), t, 0.16, -0.5 * side)
            n += 1
    for p in PUSH:                                              # a creak, and it holds
        tt = np.arange(int(0.7 * SR)) / SR
        y = np.sign(np.sin(2 * np.pi * np.cumsum(70 + 55 * tt + 10 * np.sin(40 * tt)) / SR)) * np.exp(-((tt - 0.3) / 0.16) ** 2)
        M.add('pop', np.vstack([y, y]), p - 0.3, 0.05)
        o.hit('timpani', p, 108, pitch=-4, gain=0.4)
    K.riser(POP - 2 * BAR, POP - 0.05, 1.1)
    for i in range(24):
        K.drum('snare', POP - 2 * BAR + i * BAR / 12, 0.10 + 0.02 * i)
    tt = np.arange(int(0.25 * SR)) / SR                         # the pop itself
    y = np.sin(2 * np.pi * np.cumsum(250 + 900 * np.exp(-tt / 0.012)) / SR) * np.exp(-tt / 0.035)
    M.add('pop', np.vstack([y, y]), POP, 1.2)
    K.boom(POP, 0.9)
    K.crackle(POP + 0.05, 5.0, 1.6, 0, 120)
    M.add('pop', whoosh(2.4, 900, 5000, 0.5, 3), POP, 0.7, 0.4)
    o.hit('crash', POP, 122, gain=0.5)
    for i in range(6):                                          # each glass, a note higher
        t = POUR + (i + 0.92) * 1.35 * BAR
        M.add('pop', tri.play(116, pitch=i), t, 0.5, S.pan_run(['Left', 'Right', 'Porch Left', 'Porch Right', 'Porch Front', 'Side'][i]))
        o.play('glock', (70, 72, 74, 77, 79, 82)[i], t, 0.5, 100, gain=0.45)
    b = CLINK
    while b < END - 2.1:
        M.add('pop', tri.play(110), b, 0.35)
        o.play('glock', 82, b, 0.3, 92, gain=0.3)
        b += 4 * beat
    last = END - 2.0
    K.chord([46, 62, 65, 70, 74], last, 1.4, 118, gain=0.8)
    o.play('tuba', 46, last, 1.2, 112, gain=0.7)
    o.hit('crash', last, 120, gain=0.5)
    K.boom(last, 0.6)
    K.finish()
