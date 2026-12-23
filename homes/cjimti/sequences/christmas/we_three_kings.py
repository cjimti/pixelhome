"""We Three Kings: Hopkins's carol in five verses, three kings riding the roofline towards a star over the porch.

A royal purple desert night, stars twinkling over the whole house. The kings ride in from the two outer ends of the
house: Gaspar in gold from the end of Left, Melchior in cream and Balthazar in deep amber-red one behind the other from
the free end of Right. Each is a bright rider on a camel, the camel's two humps glowing amber behind him and a trail of
glittering footprints behind that, lurching forward on the caravan's gait, a long stride and a short one a bar. They
ride through the verses and the caravan's bars between them, a little nearer the porch each time, and stand still
through each refrain, looking up at the star, until in the last verse they reach it.

Each verse is its own scene. The first is the journey: sand kicked up round the camels on every stride, a puff of gold
round each king on every note, and on "following yonder star" comets running out from the star towards them. The
second is Gaspar's gold: every note drops a gold coin somewhere on the house with a flash and a ripple, and the coins
stay, glinting, until the whole roofline is treasure. The third is Melchior's frankincense: drifting veils of pale
smoke roll along the house and Melchior swings a censer, bright, once a bar, throwing sparks at each end of its swing.
The fourth is Balthazar's myrrh, "a life of gathering gloom": the night darkens, embers glow red along the wings and
Side, a drop of resin runs down Porch Left or Porch Right towards the street on every note, and on "sealed in the
stone-cold tomb" the star all but goes out. The fifth, a step higher, is "Glorious now behold Him arise": a gold chase
marches in along the whole house, Side included, and a shell climbs from each end and bursts over the porch at the
start of every line.

Every refrain is the star's light. On the held "O" the star swells over the middle of Porch Front, and then: rings of
light out from it on every note (the first); gold rays shooting out both ways, and only westward on "westward leading"
(the second); a beam sweeping the house to and fro, smoke shimmering in it (the third); the star relit softly, its
light spreading out over the house in a slow twinkling tide (the fourth); and in the last, rings, shells and a gold
dissolve over the whole house, bursting into glitter on the last chord.

The music is our arrangement of Hopkins's tune (we_three_kings.notes, transcribed to we_three_kings.musicxml and timed
into we_three_kings.score.json), with our own harmony: a drone on bassoons and cellos under the camels' gait on
congas, a low log drum and a tambourine, the tune on oboe for the journey, horns for the gold, flute for the
frankincense, violas and cellos for the myrrh, and trumpets with violins for the last verse; strings and harp in the
refrains, a bell tree and finger cymbals on every "O", tubular bells and timpani at the end. render() and score() read
the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smooth_noise, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, hash01, rank, ring

CODE = 'CH16'
TITLE = 'We Three Kings'
KIND = 'show'
DESCRIPTION = ("Hopkins's carol in royal purple, gold and amber: three kings ride the roofline towards a star over the "
               "porch, each verse brings its own gift, and every refrain is the star's light.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
V = [5, 39, 73, 107, 141]                          # first bar of each verse
R = [20, 54, 88, 122, 156]                         # first bar of each refrain
LIFT, LAST = 140, 172
STARTS = [('intro', 1)]
for _k in range(5):
    STARTS += [(f'v{_k}', V[_k]), (f'r{_k}', R[_k])]
    if _k < 4:
        STARTS.append((f'c{_k}', R[_k] + 17))
STARTS.insert(-2, ('lift', LIFT))

NIGHT = hexc('#22083e')
PURPLE = hexc('#6a1cb0')
GOLD = hexc('#ffb020')
AMBER = hexc('#ff7010')
STAR = hexc('#fff2d0')
CREAM = hexc('#fff0c8')
SMOKE = hexc('#e6dcff')
MYRRH = hexc('#c82808')
KINGS = [GOLD, CREAM, MYRRH]                       # Gaspar, Melchior, Balthazar


def where(t):
    """(kind, verse 0..4, bar within the section) for a time: kind is intro, verse, refrain or caravan."""
    name, p = sections(STARTS, bar_of(t))
    if name == 'intro':
        return 'intro', 0, p
    if name == 'lift':
        return 'caravan', 3, 1
    return {'v': 'verse', 'r': 'refrain', 'c': 'caravan'}[name[0]], int(name[1]), p


def bar_phase(t):
    b = bar_of(t)
    t0, t1 = BAR[b], BAR.get(b + 1, BAR[b] + 1.0)
    return (t - t0) / (t1 - t0)


def gait(ph):
    """The camel's lurch through a bar of 3/8: a long stride on the first beat, a short one on the third."""
    return 0.08 + np.exp(-((ph - 0.14) / 0.1) ** 2) + 0.55 * np.exp(-((ph - 0.79) / 0.07) ** 2)


