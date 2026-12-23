"""Angels We Have Heard on High: the French carol in three verses, angels gathering on the house and every Gloria a golden comet.

A night sky of twinkling stars. The verse's four lines answer one another round the house, and every note brings an
angel: on Left for the first line, Right for the second, the two porch runs from the street back for the third and
Porch Front for the fourth. Each appears in a flash with wings of glitter opening from it and stays as a twinkling
halo, so the runs fill with a choir. In the first verse the halos are white, in the second each angel flies in along
the run with an ice-blue tail before it lands, and in the third they are gold and each sends a ring of light out.
Then the long "Glo-o-o-o-ria" is a comet: a gold head with a glittering white tail that sweeps the whole roofline on the
melisma's running notes, from the outer end of Left round the porch to the free end of Right, throwing sparks on each
note, and every angel flares gold as it passes and goes with it. "-ri-a, in ex-" sends rings of white back across the
house, and "-celsis Deo" spreads glittering gold out from the porch a step a syllable behind a bright edge. The second
Gloria sweeps back the other way with an ice-blue tail. Each verse ends with the house dissolving into twinkling gold
(ice in the second verse) and back to the stars. Glitter rises over the house into the third verse, which is a step
higher and brighter, with Side joining the blaze and a light snow of glitter everywhere.

The music is our arrangement of the tune (angels_we_have_heard.notes, transcribed to angels_we_have_heard.musicxml and
timed into angels_we_have_heard.score.json), with our own harmony: an organ holding the chords, the verse lines on flute
and oboe, then clarinets, then horns, and the Glorias on violins, trumpets and glockenspiel with timpani under the
blaze. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, by_bar, organ, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH08'
TITLE = 'Angels We Have Heard on High'
KIND = 'show'
DESCRIPTION = ("The French carol in three verses: the lines answer from run to run, every Gloria is a golden comet "
               "sweeping the whole roofline, and each \"in excelsis Deo\" blazes out from the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [1, 22, 44]
LIFT = 43
STARTS = [('v0', 1), ('v1', 22), ('lift', LIFT), ('v2', 44)]
LINES = ['Left', 'Right', ('Porch Left', 'Porch Right'), 'Porch Front']

NIGHT = hexc('#0a1440')
WHITE = hexc('#fff6e0')
GOLD = hexc('#ffc040')
ICE = hexc('#a8dcff')
HALO = hexc('#fff0c8')


def where(t):
    """(verse 0..2, bar within the verse) for a time."""
    name, p = sections(STARTS, bar_of(t))
    if name == 'intro':
        return 0, 18 + p
    if name == 'lift':
        return 1, 21
    return int(name[1]), p


def events():
    out = []
    groups = {}
    for n in MEL:
        v, p = where(n[0])
        groups.setdefault((v, p), []).append(n)
    for (v, p), notes in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        for i, n in enumerate(notes):
            if p < 8:
                out.append((n[0], n[1], 'line', dict(v=v, line=p // 2, frac=((p % 2) + (i + 1) / len(notes)) / 2)))
            elif p < 20:
                g, q = divmod(p - 8, 6)
                if q < 3:
                    out.append((n[0], n[1], 'comet', dict(v=v, g=g, frac=(q + (i + 1) / len(notes)) / 3)))
                elif q == 3:
                    out.append((n[0], n[1], 'ria', dict(v=v, g=g)))
                else:
                    out.append((n[0], n[1], 'blaze', dict(v=v, step=(q - 4) * 4 + i + 1, g=g)))
            else:
                out.append((n[0], n[1], 'amen', dict(v=v)))
    return out


EVENTS = events()


def gloria_path():
    """For each Gloria (verse, g): the comet's progress 0..1 as (times, fracs), moving through each note's length."""
    out = {}
    for t0, dd, kind, a in EVENTS:
        if kind != 'comet':
            continue
        ts, fs = out.setdefault((a['v'], a['g']), ([t0], [0.0]))
        if ts[-1] < t0:
            ts.append(t0)
            fs.append(fs[-1])
        ts.append(t0 + dd)
        fs.append(a['frac'])
    return {k: (np.array(ts), np.array(fs)) for k, (ts, fs) in out.items()}


# The balls are angels: an angel's halo brightens on a ball in turn for each note of the verse, and in the Glorias a gold
# comet circles all three at once, a step a note of the long run.
BALL_GLOW = [HALO, ICE]
BALLS = []
for _k, _v in enumerate(VERSES):
    _c = [WHITE, ICE, GOLD][_k]
    BALLS += [(BAR[_v], balls.toll('Mel', [_c, HALO], 0.9, 0.85, turn=True), balls.stars([_c], 0.3, 0.6)),
              (BAR[_v + 8], balls.spin([GOLD, _c], 'Mel', 4, 0.8, soft=0.6), balls.shower('Mel', WHITE, 0.4), balls.trio('bounce', 'Mel')),
              (BAR[_v + 11], balls.ripple('Mel', [WHITE, GOLD]), balls.glitter(GOLD, 0.08)),
              (BAR[_v + 14], balls.spin([GOLD, _c], 'Mel', 4, -0.8, soft=0.6, way=-1), balls.shower('Mel', WHITE, 0.4), balls.trio('turns', 'Mel')),
              (BAR[_v + 17], balls.burst('Mel', [GOLD, _c], 0.7), balls.gather([GOLD, _c], 0.7), balls.glitter(WHITE, 0.10))]
BALLS += [(BAR[LIFT], balls.rise([ICE, WHITE, GOLD], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[64], balls.gather([GOLD, WHITE], 0.85, 1.0), balls.glitter(GOLD, 0.14))]


def render(G, seed=8):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L = H.a['Left'], H.L
    house = (j >= 0).astype(float)                          # everything but Side
    stars = Twinkle(G.N, seed, rate=0.45)
    star_on = (np.arange(G.N) % 2 == 0)
    gl = Glitter(G.N, seed + 1, rate=10.0)
    fine = Glitter(G.N, seed + 2, rate=16.0)
    tw = Twinkle(G.N, seed + 3, rate=1.4)
    order = rank(G.N, seed + 4)
    paths = gloria_path()
    starts = np.array([e[0] for e in EVENTS])
    halo_col = [HALO, ICE, GOLD]
    rest = np.zeros(G.N)                                    # the angels resting on the house, as halos
    rest_v = -1
    flare = np.zeros(G.N)
    added = set()
    reach = 0.0
    for f in range(F):
        t = t_all[f]
        v, p = where(t)
        side = m['Side'] if v == 2 else 0
        sky = 0.1 + (0.04 if v == 2 else 0)
        fr = light(NIGHT, sky * np.ones(G.N)) + light(WHITE, 0.3 * stars(t, 0.14) * star_on)
        if v != rest_v:
            rest[:] = 0
            rest_v = v
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        cur = EVENTS[k] if k >= 0 else None
        recent = [(i, e) for i, e in enumerate(EVENTS[max(0, k - 12):k + 1], max(0, k - 12)) if e[0] <= t]
        blazes = [e for _, e in recent if e[2] == 'blaze']
        last_blaze = blazes[-1] if blazes else None
        burst = np.zeros(G.N)
        for i, (t0, dd, kind, a) in recent:
            age = t - t0
            if kind == 'line' and age < 1.2:
                runs = LINES[a['line']]
                mask = sum(m[r] for r in runs) if isinstance(runs, tuple) else m[runs]
                along = {0: H.u, 1: 1 - H.u, 2: H.back, 3: 1 - np.abs(d - H.porch) / H.porch_half}[a['line']]
                at = a['frac']
                if v == 1:                                  # the angel flies in along the run and lands
                    fly = min(age / 0.3, 1.0)
                    come = 1 if a['line'] == 3 else -1      # in from the far end of the run (the corners on Porch Front)
                    head = (1 - fly) * (0.0 if come == 1 else 1.0) + fly * at
                    core, tail = comet(along, head, 0.25, come, 0.02)
                    fr += light(ICE, (0.9 * core + 0.5 * tail * (0.4 + 0.6 * fine(t, 0.6, 1.5))) * mask * (age < 0.35))
                    land = age >= 0.3
                else:
                    land = True
                halo = np.exp(-((along - at) / 0.025) ** 2) * mask
                if land and i not in added:
                    added.add(i)
                    rest = np.maximum(rest, halo)
                age_l = age - (0.3 if v == 1 else 0)
                if age_l >= 0:
                    spread = 0.1 * min(age_l / 0.45, 1)       # wings of glitter opening from where it appears
                    wings = np.exp(-((np.abs(along - at) - spread) / 0.035) ** 2) * mask
                    burst += 0.8 * np.exp(-age_l / 0.5) * wings
                    fr += light(WHITE, 0.9 * np.exp(-age_l / 0.25) * halo)
                    if v == 2:                              # and in the last verse a gold ring from each
                        c = float(np.sum(d * halo) / max(halo.sum(), 1e-6))
                        fr += light(GOLD, 0.6 * ring(d, c, 140 * age_l, 8) * np.exp(-age_l / 0.5))
            elif kind == 'ria' and age < 1.4:                 # rings of white back across the house
                centre = L if a.get('g', 0) == 0 else a0
                fr += light(WHITE, 0.8 * ring(d, centre, 420 * age, 14) * np.exp(-age / 0.7) * (house + side))
                burst += 0.5 * np.exp(-age / 0.6) * smoothstep(420 * age + 20, 420 * age - 20, np.abs(d - centre)) * house
            elif kind == 'amen':
                u = smoothstep(0, 0.6, age) * (1 - smoothstep(dd, dd + 1.4, age))
                fill = dissolve(order, u, 0.1) * (house + side)
                col = GOLD if a['v'] != 1 else ICE
                fr += light(col, 0.55 * fill * (0.6 + 0.4 * tw(t, 0.7)))
                burst += 0.25 * fill * np.exp(-age / 1.5)
        # the halos of the angels who have come, twinkling where they rest
        if rest.any():
            fr += light(halo_col[v], 0.5 * rest * (0.55 + 0.45 * tw(t, 0.8)))
        # Gloria: a comet along the whole roofline on the running notes, the resting angels flaring as it passes
        g_cur = None
        for (gv, g), (ts, fs) in paths.items():
            if gv == v and ts[0] <= t <= ts[-1] + 0.4:
                g_cur = (g, float(np.interp(t, ts, fs)), t - ts[-1])
        if g_cur is not None:
            g, fr_, after = g_cur
            way = 1 if g == 0 else -1
            head = a0 + fr_ * (L - a0) if g == 0 else L - fr_ * (L - a0)
            core, tail = comet(d, head, 150.0, way, 9.0)
            fade = 1 - smoothstep(0, 0.4, after)
            tcol = WHITE if g == 0 else ICE
            fr += light(GOLD, 1.0 * core * fade)
            fr += light(tcol, tail * fade * (0.35 + 0.65 * gl(t, 0.7, 1.2)))
            burst += 0.5 * tail * fade
            passed = ((d - head) * way < 0) & (rest > 0)
            flare = np.maximum(flare, rest * passed)
            rest = np.where(passed, 0, rest)
            if cur is not None and cur[2] == 'comet':
                kick = np.exp(-(t - cur[0]) / 0.25) * np.exp(-((d - head) / 14.0) ** 2)
                burst += 1.2 * kick
        flare = flare * np.exp(-DT / 0.5)
        fr += light(GOLD, 0.8 * flare)
        burst += 0.8 * flare
        # in excelsis Deo: gold spreads out from the porch a step a syllable, its front a bright edge, glittering behind
        if last_blaze is not None and t - last_blaze[0] < 2.6 and cur is not None and cur[2] in ('blaze', 'amen'):
            target = 1 - last_blaze[3]['step'] / 6.0
            reach += (target - reach) * min(1, DT / 0.08)
            strike = np.exp(-(t - last_blaze[0]) / 0.35)
            inside = smoothstep(reach - 0.03, reach + 0.03, j) * house
            edge = np.exp(-((j - reach) / 0.03) ** 2) * house
            fr += light(GOLD, (0.35 + 0.25 * strike) * inside * (0.55 + 0.45 * tw(t, 0.8)) + 0.9 * edge)
            burst += (0.15 + 0.45 * strike) * inside + 0.6 * edge
            if last_blaze[3]['step'] >= 5 and v == 2:
                fr += light(GOLD, 0.45 * side * (0.55 + 0.45 * tw(t, 0.8)))
                burst += 0.3 * side
        else:
            reach = 1.0
        if p == 21 or bar_of(t) == LIFT:                   # the lift: glitter rising over the whole house
            u = (t - BAR[LIFT]) / (BAR[LIFT + 1] - BAR[LIFT])
            burst += 0.5 * np.clip(u, 0, 1) * (house + m['Side'])
        if v == 2:                                          # the last verse: a light snow of glitter everywhere
            burst += 0.04 * (house + side)
        fr += light(WHITE, 0.9 * gl(t, np.clip(burst, 0, 0.8)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """The organ holds the chords (pedal on the bass); strings double the bass. The verse lines are on flute and oboe in
    the first verse, clarinets in the second and horns in the third; the Glorias on violins and trumpets with the
    glockenspiel on the running notes and timpani under each "in excelsis Deo"; our harmony on violas, then horns."""
    H = House(G)
    o = Orchestra(M, level=2.35, produced=True)
    man, ped = organ(M, level=2.1 / 3.5, produced=True)
    porch = H.pan_run('Porch Front')
    for t, dd, m, v, h, _ in MEL:
        vv, p = where(t)
        gloria = 8 <= p < 20 or bar_of(t) < VERSES[0]
        if gloria:
            o.play('violins', m, t, dd * 0.95, v, 0.2, 0.5)
            o.play('trumpets', m, t, dd * 0.88, v - 6, porch, 0.4)
            if dd < 0.4:
                o.play('glock', m, t, dd, v - 12, porch, 0.25)
        elif vv == 0:
            o.play('flutes', m + 12, t, dd * 0.95, v - 10, -0.3, 0.4)
            o.play('oboes', m, t, dd * 0.92, v - 6, 0.2, 0.4)
        elif vv == 1:
            o.play('clarinets', m, t, dd * 0.95, v - 2, -0.2, 0.55)
        else:
            o.play('horns', m, t, dd * 0.95, v + 2, -0.3, 0.55)
            o.play('violins', m, t, dd * 0.95, v - 6, 0.2, 0.35)
    for t, dd, m, v, h, _ in HAR:
        o.play('violas' if where(t)[0] < 2 else 'horns', m, t, dd * 0.95, v - 8, -0.15, 0.4)
    for t, dd, m, v, h, _ in BASS:
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.95, v - 10, -0.2, 0.35)
        o.play('basses', m, t, dd * 0.95, v - 10, 0.2, 0.3)
        M.add('pedal', ped.play(m, v - 10, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in CHD:
        M.add('organ', man.play(m, v - 16, dd), t - 0.02, 1.0, 0.0)
    for e in EVENTS:
        if e[2] == 'blaze' and e[3]['step'] == 1:
            o.hit('timpani roll', e[0], 92, pitch=-2, gain=0.22)
        if e[2] == 'amen':
            o.hit('timpani', e[0], 104, pitch=3, gain=0.25)
    o.hit('cymbal swell', BAR[LIFT] - 0.5, 100, gain=0.28)
