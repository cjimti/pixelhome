"""I Saw Three Ships: Sandys's nine verses in sea blue and white, three white-sailed ships sailing in from the free end of Right over rolling waves, gold catching the sea at every "on Christmas day in the morning".

The roofline is a sea: waves of blue roll along it from the free end of Right in toward the porch, rising and falling
with the dance's two beats a bar, their crests paler and frothing with white glitter, and white stars twinkling over
them. Each ship is a bright white sail with a gold lantern at its bow and a glittering white wake behind it; the sea
parts round it and it bobs on the beat. In the four bars of the sea in, no ships, only night waves under the stars. In
the first verse the three ships come in from the free end of Right one a bar on "I saw three ships come sailing in", and
sail on along Right; in the second ("what was in those ships all three?") each lights from within in turn on "ships all
three"; in the third ("our Saviour Christ and His Lady") the middle ship carries a warm halo as they sail on up Porch
Right. In the band's verse the sea quickens and froths; in the fourth ("whither sailed those ships?") they turn along
Porch Front in a wind of white streaks racing in from the free end of Right; in the fifth they sail into Bethlehem, the
centre of Porch Front, and anchor there, side by side, on a calm sea. Two bars of swell. In the sixth verse ("all the
bells on earth shall ring") rings of white and blue ring out from the ships on every beat; in the seventh ("all the
angels in heaven shall sing") white angels glide in from both wing ends over a sky thick with stars; in the eighth ("all
the souls on earth shall sing") white lights come up one by one all along the house. A two-bar lift of rising glitter,
and the ninth verse ("then let us all rejoice amain"), a step higher, is the brightest sea, white bursts at the wings and
the porch, the outer ships sailing out to the middles of Left and Right, so the three ships stand on the three runs that
face the street. Every "on Christmas day in the morning" brings gold to the blue sea, from the last word of "in on":
the sails warm towards gold and the lanterns flare, and by turns gold runs out from the porch along the wave crests, a
gold glint races back along the ships' wakes, or sun-glitter comes in over the crests from the free end of Right. The
ninth verse's and the tag's mornings are the biggest, gold on every crest and glinting out from all three ships, the sea
still blue beneath. "On Christmas day, on Christmas day" glints the lanterns. Each verse has its own sea and sky: deep
night blue, then brighter, calmer or rougher, more stars or fewer, longer waves or short.

The music is our arrangement of the tune (three_ships.notes, transcribed to three_ships.musicxml and timed into
three_ships.score.json): a harp rolling in eighths like waves, the bass a jig on spiccato cellos and basses, the tune
passing from flute to oboe, violins, a fiddle-and-flute verse with tambourine, clarinet, horn, violins with tubular
bells, flutes over strings, full strings, and trumpets with the whole band in the ninth verse, every eighth note on the
players' recorded staccato or spiccato. The sea washes in under the opening and the swell. render() and score() read
the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, rank, ring
from pixelhome.ring import Orchestra, excerpt
from pixelhome.audio import SR

CODE = 'CH22'
TITLE = 'I Saw Three Ships'
KIND = 'show'
DESCRIPTION = ("The English carol's nine verses in sea blue and white: three white-sailed ships sail in from the end "
               "of the house over rolling waves to anchor at the porch, and every \"Christmas day in the morning\" "
               "brings gold to the crests and sails.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Arp'))
# sections, by bar as numbered in three_ships.notes
SECTIONS = [('sea', 1), ('v1', 5), ('v2', 13), ('v3', 21), ('band', 29), ('v4', 37), ('v5', 45), ('sea2', 53),
            ('v6', 55), ('v7', 63), ('v8', 71), ('lift', 79), ('v9', 81), ('tag', 89)]
VERSES = [b for n, b in SECTIONS if n[0] == 'v' or n == 'band']
FIRST = dict(SECTIONS)
BEAT = BAR[2] / 2                                           # a dotted crotchet, seconds

BLUE = hexc('#1048ff')
WHITE = hexc('#eef6ff')
SAIL = hexc('#ffffff')
GOLD = hexc('#ffa010')
LAMP = hexc('#ffc040')
WARM = hexc('#fff0d8')

# each section's sea and sky: wave colour, crest colour, wavelength, waves a second, wave height, floor, foam, stars,
# cross (a second train of waves rolling the other way, 0..1), glass (a calm sea's glitter of reflections)
SEAS = {
    'sea': ('#0c28e0', '#2b50f0', 230, 0.30, 0.30, 0.07, 0.02, 0.10, 0.0, 0.0),
    'v1': ('#1036ff', '#3563ff', 200, 0.42, 0.35, 0.08, 0.05, 0.08, 0.0, 0.0),
    'v2': ('#0a50ff', '#3d80ff', 170, 0.40, 0.35, 0.08, 0.05, 0.04, 0.8, 0.0),
    'v3': ('#2a3cff', '#657aff', 300, 0.20, 0.26, 0.10, 0.02, 0.06, 0.0, 0.10),
    'band': ('#0a64ff', '#5da0ff', 110, 0.90, 0.36, 0.08, 0.20, 0.02, 0.3, 0.0),
    'v4': ('#0658ff', '#67a0ff', 260, 1.10, 0.38, 0.07, 0.10, 0.00, 0.0, 0.0),
    'v5': ('#1238f0', '#3e64f8', 340, 0.18, 0.24, 0.10, 0.02, 0.07, 0.0, 0.12),
    'sea2': ('#0a44ff', '#4276ff', 420, 0.35, 0.40, 0.07, 0.06, 0.03, 0.0, 0.0),
    'v6': ('#1450ff', '#5288ff', 190, 0.50, 0.34, 0.08, 0.06, 0.03, 0.5, 0.0),
    'v7': ('#1a28e8', '#4b5af4', 260, 0.30, 0.26, 0.08, 0.03, 0.24, 0.0, 0.04),
    'v8': ('#0c48ff', '#467eff', 220, 0.40, 0.33, 0.08, 0.04, 0.05, 0.0, 0.0),
    'lift': ('#0a5aff', '#5191ff', 170, 0.60, 0.36, 0.08, 0.08, 0.04, 0.0, 0.0),
    'v9': ('#0070ff', '#6aafff', 150, 0.80, 0.40, 0.09, 0.16, 0.04, 0.4, 0.0),
    'tag': ('#0060ff', '#62a2ff', 220, 0.45, 0.36, 0.09, 0.08, 0.05, 0.0, 0.05),
}


def section(t):
    b = bar_of(t)
    name = SECTIONS[0][0]
    for n, b0 in SECTIONS:
        if b >= b0:
            name = n
    return name


def barpos(t):
    """Fractional bar number at t."""
    b = bar_of(t)
    nxt = BAR.get(b + 1, END)
    return b + np.clip((t - BAR[b]) / max(nxt - BAR[b], 1e-6), 0, 1)


def verse_notes():
    """The tune's notes by verse (by the bar a verse starts): (start bar, [(t, d, bar in verse 1..8, note in bar)])."""
    out = {}
    for n in MEL:
        b = bar_of(n[0] + 1e-4)
        v0 = max([v for v in VERSES + [FIRST['tag']] if v <= b] or [0])
        if not v0:
            continue
        out.setdefault(v0, []).append(n)
    res = {}
    for v0, notes in out.items():
        rows = []
        for n in notes:
            b = bar_of(n[0] + 1e-4)
            k = sum(1 for m in notes if bar_of(m[0] + 1e-4) == b and m[0] < n[0] - 1e-4)
            rows.append((n[0], n[1], b - v0 + 1 + (4 if v0 == FIRST['tag'] else 0), k))
        res[v0] = rows
    return res