def journey(t_all):
    """How far in (j) the caravan has come at each frame: it rides through the intro, verses and caravan bars and stands
    through the refrains, reaching each block's mark at the block's end."""
    kinds = [where(t) for t in t_all]
    w = np.array([0.0 if k[0] == 'refrain' else gait(bar_phase(t)) for t, k in zip(t_all, kinds)])
    marks = [0.0, 0.16, 0.35, 0.54, 0.73, 0.905]
    edges = [0.0] + [BAR[r] for r in R[:4]] + [BAR[R[4]]]
    P = np.full(len(t_all), marks[-1])
    for k in range(5):
        sel = (t_all >= edges[k]) & (t_all < edges[k + 1])
        c = np.cumsum(w[sel])
        P[sel] = marks[k] + (marks[k + 1] - marks[k]) * c / max(c[-1], 1e-9)
    return P, w


# A king to each ball: Gaspar's gold, Melchior's cream and Balthazar's amber, swaying on the camels' gait. Then their gifts:
# gold coins, drifting smoke, and embers in the gloom; and in the refrains the star of wonder turns.
BALL_GLOW = [PURPLE, AMBER]
_kings = lambda lv: [balls.toll(balls.beats(BAR, 1, 1), [KINGS[i]], 0.8, lv, who=w) for i, w in enumerate('tpr')]
BALLS = [(0, *_kings(0.75), balls.stars([STAR], 0.2, 0.6)),
         (BAR[V[0]], *_kings(0.85), balls.stars([STAR], 0.25, 0.7), balls.shower('Mel', GOLD, 0.15)),
         (BAR[V[1]], balls.gather([GOLD, STAR, AMBER], 0.9, 0.05), balls.shower('Mel', GOLD, 0.35)),
         (BAR[V[2]], balls.glow([SMOKE, PURPLE, SMOKE * 0.4], 0.75, 9.0, 0.9), balls.toll(balls.beats(BAR, V[2], 1), [CREAM], 0.6, 0.9, who='p'), balls.glitter(CREAM, 0.02)),
         (BAR[V[3]], balls.ember([MYRRH, AMBER], 0.85, 'Mel'), balls.stars([MYRRH], 0.2, 0.6, 0.35)),
         (BAR[LIFT], balls.rise([PURPLE, AMBER, GOLD], STAR), balls.glitter(STAR, 0.10)),
         (BAR[V[4]], *_kings(0.95), balls.climb('Mel', [PURPLE, GOLD, STAR], fill=0.2), balls.shower('Mel', STAR, 0.25))]
for _k, _r in enumerate(R):
    BALLS += [(BAR[_r], balls.burst([BAR[_r]], [STAR], 1.6), balls.glow([PURPLE, GOLD], 0.6), balls.glitter(STAR, 0.05)),
              (BAR[_r + 2], balls.spin([STAR, PURPLE], 'Mel', 6, 0.5, soft=0.7, lv=0.8 + 0.04 * _k), balls.shower('Mel', STAR, 0.2 + 0.05 * _k))]
    if _k < 4 and BAR.get(_r + 17) and _k < 3:
        BALLS += [(BAR[_r + 17], *_kings(0.75), balls.stars([STAR], 0.25, 0.6))]
