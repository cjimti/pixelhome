"""O Holy Night: Adam's carol in two verses by candlelight, the light growing until "Fall on your knees" blazes over the house.

Warm white and gold throughout, on a bed of warm stars twinkling slowly. One candle burns in the middle of Porch Front
from the first bar, and grows with the song. In the first verse every note of "O holy night, the stars are brightly
shining" puts a star on the house, a white-gold glint that flashes and stays twinkling, on the wings and round the
porch; "Long lay the world" lights candle flames one by one, from the ends of the house in to the porch, each
flickering on its own, and on "Till he appeared" a warm white light comes in from the free end of Right with a
glittering tail and reaches the porch candle on "worth", which sends a ring out. "A thrill of hope" is dawn: gold
light rises from the outer ends of the wings towards the porch behind a bright edge, glinting where it reaches.

"Fall on your knees" blazes: a white flash at the porch and a ring sweeping out over the whole house, Side too, leaving
every run alight with twinkling gold and white glitter. "O hear the angel voices" sends bands of white glitter in from
the ends of the house; every "O night divine" sends rings out from the porch star; on "when Christ was born" two
comets run in from the two ends and meet at the porch in a burst; the last "O night, O night divine" settles to
candlelight with gold falling. Under the last note the house dims to its candles, and the song turns up a half step.

The second verse is brighter and every part of it new: light streams out from the porch, a comet with a glittering
gold tail on every note, out to both ends of the house; candles stand all along the roofline, lit a note at a time
from the ends inwards, Side last; golden fireworks rise from the ends and burst over the wings and the porch while gold
dissolves over the house. Its "Fall on your knees" is the big one: brilliant white over the whole house, fireworks
bursting on the wings and the porch, and from "O night divine" to the end the whole roofline is ablaze in white and
gold, rings pulsing out from the porch on every note. Three bars of the full orchestra burst on every chord, and the
last chord dies away to the porch candle.

The music is our arrangement of Adam's tune as printed in 1871 (o_holy_night.notes, transcribed to
o_holy_night.musicxml and timed into o_holy_night.score.json): a harp flowing in eighths under the tune on clarinet,
then cellos, then oboe; violins and horns for the refrain with the organ; the second verse on violins, then horns,
and trumpets with violins and trombones in its refrain; a timpani roll into each "Fall on your knees", a cymbal swell
into the second and tubular bells on its "O night"s. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, Flicker, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, dissolve, flame, hash01, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH14'
TITLE = 'O Holy Night'
KIND = 'show'
DESCRIPTION = ("Adam's carol in two verses by candlelight: stars and flames lit note by note, the light growing until "
               "\"Fall on your knees\" blazes in white and gold over the whole house.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 3.0, 2)
MEL, HAR, BASS, CHD, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Arp'))
V1, V2, OUT, LAST = 3, 29, 55, 57
VERSES = (V1, V2)
FALL = 14                                                  # "Fall on your knees", bar 14 of the verse

WARM = hexc('#ffd8a8')
GOLD = hexc('#ffb040')
AMBER = hexc('#ff8a20')
CORE = hexc('#ffe6b8')
WHITE = hexc('#fff6ec')


def where(t):
    """(verse 0/1 or -1 before the first and 2 for the out, bar within it) for a time."""
    b = bar_of(t)
    if b < V1:
        return -1, b - V1
    if b < V2:
        return 0, b - V1
    if b < OUT:
        return 1, b - V2
    return 2, b - OUT


def notes_in(v, r0, r1):
    """The tune's notes in verse v from bar r0 up to (not including) bar r1."""
    t0, t1 = BAR[VERSES[v] + r0], BAR[VERSES[v] + r1]
    return [n for n in MEL if t0 - 1e-6 <= n[0] < t1 - 1e-6]


def bt(v, r):
    return BAR[VERSES[v] + r] if v < 2 else BAR[OUT + r]