VN = verse_notes()


def mornings():
    """(t0, t1) of every "on Christmas day in the morning": from the last note of bar 6 to the end of bar 8."""
    out = []
    for v0, rows in VN.items():
        on = [r for r in rows if r[2] == 6]
        last = [r for r in rows if r[2] == 8]
        if on and last:
            end = last[1] if len(last) > 1 else last[0]          # through "-ing", not the next verse's upbeat
            out.append((on[-1][0], end[0] + end[1]))
    return sorted(out)


def christmas_days():
    """(t0, t1) of every "on Christmas day, on Christmas day": bar 3 to the end of bar 4's dotted note."""
    out = []
    for v0, rows in VN.items():
        r3 = [r for r in rows if r[2] == 3]
        r4 = [r for r in rows if r[2] == 4]
        if r3 and r4:
            out.append((r3[0][0], r4[-1][0]))
    return sorted(out)


MORNINGS = mornings()
DAYS = christmas_days()
# each morning's gold, in order (verses 1-3, the band's verse, 4-5, 6-8, 9, the tag): gold along the crests out from
# the porch, a glint racing along the ships' wakes, sun-glitter coming in from the free end of Right; the ninth verse's
# and the tag's the biggest
MORNING_KIND = ['crests', 'wakes', 'sunrise', 'crests', 'wakes', 'sunrise', 'wakes', 'crests', 'sunrise', 'big', 'big']


