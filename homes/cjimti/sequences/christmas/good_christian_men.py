"""Good Christian Men, Rejoice: In dulci jubilo in three verses of bouncing bells, chases and rings in red and green, each verse's hammered words a burst.

Red and green bulbs twinkle along the house all through, red and green by turns, and every effect keeps the two
colours on their own pixels. Four bars of bells ring in the song: every stroke is struck in the middle of Porch Front
and sends a ring of red or green out over the house.

In the first verse two bells bounce along the house, mirrored either side of the porch, a hop a note: in from the wing
ends to the porch on one line, back out on the next, red on the left and green on the right, then swapped. Each lands
with a flash and a spray of glitter, and the bulbs of its colour it has passed stay lit, twinkling, as they fade. The
second verse is a theatre chase of red and green bulbs that steps on every note, along the house and back, then out
from the porch and in to it, and a comet leaves the porch both ways on every long note. The third verse, a step higher,
is the fullest: rings of light leave the porch on every note of one line, and on the next pairs of comets run in from
the two wing ends to meet there, under falling snow.

Each verse hammers two long words, and each gets its own burst. "News! News!": the left wing and Porch Left burst red,
then the right wing and Porch Right burst green. "Joy! Joy!": red fireworks climb from the two wing ends and burst
over Left and Right, then green ones climb the porch runs and burst over the porch. "Peace! Peace!": a red wave goes out
from the porch over the whole house, leaving its red bulbs lit, then a green one. The refrain, "Christ is born to-day!",
is candy stripes jumping along the house a note at a time in the first verse, rings in the second, and both in the
third with Side joining in; every long "day!" sends comets out from the porch. The bells peal down into the third verse
as comets come in from the free end of Right and the end of Left, and on the tag's last note the whole house fills
with twinkling red and green stripes.

The music is our arrangement of the tune as Stainer printed it in 1871 (good_christian_men.notes, transcribed to
good_christian_men.musicxml and timed into good_christian_men.score.json): tubular bells and glockenspiel in the
peals, pizzicato basses and spiccato strings on the lilt, the tune on flute and clarinet, then violins and oboe, then
trumpets and violins with the brass; every short note from the instruments' recorded staccato. Bells and timpani
strike the hammered words. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring

CODE = 'CH25'
TITLE = 'Good Christian Men, Rejoice'
KIND = 'show'
DESCRIPTION = ("In dulci jubilo in three verses of bouncing bells, chases and rings in red and green, with a burst "
               "for every News! News!, Joy! Joy! and Peace! Peace!")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD, BEL = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Bel'))
VERSES = (5, 22, 40)
LIFT, TAG, LAST = 39, 57, 58
# the phrases of a verse, by bar (from 0)
PHRASE = ['l1', 'l1', 'l2', 'l2', 'l3', 'l3', 'news', 'l4', 'l4', 'l5', 'l5', 'l6', 'l6', 'r1', 'r1', 'r2', 'r2']
LINES = ['l1', 'l2', 'l3', 'l4', 'l5', 'l6']

NIGHT = hexc('#032a0c')
RED = hexc('#ff1428')
GREEN = hexc('#00d040')
WHITE = hexc('#fff6e8')


def where(t):
    """(verse 0..2, bar within it), or ('in'|'lift'|'tag', bar within it)."""
    b = bar_of(t)
    if b < VERSES[0]:
        return 'in', b - 1
    if b == LIFT:
        return 'lift', 0
    if b >= TAG:
        return 'tag', b - TAG
    v = max(i for i, v0 in enumerate(VERSES) if b >= v0)
    return v, b - VERSES[v]


def tune():
    """Every note of the tune with its verse and phrase: an upbeat belongs to the phrase it leads into."""
    groups = {}
    for n in MEL:
        v, r = where(n[0] + 0.32)
        key = (v, PHRASE[r]) if isinstance(v, int) else (v, '')
        groups.setdefault(key, []).append(n)
    out = []
    for (v, ph), ns in groups.items():
        for i, n in enumerate(ns):
            out.append(dict(t=n[0], d=n[1], m=n[2], v=v, ph=ph, i=i, n=len(ns), ts=[x[0] for x in ns] + [
                ns[-1][0] + ns[-1][1]]))
    return sorted(out, key=lambda e: e['t'])


EVENTS = tune()


def bursts():
    """The two long hammered words of each verse: [(verse, 0|1, t)]."""
    return [(e['v'], e['i'], e['t']) for e in EVENTS if e['ph'] == 'news']


# The bells bounce from ball to ball. "News! News!" and "Joy! Joy!" burst out of all three, and the stripes turn as the house
# chases.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.toll('Bel', [RED, GREEN], 0.8), balls.stars([RED, GREEN], 0.35, 0.5))]
for _k, _v in enumerate(VERSES):
    _look = [(balls.toll('Mel', [RED, GREEN], 0.6, turn=True), balls.stars([RED, GREEN], 0.4, 0.55)), (balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8, 0.5),),
             (balls.ripple('Mel', [RED, GREEN]), balls.snow(WHITE, 0.14))][_k]
    BALLS += [(BAR[_v] - 0.3, *_look, balls.shower('Mel', WHITE, 0.2)),
              (BAR[_v + 2] - 0.3, balls.halves('Mel', RED, GREEN), balls.shower('Mel', WHITE, 0.2)),
              (BAR[_v + 4] - 0.3, *_look, balls.shower('Mel', WHITE, 0.25))]
    for _p, _m in (('news', balls.burst('Mel', [RED, GREEN], 0.8)), ('l4', balls.climb('Mel', [GREEN, WHITE, RED], fill=0.5)),
                   ('l6', balls.rows('Mel', [RED, WHITE, GREEN, WHITE])), ('r1', balls.burst('Mel', [GREEN, RED, WHITE], 0.6, turn=True))):
        _at = [e['t'] for e in EVENTS if e['v'] == _k and e['ph'] == _p]
        if _at:
            BALLS += [(min(_at) - 0.02, _m, balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', WHITE, 0.45 if _p in ('news', 'r1') else 0.2),
                       *([balls.trio('together')] if _p == 'news' else []))]
BALLS += [(BAR[LIFT], balls.rise([RED, WHITE, GREEN], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[TAG], balls.toll(balls.beats(BAR, TAG, 2), [RED, GREEN], 0.8), balls.glitter(WHITE, 0.10)),
          (BAR[LAST], balls.burst([BAR[LAST]], [WHITE], 1.2), balls.gather([RED, GREEN], 0.85, 1.0), balls.glitter(WHITE, 0.14))]


def render(G, seed=25):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L = H.m, H.d, H.j, H.L
    N = G.N
    pi = G.pi
    house = (j >= 0).astype(float)
    side = m['Side']
    left = (d < H.porch).astype(float)
    right = 1 - left
    red_bulb = (pi % 4 == 0).astype(float)
    green_bulb = (pi % 4 == 2).astype(float)
    red_pair = (pi % 4 < 2).astype(float)                # trails: two pixels in four, never sharing
    green_pair = 1 - red_pair
    from_porch = np.abs(d - H.porch)
    bed = Twinkle(N, seed, rate=0.8)
    tw = Twinkle(N, seed + 1, rate=1.6)
    gl = Glitter(N, seed + 2, rate=11.0)
    snow = Glitter(N, seed + 3, rate=5.0)
    order = rank(N, seed + 4)
    # the chase's bulbs: one every 22 units along the path, each a soft spot; and their order out from the porch
    bk, bshape = H.bulbs(22.0, 10.0)
    kp = int(round(H.porch / 22.0))
    bk_out = np.abs(bk - kp)
    a_left = H.a['Left']
    starts = np.array([e['t'] for e in EVENTS])
    # verse 1's trails, decaying
    trail_r = np.zeros(N)
    trail_g = np.zeros(N)
    # "Joy! Joy!": fireworks; red over the wings, then green up the porch runs over the porch
    shells = []
    for v, i, t0 in bursts():
        if v != 1:
            continue
        if i == 0:
            shells.append((Firework(t0 - 0.45, a_left, H.mid('Left'), rise=0.45, reach=260, speed=520, life=1.8), RED))
            shells.append((Firework(t0 - 0.45, L, H.mid('Right'), rise=0.45, reach=260, speed=520, life=1.8), RED))
        else:
            shells.append((Firework(t0 - 0.4, H.a['Porch Left'], H.porch - 0.5 * H.porch_half, rise=0.4, reach=420,
                                    speed=560, life=2.0), GREEN))
            shells.append((Firework(t0 - 0.4, H.b['Porch Right'], H.porch + 0.5 * H.porch_half, rise=0.4, reach=420,
                                    speed=560, life=2.0), GREEN))
    burst = bursts()
    bel_t = np.array([n[0] for n in BEL])
    lift_bel = [n[0] for n in BEL if where(n[0])[0] == 'lift']
    tag_last = MEL[-1][0]

    def hop(e, t, inward):
        """Where verse 1's bell is (0 at the wing ends .. 1 at the porch), hopping a note at a time; and how far
        through a hop it is (0 landed .. 1 in the air)."""
        n, i, ts = e['n'], e['i'], e['ts']
        ys = [0.06 + 0.88 * k / max(n - 1, 1) for k in range(n)]
        if not inward:
            ys = ys[::-1]
        y0 = ys[i]
        y1 = ys[i + 1] if i + 1 < n else y0
        span = ts[i + 1] - ts[i]
        u = np.clip(((t - ts[i]) / max(span, 1e-3) - 0.45) / 0.55, 0, 1)
        return y0 + (y1 - y0) * u * u * (3 - 2 * u), float(np.sin(np.pi * u))

    for f in range(F):
        t = t_all[f]
        v, r = where(t)
        vi = v if isinstance(v, int) else (-1 if v == 'in' else (1.5 if v == 'lift' else 3))
        fade_in = smoothstep(0, 1.0, t)
        # the bed: red and green bulbs twinkling, fuller each verse
        bedlv = (0.26, 0.28, 0.3, 0.3)[min(int(max(vi, 0)), 3)]
        swell = 0.6 + 0.4 * np.sin(2 * np.pi * (from_porch / 700.0 - t / 5.0))     # rolling out from the porch
        fr = light(NIGHT, 0.1 * (house + 0.6 * side) * fade_in)
        fr += light(RED, bedlv * swell * (0.35 + 0.65 * bed(t, 0.5)) * red_bulb * (house + 0.7 * side) * fade_in)
        fr += light(GREEN, bedlv * swell * (0.35 + 0.65 * bed(t + 5.1, 0.5)) * green_bulb * (house + 0.7 * side)
                    * fade_in)
        keep = np.exp(-DT / (1.4 if vi == 1 else 2.2))
        trail_r *= keep
        trail_g *= keep
        rg = np.zeros(N)                                   # red/green glitter density
        wh = np.zeros(N)                                   # snow
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        lo = int(np.searchsorted(starts, t - 2.5, side='left'))
        cur = EVENTS[k] if k >= 0 else None

        # ---- the intro: bells struck in the middle of Porch Front, a ring out on every stroke ----
        if v == 'in' or (cur is None):
            kb = int(np.searchsorted(bel_t, t + 1e-6, side='right')) - 1
            for q in range(max(kb - 4, 0), kb + 1):
                if q < 0 or where(bel_t[q])[0] != 'in':
                    continue
                a = t - bel_t[q]
                col = RED if q % 2 == 0 else GREEN
                fr += light(col, 1.2 * ring(d, H.porch, 260 * a, 18) * np.exp(-a / 1.2))
                bulbs = red_pair if col is RED else green_pair
                fr += light(col, 0.9 * np.exp(-a / 0.5) * np.exp(-(from_porch / 90.0) ** 2) * bulbs)
                rg += 0.8 * np.exp(-a / 0.5) * np.exp(-((from_porch - 300 * a) / 30.0) ** 2)

        # ---- the verses: each note's effect, by verse and phrase ----
        for q in range(max(lo, 0), k + 1):
            e = EVENTS[q]
            a = t - e['t']
            if a < 0 or not isinstance(e['v'], int):
                continue
            ev, ph, i, n = e['v'], e['ph'], e['i'], e['n']
            strike = np.exp(-a / 0.3)
            latest = q == k
            if ph in LINES:
                li = LINES.index(ph)
                if ev == 0 and latest:                     # bells bouncing, mirrored either side of the porch
                    inward = li % 2 == 0
                    y, air = hop(e, t, inward)
                    land = np.exp(-a / 0.22)
                    blob = np.exp(-((j - y) / (0.035 + 0.015 * air)) ** 2) * house
                    cl, cr = (RED, GREEN) if li % 2 == 0 else (GREEN, RED)
                    lvl = 0.75 + 0.35 * land - 0.25 * air
                    fr += light(cl, lvl * blob * left) + light(cr, lvl * blob * right)
                    rg += 0.9 * land * np.exp(-((j - y) / 0.05) ** 2) * house
                    passed = ((j <= y) if inward else (j >= y)) * house
                    if cl is RED:
                        trail_r = np.maximum(trail_r, 0.6 * red_pair * passed * left)
                        trail_g = np.maximum(trail_g, 0.6 * green_pair * passed * right)
                    else:
                        trail_g = np.maximum(trail_g, 0.6 * green_pair * passed * left)
                        trail_r = np.maximum(trail_r, 0.6 * red_pair * passed * right)
                elif ev == 1:                              # a theatre chase stepping on every note
                    if latest:                             # in a band that travels along the house with the line
                        count = sum(1 for x in EVENTS[:q + 1] if x['v'] == 1)
                        idx = (bk if li in (0, 4) else (-bk if li in (1, 5) else (-bk_out if li == 2 else bk_out)))
                        lit = ((idx - count) % 3 < 2)
                        red_on = lit & ((idx - count) % 3 == 0)
                        u = np.clip((t - e['ts'][0]) / (e['ts'][-1] - e['ts'][0]), 0, 1)
                        if li in (2, 3):
                            c = (u if li == 2 else 1 - u) * (L - H.porch)
                            band = smoothstep(c + 30, c - 30, from_porch) * np.exp(-((from_porch - c) / 220.0) ** 2)
                        else:
                            way = 1 if li in (0, 4) else -1
                            c = a_left + (u if way == 1 else 1 - u) * (L - a_left)
                            band = smoothstep(-30, 30, (c - d) * way) * np.exp(-((d - c) / 320.0) ** 2)
                        lvl = (0.7 + 0.5 * strike) * band * bshape * (0.7 + 0.3 * tw(t, 0.8)) * house
                        if li in (2, 3):                   # the band's head: a comet leading it, both ways
                            way = 1 if li == 2 else -1
                            for sgn in (-1, 1):
                                c_, tl = comet(d, H.porch + sgn * c, 240.0, sgn * way, 8.0)
                                fr += light(RED if sgn < 0 else GREEN,
                                            (1.1 * c_ + 0.6 * tl * (0.3 + 0.7 * gl(t, 0.7, 1.5))) * house)
                            gap = (c - from_porch) if li == 2 else (from_porch - c)
                            behind = ((gap > 0) & (gap < 450)) * house          # a wake behind each head
                            trail_g = np.maximum(trail_g, 0.6 * green_pair * behind * left)
                            trail_r = np.maximum(trail_r, 0.6 * red_pair * behind * right)
                        else:
                            way = 1 if li in (0, 4) else -1
                            c_, tl = comet(d, c, 320.0, way, 8.0)
                            fr += light(RED if li < 4 else GREEN,
                                        (1.1 * c_ + 0.6 * tl * (0.3 + 0.7 * gl(t, 0.7, 1.5))) * house)
                            gap = (c - d) * way
                            behind = ((gap > 0) & (gap < 650)) * house    # a wake behind it
                            if li < 4:
                                trail_g = np.maximum(trail_g, 0.6 * green_pair * behind)
                            else:
                                trail_r = np.maximum(trail_r, 0.6 * red_pair * behind)
                        fr += light(RED, lvl * red_on) + light(GREEN, lvl * (lit & ~red_on))
                        rg += 0.15 * strike * house
                    if e['d'] >= 0.55 and a < 2.0:         # a comet out of the porch both ways on a long note
                        hd = 420 * a
                        c1, t1 = comet(d, H.porch - hd, 110.0, -1, 6.0)
                        c2, t2 = comet(d, H.porch + hd, 110.0, 1, 6.0)
                        g_ = 0.3 + 0.7 * gl(t, 0.6, 1.5)
                        fade = 1 - smoothstep(1.2, 2.0, a)
                        fr += light(RED, fade * (c1 + 0.6 * t1 * g_) * house)
                        fr += light(GREEN, fade * (c2 + 0.6 * t2 * g_) * house)
                elif ev == 2:
                    col = RED if (q % 2 == 0) else GREEN
                    if li % 2 == 0 and a < 3.2:            # a ring out of the porch on every note, over the house
                        rr = 300 * a
                        edge = ring(d, H.porch, rr, 22) * np.exp(-a / 1.8) * (house + side)
                        bulbs = red_pair if col is RED else green_pair
                        fr += light(col, 1.3 * edge * (0.45 + 0.55 * bulbs))
                        rg += 0.7 * edge
                    elif li % 2 == 1 and a < 1.6:          # pairs of comets in from the wing ends to the porch
                        u = a / 1.3
                        hl = a_left + (H.porch - a_left) * u
                        hr = L - (L - H.porch) * u
                        fade = 1 - smoothstep(0.8, 1.2, u)
                        c1, t1 = comet(d, hl, 220.0, 1, 8.0)
                        c2, t2 = comet(d, hr, 220.0, -1, 8.0)
                        g_ = 0.3 + 0.7 * gl(t, 0.6, 1.5)
                        other = GREEN if col is RED else RED
                        fr += light(col, fade * (1.2 * c1 + 0.7 * t1 * g_) * house)
                        fr += light(other, fade * (1.2 * c2 + 0.7 * t2 * g_) * house)
                        near_l = np.exp(-((d - hl) / 25.0) ** 2) * fade * house     # leaving their bulbs lit
                        near_r = np.exp(-((d - hr) / 25.0) ** 2) * fade * house
                        if col is RED:
                            trail_r = np.maximum(trail_r, 0.8 * red_pair * near_l)
                            trail_g = np.maximum(trail_g, 0.8 * green_pair * near_r)
                        else:
                            trail_g = np.maximum(trail_g, 0.8 * green_pair * near_l)
                            trail_r = np.maximum(trail_r, 0.8 * red_pair * near_r)
                        if u >= 1.0 and a < 1.6:           # they meet with a flash
                            fl = np.exp(-(a - 1.3) / 0.15)
                            near = np.exp(-(from_porch / 40.0) ** 2)
                            fr += light(col, fl * near * red_bulb) + light(other, fl * near * green_bulb)
            elif ph in ('r1', 'r2'):                       # the refrain: Christ is born to-day!
                cnt = i + (6 if ph == 'r2' else 0)
                col = RED if cnt % 2 == 0 else GREEN
                if latest and ev in (0, 2):                # candy stripes pushed along a step on every note
                    way = 1 if ev == 0 else -1             # out from the porch, then in to it
                    step = cnt + smoothstep(0, 0.22, a) + 0.4 * (t - e['ts'][0])
                    cane = np.floor(from_porch / 13.0 - way * 2 * step) % 4
                    where_ = house + (side if ev == 2 else 0)
                    lvl = (0.45 + 0.6 * strike) * where_ * (0.55 + 0.45 * tw(t, 0.9))
                    fr += light(RED, lvl * (cane == 0)) + light(GREEN, lvl * (cane == 2))
                    rg += 0.25 * strike * where_
                if ev in (1, 2) and a < 2.4:               # rings out of the porch
                    fr += light(col, 1.2 * ring(d, H.porch, 260 * a, 16) * np.exp(-a / 1.1))
                    rg += 0.5 * strike * np.exp(-((from_porch - 260 * a) / 30.0) ** 2)
                if e['d'] >= 0.85 and a < 2.2:             # every long "day!": comets out of the porch
                    hd = 480 * a
                    c1, t1 = comet(d, H.porch - hd, 150.0, -1, 7.0)
                    c2, t2 = comet(d, H.porch + hd, 150.0, 1, 7.0)
                    g_ = 0.3 + 0.7 * gl(t, 0.6, 1.5)
                    fade = 1 - smoothstep(1.4, 2.2, a)
                    other = GREEN if col is RED else RED
                    fr += light(other, fade * (c1 + 0.6 * t1 * g_) * (house + side))
                    fr += light(other, fade * (c2 + 0.6 * t2 * g_) * house)

        # ---- the hammered words: News! News!, Joy! Joy!, Peace! Peace! ----
        for bv, bi, t0 in burst:
            a = t - t0
            if a < 0 or a > 3.0:
                continue
            if bv == 0:                                    # the left wing bursts red, then the right green
                zone = (m['Left'] + m['Porch Left']) if bi == 0 else (m['Right'] + m['Porch Right'])
                col, bulbs = (RED, red_bulb) if bi == 0 else (GREEN, green_bulb)
                c0 = H.mid('Left') if bi == 0 else H.mid('Right')
                lv = np.exp(-a / 0.7)
                fr += light(col, (0.35 + 0.75 * lv) * zone * (bulbs + 0.6 * (pi % 4 == 1)) * (a < 1.8)
                            * (0.6 + 0.4 * tw(t, 0.8)))
                fr += light(col, 1.2 * ring(d, c0, 260 * a, 10) * np.exp(-a / 0.6))
                rg += 0.9 * lv * zone
            elif bv == 2:                                  # a wave out of the porch over the whole house
                col, bulbs = (RED, red_bulb) if bi == 0 else (GREEN, green_bulb)
                reach = 950 * a
                inside = smoothstep(reach + 40, reach - 40, from_porch)
                edge = np.exp(-((from_porch - reach) / 35.0) ** 2)
                keep = np.exp(-max(a - 0.6, 0) / 0.9)
                fr += light(col, (1.0 * edge + 0.75 * inside * bulbs * keep * (0.6 + 0.4 * tw(t, 0.8)))
                            * (house + side))
                rg += (0.8 * edge + 0.2 * inside * keep) * (house + side)
        for sh, col in shells:
            shell, rgg, emb = sh(d, t)
            if not (shell.any() or rgg.any() or emb.any()):
                continue
            fr += light(WHITE, 0.7 * shell) + light(col, 1.4 * rgg)
            rg += 2.0 * emb

        # ---- the lift: the bells peal down; comets come in from the free end of Right and the end of Left ----
        if v == 'lift' or (v == 2 and r == 0):
            for q, t0 in enumerate(lift_bel):
                a = t - t0
                if 0 <= a < 1.6:
                    u = a / 1.4
                    fade = 1 - smoothstep(0.85, 1.1, u)
                    if q % 2 == 0:
                        c_, tl = comet(d, L - (L - H.porch) * u, 160.0, -1, 6.0)
                        col = GREEN
                    else:
                        c_, tl = comet(d, a_left + (H.porch - a_left) * u, 160.0, 1, 6.0)
                        col = RED
                    fr += light(col, fade * (c_ + 0.6 * tl * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * house)
            u = np.clip((t - BAR[LIFT]) / (BAR[VERSES[2]] - BAR[LIFT]), 0, 1)
            rg += 0.35 * u * house

        # ---- the tag: candy stripes on every note, the last filling the house ----
        if v == 'tag' or t >= tag_last:
            if cur is not None and cur['v'] == 'tag':
                a = t - cur['t']
                cnt = cur['i']
                col = RED if cnt % 2 == 0 else GREEN
                if cur['t'] < tag_last:
                    cane = np.floor(from_porch / 13.0 - 2 * (cnt + smoothstep(0, 0.3, a))) % 4
                    lvl = (0.45 + 0.6 * np.exp(-a / 0.3)) * (house + side) * (0.55 + 0.45 * tw(t, 0.9))
                    fr += light(RED, lvl * (cane == 0)) + light(GREEN, lvl * (cane == 2))
                else:
                    u = smoothstep(0, 0.8, a)
                    fill = dissolve(order, u, 0.08) * (house + side)
                    cane = np.floor(from_porch / 13.0 - 2 * (4 + 0.8 * a)) % 4
                    fr += light(RED, 0.85 * fill * (cane == 0) * (0.5 + 0.5 * tw(t, 0.8)))
                    fr += light(GREEN, 0.85 * fill * (cane == 2) * (0.5 + 0.5 * tw(t, 0.8)))
                    fr += light(RED, 1.2 * ring(d, H.porch, 400 * a, 14) * np.exp(-a / 1.2))
                    fr += light(GREEN, 1.2 * ring(d, H.porch, 260 * a, 14) * np.exp(-a / 1.0))
                    rg += 0.3 * fill * np.exp(-a / 2.0)

        sp = 0.3 + 0.7 * tw(t, 0.8)
        fr += light(RED, trail_r * sp) + light(GREEN, trail_g * sp)
        if vi >= 2:                                        # snow in the third verse
            wh += 0.012 * (house + side)
        g = gl(t, np.clip(rg, 0, 0.8))
        pick = gl.pick(t, 2)
        fr += np.where(pick[:, None] == 0, light(RED, g), light(GREEN, g))
        fr += light(WHITE, 0.6 * snow(t, np.clip(wh, 0, 0.5)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """Bells ring in the song: tubular bells on the peal, a soft glockenspiel above them. Under the tune, the lilt:
    pizzicato basses and cellos on each dotted crotchet, a spiccato chord of violas and violins on the last quaver.
    The tune on flute with clarinet an octave below in the first verse, violins with oboe in the second, trumpets over
    violins in the third with horns and trombones; the harmony on horns, then clarinets, then horns and trombones.
    Every note under about half a second uses the recorded staccato or spiccato; the longer ones are held for their
    length, as players would. Each hammered word gets a tubular bell and timpani (a crash on Peace!), the third
    verse a cymbal swell into it, and the tag's last note timpani, crash and bells."""
    H = House(G)
    o = Orchestra(M, level=2.2, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.4, 'bells')
    porch = H.pan_run('Porch Front')
    left, right = H.pan_run('Left'), H.pan_run('Right')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    def sec(t):
        v, r = where(t + 0.32)                       # an upbeat belongs to the verse it leads into
        return v

    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s == 0:
            blow('flutes', m, t, dd, v + 14, -0.3, 1.0)
            blow('clarinets', m - 12, t, dd, v - 4, -0.1, 0.4)
        elif s == 1:
            blow('violins', m, t, dd, v + 4, 0.2, 0.6)
            blow('oboes', m, t, dd, v - 8, -0.2, 0.3)
        else:
            blow('trumpets', m, t, dd, v - 4, porch, 0.45)
            blow('violins', m, t, dd, v - 4, 0.25, 0.4)
            if dd >= 0.55:
                o.play('glock', m, t, dd, v - 30, porch, 0.12)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        if s == 0:
            o.play('horns', m, t, dd * 0.95, v - 18, -0.3, 0.35)
        elif s == 1:
            o.play('clarinets', m, t, dd * 0.95, v - 12, -0.2, 0.35)
        else:
            o.play('horns', m, t, dd * 0.95, v - 8, -0.3, 0.4)
            o.play('trombones', m - 12, t, dd * 0.95, v - 14, 0.1, 0.3)
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        full = s in (2, 'tag', 'lift')
        held = dd > 1.0
        if held:
            o.play('cellos', m + 12 if m < 43 else m, t, dd, v - 6, -0.2, 0.4)
            o.play('basses', m, t, dd, v - 8, 0.2, 0.35)
            if full:
                o.play('tuba', m, t, dd, v - 8, 0.0, 0.35)
            continue
        o.play('basses', m, t, 0.1, v - 2, 0.2, 0.45)
        o.play('cellos', m + 12 if m < 43 else m, t, 0.1, v - 10, -0.2, 0.3)
        if full or s == 1:
            o.play('tuba', m, t, 0.1, v - (4 if full else 14), 0.0, 0.4)
    for t, dd, m, v, h, _ in CHD:
        s = sec(t)
        if dd > 1.0:
            o.play('violas', m, t, dd, v - 14, -0.15, 0.3)
            o.play('violins', m + 12, t, dd, v - 16, 0.25, 0.25)
            continue
        o.play('violas' if m < 62 else 'violins', m, t, 0.1, v - (14 if s == 0 else 8), 0.1, 0.35)
    for t, dd, m, v, h, _ in BEL:
        mm = m + 12 if m < 64 else m
        M.add('bells', bells.play(mm, 100), t, 0.42, porch)
        o.play('glock', mm, t, 0.3, v - 24, porch, 0.14)
    for bv, bi, t0 in bursts():
        pan = (left if bi == 0 else right) if bv == 0 else porch
        M.add('bells', bells.play(65 if bv < 2 else 67, 108), t0, 0.5, pan)
        o.hit('timpani', t0, 112, pitch=0 if bi == 0 else -2, gain=0.35, pan=pan * 0.5)
        if bv == 2:
            o.hit('crash', t0, 104, gain=0.3)
        if bv == 1:
            o.hit('triangle', t0, 90, gain=0.15, pan=pan)
    o.hit('cymbal swell', BAR[LIFT] - 0.6, 100, gain=0.28)
    o.hit('crash', BAR[VERSES[2]], 100, gain=0.28)
    o.hit('timpani roll', MEL[-1][0] - 0.8, 100, pitch=-2, gain=0.3)
    o.hit('crash', MEL[-1][0], 110, gain=0.35)
    o.hit('timpani', MEL[-1][0], 116, pitch=-2, gain=0.35)
