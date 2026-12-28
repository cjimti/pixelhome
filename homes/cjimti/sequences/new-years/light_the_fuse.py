"""Light the Fuse: one match, the longest fuse on the street, and what it is tied to.

A match strikes at the free end of Right and a fuse starts to burn along the roofline toward the porch, spitting sparks and
leaving a red ember behind it. It crosses Right, turns the corner, and halfway up the porch it goes out. Dark. A few
sparks; nothing. Then it catches again, faster, runs the length of Porch Front, down Porch Left and out along the garage, turns
round at the corner because there is nowhere left to go, and comes back with a second fuse alight behind it. The two race each
other home from both ends, lap after lap, quicker every time, until they meet over the door.

The bang is in proportion.

The band is a spy film: walking bass, muted plucks, a snare on brushes; the bar gets shorter as the fuse does. All of it stops
when the fuse goes out."""
import numpy as np
from pixelhome.fx import DT, light, nframes, perc, smoothstep
from pixelhome.oratorio import finish, over
from pixelhome.party import (BLUE, CHAMPAGNE, CYAN, GOLD, GREEN, MAGENTA, ORANGE, RED, VIOLET, WHITE, YELLOW, Band, Shells, Stage,
                             spread, voice)
from pixelhome.sparkle import hash01

CODE = 'NY12'
TITLE = 'Light the Fuse'
KIND = 'show'
DESCRIPTION = ('A match, a very long fuse, and sparks all the way round the roof. It dies halfway, catches again, doubles back '
               'and races itself to the door. Stand by for the bang.')

STRIKE, OUT, CATCH, BANG, END = 1.0, 12.5, 16.5, 56.5, 80.5
SECOND = 29.5                           # the second fuse lights at the far end


def legs(S):
    """The two fuses' ways as [(time, path distance)], straight between: the first burns the whole way, the second joins it."""
    pr, pf, left0 = S.mid('Porch Right'), S.porch, S.a['Left'] + 4
    one = [(STRIKE, S.L), (OUT, pr), (CATCH, pr), (29.5, left0), (36.5, pf - 40), (41.5, left0), (46.5, pf - 40), (50.0, left0 + 120),
           (53.0, pf - 40), (54.7, S.mid('Porch Left') - 120), (BANG, pf)]
    two = [(29.5, S.L), (36.5, pf + 40), (41.5, S.L), (46.5, pf + 40), (50.0, S.L - 150), (53.0, pf + 40),
           (54.7, S.mid('Right') - 220), (BANG, pf)]
    return one, two


def at(way, t):
    return float(np.interp(t, [w[0] for w in way], [w[1] for w in way]))


def shells(S):
    pal = [RED, CYAN, GOLD, MAGENTA, GREEN, VIOLET, ORANGE, BLUE]
    d = spread(S, 60, 12)
    out = [(BANG, S.porch, WHITE, 2.4, ORANGE)]
    t, k = BANG + 1.0, 0
    while t < END - 5.5:
        out.append((t, d[k], pal[k % 8], (1.3, 0.8, 1.0)[k % 3], pal[(k + 3) % 8]))
        k += 1
        t += (0.75, 0.5, 0.25)[k % 3]
    for s in ('Left', 'Porch Front', 'Right'):
        out.append((END - 5.0, S.mid(s), GOLD, 1.7, RED))
    return out


