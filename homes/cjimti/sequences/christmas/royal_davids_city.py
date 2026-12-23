"""Once in Royal David's City: Gauntlett's Irby in five verses by candlelight, from one candle to a procession of light and a gold blaze.

Candle gold: flame orange, warm gold and amber, with white only at the very end. A dim bed of gold stars twinkles
along the house the whole way, swelling slowly out from the porch.

The first verse is a solo, as at King's College on Christmas Eve, and the house has one candle: a match strikes in
the middle of Porch Front, the flame catches and flickers there, swelling a little on every note, and each long note
("shed", "bed", "mild", "child") sends a soft halo out along the porch; only gold stars twinkle on Left and Right. In
the second verse the organ comes in and the procession begins: on every line two candles walk in from the two ends
of the house, from the corner of Left and from the free end of Right, bobbing as they come with sparks glittering
behind them, and take their places closer and closer to the porch, until twelve stand round the first. In the third
(Alexander's fourth, "For he is our childhood's pattern") the candles burn brighter, each line sends a warm wave out
from the porch to the ends of the house, flaring the candles as it passes, the candles brighten in turn on the notes
of the tune, and sparks rise from them. In the fourth ("And our eyes at last shall see him") the candles sink low and
a train of swinging lanterns comes in at the free end of Right and travels the whole house to the end of Side, each a
pool of amber light that swells at every line. The last verse ("Not in that poor lowly stable") is the full gold
blaze: it spreads out from the porch over the whole house, a ring of gold leaves the porch on every line, the descant
glitters, fireworks burst in gold over the wings and the porch on "Set at God's right hand on high" and "Where like
stars his children crowned", white stars come out on "All in white", and on the last held chord the blaze swells and
then draws back to the one candle in the middle of Porch Front, where the song began.

The music is our arrangement of Gauntlett's tune (royal_davids_city.notes, transcribed to royal_davids_city.musicxml
and timed into royal_davids_city.score.json): the first verse a clarinet alone; then the organ with strings, horns
joining in the third verse, trumpets in the fourth, and the whole orchestra in the last with our own descant on
flute and violins, tubular bells and timpani. The tune is legato, every note held just into the next. render() and
score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, dissolve, hash01, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH30'
TITLE = "Once in Royal David's City"
KIND = 'show'
DESCRIPTION = ("Gauntlett's Irby in five verses by candlelight: one candle for the solo first verse, then a procession "
               "of candles and lanterns that grows verse by verse into a gold blaze with rings and fireworks.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 3.0, 2)
MEL, DES, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Des', 'Har', 'Bass', 'Chd'))
IN = 1
VERSES = (2, 14, 26, 38, 50)
LAST = 61                                                # the held chord

FLAME = hexc('#ffa030')
CORE = hexc('#ffd890')
EMBER = hexc('#ff6a10')
GOLD = hexc('#ffc040')
AMBER = hexc('#ff8a18')
WHITE = hexc('#fff4e2')


def where(t):
    """(verse 0..4 or -1 before the first, bar within it)."""
    b = bar_of(t)
    v = max([i for i, v0 in enumerate(VERSES) if b >= v0], default=-1)
    return v, b - (VERSES[v] if v >= 0 else IN)


def line_starts():
    """When each line of each verse starts, its upbeat included: {(verse, line): t}, and the song's end."""
    out = {}
    for v, v0 in enumerate(VERSES):
        for k in range(6):
            b = v0 + 2 * k - 1                           # the upbeat sits in the second half of the bar before
            mid = 0.5 * (BAR[b] + BAR[b + 1])
            ups = [n[0] for n in MEL if mid - 1e-3 <= n[0] < BAR[b + 1] - 1e-3]
            out[(v, k)] = ups[0] if ups else BAR[b + 1]
    return out


LINES = line_starts()


def line_span(v, k):
    t0 = LINES[(v, k)]
    t1 = LINES[(v, k + 1)] if k < 5 else (LINES[(v + 1, 0)] if v < 4 else END)
    return t0, t1


def melody_in(t0, t1):
    return [n for n in MEL if t0 - 1e-6 <= n[0] < t1 - 1e-6]