# One candle in each ball, growing with the song. "A thrill of hope" is dawn rising up them, "Fall on your knees" is light
# bursting out through every cup, and "O night divine" rings.
BALL_GLOW = [GOLD, AMBER]
BALLS = [(0, balls.candle([AMBER, CORE], 0.5), balls.stars([WHITE], 0.08, 0.5, 0.35))]
for _k, _v in enumerate(VERSES):
    BALLS += [(BAR[_v], balls.candle([AMBER, CORE], 0.6 + 0.12 * _k, 'Mel'), balls.stars([WARM, WHITE], 0.2 + 0.1 * _k, 0.75, 0.45)),
              (BAR[_v + 6], balls.candle([AMBER, GOLD, CORE], 0.72 + 0.1 * _k, 'Mel'), balls.stars([GOLD], 0.3, 0.7, 0.5)),
              (BAR[_v + 10], balls.rise([AMBER, GOLD, WARM], WHITE, 0.9), balls.shower('Mel', CORE, 0.12)),
              (BAR[_v + 14], balls.burst([BAR[_v + 14]] + sorted({n[0] for n in MEL if n[1] > 1.6 and n[0] > BAR[_v + 14] + 0.5}), [WHITE, GOLD], 1.6),
               balls.glow([GOLD, AMBER], 0.8, 7.0), balls.glitter(WHITE, 0.10), balls.trio('together', 'Mel')),
              (BAR[_v + 18], balls.ripple('Mel', [CORE, GOLD], speed=1.5, tau=1.3), balls.glow([GOLD, AMBER], 0.65, 7.0), balls.glitter(WHITE, 0.05)),
              (BAR[_v + 22], balls.climb('Mel', [AMBER, GOLD, WHITE], tau=2.0, fill=0.5), balls.glitter(GOLD, 0.05))]
BALLS += [(BAR[OUT], balls.glow([GOLD, WARM], 0.7, 7.0), balls.snow(CORE, 0.12, 0.3, 0.8)),
          (BAR[LAST], balls.candle([AMBER, CORE], 0.55), balls.stars([WHITE], 0.15, 0.6, 0.4))]