def fleet(H, t):
    """Where the three ships are (path distances) and how visible each is (0..1)."""
    x = barpos(t)
    L, P = H.L, H.porch
    # the lead ship's distance in from the free end of Right, sailing in to anchor a ship-length short of the porch
    lead = np.interp(x, [5, 13, 21, 29, 37, 45, 50.5], [0, 300, 520, 720, 880, 1000, L - (P - 55)])
    gaps = (0.0, 55.0, 110.0)
    pos = [L - max(0.0, lead - g) for g in gaps]
    vis = [smoothstep(5 + k, 5.4 + k, x) for k in range(3)]
    if x >= 81:                                         # rejoice: the outer ships sail out to the middles of Left and Right
        u = smoothstep(81, 88.5, x)
        pos = [(P - 55) * (1 - u) + H.mid('Left') * u, P, (P + 55) * (1 - u) + H.mid('Right') * u]
    return pos, vis


# The balls are three ships' lanterns on the sea: blue swell rolling up them with froth on it, a white sail and gold lamp on
# each, bells on "all the bells on earth", and gold sunrise every "Christmas day in the morning".
BALL_GLOW = [BLUE, SAIL * 0.6]
_sea = lambda lv=0.7: balls.spin([BLUE, BLUE * 0.35, WHITE * 0.7, BLUE], balls.beats(BAR, 1, 2), 4, 1.6, soft=0.8, lv=lv, accent=0.2)
BALLS = [(0, _sea(0.6), balls.glitter(WHITE, 0.03))]
for _k, (_n, _b) in enumerate(SECTIONS):
    if _n == 'sea':
        continue
    _look = {'v1': (balls.toll('Mel', [SAIL, LAMP], 0.5, turn=True), _sea()), 'v2': (balls.ember([LAMP], 1.0, 'Mel', cups=0.7), _sea(0.55)),
             'v3': (balls.toll('Mel', [WARM, LAMP], 0.6, who='p'), _sea()), 'band': (_sea(0.95), balls.shower('Mel', WHITE, 0.4)),
             'v4': (balls.orbit([SAIL], 1.3, 2, 0.4), _sea(0.6)), 'v5': (balls.candle([GOLD, LAMP], 0.85, 'Mel'), balls.glow([BLUE], 0.55)),
             'v6': (balls.toll(balls.beats(BAR, 55, 2), [SAIL, BLUE, GOLD], 0.9), balls.shower('Mel', WHITE, 0.2)),
             }.get(_n, (balls.climb('Mel', [BLUE, WHITE, GOLD], fill=0.5), balls.shower('Mel', WHITE, 0.25 + 0.03 * _k)) if _k % 2
                   else (_sea(0.9), balls.burst('Mel', [SAIL, GOLD], 0.4, turn=True), balls.shower('Mel', GOLD, 0.3)))
    BALLS += [(BAR[_b], *_look)]