# One candle, then a procession of them: only the porch ball burns for the solo, the other two are lit in the second verse, and
# they grow to torches and a gold blaze with the descant.
BALL_GLOW = [FLAME, AMBER]
BALLS = [(0, balls.candle([EMBER, FLAME, CORE], 0.65, 'Mel', who='p'), balls.stars([GOLD], 0.12, 0.55, 0.35, who='tr')),
         (BAR[VERSES[1]], balls.candle([EMBER, FLAME, CORE], 0.7, 'Mel'), balls.stars([GOLD], 0.15, 0.6, 0.4)),
         (BAR[VERSES[2]], balls.toll('Mel', [CORE, GOLD], 0.8, 0.85, turn=True), balls.candle([EMBER, FLAME, CORE], 0.65), balls.shower('Mel', GOLD, 0.12)),
         (BAR[VERSES[2] + 8], balls.ripple('Mel', [CORE, GOLD], speed=1.5, tau=1.2), balls.candle([EMBER, FLAME, CORE], 0.65), balls.shower('Mel', GOLD, 0.15)),
         (BAR[VERSES[3]], balls.orbit([GOLD, AMBER], BAR[3] - BAR[2], 2, 0.4, 0.95, 2.2), balls.ember([EMBER], 0.7)),
         (BAR[VERSES[3] + 8], balls.climb('Mel', [EMBER, AMBER, GOLD], tau=2.0, fill=0.5), balls.stars([GOLD], 0.3, 0.7)),
         (BAR[VERSES[4]], balls.fire([EMBER, FLAME, GOLD, CORE], 1.0, 1.1, 'Mel'), balls.shower('Des', WHITE, 0.4)),
         (BAR[VERSES[4] + 8], balls.burst('Des', [GOLD, WHITE], 0.9), balls.glow([GOLD, AMBER], 0.75), balls.glitter(WHITE, 0.10)),
         (BAR[LAST], balls.burst([BAR[LAST]], [WHITE], 2.0), balls.glow([GOLD, CORE], 0.85), balls.glitter(WHITE, 0.10))]