def render(G, seed=1):
    S = Stage(G, seed)
    F = nframes(END)
    out = np.zeros((F, S.N, 3), np.float32)
    d = S.d
    one, two = legs(S)
    sky = Shells(S, shells(S), seed)
    ember = np.zeros(S.N)                                       # how hot the burnt fuse still is
    grain = 0.6 + 0.4 * hash01(np.arange(S.N), 8)
    for f in range(F):
        t = f * DT
        if t < BANG:
            tension = smoothstep(CATCH, BANG, t)
            ember *= np.exp(-DT / (9.0 - 4 * tension))
            fr = np.zeros((S.N, 3))
            twist = ((S.pi - int(8 * t * (1 + tension))) % 6) < 2   # the fuse itself: a twisted cord, creeping, waiting
            fr += light(VIOLET, np.where(twist, 0.55, 0.22) * (0.75 + 0.25 * np.sin(S.d / 150 - 1.5 * t)))
            fr = over(fr, BLUE, (~twist) * S.twinkle(t, 0.35), 0.6)
            fires = [at(one, t)] + ([at(two, t)] if t >= SECOND else [])
            burning = STRIKE <= t < OUT or t >= CATCH
            if burning:
                for p in fires:
                    ember = np.maximum(ember, np.exp(-((d - p) / 9) ** 2))
            glow = ember * grain * (0.75 + 0.25 * np.sin(9 * t + 7 * grain * S.pi))
            fr = over(fr, RED if t < SECOND else ORANGE, np.clip(2.2 * glow, 0, 1), 0.42 + 0.5 * np.clip(glow, 0, 1))
            if burning:
                for p in fires:
                    a = np.abs(d - p)
                    size = 1 + 1.2 * tension + (1.5 * np.exp(-(t - STRIKE) / 0.4) if t < STRIKE + 2 else 0) \
                        + 2.0 * np.exp(-max(t - CATCH, 0) / 0.4) * (t >= CATCH)
                    fr = over(fr, ORANGE, 0.95 * np.exp(-(a / (34 * size)) ** 2), 0.85)
                    fr = over(fr, YELLOW, np.exp(-(a / (15 * size)) ** 2), 1.0)
                    fr = S.sparkle(fr, t, 0.75 * np.exp(-(a / (120 * size)) ** 2), CHAMPAGNE, 1.0, 1.6, fine=True)
                    fr = over(fr, WHITE, np.exp(-(a / (6 * size)) ** 2), 1.0)
            elif t >= OUT:                                      # out: smoke, and three sparks that come to nothing
                a = t - OUT
                fr = fr * (0.35 + 0.65 * np.exp(-a / 0.3))
                for ts in (1.4, 2.5, 3.4):
                    if 0 <= a - ts < 0.5:
                        k = np.exp(-((d - at(one, t)) / 40) ** 2) * np.exp(-(a - ts) / 0.12)
                        fr = S.sparkle(fr, t, 0.9 * k, CHAMPAGNE, 1.0, 1.5, fine=True)
            if t > BANG - 0.25:
                fr *= 0.0
        else:
            a = t - BANG
            front = 1.8 * a
            heat = np.exp(-a / 6)
            fr = (ORANGE * heat + VIOLET * (1 - heat)) * perc(0.35 + 0.3 * np.clip(np.sin(S.dist / 30 - 10 * a), 0, 1))[:, None]
            fr = fr * smoothstep(front, front - 0.06, S.out)[:, None]
            fr = sky(fr, t)
            fr = S.sparkle(fr, t, (0.10 + 0.7 * np.exp(-a / 2.5) + 0.6 * np.exp(-(t - END + 5) / 1.5) * (t > END - 5)) * (S.out < front),
                           WHITE, 1.0, 1.7)
            fr = over(fr, WHITE, np.exp(-((S.out - front) / 0.06) ** 2), 1.0)
            if a < 1.2:
                fr = over(fr, WHITE, np.full(S.N, np.exp(-a / 0.2)), 1.0)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G, 2.0)