for _k, (_a, _z) in enumerate(MORNINGS):
    _next = max((q for q in BALLS if q[0] <= _a), key=lambda q: q[0])
    BALLS += [(_a, balls.rise([GOLD, LAMP, SAIL], SAIL, 0.9, over=_z - _a), _sea(0.5), balls.shower('Mel', GOLD, 0.35))]
    if not any(_z - 0.7 < q[0] < _z + 0.7 for q in BALLS) and _z < D - 3:
        BALLS += [(_z, *_next[1:])]


def render(G, seed=22):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d = H.m, H.d
    pi = G.pi
    house = 1 - m['Side']
    stars = Twinkle(G.N, seed, rate=0.5)
    tw = Twinkle(G.N, seed + 1, rate=1.3)
    foam = Glitter(G.N, seed + 2, rate=9.0)
    gl = Glitter(G.N, seed + 3, rate=12.0)
    sunglt = Glitter(G.N, seed + 5, rate=10.0)
    order = rank(G.N, seed + 4)
    ph = 0.0
    names = [n for n, _ in SECTIONS]
    starts = np.array([BAR[b] for _, b in SECTIONS])
    params = np.array([[*hexc(SEAS[n][0]), *hexc(SEAS[n][1]), *SEAS[n][2:]] for n in names])
    shells = []
    for b0 in (FIRST['v9'], FIRST['v9'] + 4):           # white bursts at the wings and the porch in the ninth verse
        t0 = BAR[b0]
        for start, at in ((H.a['Left'], H.mid('Left')), (H.a['Porch Left'], H.porch), (H.L, H.mid('Right'))):
            shells.append(Firework(t0 - 0.4, start, at, rise=0.4, reach=260, speed=520, life=2.0))
    v2_lamps = [r for r in VN.get(FIRST['v2'], []) if r[2] == 2]
    v6_beats = [BAR[b] + k * BEAT for b in range(FIRST['v6'], FIRST['v7']) for k in (0, 1)]
    angels = [BAR[b] for b in range(FIRST['v7'], FIRST['v8'])]
    winds = [BAR[b] + k * BEAT for b in range(FIRST['v4'], FIRST['v5']) for k in (0, 1)]
    for f in range(F):
        t = t_all[f]
        name = section(t)
        x = barpos(t)
        # this section's sea, blended over a second at each change
        i = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        u = smoothstep(starts[i] - 0.6, starts[i] + 0.6, t) if i > 0 else 1.0
        pr = params[i] * u + params[max(i - 1, 0)] * (1 - u)
        wave_c, crest_c = pr[0:3], pr[3:6]
        lam, speed, amp, floor, froth, star, cross, glass = pr[6:]
        ph += speed * DT
        rock = 1 + 0.15 * np.sin(2 * np.pi * (t / BEAT))           # the dance's two beats a bar
        h = 0.5 + 0.5 * np.sin(2 * np.pi * (d / lam + ph))
        h2 = 0.5 + 0.5 * np.sin(2 * np.pi * (d / (lam * 0.37) + 1.7 * ph + 0.3))
        h3 = 0.5 + 0.5 * np.sin(2 * np.pi * (d / (lam * 0.8) - 0.8 * ph))     # the other way
        hh = np.clip((1 - cross) * (0.75 * h + 0.25 * h2) + cross * (0.5 * h + 0.5 * h3), 0, 1)
        group = 0.8 + 0.2 * np.sin(2 * np.pi * (d / 900.0 + 0.06 * t))       # waves come in sets
        lv = floor + amp * rock * group * hh ** 1.6             # troughs about 0.08, crests 0.35..0.5
        tex = 0.8 + 0.2 * tw(t, 0.8)
        span = house + 0.4 * m['Side']
        # gold mornings: accents on a blue sea, a different one each time (MORNING_KIND), the last verse's the biggest
        sun = np.zeros(G.N)                                 # how far the morning has reached each pixel, 0..1
        crestgold = np.zeros(G.N)                           # gold along the wave crests
        sunglit = np.zeros(G.N)                             # density of gold sun-glitter
        morn, mkind, mage = 0.0, None, 0.0
        for q, (t0, t1) in enumerate(MORNINGS):
            if t0 - 0.1 <= t <= t1 + 1.0:
                e = smoothstep(t0 - 0.1, t0 + 0.3, t) * (1 - smoothstep(t1, t1 + 0.9, t))
                kind = MORNING_KIND[q]
                a = t - t0
                if kind in ('crests', 'big'):               # gold running out from the porch along the crests
                    front = smoothstep(450 * a + 50, 450 * a - 50, np.abs(d - H.porch))
                elif kind == 'sunrise':                     # sun-glitter coming in from the free end of Right
                    front = smoothstep(500 * a + 60, 500 * a - 60, H.L - d)
                else:                                       # 'wakes': only round the ships and along their wakes
                    front = np.zeros(G.N)
                thr = 0.55 if kind == 'big' else 0.7
                sun = np.maximum(sun, e * front)
                if kind in ('crests', 'big'):
                    crestgold = np.maximum(crestgold, e * front * smoothstep(thr, thr + 0.15, hh))
                sunglit = np.maximum(sunglit, e * front * (0.5 if kind == 'big' else 0.45) * hh ** 3)
                if e > morn:
                    morn, mkind, mage = e, kind, a
        mix = hh[:, None] ** 3
        sea_col = wave_c[None, :] * (1 - mix) + crest_c[None, :] * mix
        sea_col = sea_col * (1 - crestgold[:, None]) + GOLD[None, :] * crestgold[:, None]
        # the ships
        pos, vis = fleet(H, t)
        clear = np.ones(G.N)
        ships = np.zeros(G.N)
        lamps = np.zeros(G.N)
        wake = np.zeros(G.N)
        bob = 0.85 + 0.15 * np.sin(2 * np.pi * t / BEAT)
        moving = (5 <= x < 51) or (81 <= x < 89)
        for k in range(3):
            if vis[k] <= 0:
                continue
            s = pos[k] + 4.0 * np.sin(2 * np.pi * t / BEAT + k)
            way = -1 if x < 81 or k == 0 else (1 if k == 2 else 0)
            sail = np.exp(-((d - s) / 13.0) ** 4)
            ships += vis[k] * sail * bob
            clear *= 1 - vis[k] * np.exp(-((d - s) / 30.0) ** 2)
            bow = s + way * 17 if way else s
            lamps += vis[k] * np.exp(-((d - bow) / 3.5) ** 2)
            if moving and way:
                _, tail = comet(d, s - way * 14, 90.0, way, 4.0)
                wake += vis[k] * tail
        lv = np.maximum(lv, 0.5 * crestgold)                    # gold crests catch the sun
        lv = lv * (0.35 + 0.65 * clear)
        fr = perc_col(sea_col, lv * tex * span)
        dens = froth * hh ** 6 * span + 0.5 * wake + glass * span
        # stars over the sea
        fr += light(WHITE, 0.32 * stars(t, star) * span * (1 - sun))
        # a morning's gold glint racing back along each ship's wake (out both ways from a ship at anchor)
        if mkind in ('wakes', 'big') and morn > 0:
            for k in range(3):
                if vis[k] <= 0:
                    continue
                ways = [1, -1] if not moving or mkind == 'big' else [1 if x < 81 else -1]
                for w_ in ways:
                    hd = pos[k] + w_ * (25 + 520 * mage)
                    core, tail = comet(d, hd, 140.0, w_, 6.0)
                    fr += light(GOLD, 0.75 * morn * vis[k] * (core + 0.5 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5))) * span)
                    sunglit = np.maximum(sunglit, 0.5 * morn * tail * span)
        # what the verses add
        if name == 'v2':                                       # each ship lit from within on "ships all three"
            for k, r in enumerate(v2_lamps[:3]):
                e = np.exp(-max(t - r[0], 0) / 1.5) * (t >= r[0])
                ships += 0.6 * e * np.exp(-((d - pos[k]) / 22.0) ** 2)
                lamps += 0.8 * e * np.exp(-((d - pos[k]) / 10.0) ** 2)
        if name == 'v3':                                       # a warm halo round the middle ship
            r = 26 + 8 * np.sin(2 * np.pi * t / (2 * BEAT))
            fr += light(WARM, 0.6 * vis[1] * ring(d, pos[1], r, 5.0) * (0.6 + 0.4 * tw(t, 0.9)))
        if name == 'v4':                                       # a wind of white streaks racing in from the free end
            for t0 in winds:
                a = t - t0
                if 0 <= a < 2.2:
                    core, tail = comet(d, H.L - 900 * a, 180.0, -1, 7.0)
                    fr += light(WHITE, (1.0 * core + 0.55 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5))) * house)
                    dens += 0.5 * tail * house
        if name == 'v5':                                       # the harbour: warm windows twinkling over the porch
            u5 = smoothstep(BAR[FIRST['v5'] + 4], BAR[FIRST['v5'] + 6], t)
            fr += light(WARM, 0.45 * u5 * stars(t + 3.3, 0.35) * m['Porch Front'] * (np.abs(d - H.porch) > 90))
        if name == 'v6' or (name == 'v7' and x < FIRST['v7'] + 0.5):       # bells ringing out from the ships
            for q, t0 in enumerate(v6_beats):
                a = t - t0
                if 0 <= a < 2.0:
                    rr = sum(ring(d, pos[k], 300 * a, 10 + 12 * a) for k in range(3)) * np.exp(-a / 0.8)
                    fr += light(WHITE if q % 2 == 0 else BLUE, 1.0 * np.clip(rr, 0, 1) * span)
                    dens += 0.4 * rr
        if name == 'v7':                                       # angels gliding in from both wing ends
            for t0 in angels:
                a = t - t0
                if 0 <= a < 2.4:
                    p = smoothstep(0, 2.4, a)
                    fade = 1 - smoothstep(1.8, 2.4, a)
                    for hd, w in ((H.a['Left'] + p * (H.porch - 120 - H.a['Left']), 1),
                                  (H.L - p * (H.L - H.porch - 120), -1)):
                        core, tail = comet(d, hd, 170.0, w, 8.0)
                        fr += light(WHITE, (1.0 * core + 0.6 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5))) * fade * house)
                        dens += 0.5 * tail * fade * house
        if name == 'v8':                                       # souls: white lights coming up one by one
            u8 = smoothstep(BAR[FIRST['v8']], BAR[FIRST['v8'] + 7], t)
            up = np.clip((u8 * 0.5 - order) / 0.02 + 1, 0, 1) * (order < 0.5)
            fr += light(WHITE, 0.55 * up * (0.5 + 0.5 * tw(t + 1.7, 0.9)) * span)
        if name == 'lift':                                     # glitter rising over the whole house
            ul = (t - BAR[FIRST['lift']]) / (BAR[FIRST['v9']] - BAR[FIRST['lift']])
            dens += 0.4 * np.clip(ul, 0, 1) * (house + m['Side'])
        for sh in shells:
            shell, rg, emb = sh(d, t)
            if shell.any() or rg.any():
                fr += light(WHITE, 1.0 * shell) + light(WHITE, 1.4 * rg) + light(BLUE, 0.5 * rg)
            dens += 2.2 * emb
        # "on Christmas day, on Christmas day": the lanterns glint gold
        glint = 0.0
        for t0, t1 in DAYS:
            if t0 <= t <= t1 + 0.6:
                glint = max(glint, 0.5 * (1 - smoothstep(t1, t1 + 0.6, t)))
        ships = ships * (0.72 + 0.28 * tw(t + 9.1, 0.9))          # canvas catching the light, pixel by pixel
        flare = 0.45 * morn                                 # the sails warm towards gold at every morning
        sail_col = SAIL * (1 - flare) + LAMP * flare
        fr = fr * (1 - np.clip(ships, 0, 1))[:, None] + light(sail_col, 0.95 * np.clip(ships, 0, 1))
        fr += light(LAMP, np.clip((0.4 + glint + 0.45 * morn) * lamps, 0, 1.0))
        g = gl(t, np.clip(dens, 0, 0.8))
        fr += light(WHITE, 0.85 * g)
        fr += light(GOLD, 0.95 * sunglt(t, np.clip(sunglit, 0, 0.6)))
        if t < 0.8:
            fr *= smoothstep(0, 0.8, t)
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def perc_col(cols, level):
    """light() for a colour per pixel: (N,3) colours at per-pixel perceptual levels."""
    return light(np.ones(3), level) * cols