BALLS += [(BAR[LAST], balls.burst([BAR[LAST]], [STAR], 1.5), balls.glitter(GOLD, 0.14))]


def render(G, seed=16):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L, porch = H.a['Left'], H.L, H.porch
    house = (j >= 0).astype(float)
    side = m['Side']
    pf = m['Porch Front']
    from_porch = np.abs(d - porch)
    star = np.exp(-(from_porch / 7.0) ** 2) * pf
    halo = np.exp(-(from_porch / 30.0) ** 2) * pf
    walk = np.where(d <= porch, d - a0, L - d)               # distance in from the nearer outer end (Side below 0)
    stars = Twinkle(G.N, seed, rate=0.35)
    tw = Twinkle(G.N, seed + 1, rate=1.1)
    ember = Twinkle(G.N, seed + 2, rate=1.8)
    gl = Glitter(G.N, seed + 3, rate=11.0)                    # gold glitter
    wg = Glitter(G.N, seed + 4, rate=13.0)                    # white glitter
    sand = Glitter(G.N, seed + 5, rate=16.0)
    order = rank(G.N, seed + 6)
    road = Twinkle(G.N, seed + 7, rate=0.8)
    NX = np.linspace(-3000, 6000, 4000)                       # drifting smoke: two smooth noises, scrolled
    N1 = np.clip(0.5 + 0.7 * smooth_noise(rng, NX, 90.0, 3), 0, 1)
    N2 = np.clip(0.5 + 0.7 * smooth_noise(rng, NX, 55.0, 2), 0, 1)
    star_px = (hash01(np.arange(G.N), seed, 9) < 0.35).astype(float)
    P, W = journey(t_all)
    starts = np.array([n[0] for n in MEL])
    info = [where(n[0] + 1e-4) for n in MEL]
    # the gold: a coin for every note of the second verse, somewhere on the house (not on the star)
    ct1 = [n[0] for n, k in zip(MEL, info) if k[:2] == ('verse', 1)]
    coin_t = [c for c in ct1 for _ in (0, 1)]              # two coins a note, one on each side of the porch
    coin_d = np.array([rng.uniform(a0 + 10, porch - 40) if q % 2 == 0 else rng.uniform(porch + 40, L - 10)
                       for q in range(len(coin_t))])
    coins = [np.exp(-((d - c) / 3.5) ** 2) for c in coin_d]
    coin_glint = [np.exp(-((d - c) / 15.0) ** 2) for c in coin_d]
    coin_tw = rng.uniform(0, 6.3, len(coin_t))
    # the shells of the last verse and the last refrain: one from each end at the start of every line
    shells = []
    for p0 in (0, 4, 8, 12):
        t0 = BAR[V[4] + p0]
        shells += [Firework(t0 - 0.2, a0, porch, rise=0.8, reach=700, speed=520, life=1.8),
                   Firework(t0 - 0.2, L, porch, rise=0.8, reach=700, speed=520, life=1.8)]
    for p0 in (1, 9, 13):
        t0 = BAR[R[4] + p0]
        shells += [Firework(t0 - 0.25, a0, porch, rise=0.75, reach=900, speed=600, life=2.0),
                   Firework(t0 - 0.25, L, porch, rise=0.75, reach=900, speed=600, life=2.0)]
    last_t = MEL[-1][0]
    for f in range(F):
        t = t_all[f]
        kind, v, p = where(t)
        ph = bar_phase(t)
        fade_in = smoothstep(0.0, 2.0, t)
        fade = 1 - smoothstep(END, D, t)
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        n = MEL[k] if k >= 0 else None
        age = t - n[0] if n is not None else 99.0
        strike = np.exp(-age / 0.3)
        gloom = 0.0
        if kind == 'verse' and v == 3:
            gloom = smoothstep(0, 3, t - BAR[V[3]])
        elif kind == 'refrain' and v == 3:
            gloom = 1 - smoothstep(BAR[R[3]], BAR[R[3] + 6], t)
        elif kind == 'caravan' and v == 2:
            gloom = smoothstep(BAR[R[2] + 17], BAR[V[3]], t) * 0.5
        # the desert night: purple, a few stars twinkling
        bed = (0.11 - 0.05 * gloom) * (0.8 + 0.2 * tw(t, 0.5))
        fr = light(NIGHT, bed * fade_in * np.ones(G.N))
        fr += light(PURPLE, 0.16 * (1 - 0.6 * gloom) * fade_in * tw(t, 0.18))
        fr += light(STAR, 0.32 * fade_in * stars(t, 0.14) * star_px)
        gold_d = np.zeros(G.N)
        white_d = np.zeros(G.N)
        # the star over the porch: faint in the journey, growing with every verse, blazing in the refrains
        if kind == 'refrain':
            if p == 0:
                sw = smoothstep(BAR[R[v]], BAR[R[v] + 1], t)
            else:
                sw = 1.0
            s_lvl = (0.35 + 0.65 * sw) * (0.55 + 0.45 * (1 - gloom))
        else:
            s_lvl = 0.25 + 0.06 * v
            if kind == 'verse' and v == 3:                    # sealed in the stone-cold tomb: the star all but out
                s_lvl *= 1 - 0.85 * smoothstep(BAR[V[3] + 11], BAR[V[3] + 14], t)
            if kind == 'caravan' and v == 3:
                s_lvl = 0.2
        s_lvl *= fade_in
        fr += light(STAR, s_lvl * star * (0.85 + 0.15 * np.sin(7 * t)))
        white_d += 0.35 * s_lvl * halo
        # the kings, standing in the refrains, riding the rest
        pos = [P[f], P[f] + 0.045, P[f]]
        moving = kind != 'refrain'
        for kk in range(3):
            jk = min(pos[kk], 0.985)
            if kk == 0:
                dk, way = a0 + jk * (porch - a0), 1
            else:
                dk, way = L - jk * (L - porch), -1
            feat = (kind in ('verse', 'refrain') and v == kk + 1) or (kind == 'verse' and v in (0, 4))
            lv = (1.0 if feat else 0.7) * smoothstep(0.3 + 0.5 * kk, 1.8 + 0.5 * kk, t)
            core, tail = comet(d, dk, 45.0, way, 3.2)
            bob = W[f] if moving else 0.25
            humps = (np.exp(-((d - (dk - way * 10)) / 3.5) ** 2) + np.exp(-((d - (dk - way * 18)) / 3.5) ** 2))
            fr += light(KINGS[kk], 0.95 * lv * core)
            fr += light(AMBER, (0.3 + 0.25 * min(bob, 1.0)) * lv * humps)
            trail = tail * (np.abs(d - dk) > 22)
            ridden = (walk >= 0) & (np.where(d <= porch, d <= dk, d >= dk)) & (np.abs(d - dk) > 22)
            ridden = ridden & (((d <= porch) if kk == 0 else (d > porch)))
            prints = ridden * ((np.floor(walk / 7.0) % 2) == (kk == 2))
            fr += light(KINGS[kk], 0.4 * lv * prints * road(t, 0.35))
            fr += light(KINGS[kk], 0.35 * lv * trail * (0.3 + 0.7 * tw(t, 0.6)))
            gold_d += 0.25 * lv * trail
            if moving:                                         # sand kicked up round the camel on every stride
                feet = np.exp(-((d - (dk - way * 14)) / 12.0) ** 2)
                fr += light(AMBER, 0.8 * sand(t, 0.45 * min(bob, 1.2) * feet * lv))
            else:                                              # a halo round each king as he looks up at the star
                gold_d += 0.25 * np.exp(-((d - dk) / 10.0) ** 2) * lv
            if kind == 'verse' and v == 0 and n is not None:   # a puff of gold round each king on every note
                gold_d += 0.7 * strike * np.exp(-((d - dk) / 14.0) ** 2)
            if kind == 'verse' and v == 2 and kk == 1:         # Melchior's censer, swinging once a bar
                sw = np.sin(2 * np.pi * ph)
                cd = dk + way * 8 + 34 * sw
                arc = np.abs(d - (dk + way * 8)) < 34
                fr += light(CREAM, 1.0 * np.exp(-((d - cd) / 3.0) ** 2) + 0.25 * arc * (0.4 + 0.6 * tw(t, 0.8)))
                white_d += 0.9 * (abs(sw) > 0.85) * np.exp(-((d - cd) / 12.0) ** 2)
        if kind == 'verse':
            if v == 0 and p < 12 and n is not None:             # the tune as stars flaring over the desert
                for q in range(max(0, k - 2), k + 1):
                    a = t - MEL[q][0]
                    jn = 0.15 + 0.6 * np.clip((MEL[q][2] - 62) / 12.0, 0, 1)
                    at = np.exp(-((j - jn) / 0.018) ** 2) * house
                    fr += light(STAR if q % 2 else GOLD, 0.95 * at * np.exp(-a / 0.5))
                    fr += light(PURPLE, 0.6 * ring(j, jn, 0.25 * a, 0.012) * np.exp(-a / 0.6) * house)
                    white_d += 0.6 * np.exp(-a / 0.4) * np.exp(-((j - jn) / 0.05) ** 2) * house
            if v == 0 and p >= 12 and n is not None:            # following yonder star: comets out to the kings
                for way in (1, -1):
                    core, tail = comet(d, porch + way * 520 * age, 70, way, 4)
                    fr += light(GOLD, (0.9 * core + 0.5 * tail * (0.4 + 0.6 * gl(t, 0.7, 1))) * house * np.exp(-age / 1.2))
            if v == 1:                                          # Gaspar's gold: coins drop and stay, glinting
                for q, (ct, cb) in enumerate(zip(coin_t, coins)):
                    a = t - ct
                    if a < 0:
                        break
                    fr += light(GOLD, (0.6 + 0.3 * np.sin(4 * t + coin_tw[q])) * cb)
                    if a < 0.8:
                        fr += light(STAR, 1.0 * np.exp(-a / 0.15) * cb)
                        fr += light(GOLD, 0.8 * ring(d, coin_d[q], 120 * a, 5) * np.exp(-a / 0.35) * house)
                    gold_d += (0.12 + 0.5 * np.exp(-a / 0.6)) * coin_glint[q]
            if v == 2:                                          # frankincense: veils of smoke drifting along the house
                u = t - BAR[V[2]]
                veil = (np.interp(d - 38 * u, NX, N1) * np.interp(d + 17 * u, NX, N2)) ** 0.7
                lvl = smoothstep(0, 3, u)
                fr += light(SMOKE, lvl * (0.08 + 0.5 * veil ** 2) * (0.5 + 0.5 * tw(t, 0.7)) * (house + side))
                white_d += 0.12 * lvl * veil ** 2 * (house + side)
                if n is not None:
                    dk = L - min(pos[1], 0.985) * (L - porch)
                    white_d += 0.35 * strike * np.exp(-((d - dk) / 25.0) ** 2)
            if v == 3:                                          # myrrh: embers, and a drop of resin on every note
                fr += light(MYRRH, 0.5 * gloom * ember(t, 0.22) * (m['Left'] + m['Right'] + side))
                for q in range(max(0, k - 5), k + 1):
                    a = t - MEL[q][0]
                    if a > 2.2 or where(MEL[q][0] + 1e-4)[:2] != ('verse', 3):
                        continue
                    run = m['Porch Left'] if q % 2 == 0 else m['Porch Right']
                    u = min(a / 2.0, 1.0)
                    core, tail = comet(H.back, 1 - u, 0.35, -1, 0.03)
                    gold_d += 0.45 * tail * run * np.exp(-a / 1.0)
                    fr += light(MYRRH, (core + 0.6 * tail * (0.4 + 0.6 * gl(t, 0.7, 1))) * run * np.exp(-a / 1.5))
                    fr += light(AMBER, 0.7 * core * run * np.exp(-a / 0.7))
            if v == 4:                                          # glorious: a gold chase marches in along the whole house
                step = int((t - BAR[V[4]]) / ((BAR[V[4] + 1] - BAR[V[4]]) / 3))
                cell = np.floor(walk / 9.0).astype(int)
                chase = ((cell + step) % 4 == 0).astype(float)
                fr += light(GOLD, 0.5 * chase * (0.5 + 0.5 * tw(t, 0.8)))
                fr += light(PURPLE, 0.3 * (1 - chase) * (0.5 + 0.5 * tw(t, 0.5)))
                gold_d += 0.05
        if kind == 'refrain' and p >= 1:
            fr += light(GOLD, 0.35 * (1 - 0.5 * gloom) * stars(t, 0.18) * (house + side) * (1 - star_px))
        if kind == 'verse' and v < 4:
            fr += light(PURPLE, 0.25 * tw(t, 0.12) * (house + side))
        if kind == 'refrain' and n is not None and p >= 1:
            recent = [(q, t - MEL[q][0]) for q in range(max(0, k - 3), k + 1)
                      if where(MEL[q][0] + 1e-4)[0] == 'refrain' and t - MEL[q][0] < 2.0]
            if v == 0:                                          # rings out from the star on every note
                for q, a in recent:
                    col = STAR if q % 2 else GOLD
                    fr += light(col, 1.0 * ring(d, porch, 700 * a, 12) * np.exp(-a / 1.1) * (house + side))
                    white_d += 0.6 * np.exp(-a / 0.7) * np.exp(-((from_porch - 700 * a) / 40.0) ** 2) * (house + side)
            elif v == 1:                                        # gold rays, westward only on "westward leading"
                for q, a in recent:
                    ql = (where(MEL[q][0] + 1e-4)[2] - 1) // 4
                    for way in ((-1,) if ql == 2 else (1, -1)):
                        core, tail = comet(d, porch + way * 1100 * a, 220, way, 5)
                        fr += light(GOLD, (core + 0.55 * tail * (0.3 + 0.7 * gl(t, 0.8, 1))) * np.exp(-a / 1.0) * (house + side))
                        gold_d += 0.4 * tail * np.exp(-a / 0.7)
            elif v == 2:                                        # a beam sweeping the house, smoke shimmering in it
                u = t - BAR[R[2] + 1]
                c = porch + 1150 * np.sin(2 * np.pi * u / (8 * (BAR[R[2] + 2] - BAR[R[2] + 1])))
                beam = np.exp(-((d - c) / 120.0) ** 2) * (house + side)
                fr += light(STAR, 0.6 * beam * (0.3 + 0.7 * tw(t, 0.8)))
                white_d += 0.35 * beam
                fr += light(SMOKE, 0.12 * (house + side) * tw(t, 0.4))
                fr += light(GOLD, 0.7 * ring(d, porch, 400 * age, 8) * np.exp(-age / 0.7) * house)
            elif v == 3:                                        # relit softly, its light spreading out as a tide
                u = smoothstep(BAR[R[3] + 1], BAR[R[3] + 16], t)
                tide = smoothstep(u * 1300 + 30, u * 1300 - 30, from_porch) * (house + side)
                fr += light(GOLD, 0.5 * tide * tw(t, 0.5))
                for q, a in recent:
                    fr += light(GOLD, 0.55 * ring(d, porch, 300 * a, 8) * np.exp(-a / 1.0) * house)
            else:                                               # the last: rings, shells and a gold dissolve
                for q, a in recent:
                    col = STAR if q % 2 else GOLD
                    fr += light(col, 1.0 * ring(d, porch, 800 * a, 12) * np.exp(-a / 1.0))
                    white_d += 0.7 * np.exp(-a / 0.8) * np.exp(-((from_porch - 800 * a) / 40.0) ** 2)
                u = smoothstep(BAR[R[4] + 1], BAR[R[4] + 12], t)
                fr += light(GOLD, 0.32 * dissolve(order, u, 0.1) * (0.15 + 0.85 * tw(t, 0.6)) * (house + side))
                fr += light(PURPLE, 0.25 * (1 - dissolve(order, u, 0.1)) * (house + side))
                white_d += 0.06 * (house + side)
            if p == 16 and v < 4:                               # "perfect light": a wide flash ring
                fr += light(STAR, 0.8 * ring(d, porch, 420 * age, 14) * np.exp(-age / 0.7))
        elif kind == 'refrain' and p == 0:                      # the held "O": glitter gathering round the star
            sw = smoothstep(BAR[R[v]], BAR[R[v] + 1], t)
            white_d += 0.7 * sw * np.exp(-(from_porch / 60.0) ** 2)
            gold_d += 0.4 * sw * np.exp(-(from_porch / 120.0) ** 2) * house
        if kind == 'refrain' and v == 1 and p <= 2:            # the gold coins shower away
            a = t - BAR[R[1]]
            for cb in coins:
                gold_d += 0.8 * np.exp(-a / 0.7) * (cb > 0.1)
        # the shells
        for sh in shells:
            shell, rg, embers = sh(d, t)
            if shell.any() or rg.any() or embers.any():
                fr += light(STAR, 1.2 * shell) + light(GOLD, 1.4 * rg)
                white_d += 0.8 * shell
                gold_d += embers * 1.4
        a = t - last_t                                          # the last chord bursts into glitter
        if a >= 0:
            fr += light(GOLD, 0.9 * ring(d, porch, 500 * a, 20) * np.exp(-a / 1.0))
            white_d += 0.5 * np.exp(-a / 1.2) * (house + side)
            gold_d += 0.5 * np.exp(-a / 1.5) * (house + side)
        fr += light(GOLD, 0.9 * gl(t, np.clip(gold_d, 0, 0.8)))
        fr += light(STAR, 0.85 * wg(t, np.clip(white_d, 0, 0.8)))
        out[f] = fr * fade
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """The caravan: a drone on E and B (bassoons and cellos) under the camels' gait, a conga on the long stride and a
    quinto on the short one, a low log drum on every bar and a tambourine shake on the second beat. The tune is on oboe
    for the journey (bassoon on our counter-voice), horns for the gold (trombones under), flute for the frankincense
    (clarinet under), violas with cellos for the myrrh (bassoon under), and trumpets with violins for the last verse
    (horns under). The refrains are strings with harp and the counter-voice on horns, a bell tree and finger cymbals on
    every held "O", and a tubular bell on every "perfect light". Short notes use the recorded staccato, long ones are
    held for their length."""
    H = House(G)
    o = Orchestra(M, level=2.4, produced=True)
    gait_bus = 'gait'
    o.bus(gait_bus, 0.5, 'kit')
    conga = M.hits('Percussion/Conga-HitN_v[23]*.wav')
    quinto = M.hits('Percussion/Quinto-HitN_v[12]*.wav')
    log = M.hits('Percussion/LogDrumLo_MedM_v[23]*.wav')
    tamb = M.hits('Percussion/Tamb1-Shake_v1*.wav')
    finger = M.hits('Percussion/susCymb1-hit-bell_mf.wav')
    tree = M.hits('Percussion/BellTree_Stroke*.wav')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')
    left, right = H.pan_run('Left'), H.pan_run('Right')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    for t, dd, m, v, h, _ in MEL:
        kind, vv, p = where(t + 1e-4)
        if kind == 'verse':
            if vv == 0:
                blow('oboes', m, t, dd, v + 4, 0.1, 0.6)
            elif vv == 1:
                blow('horns', m, t, dd, v + 4, left, 0.6)
            elif vv == 2:
                blow('flutes', m, t, dd, v + 6, right, 0.55)
            elif vv == 3:
                blow('violas', m, t, dd, v + 4, 0.2, 0.5)
                blow('cellos', m - 12, t, dd, v - 4, -0.2, 0.35)
            else:
                blow('trumpets', m, t, dd, v + 2, porch, 0.5)
                blow('violins', m, t, dd, v, 0.25, 0.45)
        else:
            blow('violins', m, t, dd, v + (6 if vv == 4 else 0), 0.25, 0.5)
            if vv == 4:
                blow('trumpets', m, t, dd, v, porch, 0.4)
            elif vv in (1, 2):
                blow('flutes' if vv == 2 else 'oboes', m, t, dd, v - 8, -0.3, 0.25)
    for t, dd, m, v, h, _ in HAR:
        kind, vv, p = where(t + 1e-4)
        if kind == 'verse':
            sec = ('bassoons', 'trombones', 'clarinets', 'bassoons', 'horns')[vv]
            blow(sec, m, t, dd, v - 6, -0.25, 0.4)
        else:
            blow('horns', m, t, dd, v - 6 + (6 if vv == 4 else 0), -0.3, 0.42)
    for t, dd, m, v, h, _ in BASS:
        kind, vv, p = where(t + 1e-4)
        if kind in ('intro', 'caravan'):
            o.play('bassoons', m + 12, t, dd, v - 4, -0.1, 0.3)
            o.play('cellos', m + 12, t, dd, v - 6, -0.2, 0.3)
        else:
            o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.95, v - 6, -0.2, 0.38)
            o.play('basses', m, t, dd * 0.95, v - 8, 0.2, 0.32)
    for t, dd, m, v, h, _ in CHD:
        kind, vv, p = where(t + 1e-4)
        o.play('harp', m, t, 0.3, v - (10 if kind in ('intro', 'caravan') else 6), 0.4, 0.3)
    # the camels' gait, a long stride and a short one a bar, through everything but the refrains
    for b in range(1, LAST + 1):
        kind, vv, p = where(BAR[b] + 1e-4)
        if kind == 'refrain' or b + 1 not in BAR:
            continue
        bl = BAR[b + 1] - BAR[b]
        soft = 0 if kind in ('intro', 'caravan') else -12
        pan = 0.4 * np.sin(b * 0.7)
        M.add(gait_bus, conga.play(100 + soft), BAR[b], 0.55, pan)
        M.add(gait_bus, quinto.play(84 + soft), BAR[b] + 2 * bl / 3, 0.45, pan)
        M.add(gait_bus, tamb.play(70 + soft), BAR[b] + bl / 3, 0.18, -pan)
        if p % 2 == 0:
            M.add(gait_bus, log.play(96 + soft), BAR[b], 0.45, 0.0)
    for k in range(5):
        t0 = BAR[R[k]]
        M.add(gait_bus, tree.play(96), t0, 0.35, porch)
        M.add(gait_bus, finger.play(90), t0 + 0.02, 0.3, porch)
        o.hit('timpani roll', t0, 80 + 6 * k, pitch=2, gain=0.18)
        tl = BAR[R[k] + 16]
        M.add('bells', bells.play(67 if k < 4 else 69, 96), tl, 0.45, porch)
    for k, b0 in enumerate(V):
        if k == 4:
            o.hit('cymbal swell', b0 - 1.0, 96, gain=0.28)
            o.hit('crash', BAR[b0], 104, gain=0.3)
        for p0 in ((0, 4, 8, 12) if k == 4 else ()):
            o.hit('timpani', BAR[b0 + p0], 100, gain=0.35)
    for p0 in (1, 9, 13):
        o.hit('timpani', BAR[R[4] + p0], 104, gain=0.35)
    t = MEL[-1][0]
    o.hit('timpani roll', t, 100, pitch=-3, gain=0.3)
    o.hit('crash', t, 100, gain=0.3)
    o.hit('gong', t + 0.05, 90, gain=0.25)
    M.add('bells', bells.play(57, 104), t, 0.5, porch)
    M.add('bells', bells.play(69, 100), t, 0.4, porch)