def render(G, seed=14):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L = H.m, H.d, H.j, H.L
    N = G.N
    whole = np.ones(N)
    house = (j >= 0).astype(float)
    side = m['Side']
    jx = np.where(j >= 0, j, -0.6 * j)                     # Side continues the wings' outer ends, further out
    from_porch = np.abs(d - H.porch)
    stars_bed = Twinkle(N, seed, rate=0.3)
    bed_on = (hash01(np.arange(N), seed, 1) < 0.45).astype(float)
    tw = Twinkle(N, seed + 1, rate=1.1)
    tw2 = Twinkle(N, seed + 2, rate=2.2)
    gl = Glitter(N, seed + 3, rate=9.0)
    gl2 = Glitter(N, seed + 4, rate=14.0)
    order = rank(N, seed + 5)
    flick = Flicker(rng, 2, 1.3, 4.5)
    breath = decay(t_all, [n[0] for n in MEL], 0.9)

    candle_core = np.exp(-(from_porch / 6.0) ** 2)
    candle_halo = np.exp(-(from_porch / 26.0) ** 2)
    rays = np.exp(-(from_porch / 90.0) ** 2) * (m['Porch Front'] + 0.6 * (m['Porch Left'] + m['Porch Right']))

    # verse 1, line 1: a star for every note, round the wings and the porch (never Side)
    runs = ['Left', 'Right', 'Porch Front', 'Porch Left', 'Porch Right']
    s_notes = notes_in(0, 0, 5)
    s_t = np.array([n[0] for n in s_notes])
    s_d = np.array([H.a[runs[i % 5]] + (0.1 + 0.8 * hash01(i, seed, 11)) * (H.b[runs[i % 5]] - H.a[runs[i % 5]])
                    for i in range(len(s_notes))])
    s_shape = np.exp(-((d[:, None] - s_d[None, :]) / 4.5) ** 2)
    s_ph = hash01(np.arange(len(s_notes)), seed, 12) * 2 * np.pi

    lw, rw = H.b['Left'] - H.a['Left'], H.b['Right'] - H.a['Right']
    # verse 1, line 2: eight candles, lit two notes apiece from the ends of the house inwards
    c1 = np.array([H.a['Left'] + 0.12 * lw, L - 0.08 * rw, H.a['Left'] + 0.55 * lw, H.a['Right'] + 0.55 * rw,
                   H.b['Left'], H.a['Right'], H.mid('Porch Left'), H.mid('Porch Right')])
    c1_t = np.array([n[0] for n in notes_in(0, 5, 10)][::2][:len(c1)])
    # verse 2, line 2: candles all along the roofline, one a note, from the ends inwards and Side last
    c2_all = np.concatenate([np.linspace(H.a['Left'] + 30, H.porch - 60, 9), np.linspace(H.porch + 60, L - 25, 9)])
    srt = np.argsort(d)
    jj = np.interp(c2_all, d[srt], j[srt])
    c2 = np.concatenate([c2_all[np.argsort(jj, kind='stable')], np.linspace(H.b['Side'] - 40, 60, 3)])
    c2_t = np.array([n[0] for n in notes_in(1, 5, 10)][:len(c2)])
    c2 = c2[:len(c2_t)]
    c_fl = Flicker(rng, 32, 0.8, 3.0)

    def candles(t, cs, ts, reach, sd, lvl=1.0):
        lit = int(np.sum(ts <= t))
        if not lit:
            return 0
        rel = np.abs(d[:, None] - cs[None, :lit])
        k = np.argmin(rel, axis=1)
        dist = rel[np.arange(N), k]
        wob = 1 + 0.18 * c_fl(t)[k]                                   # each candle breathing on its own
        heat = flame(dist / reach, t, sd, (1.0 + 0.3 * breath[f]) * wob)
        strike = np.exp(-(t - ts[:lit]) / 0.5)                           # a match struck as each is lit
        glow = np.exp(-(dist / (2.2 * reach)) ** 2) * wob
        res = light(AMBER, lvl * (0.75 * heat + 0.14 * glow)) + light(CORE, lvl * 0.85 * heat ** 3)
        res += light(WHITE, gl2(t, 0.9 * strike[k] * np.exp(-(dist / 40.0) ** 2)))
        return res

    # verse 2, line 1: a comet out from the porch on every note, both ways in turn
    streams = [(n[0], 1 if i % 2 else -1) for i, n in enumerate(notes_in(1, 0, 5))]

    # fireworks: (launch, from, to, rise, reach, life)
    fw = []
    spots = [(L, H.a['Right'] + 0.55 * rw), (H.a['Left'], H.a['Left'] + 0.5 * lw),
             (H.b['Porch Right'], H.porch + 50), (H.a['Porch Left'], H.porch - 50)]
    for k, r in enumerate((10, 11, 12, 13)):
        fw.append((bt(1, r), spots[k][0], spots[k][1], 0.8, 220, 2.6))
    for k, (a0, at) in enumerate([(H.b['Porch Right'], H.porch), (L, H.a['Right'] + 0.5 * rw),
                                  (H.a['Left'], H.a['Left'] + 0.5 * lw)]):
        fw.append((bt(1, FALL) - 0.6 + 0.3 * k, a0, at, 0.6, 320, 3.0))
    fw.append((bt(1, FALL + 1) - 0.5, H.a['Porch Left'], H.porch - 30, 0.5, 280, 2.6))
    out_spots = [H.porch, H.a['Left'] + 0.5 * lw, H.a['Right'] + 0.5 * rw, H.porch]
    out_from = [H.b['Porch Right'], H.a['Left'], L, H.a['Porch Left']]
    for k in range(4):
        t0 = BAR[OUT] + k * (BAR[OUT + 1] - BAR[OUT]) / 2
        fw.append((t0 - 0.5, out_from[k], out_spots[k], 0.5, 380, 3.0))
    fw.append((BAR[LAST] - 0.5, H.b['Porch Right'], H.porch, 0.5, 700, 4.5))

    def onsets(v, r0, r1):
        return [n[0] for n in notes_in(v, r0, r1)]
    voices = {v: onsets(v, 16, 18) for v in (0, 1)}
    divine = {v: onsets(v, 18, 20) + onsets(v, 22, 26) for v in (0, 1)}
    born = {v: (bt(v, 20), onsets(v, 21, 22)[0]) for v in (0, 1)}
    appeared = (bt(0, 7) + 0.5 * (bt(0, 8) - bt(0, 7)), onsets(0, 9, 10)[0])

    def waves(t, inward, period=3.2, lam=360.0):
        """Broad bands of light moving out from the porch, or in from the ends of the house."""
        if inward:
            return 0.5 + 0.5 * np.cos(2 * np.pi * (jx * 2.6 - t / period))
        return 0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / lam - t / period))

    for f in range(F):
        t = t_all[f]
        v, r = where(t)
        vt = max(v, 0)
        grow = 0.0 if v < 0 else (1.0 if v == 2 else np.clip((t - bt(vt, 0)) / (bt(vt, FALL) - bt(vt, 0)), 0, 1))
        k = 0.8 if v <= 0 else 1.0
        dusk = smoothstep(0, 2.5, t) * (1 - smoothstep(END + 0.3, D, t))

        # the bed: warm stars, slowly twinkling, a little brighter as the verse grows
        fr = light(WARM, (0.035 + 0.03 * grow) * house * dusk)
        fr += light(WARM, (0.16 + 0.1 * grow + 0.08 * (v == 1)) * stars_bed(t, 0.22) * bed_on * whole * dusk)

        # the porch candle, from the first bar, growing with the song
        fl = flick(t)
        c_lvl = (0.5 + 0.25 * grow + 0.15 * (v >= 1) + 0.15 * breath[f]) * (1 + 0.1 * fl[0]) * smoothstep(0.2, 2.5, t)
        c_lvl *= 1 - smoothstep(END + 1.2, D, t)
        fr += light(CORE, c_lvl * candle_core) + light(AMBER, 0.55 * c_lvl * candle_halo * (1 + 0.15 * fl[1]))

        # ---- verse 1 ----
        if v == 0 and r < FALL:
            age = t - s_t
            on = age >= 0
            if on.any():                                    # line 1: stars, a glint each that stays twinkling
                stay = (0.35 + 0.2 * np.sin(2.1 * t + s_ph)) * (1 - 0.7 * smoothstep(bt(0, 9), bt(0, 12), t))
                lvl = np.where(on, 1.1 * np.exp(-np.maximum(age, 0) / 0.3) + stay, 0)
                fr += light(WHITE, np.clip(s_shape @ lvl, 0, 1))
                fr += light(GOLD, 0.7 * gl(t, np.clip(s_shape @ (on * np.exp(-np.maximum(age, 0) / 0.6)), 0, 1)))
            fr += candles(t, c1, c1_t, 34.0, seed + 20)    # line 2 on: candles, from the ends inwards
            a0, a1 = appeared                               # "Till he appeared": light from the free end of Right
            if a0 <= t < a1 + 0.2:
                u = np.clip((t - a0) / (a1 - a0), 0, 1)
                head = L - (L - H.porch) * (1 - (1 - u) ** 1.6)
                core, tail = comet(d, head, 220.0, -1, 9.0)
                fade = 1 - smoothstep(a1, a1 + 0.2, t)
                fr += light(WHITE, core * fade) + light(GOLD, 0.6 * tail * fade * (0.4 + 0.6 * gl2(t, 0.6, 1.5)))
            if a1 <= t < a1 + 3.0:
                a = t - a1
                fr += light(GOLD, 0.8 * ring(d, H.porch, 300 * a, 14) * np.exp(-a / 1.0))
            t_dawn = bt(0, 9) + 0.6 * (bt(0, 10) - bt(0, 9))
            if t >= t_dawn:                                 # line 3: dawn from the wings' outer ends to the porch
                u = np.clip((t - bt(0, 10)) / (bt(0, 14) - bt(0, 10)), 0, 1)
                jf = 0.05 + 0.9 * u
                inside = smoothstep(jf + 0.02, jf - 0.06, j) * house
                edge = np.exp(-((j - jf) / 0.025) ** 2) * house
                pre = smoothstep(t_dawn, bt(0, 10) + 1.0, t)
                fr += light(GOLD, pre * inside * (0.1 + 0.4 * tw(t, 0.5))) + light(WHITE, 0.8 * pre * edge)
                fr += light(WHITE, 0.8 * gl(t, pre * (0.08 * inside + 0.6 * edge * (0.5 + breath[f]))))

        # ---- verse 2 ----
        if v == 1 and r < FALL:
            lift = 1 - smoothstep(bt(1, 0), bt(1, 1), t)
            fr += light(GOLD, 0.3 * lift * house * (0.3 + 0.7 * tw(t, 0.4)))
            for t0, way in streams:                         # line 1: light streams out from the porch
                age = t - t0
                if 0 <= age < 4.0:
                    head = H.porch + way * 380 * age
                    core, tail = comet(d, head, 320.0, way, 11.0)
                    fade = np.exp(-age / 2.4) * (1 - smoothstep(3.0, 4.0, age))
                    fr += light(WHITE, core * fade)
                    fr += light(GOLD, tail * fade * (0.35 + 0.65 * gl(t, 0.6, 1.4)))
            fr += candles(t, c2, c2_t, 30.0, seed + 30)    # line 2 on: candles all along the roofline
            if r >= 10:                                     # line 3: gold dissolving over the house
                u = np.clip((t - bt(1, 10)) / (bt(1, 14) - bt(1, 10)), 0, 1)
                fill = dissolve(order, 0.6 * u, 0.08) * (house + 0.5 * side)
                fr += light(GOLD, fill * (0.1 + 0.4 * tw(t, 0.6)))

        # ---- the refrains (both verses) ----
        if v in (0, 1) and r >= FALL:
            age = t - bt(v, FALL)
            # the blaze: a white flash at the porch and a ring sweeping over the whole house
            reach = 750 * age
            swept = smoothstep(reach + 60, reach - 60, from_porch)
            flash = np.exp(-age / (1.0 if v == 0 else 1.6))
            lag = age - from_porch / 750
            wake = np.where(lag >= 0, np.exp(-np.maximum(lag, 0) / (1.1 if v == 0 else 1.8)), 0)
            fr += light(WHITE, k * (ring(d, H.porch, reach, 36) * (age < 2.2) + 0.9 * wake * (0.6 + 0.4 * tw2(t, 0.5))))
            if r < 16:                                      # the verse's candles burn on until the blaze takes them
                gone = 1 - smoothstep(0.8, 3.0, age)
                fr += candles(t, c1, c1_t, 34.0, seed + 20, gone) if v == 0 else candles(t, c2, c2_t, 30.0, seed + 30,
                                                                                          gone)
            # the field: gold in broad bands moving over the house, its level and direction riding the refrain
            if r < 16:
                lvl, inward = 0.3 + 0.6 * np.exp(-age / 4.0), False
            elif r < 18:
                lvl, inward = 0.34, True
            elif r < 20:
                lvl, inward = 0.36, False
            elif r < 22:
                lvl, inward = 0.32, True
            elif v == 0:
                lvl, inward = 0.36 * (1 - 0.7 * smoothstep(bt(0, 24), bt(0, 25) + 1.0, t)), False
            else:
                lvl, inward = 0.4 + 0.45 * smoothstep(bt(1, 22), bt(1, 24), t), False
            wv = waves(t, inward, 2.6 if v == 1 and r >= 22 else 3.4)
            fld = k * lvl * swept * (0.2 + 0.8 * wv)
            fr += light(GOLD, fld * (0.25 + 0.75 * tw(t, 0.55)))
            fr += light(WHITE, 0.8 * fld * tw2(t, 0.16 + 0.1 * (v == 1 and r >= 22)))
            fr += light(WHITE, 0.95 * gl(t, swept * (0.03 + 0.15 * flash + 0.1 * fld * wv)))
            for t0 in voices[v]:                            # "O hear the angel voices": glitter in from the ends
                a = t - t0
                if 0 <= a < 2.6:
                    band = np.exp(-((jx - (1 - a / 2.2)) / 0.08) ** 2) * (house + side)
                    fr += light(WHITE, 0.55 * band * np.exp(-a / 2.0))
                    fr += light(WHITE, gl2(t, 0.9 * band * np.exp(-a / 1.8)))
            for t0 in divine[v]:                            # "O night divine": rings out from the porch star
                a = t - t0
                if 0 <= a < 4.0:
                    big = 1.0 if v == 1 else 0.75
                    fr += light(WHITE, big * ring(d, H.porch, 300 * a, 22 + 12 * a) * np.exp(-a / 1.6))
                    fr += light(GOLD, 0.8 * big * ring(d, H.porch, 170 * a, 18) * np.exp(-a / 1.3))
            star = decay(np.array([t]), divine[v], 1.2)[0] * (t >= divine[v][0])
            fr += light(WHITE, (0.4 + 0.6 * star) * candle_core * 1.5) + light(GOLD, 0.7 * star * rays)
            b0, b1 = born[v]                                # "when Christ was born": comets in, meeting in a burst
            if b0 <= t < b1 + 0.1:
                u = np.clip((t - b0) / (b1 - b0), 0, 1)
                hj = u ** 1.3
                core = np.exp(-((j - hj) / 0.018) ** 2) * house
                tail = np.where(j < hj, np.exp(-(hj - j) / 0.16), 0) * house
                fr += light(WHITE, core) + light(GOLD, 0.8 * tail * (0.35 + 0.65 * gl(t, 0.6, 1.3)))
            if b1 <= t < b1 + 3.0:
                a = t - b1
                rr = 600 * a * (1 - 0.15 * a)
                fr += light(WHITE, 0.9 * np.exp(-(from_porch / 60.0) ** 2) * np.exp(-a / 0.3)
                            + 0.9 * ring(d, H.porch, rr, 22) * np.exp(-a / 1.1))
                fr += light(GOLD, gl2(t, 0.6 * np.exp(-a / 1.2) * smoothstep(rr + 30, rr - 30, from_porch)))
            if v == 0 and r >= 24:                          # the end of verse 1: back to the candles, gold falling
                u = smoothstep(bt(0, 24), bt(0, 25) + 1.0, t)
                fr += light(GOLD, 0.8 * gl2(t, 0.12 * (1 - 0.6 * u) * whole))
                ts = np.full(len(c1), bt(0, 25)) + 0.25 * np.arange(len(c1))
                fr += candles(t, c1, ts, 34.0, seed + 20, smoothstep(bt(0, 25), bt(0, 25) + 1.5, t))

        # ---- the out: bands of gold racing out on the full orchestra, then dying away in to the porch candle ----
        if v == 2:
            a = t - BAR[LAST]
            u = np.clip(a / (END + 0.8 - BAR[LAST]), 0, 1)
            front = j.min() - 0.25 + (1.0 - j.min() + 0.25) * u ** 0.8     # dying away from Side and the ends inwards
            keep = smoothstep(front, front + 0.25, j)
            wv = waves(t, False, 1.8 if a < 0 else 3.0, 300.0)
            lvl = 0.85 if a < 0 else 0.75 * (1 - 0.5 * front)
            fld = lvl * keep * (0.2 + 0.8 * wv)
            fr += light(GOLD, fld * (0.25 + 0.75 * tw(t, 0.6)))
            fr += light(WHITE, 0.8 * fld * tw2(t, 0.22))
            fr += light(WHITE, 0.9 * gl(t, keep * (0.05 + 0.1 * fld)))
            fr += light(WHITE, 0.6 * star_out(t) * rays)

        # fireworks: a shell climbing along the roofline, bursting into a ring and a fall of gold
        for t0, a0, at, rise, reach, life in fw:
            a = t - t0
            if 0 <= a < rise:
                p = 1 - (1 - a / rise) ** 2
                core, tail = comet(d, a0 + (at - a0) * p, 60.0, 1 if at > a0 else -1, 4.0)
                fr += light(WHITE, core + 0.4 * tail) + light(GOLD, gl2(t, 0.6 * tail))
            elif rise <= a < rise + life:
                b = a - rise
                rr = reach * (1 - np.exp(-b / 0.35))
                fade = np.exp(-b / (0.4 * life))
                inside = smoothstep(rr + 15, rr - 15, np.abs(d - at))
                fr += light(WHITE, ring(d, at, rr, 10 + 14 * b) * fade + np.exp(-(np.abs(d - at) / 40.0) ** 2)
                            * np.exp(-b / 0.12))
                fr += light(GOLD, 0.45 * inside * fade * (0.3 + 0.7 * tw(t, 0.6)))
                fr += light(GOLD, gl2(t, 0.7 * inside * np.exp(-b / (0.55 * life))))

        out[f] = fr * (1 - smoothstep(END + 0.5, D, t)) if t > END + 0.5 else fr
    return porch_light(np.clip(out, 0, 1), G)