def score(M, G):
    """A harp rolling eighths like waves under every verse, the bass a jig on spiccato cellos and basses (tuba in the
    ninth verse), held chords on soft clarinets or strings. The tune: flute (first verse), oboe with clarinet (second),
    violins with violas (third), violins and flute with tambourine for the band's verse, clarinet (fourth), horn (fifth),
    violins with tubular bells on every downbeat (sixth, the bells), flutes over strings (seventh, the angels), full
    strings with horns (eighth), trumpets and violins with the whole band, timpani and tubular bells (ninth and the tag).
    Every eighth note is played from the players' recorded staccato or spiccato and every longer note held for its
    length. A triangle marks each gold "morning"; the sea washes in under the opening and the swell."""
    H = House(G)
    o = Orchestra(M, level=2.2, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.28, 'bells')
    tamb = M.hits('Percussion/Tamb1-Hit*.wav')
    o.bus('kit', 0.4, 'kit')
    porch, right = H.pan_run('Porch Front'), H.pan_run('Right')

    def blow(sec, mm, t, dd, v, pan, gain, short=0.4):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(sec, mm, t, 0.1, v, pan, gain)
        else:
            o.play(sec, mm, t, dd * 0.95, v, pan, gain)

    def sec(t):
        return section(t + 1e-4)

    TUNE = {'v1': [('flutes', 0, 0.55, 0)], 'v2': [('oboes', 0, 0.5, 0)], 'v3': [('violins', 0, 0.5, 0)],
            'band': [('violins', 0, 0.45, 0), ('flutes', 0, 0.35, -4)], 'v4': [('clarinets', 0, 0.55, 0)],
            'v5': [('horns', 0, 0.55, 2)], 'v6': [('violins', 0, 0.5, 0)],
            'v7': [('flutes', 0, 0.5, 0), ('violins', 0, 0.25, -10)], 'v8': [('violins', 0, 0.5, 2)],
            'v9': [('trumpets', 0, 0.5, 2), ('violins', 0, 0.42, 0)], 'tag': [('trumpets', 0, 0.5, 2), ('violins', 0, 0.42, 0)],
            'sea': [('flutes', 0, 0.5, 0)], 'sea2': [('violins', 0, 0.5, 0)], 'lift': [('trumpets', 0, 0.5, 0)]}
    SECOND = {'v2': [('clarinets', 0.4)], 'v3': [('violas', 0.4)], 'band': [('violas', 0.3)],
              'v4': [('bassoons', 0.35)], 'v5': [('violas', 0.35)], 'v6': [('violas', 0.35)], 'v7': [('violins', 0.3)],
              'v8': [('violas', 0.4), ('horns', 0.3)], 'v9': [('horns', 0.45)], 'tag': [('horns', 0.45)],
              'sea': [('clarinets', 0.3)], 'sea2': [('violas', 0.3)], 'lift': [('horns', 0.4)]}
    for t, dd, mm, v, h, _ in MEL:
        for s, tr, g, dv in TUNE[sec(t + 0.25)]:          # an upbeat goes to the players of the verse it begins
            blow(s, mm + tr, t, dd, v + dv, porch if s == 'trumpets' else 0.2, g)
    for t, dd, mm, v, h, _ in HAR:
        for s, g in SECOND.get(sec(t + 0.25), []):
            blow(s, mm, t, dd, v - 8, -0.2, g)
    for t, dd, mm, v, h, _ in BASS:
        s = sec(t)
        if dd > 1.0:                                        # the last note, held
            o.play('cellos', mm + 12, t, dd, v - 8, -0.2, 0.4)
            o.play('basses', mm, t, dd, v - 10, 0.2, 0.35)
            o.play('tuba', mm, t, dd, v - 10, 0.0, 0.35)
            continue
        o.play('cellos', mm + 12 if mm < 43 else mm, t, 0.1, v - 4, -0.2, 0.45)
        o.play('basses', mm, t, 0.1, v - 8, 0.2, 0.35)
        if s in ('v9', 'tag', 'lift'):
            o.play('tuba', mm, t, 0.1, v - 6, 0.0, 0.35)
    for t, dd, mm, v, h, _ in CHD:
        s = sec(t)
        if s in ('v8', 'v9', 'tag', 'lift'):
            o.play('violas', mm, t, dd * 0.97, v - 18, -0.15, 0.25)
            o.play('horns', mm, t, dd * 0.97, v - 20, -0.3, 0.2)
        elif s in ('v3', 'v5', 'v6', 'v7'):
            o.play('violas', mm, t, dd * 0.97, v - 20, -0.15, 0.22)
        else:
            o.play('clarinets', mm, t, dd * 0.97, v - 22, -0.2, 0.2)
    for t, dd, mm, v, h, _ in ARP:
        s = sec(t)
        o.play('harp', mm, t, max(dd, 0.3), v - (4 if s in ('v9', 'tag', 'band') else 10), 0.4, 0.5)
        if s == 'v7':                                       # the angels: the harp doubled an octave up
            o.play('harp', mm + 12, t, 0.3, v - 18, -0.4, 0.3)
    # tambourine through the band's verse and the ninth; bells on the sixth verse's downbeats and the ninth's
    for b in range(FIRST['band'], FIRST['v4']):
        for k in range(2):
            M.add('kit', tamb.play(96 if k == 0 else 78), BAR[b] + k * BEAT, 0.45, 0.3)
    for b in range(FIRST['v9'], FIRST['tag'] + 4):
        for k in range(2):
            M.add('kit', tamb.play(100 if k == 0 else 80), BAR[b] + k * BEAT, 0.42, 0.3)
    notes_at = {round(n[0], 3): n[2] for n in MEL}
    for b in range(FIRST['v6'], FIRST['v7']):
        mm = notes_at.get(round(BAR[b], 3), 67)
        M.add('bells', bells.play(mm - 12 if mm > 72 else mm, 92), BAR[b], 0.42, porch)
    o.hit('timpani roll', BAR[FIRST['lift']], 96, pitch=2, gain=0.3)
    o.hit('cymbal swell', BAR[FIRST['v9']] - 0.9, 100, gain=0.3)
    o.hit('crash', BAR[FIRST['v9']], 104, gain=0.3)
    for b in range(FIRST['v9'], FIRST['tag'], 2):
        o.hit('timpani', BAR[b], 108, pitch=2 if b % 4 == 1 else -3, gain=0.28)
    # a triangle at every gold morning; bells with it in the ninth verse and the tag
    for t0, t1 in MORNINGS:
        o.hit('triangle', t0, 90, gain=0.22, pan=porch)
        if t0 >= BAR[FIRST['v9']]:
            M.add('bells', bells.play(69, 96), t0, 0.4, porch)
    o.hit('crash', BAR[FIRST['tag'] + 3], 108, gain=0.3)
    # the sea washing in under the opening, the band's verse and the swell
    for b0, b1, lvl in ((1, 5, 1.0), (53, 55, 1.0), (5, 7, 0.6)):
        for b in range(b0, b1):
            for k in range(2):
                t0 = BAR[b] + k * BEAT
                n = int(1.3 * SR)
                tt = np.arange(n) / SR
                env = np.sin(np.pi * np.clip(tt / 1.3, 0, 1)) ** 2
                sig = o._noise(0, 250, 3200, int(t0 * 100) + 3, n=n) * env
                o._sfx(sig, t0 - 0.3, 0.16 * lvl, right * (1 - 0.6 * k))
    o.effects([(0, -2.0), (BAR[7], -6.0), (BAR[52], -6.0), (BAR[53], -2.0), (BAR[55], -6.0)])