def render(G, seed=30):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L, N = H.m, H.d, H.j, H.L, G.N
    house = (j >= 0).astype(float)
    side = m['Side']
    whole = np.ones(N)
    from_porch = np.abs(d - H.porch)
    stars = Twinkle(N, seed, rate=0.5)
    tw = Twinkle(N, seed + 1, rate=1.2)
    gl = Glitter(N, seed + 2, rate=9.0)
    sparks = Glitter(N, seed + 3, rate=4.0)
    order = rank(N, seed + 4)
    a_left = H.a['Left']
    mel_t = np.array([n[0] for n in MEL])
    breath = decay(t_all, mel_t, 0.9)
    des_t = np.array([n[0] for n in DES])

    by_d = np.argsort(d)
    rng = np.random.default_rng(seed)
    fl_a = rng.uniform(0.6, 1.0, 64)
    fl_p = rng.uniform(0, 2 * np.pi, (64, 3))
    px_ph = rng.uniform(0, 2 * np.pi, N)
    d_sorted = d[by_d]

    def candle(c, t, lvl, k, size=1.0):
        """A candle flame at path distance c: a hot core, a flickering flame round it, a soft glow (worked out only on
        the pixels near it)."""
        lo, hi = np.searchsorted(d_sorted, [c - 110 * size, c + 110 * size])
        idx = by_d[lo:hi]
        fr = np.zeros((N, 3))
        if not len(idx):
            return fr
        dd = d[idx] - c
        x = np.abs(dd) / (13.0 * size)
        # a flame's flicker: its reach wavers on three slow beats of its own, and each pixel's tongue on a faster one
        reach = 0.35 + 0.9 * (0.5 * fl_a[k % 64] * (0.5 + 0.5 * np.sin(3.1 * t + fl_p[k % 64, 0]))
                              + 0.3 * (0.5 + 0.5 * np.sin(7.3 * t + fl_p[k % 64, 1]))
                              + 0.2 * (0.5 + 0.5 * np.sin(13.7 * t + fl_p[k % 64, 2])))
        tongue = reach * (0.8 + 0.4 * np.sin(9.0 * t + px_ph[idx]))
        heat = np.clip(1 - x / tongue, 0, 1) ** 1.3
        flick = 0.85 + 0.15 * np.sin(17.3 * t + 2.1 * k) * np.sin(7.1 * t + k)
        fr[idx] = (light(CORE, lvl * flick * np.exp(-(dd / (3.2 * size)) ** 2))
                   + light(FLAME, lvl * 0.9 * heat * (x < 1.6))
                   + light(EMBER, lvl * 0.22 * np.exp(-(dd / (34.0 * size)) ** 2)))
        return fr

    # the procession of the second verse: two candles a line, from the two ends of the house to the porch
    targets = [0.88, 0.76, 0.64, 0.52, 0.40, 0.28]
    walkers = []
    for k, jt in enumerate(targets):
        t0, t1 = line_span(1, k)
        arrive = t0 + 0.85 * (t1 - t0)
        walkers.append((t0, arrive, a_left, a_left + jt * (H.porch - a_left), 2 * k))
        walkers.append((t0 + 0.25, arrive + 0.25, L + 10, L - jt * (L - H.porch), 2 * k + 1))
    places = np.array([w[3] for w in walkers] + [H.porch])
    # the fourth verse's lanterns: a train from the free end of Right round the whole house
    v4a, v4b = LINES[(3, 0)], LINES[(4, 0)]
    gap, speed = 150.0, (L + 12 * 150.0) / (v4b - v4a)
    # fireworks in the last verse
    shells = []
    for k in (3, 4):
        t0, _ = line_span(4, k)
        for q, (start, at) in enumerate(((a_left, H.mid('Left')), (H.a['Porch Left'], H.porch), (L, H.mid('Right')))):
            shells.append(Firework(t0 + 0.2 * q, start, at, rise=0.6, reach=320, speed=420, life=2.6))

    for f in range(F):
        t = t_all[f]
        v, r = where(t)
        fr = np.zeros((N, 3))
        # ---- the bed: gold stars, a slow swell moving out from the porch
        lv = (0.1, 0.16, 0.2, 0.22, 0.26)[max(v, 0)] * (1 if v >= 0 else smoothstep(0, 2, t))
        swell = 0.55 + 0.45 * np.cos(2 * np.pi * (from_porch / 700.0 - t / 9.0))
        wings = m['Left'] + m['Right']
        cover = house * (0.55 + 0.45 * (v >= 1)) + wings * 0.6 + side * (0.25 + 0.15 * (v >= 3))
        fr += light(GOLD, lv * swell * (0.25 + 0.75 * stars(t, 0.35)) * cover)

        # ---- the one candle: from the match to the end
        lit = smoothstep(BAR[IN] + 0.6, BAR[IN] + 2.0, t)
        if t > BAR[IN] + 0.4:
            a = t - (BAR[IN] + 0.4)
            fr += light(WHITE, np.exp(-a / 0.12) * np.exp(-(from_porch / 5.0) ** 2))
            fr += light(GOLD, gl(t, 0.8 * np.exp(-a / 0.3) * np.exp(-(from_porch / 25.0) ** 2)))
        centre = lit * (0.8 + 0.25 * breath[f]) * (1.0 if v < 4 else 1.15)
        fr += candle(H.porch, t, centre, 0, 1.15)

        # ---- verse 1: the solo; each long note sends a halo along the porch, stars on the wings
        if v <= 0:
            fr += light(GOLD, 0.32 * stars(t + 3, 0.3) * wings * lit)
            for n in MEL:
                if n[1] > 1.0 and v == 0:
                    a = t - n[0]
                    if 0 <= a < 4.0:
                        fr += light(GOLD, 0.7 * ring(d, H.porch, 70 * a, 18 + 6 * a) * np.exp(-a / 1.4)
                                    * (house + side))
                        fr += light(AMBER, 0.25 * (from_porch < 70 * a) * np.exp(-a / 1.2) * tw(t, 0.6) * house)

        # ---- the standing candles (from the second verse; sinking low in the fourth, bright in the fifth)
        if v >= 1:
            lvl_c = {1: 0.8, 2: 1.0, 3: 0.45, 4: 1.0}[v] * (1 - smoothstep(END - 1.6, END + 1.2, t))
            note_i = int(np.searchsorted(mel_t, t + 1e-6, side='right')) - 1
            for q, (t0, t1, d0, d1, k) in enumerate(walkers):
                if t < t0:
                    continue
                if t < t1:                              # walking in, bobbing, sparks behind
                    u = (t - t0) / (t1 - t0)
                    u = u * u * (3 - 2 * u)
                    c = d0 + (d1 - d0) * u + 4 * np.sin(2 * np.pi * 1.1 * t + k)
                    way = 1 if d1 > d0 else -1
                    behind = (d - c) * (-way)
                    trail = (behind > 8) * np.exp(-np.maximum(behind - 8, 0) / 90.0) * house
                    fr += light(AMBER, gl(t, 0.5 * trail, 2.0))
                    fr += light(FLAME, 0.12 * trail * (0.5 + 0.5 * tw(t, 0.7)))
                    fr += candle(c, t, 0.95, k + 1)
                else:
                    flare = 0.0
                    if v == 2 and note_i >= 0 and note_i % len(walkers) == q:
                        flare = 0.5 * np.exp(-(t - mel_t[note_i]) / 0.7)
                    settle = np.exp(-(t - t1) / 0.5)
                    fr += candle(d1, t, lvl_c * (1 + 0.1 * breath[f]) + 0.35 * settle + flare, k + 1)
                    if v == 2:                          # sparks rising from the candles
                        fr += light(AMBER, sparks(t, 0.5 * np.exp(-((d - d1) / 22.0) ** 2), 2.0))

        # ---- verse 2 (Alexander's fourth): a warm wave out from the porch on every line
        if v == 2 or (v == 3 and r == 0):
            for k in range(6):
                t0, t1 = line_span(2, k)
                a = t - t0
                if 0 <= a < (t1 - t0) + 2.0:
                    reach = 1300 * a / (t1 - t0)
                    band = np.exp(-((from_porch - reach) / 140.0) ** 2) * (1 - smoothstep(t1 - t0, t1 - t0 + 2, a))
                    fr += light(GOLD, 0.75 * band * (0.45 + 0.55 * tw(t, 0.7)) * (house + side))
                    fr += light(AMBER, 0.35 * smoothstep(reach + 50, reach - 50, from_porch) * np.exp(-a / 2.5)
                                * (0.4 + 0.6 * tw(t + 1, 0.6)) * (house + side * 0.6))
                    fr += light(WHITE, gl(t, 0.35 * band))

        # ---- verse 4 (Alexander's fifth): a train of lanterns swinging round the whole house
        if v == 3 or (v == 4 and t < LINES[(4, 0)] + 3.0):
            a = t - v4a
            fade = 1 - smoothstep(v4b, v4b + 3.0, t)
            lt = [ln for ln in range(6) if LINES[(3, ln)] <= t]
            swell_l = np.exp(-(t - LINES[(3, lt[-1])]) / 2.5) if lt else 0.0
            for q in range(14):
                c = L + 30 - speed * a + q * gap
                if c < -60 or c > L + 40:
                    continue
                c = c + 9 * np.sin(2 * np.pi * 0.7 * t + q)          # swinging
                pool = np.exp(-((d - c) / 45.0) ** 2)
                lamp = np.exp(-((d - c) / 9.0) ** 2)
                lvl_l = fade * (0.75 + 0.35 * swell_l) * (0.92 + 0.08 * np.sin(5.3 * t + q))
                fr += light(GOLD, lvl_l * lamp) + light(AMBER, lvl_l * 0.5 * pool * (0.5 + 0.5 * tw(t, 0.8)))
                fr += light(CORE, gl(t, 0.35 * lvl_l * pool, 2.0))

        # ---- verse 5: the gold blaze
        if v == 4:
            t00 = LINES[(4, 0)]
            a = t - t00
            reach = 220 * a
            spread = smoothstep(reach + 80, reach - 80, from_porch) * (house + side)
            blaze = dissolve(order, np.clip(a / 4.0, 0, 1), 0.1) * spread
            final = smoothstep(BAR[LAST], BAR[LAST] + 2.0, t)
            recede = smoothstep(END - 1.6, END + 1.2, t)
            keep = 1 - recede * (1 - np.exp(-(from_porch / 40.0) ** 2))
            tex = 0.45 + 0.55 * tw(t, 0.8)
            pulse = 0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / 520.0 - a / 2.4))    # waves rolling out of the porch
            dim = 1 - 0.5 * max([np.exp(-((t - sh.burst - 0.6) / 1.3) ** 2) for sh in shells])   # dark round the bursts
            blaze = blaze * dim
            fr += light(GOLD, (0.22 + 0.42 * pulse + 0.2 * final) * blaze * tex * keep)
            fr += light(AMBER, (0.12 + 0.25 * (1 - pulse)) * blaze * (1 - tex) * keep)
            for k in range(6):
                t0, _ = line_span(4, k)
                aa = t - t0
                if 0 <= aa < 5.0:
                    rg_ = ring(d, H.porch, 200 * aa, 40) * np.exp(-aa / 2.0) * (house + side)
                    fr += light(CORE, rg_) + light(WHITE, 0.6 * ring(d, H.porch, 200 * aa, 10) * np.exp(-aa / 1.5))
                    fr += light(GOLD, gl(t, 0.5 * np.exp(-aa / 1.6) * np.exp(-((from_porch - 200 * aa) / 60.0) ** 2)))
            # the descant glitters
            di = int(np.searchsorted(des_t, t + 1e-6, side='right')) - 1
            if di >= 0:
                e = np.exp(-(t - des_t[di]) / 0.5)
                spot = hash01(di, seed, 5) * (L - a_left) + a_left
                fr += light(CORE, gl(t, 0.7 * e * np.exp(-((d - spot) / 80.0) ** 2), 2.0) * keep)
            t5, _ = line_span(4, 5)                      # All in white: white stars
            if t >= t5:
                wv = smoothstep(t5, t5 + 2.0, t) * keep
                fr += light(WHITE, 0.6 * stars(t + 9, 0.35) * wv * (house + side))
                fr += light(WHITE, gl(t, 0.06 * wv * (house + side)))
            if t >= BAR[LAST]:                           # the held chord: one more ring, the blaze swells
                aa = t - BAR[LAST]
                fr += light(WHITE, ring(d, H.porch, 500 * aa, 26) * np.exp(-aa / 1.8))
            for sh in shells:
                shell, rg, emb = sh(d, t)
                if shell.any() or rg.any() or emb.any():
                    fr += light(WHITE, 0.9 * shell) + light(CORE, 1.2 * rg) + light(WHITE, 0.7 * rg)
                    fr += light(WHITE, gl(t, np.clip(1.5 * emb, 0, 0.8)))

        if t > END + 0.5:
            fr = fr * (1 - smoothstep(END + 0.5, D, t) * (1 - np.exp(-(from_porch / 30.0) ** 2)))[:, None]
            fr = fr * (1 - smoothstep(D - 1.0, D, t))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """The first verse is a clarinet alone at the written pitch, warm and pure in its low register, as the solo treble
    sings it at King's, every note held just into the next.
    From the second verse the organ holds our harmony (pedal on the bass) with the tune on violins and a clarinet and
    our alto and tenor on violas and cellos; horns join in the third verse with an oboe on the tune; trumpets in the
    fourth, with timpani at the lines; in the last verse the full orchestra with the organ, the tune on trumpets,
    horns and violins and our descant on flute and violins, tubular bells at every line, timpani under the fireworks,
    a cymbal swell into the verse and a roll under the last chord. A soft triangle as the match strikes."""
    H = House(G)
    o = Orchestra(M, level=2.0, produced=True)
    man, ped = organ(M, level=1.9 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.24, 'bells')
    porch = H.pan_run('Porch Front')

    def legato(section, m, t, dd, v, pan, gain):
        o.play(section, m, t, dd + 0.06, v, pan, gain)

    def verse(t):
        v, r = where(t + 0.3)                            # an upbeat belongs to the verse it leads into
        return v

    o.hit('triangle', BAR[IN] + 0.4, 60, gain=0.1, pan=porch)
    for t, dd, m, v, h, _ in MEL:
        s = verse(t)
        if s <= 0:
            legato('clarinets', m, t, dd, v + 10, porch, 0.55)
        elif s == 1:
            legato('violins', m, t, dd, v + 10, 0.2, 0.9)
            legato('clarinets', m, t, dd, v, -0.2, 0.45)
        elif s == 2:
            legato('violins', m, t, dd, v + 10, 0.2, 0.95)
            legato('oboes', m, t, dd, v + 2, 0.3, 0.45)
        elif s == 3:
            legato('horns', m, t, dd, v + 4, -0.3, 0.45)
            legato('violins', m, t, dd, v, 0.2, 0.4)
            legato('trumpets', m, t, dd, v - 12, porch, 0.2)
        else:
            legato('trumpets', m, t, dd, v + 2, porch, 0.45)
            legato('horns', m, t, dd, v, -0.3, 0.45)
            legato('violins', m, t, dd, v, 0.2, 0.4)
    for t, dd, m, v, h, _ in DES:
        legato('flutes', m, t, dd, v + 8, -0.35, 0.55)
        legato('violins', m, t, dd, v - 4, 0.3, 0.3)
    for t, dd, m, v, h, _ in HAR:
        s = verse(t)
        if s == 1:
            o.play('violas' if m >= 55 else 'cellos', m, t, dd * 0.98 + 0.04, v - 8, -0.1, 0.5)
        elif s == 2:
            o.play('horns', m, t, dd * 0.98 + 0.04, v - 14, -0.3, 0.3)
            o.play('violas' if m >= 55 else 'cellos', m, t, dd * 0.98 + 0.04, v - 16, -0.1, 0.3)
        elif s >= 3:
            o.play('trombones' if m < 57 else 'horns', m, t, dd * 0.98 + 0.04, v - (10 if s == 4 else 14), 0.1, 0.32)
            o.play('violas' if m >= 55 else 'cellos', m, t, dd * 0.98 + 0.04, v - 14, -0.1, 0.3)
    for t, dd, m, v, h, _ in BASS:
        s = verse(t)
        M.add('pedal', ped.play(m, v - (14 if s == 1 else 10 if s < 4 else 6), dd + 0.04), t - 0.02, 1.0, 0.0)
        o.play('cellos', m + 12, t, dd * 0.98 + 0.04, v - (20 if s < 3 else 10), -0.2, 0.3)
        if s >= 3:
            o.play('basses', m, t, dd * 0.98 + 0.04, v - (16 if s == 3 else 8), 0.2, 0.3)
    for t, dd, m, v, h, _ in CHD:
        s = verse(t)
        M.add('organ', man.play(m, v - (16 if s == 1 else 12 if s == 2 else 12 if s == 3 else 8), dd + 0.04),
              t - 0.02, 1.0, 0.0)
    # the fourth verse: timpani at the lines; the last: bells at every line, fireworks, the last chord
    for k in range(6):
        o.hit('timpani', LINES[(3, k)], 84, pitch=0 if k % 2 == 0 else -5, gain=0.2)
        M.add('bells', bells.play((77, 72, 74, 69, 72, 77)[k], 96), LINES[(4, k)], 0.42, porch)
    o.hit('cymbal swell', LINES[(4, 0)] - 1.4, 94, gain=0.26)
    o.hit('timpani roll', LINES[(4, 0)] - 1.0, 88, pitch=0, gain=0.22)
    for k in (3, 4):
        t0, _ = line_span(4, k)
        for q, pan in enumerate((H.pan_run('Left'), porch, H.pan_run('Right'))):
            o.hit('timpani', t0 + 0.2 * q + 0.6, 104 - 4 * q, pitch=-2 * q, gain=0.26, pan=pan)
            o.hit('triangle', t0 + 0.2 * q + 0.62, 76, gain=0.1, pan=pan)
    o.hit('timpani roll', BAR[LAST] - 0.3, 96, pitch=0, gain=0.3)
    M.add('bells', bells.play(77, 104), BAR[LAST], 0.5, porch)
    M.add('bells', bells.play(65, 92), BAR[LAST] + 0.05, 0.38, -0.3)
    o.hit('crash', BAR[LAST], 92, gain=0.2)
