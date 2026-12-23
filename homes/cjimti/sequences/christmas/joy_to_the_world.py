"""Joy to the World: Lowell Mason's Antioch with his own harmony, four verses of comets, rings and fireworks in red and green.

A bed of red and green bulbs twinkles along the house, fuller every verse. The opening line's falling scale, "Joy to the
world, the Lord is come", is a comet cascading from the middle of Porch Front down both sides of the house to the wing
ends, a step a note, red and green by turns, with a glittering tail and a burst of glitter on every note; the red bulbs
it passes stay lit, twinkling, and fade. "Let earth receive her King" climbs back up as a green comet lighting the green
bulbs, and the long "King" sends a red ring out from the porch. "Let every heart prepare Him room" is a red comet across
the house from the end of Left to the free end of Right, dropping a ring of light on every note, and the first "And
heaven and nature sing" crosses back in green. The repeated notes of the next two are a theatre chase round the house in
the first verse, the red and the green bulbs flashing by turns in the second, rings out from the porch in the third and
both in the fourth. On the last line's high "heaven" fireworks climb from the ends of the house and the porch and burst
in red and green, the run down cascades out again, and the final note dissolves the house into twinkling red and green
candy stripes. Snow glitters over the house from the third verse, and the fourth, a step higher, is the brightest, with
a firework on its "King" too.

The music is Mason's four parts (joy_to_the_world.notes, from his 1839 print, transcribed to joy_to_the_world.musicxml
and timed into joy_to_the_world.score.json), orchestrated by verse: a brass choir, then strings, then woodwinds with
strings, then everyone with timpani, cymbals and tubular bells. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH10'
TITLE = 'Joy to the World'
KIND = 'show'
DESCRIPTION = ("Lowell Mason's Antioch with his own harmony, in bright red and green: the opening scale cascades "
               "from the porch down to the wing ends, and the last line bursts over the whole house.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, ALT, TEN, BASS = (part(EX, p) for p in ('Mel', 'Alt', 'Ten', 'Bass'))
VERSES = [1, 21, 41, 62]
LIFT = 61
STARTS = [('v0', 1), ('v1', 21), ('v2', 41), ('lift', LIFT), ('v3', 62)]
# the lines of a verse, by where they start (bar of the verse, counted from 1, with the beat as a fraction)
LINES = [(1.0, 'fall'), (4.75, 'climb'), (8.75, 'across'), (10.75, 'back'), (12.75, 'gold'), (14.75, 'red'),
         (16.75, 'last')]
RUNS = ['Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right']

NIGHT = hexc('#03300f')
WHITE = hexc('#fff6e8')
GREEN = hexc('#00d040')
RED = hexc('#ff1428')
GOLD = hexc('#ffb428')


def place(t):
    """(verse 0..3, position in the verse in bars from 1)."""
    b = bar_of(t)
    name, p = sections(STARTS, b)
    nxt = BAR.get(b + 1, END)
    frac = (t - BAR[b]) / max(nxt - BAR[b], 1e-6)
    if name == 'intro':
        return 0, 17 + p + frac
    if name == 'lift':
        return 2, 21.0
    return int(name[1]), 1 + p + frac


def line_of(x):
    k = max(i for i, (x0, _) in enumerate(LINES) if x >= x0 - 1e-3)
    return k, LINES[k][1]


def events():
    groups = {}
    for n in MEL:
        v, x = place(n[0] + 1e-4)
        k, kind = line_of(x)
        groups.setdefault((v, k), []).append(n)
    out = []
    for (v, k), notes in groups.items():
        for i, n in enumerate(notes):
            out.append((n[0], n[1], LINES[k][1], dict(v=v, i=i, n=len(notes), m=n[2] - (2 if v == 3 else 0))))
    return sorted(out, key=lambda e: e[0])


EVENTS = events()


def paths():
    """For each line of each verse, (times, notes): when each note of the line starts, for comets that move with them."""
    out = {}
    for t0, dd, kind, a in EVENTS:
        out.setdefault((a['v'], kind), []).append((t0, dd, a))
    return out


# The opening scale falls down the balls and climbs back; "heaven and nature sing" spins them red and green, and the high
# "heaven" goes up as fireworks.
BALL_GLOW = [RED, GREEN]
BALLS = []
for _k, _v in enumerate(VERSES):
    _a, _b = (GREEN, RED) if _k % 2 else (RED, GREEN)
    BALLS += [(BAR[_v], balls.climb('Mel', [_b, WHITE, _a], fill=0.55), balls.shower('Mel', WHITE, 0.3)),
              (BAR[_v + 8], balls.toll('Mel', [_a, _b], 0.6, turn=True), balls.stars([_a, _b], 0.4, 0.55), balls.shower('Mel', GOLD, 0.25)),
              (BAR[_v + 12], [balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8), balls.halves('Mel', RED, GREEN),
                              balls.ripple('Mel', [RED, GREEN]), balls.spin([RED, GOLD, GREEN, GOLD], 'Mel', 8, 0.8)][_k], balls.glitter(WHITE, 0.07)),
              (BAR[_v + 16], balls.burst('Mel', [GOLD, _a, _b], 0.6), balls.stars([_a, _b], 0.4, 0.55), balls.shower('Mel', WHITE, 0.55))]
BALLS += [(BAR[LIFT], balls.rise([GREEN, RED, GOLD], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[81], balls.burst([BAR[81]], [GOLD], 0.8), balls.spin([RED, WHITE, GREEN, WHITE], balls.beats(BAR, 80, 2), 8, 0.8), balls.glitter(WHITE, 0.16))]


def render(G, seed=10):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L = H.a['Left'], H.L
    house = (j >= 0).astype(float)
    pi = G.pi
    red_bulb = (pi % 4 == 0).astype(float)                  # red bulbs and green bulbs never share a pixel
    green_bulb = (pi % 4 == 2).astype(float)
    bed = Twinkle(G.N, seed, rate=0.8)
    tw = Twinkle(G.N, seed + 1, rate=1.6)
    gl = Glitter(G.N, seed + 2, rate=11.0)
    snow = Glitter(G.N, seed + 3, rate=6.0)
    order = rank(G.N, seed + 4)
    stripe = (np.floor(d / 30.0) % 2).astype(bool)
    P = paths()
    shells = []
    for (v, kind), notes in P.items():
        if kind == 'last':
            hi = [x for x in notes if x[2]['m'] >= 72]
            if hi:
                t0 = hi[0][0]
                for start, at in ((a0, H.mid('Left')), (L, H.mid('Right')), (H.a['Porch Left'], H.porch)):
                    shells.append(Firework(t0 - 0.45, start, at, rise=0.45, reach=420, speed=560, life=2.4))
        if kind == 'climb' and v == 3:                      # the last verse's King gets a firework too
            t0 = notes[-1][0]
            shells.append(Firework(t0 - 0.4, H.a['Porch Left'], H.porch, rise=0.4, reach=300, speed=480, life=1.8))
    trail_r = np.zeros(G.N)
    trail_g = np.zeros(G.N)
    starts = np.array([e[0] for e in EVENTS])

    def head_at(notes, t, pos):
        """A comet's position at t, moving from note to note: pos(i, n) is where note i of n puts it."""
        n = len(notes)
        ts = [x[0] for x in notes] + [notes[-1][0] + notes[-1][1]]
        ps = [pos(i, n) for i in range(n)] + [pos(n - 1, n)]
        return float(np.interp(t, ts, ps))

    for f in range(F):
        t = t_all[f]
        v, x = place(t)
        bright = (1.0, 1.0, 1.05, 1.15)[v]
        fr = light(NIGHT, 0.1 * np.ones(G.N))
        bedlv = (0.12, 0.18, 0.18, 0.24)[v]                 # a bed of red and green bulbs, fuller each verse
        fr += light(RED, bedlv * bed(t, 0.5) * red_bulb) + light(GREEN, bedlv * bed(t + 7.3, 0.5) * green_bulb)
        trail_r *= np.exp(-DT / 1.6)
        trail_g *= np.exp(-DT / 1.6)
        rg = np.zeros(G.N)                                  # red/green glitter density
        wh = np.zeros(G.N)                                  # white glitter density
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        cur = EVENTS[k] if k >= 0 else None
        if cur is not None:
            t0, dd, kind, a = cur
            age = t - t0
            strike = np.exp(-age / 0.3)
            notes = P[(a['v'], kind)]
            i, n = a['i'], a['n']
            if kind == 'fall':                              # a comet cascading down from the porch to the wing ends
                y = head_at(notes, t, lambda i, n: 1 - i / max(n - 1, 1))
                core, tail = comet(j, y, 0.25, -1, 0.02)
                col = RED if i % 2 == 0 else GREEN
                fr += light(col, (0.9 * core + 0.5 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * house * bright)
                trail_r = np.maximum(trail_r, 0.7 * red_bulb * (j >= y) * house)
                rg += 0.9 * strike * np.exp(-((j - y) / 0.05) ** 2) * house
            elif kind == 'climb':                           # and a green one climbing back up
                y = head_at(notes, t, lambda i, n: i / max(n - 1, 1))
                core, tail = comet(j, y, 0.25, 1, 0.02)
                fr += light(GREEN, (0.9 * core + 0.5 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * house * bright)
                trail_g = np.maximum(trail_g, 0.7 * green_bulb * (j <= y) * house)
                rg += 0.8 * strike * np.exp(-((j - y) / 0.05) ** 2) * house
                if i == n - 1 and dd > 0.5:                 # King: a red ring bursts from the porch
                    fr += light(RED, ring(d, H.porch, 300 * age, 12) * np.exp(-age / 0.8) * bright)
                    rg += 0.7 * np.exp(-age / 0.6) * smoothstep(300 * age + 30, 300 * age - 30, np.abs(d - H.porch))
            elif kind in ('across', 'back'):                # a comet across the house, a ring dropped on every note
                way = 1 if kind == 'across' else -1
                frac = head_at(notes, t, lambda i, n: (i + 1) / n)
                hd = a0 + frac * (L - a0) if way == 1 else L - frac * (L - a0)
                col = RED if kind == 'across' else GREEN
                core, tail = comet(d, hd, 120.0, way, 6.0)
                fr += light(col, (core + 0.5 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * house * bright)
                at = a0 + (i + 1) / n * (L - a0) if way == 1 else L - (i + 1) / n * (L - a0)
                fr += light(col, 0.8 * ring(d, at, 160 * age, 7) * np.exp(-age / 0.5) * house)
                if kind == 'across':
                    trail_r = np.maximum(trail_r, 0.6 * red_bulb * ((d - hd) * way < 0) * house)
                else:
                    trail_g = np.maximum(trail_g, 0.6 * green_bulb * ((d - hd) * way < 0) * house)
            elif kind in ('gold', 'red'):                   # a theatre chase round the house, red and green by turns
                col = (GREEN if i % 2 == 0 else RED) if kind == 'gold' else (RED if i % 2 == 0 else GREEN)
                if a['v'] in (0, 3):                        # a theatre chase round the house
                    step = k if kind == 'gold' else -k
                    chase = ((pi - 2 * step) % 6 < 2) * house
                    fr += light(col, (0.45 + 0.5 * strike) * chase * bright)
                if a['v'] == 1:                             # the red bulbs and the green bulbs flashing by turns
                    bulbs = red_bulb if col is RED else green_bulb
                    fr += light(col, (0.35 + 0.65 * strike) * bulbs * house * (0.6 + 0.4 * tw(t, 0.8)))
                if a['v'] in (2, 3):                        # a ring out from the porch on every note
                    fr += light(col, 0.9 * ring(d, H.porch, 260 * age, 9) * np.exp(-age / 0.7) * house)
                    rg += 0.5 * strike * np.exp(-((np.abs(d - H.porch) - 260 * age) / 25.0) ** 2) * house
                rg += (0.1 + 0.05 * i) * strike * house
            elif kind == 'last':
                if a['m'] < 70 and i >= 3:                  # after "heaven": the run cascades down again
                    y = head_at([x for x in notes if x[2]['i'] >= 3], t, lambda q, nn: 1 - q / max(nn - 1, 1))
                    core, tail = comet(j, y, 0.3, -1, 0.02)
                    fr += light(RED if i % 2 else GREEN, (0.9 * core + 0.5 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * house)
                    rg += 0.6 * strike * np.exp(-((j - y) / 0.05) ** 2) * house
                    if i == n - 1:                          # the final note: candy stripes dissolve in, glittering
                        u = smoothstep(0, 0.5, age) * (1 - smoothstep(dd, dd + 1.2, age))
                        fill = dissolve(order, u, 0.08) * (house + m['Side'] * (v == 3))
                        fr += light(RED, 0.75 * fill * stripe * (0.6 + 0.4 * tw(t, 0.8)))
                        fr += light(GREEN, 0.75 * fill * ~stripe * (0.6 + 0.4 * tw(t, 0.8)))
                        rg += 0.25 * fill
                        wh += 0.1 * fill * np.exp(-age / 1.0)
                elif a['m'] < 72:
                    fr += light(GREEN, (0.3 + 0.5 * strike) * ((pi - 2 * k) % 6 < 2) * house)
        # Fireworks on the high "heaven" of every last line
        for sh in shells:
            shell, rgg, emb = sh(d, t)
            if not (shell.any() or rgg.any() or emb.any()):
                continue
            col = RED if shells.index(sh) % 2 == 0 else GREEN
            fr += light(WHITE, 0.8 * shell) + light(col, 1.4 * rgg)
            rg += 2.0 * emb
        fr += light(RED, trail_r * (0.5 + 0.5 * tw(t, 0.9))) + light(GREEN, trail_g * (0.5 + 0.5 * tw(t, 0.9)))
        if v >= 2:                                          # snow from the third verse
            wh += (0.015 if v == 2 else 0.03) * house
        g = gl(t, np.clip(rg, 0, 0.8))
        pick = gl.pick(t, 2)
        fr += np.where(pick[:, None] == 0, light(RED, g), light(GREEN, g))
        fr += light(WHITE, 0.8 * snow(t, np.clip(wh, 0, 0.5)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """Mason's four parts: a brass choir in the first verse (trumpets, horns, trombones, tuba), strings in the second,
    woodwinds doubling the strings in the third, and everyone in the fourth with timpani and cymbals; tubular bells on
    the first beat of each verse."""
    H = House(G)
    o = Orchestra(M, level=2.15, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')
    left, right = H.pan_run('Left'), H.pan_run('Right')
    choirs = {
        0: {'Mel': [('trumpets', 0, 0.5)], 'Alt': [('horns', 0, 0.45)], 'Ten': [('trombones', 0, 0.42)],
            'Bass': [('tuba', 0, 0.45)]},
        1: {'Mel': [('violins', 0, 0.5)], 'Alt': [('violins', 0, 0.38)], 'Ten': [('violas', 0, 0.42)],
            'Bass': [('cellos', 0, 0.45), ('basses', -12, 0.3)]},
        2: {'Mel': [('violins', 0, 0.45), ('flutes', 12, 0.2)], 'Alt': [('clarinets', 0, 0.4)],
            'Ten': [('violas', 0, 0.38), ('bassoons', 0, 0.25)], 'Bass': [('cellos', 0, 0.42), ('basses', -12, 0.3)]},
        3: {'Mel': [('trumpets', 0, 0.5), ('violins', 0, 0.4)], 'Alt': [('horns', 0, 0.42), ('violins', 0, 0.3)],
            'Ten': [('trombones', 0, 0.4), ('violas', 0, 0.3)],
            'Bass': [('tuba', 0, 0.4), ('cellos', 0, 0.38), ('basses', -12, 0.28)]},
    }
    pans = {'Mel': porch, 'Alt': left * 0.5, 'Ten': right * 0.5, 'Bass': 0.0}
    for who, notes in (('Mel', MEL), ('Alt', ALT), ('Ten', TEN), ('Bass', BASS)):
        for t, dd, m, v, h, _ in notes:
            vv = place(t)[0] if bar_of(t) >= VERSES[0] else 0
            for sec, tr, g in choirs[vv][who]:
                mm = m + tr
                if sec == 'basses' and mm < 28:
                    mm += 12
                o.play(sec, mm, t, dd * 0.92, v - 4, pans[who], g)
    for b0 in VERSES:
        M.add('bells', bells.play(62 if b0 < VERSES[3] else 64, 96), BAR[b0], 0.45, porch)
    o.hit('cymbal swell', BAR[LIFT] - 0.3, 100, gain=0.3)
    o.hit('crash', BAR[VERSES[3]], 108, gain=0.35)
    for e in EVENTS:
        if place(e[0])[0] == 3 and e[2] == 'last' and e[3]['m'] >= 72:
            o.hit('crash', e[0], 104, gain=0.3)
            o.hit('timpani', e[0], 116, pitch=2, gain=0.35)
        if place(e[0])[0] == 3 and e[2] == 'climb' and e[3]['i'] == e[3]['n'] - 1:
            o.hit('timpani roll', e[0], 100, pitch=0, gain=0.3)
    o.hit('timpani roll', EVENTS[-1][0], 104, pitch=2, gain=0.35)