def score(M, G):
    from pixelhome.audio import SR
    S = Stage(G)
    K = Band(M, level=0.95, use=('pluck', 'stab', 'bass'))
    o = K.o
    pizz = M.sampler('Strings/Solo Contrabass/Pizz/*.wav', tune=-12)
    vpizz = M.sampler('Strings/Violin Section/Pizz/*.wav', tune=-12)
    o.bus('pizz', 0.75, 'low')
    o.bus('fizz', 0.30, 'fx')
    one, two = legs(S)

    def fizz(t0, t1, way, gain):                                # the fuse, wherever it is on the house
        rng = np.random.default_rng(int(t0 * 10) + 3)
        n = int((t1 - t0) * SR)
        y = K._band(rng, n, 2200, 9000)
        wob = np.interp(np.arange(n), np.linspace(0, n, int((t1 - t0) * 24)), rng.uniform(0.35, 1, int((t1 - t0) * 24)))
        fade = np.clip(np.arange(n) / 2000, 0, 1) * np.clip((n - np.arange(n)) / 2000, 0, 1)
        pans = np.array([S.pan(at(way, t0 + s)) for s in np.linspace(0, t1 - t0, 60)])
        p = np.interp(np.arange(n), np.linspace(0, n, 60), pans)
        y = y * wob * fade * gain
        M.add('fizz', np.vstack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)]) * 1.4, t0)

    fizz(STRIKE, OUT, one, 0.8)
    fizz(CATCH, BANG - 0.25, one, 1.0)
    fizz(SECOND, BANG - 0.25, two, 1.0)
    for t in (STRIKE - 0.15, CATCH - 0.05):
        K.crackle(t, 0.8, 2.0, S.pan(at(one, t)), 160)
    for ts in (1.4, 2.5, 3.4):
        K.crackle(OUT + ts, 0.3, 1.6, S.pan(at(one, OUT)), 120)
    # E minor, a walking line; the beats come closer together after it catches
    walk = [40, 43, 45, 46, 47, 46, 45, 43]
    riff = [(0, 64), (1.5, 67), (2, 66), (3, 71), (4, 70), (5.5, 67), (6, 64), (7, 63)]
    t, i = STRIKE + 1.0, 0
    beats = []
    while t < OUT - 0.2:
        beats.append((t, 0.48, i, 0.55))
        t += 0.48
        i += 1
    t, i = CATCH + 0.5, 0
    while t < BANG - 0.3:
        u = (t - CATCH) / (BANG - CATCH)
        step = 0.44 - 0.20 * u ** 1.4
        beats.append((t, step, i, 0.75 + 0.45 * u))
        t += step
        i += 1
    for t, step, i, g in beats:
        up = 2 * (i // 32 % 4) if t > SECOND else 0                 # up a tone every eight bars once there are two
        M.add('pizz', pizz.play(walk[i % 8] + up, 108), t, 1.0 * g, 0.1)
        o.play('cellos', walk[i % 8] + up + 12, t, 0.12, 92, gain=0.6 * g)
        K.drum('hat', t + step / 2, 0.8 * g, 0.2)
        if i % 2:
            K.drum('snare', t, 0.30 * g)
        for b, m in riff:
            if int(b) == i % 8:
                tt = t + (b % 1) * step
                M.add('pizz', vpizz.play(m + up, 104), tt, 0.9 * g, -0.2)
                K.n('pluck', m + up, tt, 0.18, 92)
                if t > SECOND + 7:
                    o.play('trumpets', m + up, tt, 0.15, 100, gain=0.5 * g)
                    o.play('trombones', m + up - 12, tt, 0.15, 98, gain=0.5 * g)
        if t > SECOND:
            K.drum('kick', t, 0.6 * g)
            K.n('bass', walk[i % 8] + up, t, step * 0.7, 98)
        if t > SECOND + 17:
            for q in range(2):
                K.drum('snare', t + q * step / 2, 0.22 * g)
                o.play('violins', 76 + up + (i % 2), t + q * step / 2, 0.1, 108, gain=0.8)
    K.riser(BANG - 7, BANG - 0.25, 1.1)
    o.hit('timpani roll', BANG - 3, 112, pitch=-10, gain=0.5)
    # the bang: E major, and a brass tune to go with it
    K.drum('sub', BANG, 1.3)
    for g in (0, 0.04, 0.09):
        K.boom(BANG + g, 1.2, (0, -0.5, 0.5)[int(g * 25) % 3])
    for j in range(3):
        o.hit('crash', BANG + 0.01 * j, 124, gain=0.5, pan=(j - 1) * 0.6)
    for s in shells(S)[1:]:
        K.boom(s[0], 0.42 * s[3], S.pan(s[1]))
        K.crackle(s[0] + 0.25, 1.2, 0.7, S.pan(s[1]))
    prog = [(40, 'maj'), (45, 'maj'), (47, 'maj'), (40, 'maj'), (37, 'min'), (45, 'maj'), (47, 'maj'), (40, 'maj'), (45, 'maj')]
    tune = [(0, 1.5, 64), (1.5, .5, 68), (2, 2, 71), (4, 1.5, 73), (5.5, .5, 71), (6, 2, 69), (8, 1.5, 71), (9.5, .5, 73), (10, 1, 75),
            (11, 1, 71), (12, 4, 76), (16, 1.5, 76), (17.5, .5, 75), (18, 2, 73), (20, 1.5, 73), (21.5, .5, 71), (22, 2, 69),
            (24, 1, 71), (25, 1, 73), (26, 1, 75), (27, 1, 78), (28, 5, 76)]
    q = 0.5
    base = BANG + 1.0
    for j, (root, kind) in enumerate(prog):
        t = base + 2 * j
        ch = voice(root, kind, 59)
        K.chord([root + 12] + ch, t, 1.9, 108, gain=0.5)
        o.play('tuba', root, t, 1.8, 104, gain=0.7)
        for m in ch:
            o.play('violins trem', m + 12, t, 1.95, 104, gain=0.7)
            K.n('stab', m, t, 1.8, 92)
        for b in range(4):
            K.drum('kick', t + b * q, 0.9)
            K.drum('snare', t + b * q + q / 2, 0.35)
            K.n('bass', root, t + b * q, 0.3, 100)
    for b, l, m in tune:
        for sec, sh, g in (('trumpets', 0, 0.8), ('horns', -12, 0.7), ('violins', 12, 0.7)):
            o.play(sec, m + sh, base + b * q, l * q * 0.95, 114, gain=g)
    for j in range(2):
        o.hit('crash', END - 5 + 0.01 * j, 120, gain=0.45, pan=j - 0.5)
    K.finish()