def star_out(t):
    """The porch star's blaze through the out: strongest on the last chord."""
    return smoothstep(BAR[OUT], BAR[OUT] + 0.3, t) * (1 - smoothstep(BAR[LAST] + 1.0, END + 0.5, t))


def score(M, G):
    """A harp flowing in eighths under everything. The tune is on clarinet, then cellos ("Long lay the world"), then
    oboe and clarinet ("A thrill of hope"); violins with horns on our harmony for the refrain, the organ holding the
    chords and a timpani roll into "Fall on your knees". The second verse has violins and clarinet, then horns, then
    trumpets over violins in the refrain with trombones on the harmony, the organ full with its pedal, a cymbal swell
    into "Fall", tubular bells on the last "O night"s and the out on the full orchestra. Short notes are played from
    the instruments' recorded staccato and every longer note is held for its length."""
    H = House(G)
    o = Orchestra(M, level=2.2, produced=True)
    man, ped = organ(M, level=1.9 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.28, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v - 4, pan, gain)
        else:
            o.play(section, m, t, dd * 0.98, v, pan, gain)

    for t, dd, m, v, h, _ in MEL:
        vv, r = where(t)
        refrain = r >= FALL
        if vv == 0:
            if refrain:
                blow('violins', m, t, dd, v + 6, 0.2, 0.55)
                blow('flutes', m, t, dd, v - 10, -0.35, 0.2)
            elif r < 5:
                blow('clarinets', m, t, dd, v + 6, -0.2, 0.6)
            elif r < 10:
                blow('cellos', m, t, dd, v + 8, -0.25, 0.55)
            else:
                blow('oboes', m, t, dd, v + 8, 0.3, 0.45)
                blow('clarinets', m, t, dd, v - 2, -0.2, 0.3)
            o.play('harp', m, t, dd, v - 16, porch, 0.22)
        else:
            if refrain:
                blow('trumpets', m, t, dd, v + 4, porch, 0.48)
                blow('violins', m, t, dd, v + 2, 0.25, 0.5)
            elif r < 10:
                blow('violins', m, t, dd, v + 6, 0.25, 0.55)
                blow('clarinets', m, t, dd, v - 4, -0.2, 0.3)
            else:
                blow('horns', m, t, dd, v + 8, -0.3, 0.6)
                blow('violins', m, t, dd, v - 2, 0.25, 0.35)
    for t, dd, m, v, h, _ in HAR:
        vv, r = where(t)
        if vv == 0 and r >= FALL:
            o.play('horns', m, t, dd * 0.98, v - 10, -0.3, 0.42)
        elif vv == 0 and r >= 10:
            o.play('violas', m, t, dd * 0.98, v - 18, -0.15, 0.35)
        elif vv == 1 and r >= FALL:
            o.play('horns', m, t, dd * 0.98, v - 4, -0.3, 0.45)
            o.play('trombones', m - 12, t, dd * 0.98, v - 10, 0.1, 0.3)
        elif vv == 1:
            o.play('violas', m, t, dd * 0.98, v - 14, -0.15, 0.38)
    for t, dd, m, v, h, _ in BASS:
        vv, r = where(t)
        loud = vv == 2 or r >= FALL
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.98, v - (8 if loud else 20), -0.2, 0.35)
        o.play('basses', m, t, dd * 0.98, v - (8 if loud else 22), 0.2, 0.3)
        if loud or vv == 1:
            M.add('pedal', ped.play(m, v - (6 if loud else 20), dd), t - 0.02, 1.0, 0.0)
        if vv == 2:
            o.play('tuba', m, t, dd * 0.98, v - 4, 0.0, 0.35)
    for t, dd, m, v, h, _ in CHD:
        vv, r = where(t)
        if vv == 2 or r >= FALL:
            M.add('organ', man.play(m, v - (8 if vv >= 1 else 16), dd), t - 0.02, 1.0, 0.0)
        elif vv == 1:
            o.play('violas' if m < 62 else 'violins', m, t, dd * 0.98, v - 30, 0.0, 0.25)
        if vv == 2:
            o.play('horns', m, t, dd * 0.98, v + 4, -0.3, 0.4)
            o.play('trumpets', m + 12 if m < 60 else m, t, dd * 0.9, v - 2, porch, 0.3)
            o.play('trombones', m - 12, t, dd * 0.98, v - 2, 0.1, 0.35)
    for t, dd, m, v, h, _ in ARP:
        vv, r = where(t)
        quiet = 20 if vv <= 0 and r < FALL else 12
        o.play('harp', m, t, max(dd, 0.6), v - quiet, 0.35, 0.45)
    # the refrains: a timpani roll into each "Fall on your knees", a cymbal swell into the second, bells on "O night"
    for v in (0, 1):
        tf = bt(v, FALL)
        o.hit('timpani roll', tf - 1.6, 88 if v == 0 else 100, pitch=-3, gain=0.22 if v == 0 else 0.3)
        o.hit('timpani', tf, 100 if v == 0 else 112, pitch=-3, gain=0.3)
        if v == 1:
            o.hit('cymbal swell', tf - 2.2, 100, gain=0.3)
            o.hit('crash', tf, 104, gain=0.3)
            for n in notes_in(1, 18, 26):
                if n[1] > 1.0:
                    M.add('bells', bells.play(n[2] - 12, 96), n[0], 0.5, porch)
    o.hit('timpani roll', BAR[OUT] - 1.0, 100, pitch=1, gain=0.3)
    for k in range(4):
        o.hit('timpani', BAR[OUT] + k * (BAR[OUT + 1] - BAR[OUT]) / 2, 108, pitch=1 if k % 2 == 0 else -4, gain=0.3)
    o.hit('timpani roll', BAR[LAST] - 0.6, 104, pitch=1, gain=0.32)
    o.hit('crash', BAR[LAST], 108, gain=0.32)
    M.add('bells', bells.play(61, 104), BAR[LAST], 0.5, porch)
    M.add('bells', bells.play(68, 96), BAR[LAST] + 0.05, 0.4, -0.3)
