"""Up on the Housetop: Hanby's song in three verses in red and green, a sleigh landing on the roof and reindeer hooves clicking along it.

The set's one Santa song, and Santa stays out of sight: only his sleigh and the reindeer's hooves are on the roof. Red
bulbs and green bulbs (never on the same pixel) twinkle along the whole house underneath, the twinkle swelling as it
travels along the roofline. The sleigh is a gold lamp at the front of a red body with a trail of glittering red and green
behind it. In the four bars of the band it comes in from the free end of Right with sleigh bells sparkling over the
house, lands on Right and bounces to a stop.

The first verse ("Upon the house, no delay, no pause") is the reindeer's: four hooves, two green and two red, hop along
the roof from the sleigh to the middle of Porch Front, a hop on every note of the tune with a click as each lands, and
every landing leaves a hoofprint of red or green bulbs twinkling behind them; each long note rings out from the middle
of Left. The second verse (the stocking of little Will, hammer and gimlet, whistle and whirligig) is the toy box: red
and green bulbs chase along Left and Right like a theatre marquee, a step a note; a red and a green comet whirl back and
forth across Porch Front like a whirligig; and each long note fills a stocking, Porch Left in red or Porch Right in
green, dissolving in from the street to the porch. The third verse (the stocking of little Nell) goes up a step and is
the brightest: the sleigh takes off and flies the whole house from Right to the end of Side with its trail glittering
behind it, rings of red and green leave the porch on every bar, and snow glitters over the house with Side joining in.

The chorus is the same game three times, bigger each time. On every "O! O! O!" the sleigh bounces along Right, a hop a
note with a burst of glitter where it lands, and Porch Front blooms red, green, red from its middle. "Who wouldn't go"
sends a comet along Left in green and then along Right in red, a step a note, ringing out on "go" and leaving the run in
twinkling bulbs. "Up on the house-top" races a red comet in from the end of Left and a green one in from the free end of
Right to the porch; "click! click! click!" is three sharp sparkles on the roof, on Left, in the middle of Porch Front and
on Right; "Down through the chimney" drops a comet from the middle of Porch Front both ways down Porch Left and Porch
Right; and "good St Nick" bursts the red and green bulbs out from the porch over the house. The last chorus adds
fireworks over the wings and the porch. In the tag the comet drops again, slowly, the bulbs swell on the held chord,
the sleigh flies out at the free end of Right, and the stinger flashes the house.

The music is our arrangement of Hanby's tune as he printed it in 1866 (up_on_the_housetop.notes, transcribed to
up_on_the_housetop.musicxml and timed into up_on_the_housetop.score.json): a brisk band with sleigh bells on every beat,
claves for the hooves and the clicks, a harp glissando down the chimney. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, onsets, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH27'
TITLE = 'Up on the Housetop'
KIND = 'show'
DESCRIPTION = ("Hanby's Up on the Housetop in three verses, in red and green: a sleigh lands on the roof, reindeer "
               "hooves click along it, and every chorus bounces, clicks and drops a comet down the chimney.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.8, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
# sections, by bar as numbered in up_on_the_housetop.notes
IN, V1, C1, L1, V2, C2, LIFT, V3, C3, TAG, STING = 1, 5, 13, 21, 23, 31, 39, 41, 49, 57, 59
VERSES, CHORUSES = (V1, V2, V3), (C1, C2, C3)
BEATS = onsets(BASS + CHD)

RED = hexc('#ff1208')
GREEN = hexc('#00d040')
GOLD = hexc('#ffb020')
WHITE = hexc('#fff2dc')


def where(t):
    """(section, number 0..2, bar within it)."""
    b = bar_of(t)
    if b >= STING:
        return 'sting', 0, b - STING
    if b >= TAG:
        return 'chorus', 3, b - TAG + 6                # the tag is the chorus's last line again
    for n, c in enumerate(CHORUSES):
        if c <= b < c + 8:
            return 'chorus', n, b - c
    for n, v in enumerate(VERSES):
        if v <= b < v + 8:
            return 'verse', n, b - v
    if b < V1:
        return 'in', 0, b - IN
    if b < V2:
        return 'link', 0, b - L1
    return 'lift', 0, b - LIFT


def in_bar(bar, notes=None):
    return [n for n in (notes or MEL) if bar_of(n[0] + 1e-4) == bar]


def plan(H):
    """Where the sleigh is: a list of moves (t0, t1, d0, d1, kind), kind 'glide' (eased), 'hop' (a bounce) or 'fly'."""
    rw = H.b['Right'] - H.a['Right']
    S0 = H.a['Right'] + 0.6 * rw
    moves = [(0.0, BAR[IN + 3], H.L + 40, S0, 'glide')]
    for k in range(3):                                  # three small bounces to a stop
        t0 = BAR[IN + 3] + k * 0.42 * 0.7 ** k
        moves.append((t0, t0 + 0.3 * 0.7 ** k, S0, S0, 'hop'))

    def hops(c, p, step):
        for n in in_bar(c) + in_bar(c + 2):
            moves.append((n[0], n[0] + min(n[1], 0.3), p, p + step, 'hop'))
            p += step
        return p
    p = hops(C1, S0, -45.0)
    p = hops(C2, p, 45.0)
    moves.append((BAR[V3], BAR[C3], p, -80.0, 'fly'))
    p = hops(C3, H.L + 20, -62.0)
    moves.append((BAR[TAG + 1], END + 0.8, p, H.L + 60, 'glide'))
    return sorted(moves), S0


def sleigh_at(moves, t, d_park):
    """(position, way it faces, how high in a bounce 0..1, landed just now 0..1)."""
    pos, way, up, land = d_park, -1, 0.0, 0.0
    for t0, t1, d0, d1, kind in moves:
        if t < t0:
            break
        if t >= t1:
            pos = d1
            way = -1 if d1 < d0 else (1 if d1 > d0 else way)
            land = max(land, np.exp(-(t - t1) / 0.18)) if kind == 'hop' else land
            continue
        u = (t - t0) / (t1 - t0)
        way = -1 if d1 < d0 else (1 if d1 > d0 else way)
        if kind == 'glide':
            u = 1 - (1 - u) ** 2.2
            pos = d0 + (d1 - d0) * u
        elif kind == 'hop':
            pos = d0 + (d1 - d0) * u
            up = np.sin(np.pi * u)
        else:
            pos = d0 + (d1 - d0) * u
        land = 0.0
    return pos, way, up, land


# Hooves click from ball to ball, the toys whirl round them, and "Ho, ho, ho" bursts out of the insides, a ball to a ho.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.spin([RED, WHITE], balls.beats(BAR, 1, 4), 6, 1.0), balls.glitter(GOLD, 0.08)),
         (BAR[V1], balls.toll('Mel', [GREEN, RED], 0.35, turn=True), balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', GOLD, 0.2)),
         (BAR[V2], balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8), balls.glitter(WHITE, 0.05)),
         (BAR[V2 + 4], balls.orbit([RED, GREEN], 0.9, 2, 0.7), balls.stars([RED, GREEN], 0.35, 0.5), balls.shower('Mel', WHITE, 0.2)),
         (BAR[V3], balls.climb('Mel', [GREEN, WHITE, RED], fill=0.55), balls.shower('Mel', GOLD, 0.3)),
         (BAR[LIFT], balls.rise([RED, GREEN], WHITE), balls.glitter(WHITE, 0.12)),
         (BAR[L1], balls.rows(balls.beats(BAR, L1, 4), [RED, GREEN]), balls.glitter(GOLD, 0.08))]
for _k, _c in enumerate(CHORUSES):
    BALLS += [(BAR[_c], balls.burst('Mel', [RED, GREEN, GOLD], 0.6, turn=True), balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', WHITE, 0.35)),
              (BAR[_c + 4], balls.halves('Mel', RED, GREEN), balls.shower('Mel', WHITE, 0.3))]
BALLS += [(BAR[TAG], balls.spin([RED, GOLD, GREEN, GOLD], balls.beats(BAR, TAG, 4), 8, 0.8), balls.glitter(WHITE, 0.12)),
          (BAR[STING], balls.burst([BAR[STING]], [GOLD], 1.0), balls.gather([RED, GREEN], 0.85, 1.0), balls.glitter(WHITE, 0.15))]


def render(G, seed=27):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L, N = H.m, H.d, H.j, H.L, G.N
    pi = G.pi
    red_b = (pi % 4 == 0).astype(float)                 # red bulbs and green bulbs never share a pixel
    green_b = (pi % 4 == 2).astype(float)
    house = (j >= 0).astype(float)
    side = m['Side']
    whole = np.ones(N)
    bed = Twinkle(N, seed, rate=0.9)
    tw = Twinkle(N, seed + 1, rate=1.8)
    gl = Glitter(N, seed + 2, rate=12.0)
    snow = Glitter(N, seed + 3, rate=5.0)
    order = rank(N, seed + 4)
    from_porch = np.abs(d - H.porch)
    moves, S0 = plan(H)
    a_left = H.a['Left']
    mid_l, mid_r = H.mid('Left'), H.mid('Right')
    trail_r, trail_g = np.zeros(N), np.zeros(N)
    W = 34.0
    stripe = (np.floor(d / W) % 2).astype(bool)
    between = (pi % 2 == 1).astype(float)              # the pixels between the bulbs

    # verse 1: the hooves, a hop a note from beside the sleigh to the porch
    v1 = [n for n in MEL if V1 <= bar_of(n[0] + 1e-4) < C1]
    hoof_t = np.array([n[0] for n in v1])
    hoof_d = np.array([n[1] for n in v1])
    step = (S0 - 45 - (H.porch + 60)) / len(v1)
    hoof_off = np.array([0.0, 13.0, 34.0, 47.0])        # two pairs: green in front, red behind
    # verse 2: the marquee steps a note at a time; long notes fill a stocking
    v2 = [n for n in MEL if V2 <= bar_of(n[0] + 1e-4) < C2]
    v2_t = np.array([n[0] for n in v2])
    v2_long = [n for n in v2 if n[1] > 0.6]
    v1_long = [n for n in v1 if n[1] > 0.6]
    # fireworks over the last chorus's "good St Nick" and the stinger
    shells = []
    for t0 in ([n[0] for n in in_bar(C3 + 7)][-1:] + [BAR[STING]]):
        for k, (start, at) in enumerate(((a_left, mid_l), (H.a['Porch Left'], H.porch), (L, mid_r))):
            shells.append((k, Firework(t0 - 0.45 + 0.08 * k, start, at, rise=0.45, reach=260, speed=480, life=2.0)))

    def sleigh(p, way, t, lvl=1.0, up=0.0, land=0.0, trail=150.0):
        """The sleigh at p facing way: a flickering gold lamp, a red body that twinkles and shimmers, gold glitter on its
        runners, glittering red and green behind it. It rocks a little even when it stands."""
        p = p + 3.5 * np.sin(2 * np.pi * 1.1 * t) * (1 - up)
        behind = (d - p) * (-way)
        lamp = np.exp(-((d - p) / 6.0) ** 2)
        body = smoothstep(2, 8, behind) * (1 - smoothstep(48, 58, behind))
        lift = (1 - 0.55 * up) * (0.88 + 0.12 * np.sin(2 * np.pi * 1.1 * t + 1.0))
        flick = 0.6 + 0.4 * (0.5 + 0.5 * np.sin(23.0 * t) * np.sin(9.7 * t + 1.3))
        fr = light(GOLD, lvl * lift * flick * lamp)
        shimmer = 0.55 + 0.45 * np.sin(2 * np.pi * (behind / 18.0 - 2.0 * t))
        grain = np.where(pi % 3 == 0, 0.35, 1.0)
        fr += light(RED, lvl * lift * body * (1 - green_b) * grain * (0.55 + 0.45 * shimmer) * (0.7 + 0.3 * tw(t, 0.9)))
        fr += light(GOLD, 0.8 * lvl * gl(t, 0.3 * body, 2.5, rate=16.0) * (1 - green_b))      # the runners
        tl = np.where(behind > 50, np.exp(-(behind - 50) / trail), 0.0)
        g = gl(t, 0.6 * tl, 1.6)
        pick = gl.pick(t, 2)
        fr += np.where(pick[:, None] == 0, light(RED, lvl * g * (1 - green_b)), light(GREEN, lvl * g * (1 - red_b)))
        if land:
            near = np.exp(-((d - p) / 40.0) ** 2)
            g2 = gl(t, 0.9 * land * near, 2.0)
            fr += light(GREEN, g2 * green_b) + light(RED, g2 * red_b)
        return fr

    for f in range(F):
        t = t_all[f]
        sec, n, k = where(t)
        b = bar_of(t)
        hi = n >= 2
        fade = smoothstep(0, 2.0, t) * (1 - smoothstep(END + 0.4, D, t))
        trail_r *= np.exp(-DT / 3.0)
        trail_g *= np.exp(-DT / 3.0)

        # ---- the bed: red bulbs and green bulbs twinkling, the twinkle swelling as it travels along the house
        lv = {'in': 0.3, 'link': 0.3, 'lift': 0.3, 'sting': 0.3, 'verse': (0.34, 0.34, 0.38)[min(n, 2)]}.get(
            sec, (0.32, 0.34, 0.38, 0.38)[n])
        swell = 0.55 + 0.45 * np.sin(2 * np.pi * (d / 640.0 - t / 4.0))
        cover = house + side * (0.45 + 0.55 * hi)
        if sec == 'verse' and n == 1:                   # the marquee has the wings in the second verse
            cover = cover * (1 - m['Left'] - m['Right'])
        if sec == 'chorus' and n == 1:                  # and the house in the second chorus
            cover = cover * side
        fr = light(RED, lv * swell * (0.5 + 0.5 * bed(t, 0.55)) * red_b * cover * fade)
        fr += light(GREEN, lv * swell * (0.5 + 0.5 * bed(t + 5.1, 0.55)) * green_b * cover * fade)

        p, way, up, land = sleigh_at(moves, t, S0)
        flying = BAR[V3] <= t < BAR[C3]

        # ---- the band's four bars: the sleigh comes in and lands; sleigh bells sparkle
        if sec == 'in':
            fr += sleigh(p, way, t, 1.0, up, land, 220.0)
            u = smoothstep(0, BAR[IN + 2], t)
            base = 0.42 * u * (0.45 + 0.55 * tw(t, 0.7)) * between * house
            fr += light(RED, base * stripe) + light(GREEN, base * ~stripe)
            if b == IN + 3:
                a = t - BAR[IN + 3]
                fr += light(WHITE, 0.8 * ring(d, p, 30 + 160 * a, 8) * np.exp(-a / 0.4))

        # ---- verse 1: hooves hopping from the sleigh to the porch, clicking, leaving hoofprints
        elif sec == 'verse' and n == 0:
            fr += sleigh(p, way, t, 0.9)
            i = int(np.searchsorted(hoof_t, t + 1e-6, side='right')) - 1
            head = S0 - 45 - step * (i + 1 if i >= 0 else 0)
            path = smoothstep(head - 10, head + 30, d) * (d < S0 - 20)
            if i >= 0:                                  # every note jingles the bulbs round the hooves
                e = np.exp(-(t - hoof_t[i]) / 0.3)
                near = np.exp(-((d - head - 25) / 70.0) ** 2)
                fr += light(GREEN, 0.85 * e * near * green_b) + light(RED, 0.85 * e * near * red_b)
            tex = 0.45 + 0.55 * tw(t, 0.8)
            fr += light(RED, 0.8 * path * red_b * tex) + light(GREEN, 0.8 * path * green_b * tex)
            landed_on = (d > S0 - 20) * m['Right']          # the end of Right where the sleigh came in
            fr += light(RED, 0.5 * landed_on * red_b * tex) + light(GREEN, 0.5 * landed_on * green_b * tex)
            fr += light(RED, 0.3 * landed_on * between * stripe * tex) + light(GREEN, 0.3 * landed_on * between * ~stripe * tex)
            fr += light(RED, 0.18 * path * between * stripe) + light(GREEN, 0.18 * path * between * ~stripe)
            for q, off in enumerate(hoof_off):
                lag = 0.06 * (q // 2)                   # the back pair hops a moment after the front
                iq = int(np.searchsorted(hoof_t + lag, t + 1e-6, side='right')) - 1
                if iq < 0:
                    hp, u = S0 - 45 + off, 1.0
                else:
                    dur = min(hoof_d[iq], 0.24)
                    u = np.clip((t - hoof_t[iq] - lag) / dur, 0, 1)
                    hp = S0 - 45 + off - step * (iq + u)
                col = GREEN if q < 2 else RED
                lift_ = 1 - 0.6 * np.sin(np.pi * u)
                fr += light(col, lift_ * np.exp(-((d - hp) / 3.5) ** 2))
                if iq >= 0:
                    landed = t - (hoof_t[iq] + lag + min(hoof_d[iq], 0.24))
                    if 0 <= landed < 0.3:
                        fr += light(WHITE, 0.9 * np.exp(-landed / 0.07) * np.exp(-((d - hp) / 3.0) ** 2))
                        bulbs = green_b if q < 2 else red_b
                        mark = bulbs * np.exp(-((d - hp) / 9.0) ** 2) * 0.85
                        if q < 2:
                            trail_g = np.maximum(trail_g, mark)
                        else:
                            trail_r = np.maximum(trail_r, mark)
            for nl in v1_long:                          # each long note rings out from the middle of Left
                a = t - nl[0]
                if 0 <= a < 2.0:
                    col = GREEN if v1_long.index(nl) % 2 == 0 else RED
                    bul = green_b if col is GREEN else red_b
                    r = 200 * a
                    fr += light(col, 0.9 * ring(d, mid_l, r, 10) * m['Left'] * np.exp(-a / 0.8))
                    inside = (np.abs(d - mid_l) < r) * m['Left']
                    fr += light(col, 0.6 * inside * bul * np.exp(-a / 1.0) * (0.6 + 0.4 * tw(t, 0.8)))
            fr += light(GREEN, 0.7 * snow(t, 0.04 * m['Left'] * green_b * 4))
            wave = 0.5 + 0.5 * np.sin(2 * np.pi * ((d - a_left) / 260.0 - t / 2.2))
            fr += light(RED, 0.6 * wave * m['Left'] * red_b * tex) + light(GREEN, 0.6 * (1 - wave) * m['Left'] * green_b * tex)

        # ---- verse 2: the toy box: a marquee on the wings, a whirligig on Porch Front, stockings filling
        elif sec == 'verse' and n == 1:
            fr += sleigh(p, way, t, 0.55)
            i = int(np.searchsorted(v2_t, t + 1e-6, side='right')) - 1
            strike = np.exp(-(t - v2_t[max(i, 0)]) / 0.25) if i >= 0 else 0.0
            wings = m['Left'] + m['Right']
            st = max(i, 0)
            mr = ((pi - st) % 4 == 0).astype(float)
            mg = ((pi - st) % 4 == 2).astype(float)
            wave = 0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / 300.0 - (t - BAR[V2]) / 1.67))   # swells out from the porch
            lvm = (0.5 + 0.45 * strike) * wings * (0.55 + 0.45 * wave) * (0.7 + 0.3 * tw(t, 0.8)) * 1.25
            fr += light(RED, lvm * mr) + light(GREEN, lvm * mg)
            # the whirligig: two comets whirling back and forth across Porch Front
            span = H.porch_half * 0.92
            ph = 2 * np.pi * (t - BAR[V2]) / 1.6
            for c, sgn in ((RED, 1), (GREEN, -1)):
                hd = H.porch + sgn * span * np.sin(ph)
                vel = sgn * np.cos(ph)
                core, tail = comet(d, hd, 45.0, 1 if vel >= 0 else -1, 4.0)
                fr += light(c, (core + 0.6 * tail) * m['Porch Front'])
            for q, nl in enumerate(v2_long):            # a stocking filling, from the street to the porch
                a = t - nl[0]
                if 0 <= a < 3.0:
                    run, col = (('Porch Left', RED), ('Porch Right', GREEN))[q % 2]
                    toward = H.back                     # 0 at the street, 1 at the back of the porch
                    u = smoothstep(0, 0.8, a)
                    fill = dissolve(order, u * 1.05, 0.1) * (toward <= u + 0.05) * m[run]
                    bul = red_b if col is RED else green_b
                    keep = np.exp(-max(a - 1.0, 0) / 0.8)
                    fr += light(col, fill * keep * (bul + 0.45 * between) * (0.35 + 0.65 * tw(t, 0.9)))
                    g = gl(t, 0.6 * np.exp(-a / 0.6) * fill)
                    fr += light(col, g)

        # ---- verse 3: the sleigh flies the whole house; rings from the porch on every bar; snow
        elif sec == 'verse' and n == 2:
            fr += sleigh(p, way, t, 1.0, 0, 0, 260.0)
            # the trail it leaves stays lit in bulbs
            passed = smoothstep(p + 20, p + 120, d) * (house + side)
            tex = 0.45 + 0.55 * tw(t, 0.8)
            fr += light(RED, 0.7 * passed * red_b * tex) + light(GREEN, 0.7 * passed * green_b * tex)
            fr += light(RED, 0.25 * passed * between * stripe * tex) + light(GREEN, 0.25 * passed * between * ~stripe * tex)
            for bb in range(V3, C3):
                a = t - BAR[bb]
                if 0 <= a < 2.6:
                    col = RED if (bb - V3) % 2 == 0 else GREEN
                    r = 380 * a
                    fr += light(col, ring(d, H.porch, r, 14) * np.exp(-a / 1.1) * (house + side))
                    bul = red_b if col is RED else green_b
                    fr += light(col, 0.5 * (from_porch < r) * bul * np.exp(-a / 0.9) * (house + side))
                    g = gl(t, 0.55 * np.exp(-a / 0.9) * np.exp(-((from_porch - r) / 40.0) ** 2))
                    fr += light(col, g)
            fr += light(WHITE, 0.6 * snow(t, 0.018 * (house + side)))
            fr += light(GREEN, 0.25 * tw(t, 0.35) * green_b * (house + side))

        # ---- between verses: candy stripes marching; the lift sweeps stripes in from the ends
        elif sec == 'link':
            fr += sleigh(p, way, t, 0.7)
            ph = int((t - BAR[L1]) / (BAR[L1 + 1] - BAR[L1]) * 4)
            sk = (np.floor(d / W) + ph) % 2
            lvs = 0.5 * (0.6 + 0.4 * tw(t, 0.8)) * house
            fr += light(RED, lvs * (sk == 0) * red_b) + light(GREEN, lvs * (sk == 1) * green_b)
            fr += light(RED, 0.6 * lvs * between * (sk == 0)) + light(GREEN, 0.6 * lvs * between * (sk == 1))
        elif sec == 'lift':
            fr += sleigh(p, way, t, 0.8)
            u = np.clip((t - BAR[LIFT]) / (BAR[V3] - BAR[LIFT]), 0, 1)
            from_l = a_left + u * (H.porch - a_left)
            from_r = L - u * (L - H.porch)
            lit = (((d >= a_left) & (d <= from_l)) | (d >= from_r)).astype(float)
            tex = (0.3 + 0.7 * tw(t, 0.9)) * np.where(pi % 3 == 0, 0.25, 1.0)
            moving = ((np.floor((np.abs(d - H.porch) + 120 * (t - BAR[LIFT])) / W)) % 2).astype(bool)  # marching in
            fr += light(RED, 0.8 * lit * moving * tex) + light(GREEN, 0.8 * lit * ~moving * tex)
            fr += light(WHITE, 0.6 * gl(t, 0.08 * lit))
            heads = np.exp(-((d - from_l) / 20.0) ** 2) + np.exp(-((d - from_r) / 20.0) ** 2)
            fr += light(WHITE, 0.7 * gl(t, 0.7 * heads))

        # ---- the chorus (and the tag): the same anchors each time, each chorus its own motion and colour order.
        # The first is comets, the second a marquee, the third everything both ways at once with Side and fireworks.
        elif sec == 'chorus':
            if not flying:
                fr += sleigh(p, way, t, 1.0, up, land, 120.0)
            style = min(n, 2)
            first, second = ((RED, red_b), (GREEN, green_b)) if style != 1 else ((GREEN, green_b), (RED, red_b))
            bi = int(np.searchsorted(BEATS, t + 1e-6, side='right'))
            tex = 0.45 + 0.55 * tw(t, 0.7)
            notes = in_bar(b)
            idx = max([q for q, x in enumerate(notes) if x[0] <= t + 1e-6], default=-1)
            c0 = CHORUSES[n] if n < 3 else TAG - 6
            sofar = sum(1 for x in MEL if BAR[c0] - 1e-6 <= x[0] <= t + 1e-6)     # notes so far in this chorus
            if style == 0:                              # candy stripes stepping a stripe a beat
                marching = ((np.floor(d / W) + bi) % 2).astype(bool)
                base = 0.46 * tex * between * house
                fr += light(RED, base * marching) + light(GREEN, base * ~marching)
            elif style == 1:                            # a marquee round the house, a step a note
                mr = ((pi - sofar) % 4 == 0).astype(float)
                mg = ((pi - sofar) % 4 == 2).astype(float)
                fr += light(GREEN, 0.62 * mr * tex * house) + light(RED, 0.62 * mg * tex * house)
            else:                                       # stripes marching in to the porch from both ends
                inward = ((np.floor(np.abs(d - H.porch) / W) + bi) % 2).astype(bool)
                base = 0.5 * tex * between * (house + side)
                fr += light(RED, base * inward) + light(GREEN, base * ~inward)
            if idx >= 0:
                t0, dd = notes[idx][0], notes[idx][1]
                age = t - t0
                strike = np.exp(-age / 0.3)
                sounding = 1.0 if age < dd else np.exp(-(age - dd) / 0.3)
                nn = len(notes)
                prog = min(idx + min(age / 0.12, 1), nn) / nn

                def wing_comet(run, col, bul, prog, out_=True):
                    a0, a1 = (H.a['Left'], H.b['Left']) if run == 'Left' else (H.a['Right'], H.b['Right'] - 40)
                    if not out_:
                        a0, a1 = a1, a0
                    hd = a0 + (a1 - a0) * prog
                    wy = 1 if a1 > a0 else -1
                    core, tail = comet(d, hd, 140.0, wy, 6.0)
                    o = light(col, (core + 0.55 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * m[run])
                    behind = ((d - hd) * wy < 0) * m[run]
                    return o + light(col, (0.75 + 0.25 * strike) * behind * bul * (0.6 + 0.4 * tw(t, 0.8)))

                if k in (0, 2):                         # O! O! O!
                    cols = (first, second, first) if k == 0 else (second, first, second)
                    col, bul = cols[idx % 3]
                    if style == 1:                      # three rings stepping out from the porch, each staying
                        for q in range(idx + 1):
                            cq, bq = cols[q % 3]
                            aq = t - notes[q][0]
                            rq = (0.55, 1.6, 3.2)[q] * H.porch_half * min(aq / 0.12, 1)
                            stay = np.exp(-max(aq - 0.12, 0) / 1.2)
                            band = np.exp(-((from_porch - rq) / 45.0) ** 2) * house
                            fr += light(cq, (0.8 + 0.2 * np.exp(-aq / 0.2)) * stay * band * (bq + 0.7 * between)
                                        * (0.6 + 0.4 * tex))
                            fr += light(cq, 0.35 * stay * (from_porch < rq) * bq * house * tex)
                            fr += light(cq, gl(t, 0.6 * np.exp(-aq / 0.4) * band) * (bq + between))
                    else:                               # Porch Front blooms; the bounce rings out along the house
                        grow = np.clip(age / 0.15, 0, 1) * H.porch_half * 1.05
                        shape = smoothstep(grow + 25, grow - 5, from_porch) * m['Porch Front']
                        fr += light(col, (0.5 + 0.5 * strike) * sounding * shape * (bul + 0.5 * between) * tex)
                        fr += light(col, gl(t, 0.6 * strike * shape) * (bul + between))
                        r = 520 * age
                        fr += light(col, 0.9 * ring(d, H.porch, r, 16) * np.exp(-age / 0.5) * house)
                        fr += light(col, 0.5 * (from_porch < r) * bul * np.exp(-age / 0.35) * house)
                        if style == 2:                  # and rings run in from the wings' middles, the other colour
                            oc, ob = cols[(idx + 1) % 3]
                            for mid in (mid_l, mid_r):
                                fr += light(oc, 0.9 * ring(d, mid, 300 * age, 12) * np.exp(-age / 0.5) * (house + side))
                            fr += light(oc, 0.45 * strike * side * ob)
                elif k in (1, 3):                       # Who wouldn't go
                    (col, bul), (oc, ob) = (first, second) if k == 1 else (second, first)
                    if style == 0:                      # a comet along one wing, ringing on "go"
                        run = 'Left' if k == 1 else 'Right'
                        fr += wing_comet(run, col, bul, prog)
                        if idx == nn - 1:
                            fr += light(col, ring(d, H.mid(run), 260 * age, 10) * m[run] * np.exp(-age / 0.6))
                            fr += light(col, gl(t, 0.5 * np.exp(-age / 0.5) * m[run]))
                    elif style == 1:                    # the marquee's bulbs of one colour chase hard, racing on "go"
                        step = sofar + (12 * age if idx == nn - 1 else 0)
                        chase = (((pi - int(step)) % 6) < 2).astype(float) * bul * house
                        fr += light(col, (0.65 + 0.35 * strike) * chase * 2)
                        fr += light(col, gl(t, 0.3 * strike * house) * bul)
                    else:                               # comets along both wings at once, rings on both on "go"
                        fr += wing_comet('Left', col, bul, prog) + wing_comet('Right', oc, ob, prog, False)
                        if idx == nn - 1:
                            for run, c_ in (('Left', col), ('Right', oc)):
                                fr += light(c_, ring(d, H.mid(run), 260 * age, 10) * m[run] * np.exp(-age / 0.6))
                elif k == 4:                            # Up on the house-top
                    reach_l = a_left + prog * (H.porch - a_left - 30)
                    reach_r = L - prog * (L - H.porch - 30)
                    if style == 1:                      # the marquee fills in from both ends, a note at a time
                        filled = ((d <= reach_l) & (d >= a_left)) | (d >= reach_r)
                        mr = ((pi - sofar) % 4 == 0) & filled
                        mg = ((pi - sofar) % 4 == 2) & filled
                        fr += light(first[0], mr * (0.6 + 0.4 * tex)) + light(second[0], mg * (0.6 + 0.4 * tex))
                        fr += light(WHITE, 0.7 * gl(t, 0.5 * strike * np.exp(-((d - reach_l) / 30.0) ** 2 - 0) + 0.5 * strike * np.exp(-((d - reach_r) / 30.0) ** 2)))
                    else:
                        heads = [(reach_l, 1, first), (reach_r, -1, second)]
                        if style == 2:                  # and two more out from the porch, crossing them
                            out_r = H.porch + prog * (L - H.porch)
                            out_l = H.porch - prog * (H.porch - a_left)
                            heads += [(out_l, -1, second), (out_r, 1, first)]
                        for hd, wy, (col, bul) in heads:
                            core, tail = comet(d, hd, 160.0, wy, 6.0)
                            fr += light(col, (core + 0.5 * tail * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * (house + side * (style == 2)))
                        for hd, wy, (col, bul) in heads[:2]:
                            behind = ((d - hd) * wy < 0) & ((d - (a_left if wy > 0 else L)) * wy >= 0)
                            fr += light(col, (0.55 + 0.3 * strike) * behind * bul * (0.6 + 0.4 * tw(t, 0.8)))
                elif k == 5:                            # click! click! click!: three sharp sparkles on the roof
                    spots = [(mid_l, H.porch, mid_r), (mid_r, H.porch, mid_l)][style == 1]
                    for q in range(idx + 1):
                        a = t - notes[q][0]
                        col = (first, second, first)[q % 3][0]
                        ats = (mid_l, H.porch, mid_r) if style == 2 else (spots[q % 3],)
                        for at in ats:
                            near = np.exp(-((d - at) / 45.0) ** 2)
                            fr += light(WHITE, np.exp(-a / 0.16) * np.exp(-((d - at) / 4.0) ** 2))
                            fr += light(col, gl(t, 0.95 * np.exp(-a / 0.35) * near, 4.0, rate=24.0))
                            fr += light(col, 0.9 * ring(d, at, 140 * a, 6) * np.exp(-a / 0.35))
                elif k == 6:                            # Down through the chimney: a comet drops both ways
                    slow = n == 3
                    prog = min(idx + min(age / (0.3 if slow else 0.12), 1), nn) / nn
                    reach = prog * (H.porch - H.a['Porch Left'])
                    pr = m['Porch Left'] + m['Porch Front'] + m['Porch Right']
                    for wy, (col, bul) in ((-1, first), (1, second)):
                        hd = H.porch + wy * reach
                        core, tail = comet(d, hd, 120.0, wy, 5.0)
                        fr += light(col, (core + 0.6 * tail * (0.3 + 0.7 * gl(t, 0.7, 1.5))) * pr)
                        fr += light(col, (0.35 + 0.3 * strike) * (np.abs(d - H.porch) < reach) * pr * bul
                                    * ((d - H.porch) * wy > 0))
                    fr += light(WHITE, 0.9 * np.exp(-age / 0.1) * np.exp(-(from_porch / 6.0) ** 2) * (idx == 0))
                    if style == 2 and not slow:         # and comets climb the wings to meet it
                        fr += wing_comet('Left', second[0], second[1], prog)
                        fr += wing_comet('Right', first[0], first[1], prog, False)
                    else:                               # the wings stay lit
                        fr += light(RED, 0.3 * (m['Left'] + m['Right']) * red_b * (0.5 + 0.5 * tw(t, 0.8)))
                        fr += light(GREEN, 0.3 * (m['Left'] + m['Right']) * green_b * (0.5 + 0.5 * tw(t + 3, 0.8)))
                elif k == 7:                            # good St Nick: the bulbs burst over the house
                    if idx < nn - 1:
                        col, bul = (second, first)[idx % 2]
                        fr += light(col, (0.5 + 0.5 * strike) * bul * (m['Left'] + m['Right']) * (0.6 + 0.4 * tw(t, 0.8)))
                        fr += light(col, gl(t, 0.4 * strike * (m['Left'] + m['Right'])) * bul)
                    else:
                        tag = n == 3
                        r = (300 if tag else 900) * age
                        if style == 1 and not tag:      # in from the two ends to the porch
                            u = smoothstep(-60, 60, r - j * 1100) * house
                        else:
                            u = smoothstep(r + 60, r - 60, from_porch) * (house + side * (style == 2))
                            if style == 2 and not tag:
                                u = np.maximum(u, smoothstep(-60, 60, r - j * 1100) * house)
                        keep = (np.exp(-max(age - dd, 0) / 0.6) if not tag else
                                0.6 + 0.4 * smoothstep(0, dd, age)) * sounding ** 0.3
                        tex2 = 0.55 + 0.45 * tw(t, 0.9)
                        fr += light(RED, 0.85 * u * red_b * tex2 * keep) + light(GREEN, 0.85 * u * green_b * tex2 * keep)
                        fr += light(RED, 0.4 * u * between * stripe * keep) + light(GREEN, 0.4 * u * between * ~stripe * keep)
                        g = gl(t, 0.45 * u * np.exp(-age / 0.8))
                        fr += light(RED, g * red_b) + light(GREEN, g * green_b)

        # ---- the stinger
        elif sec == 'sting':
            a = t - BAR[STING]
            e = np.exp(-a / 0.4)
            fr += light(RED, 1.0 * e * stripe * (house + side)) + light(GREEN, 1.0 * e * ~stripe * (house + side))
            fr += light(WHITE, gl(t, 0.4 * e * whole))

        if sec == 'chorus' and n == 3 and t > BAR[TAG + 1]:
            fr += sleigh(p, way, t, 1.0, 0, 0, 260.0)

        # hoofprints and trails
        fr += light(RED, trail_r * (0.5 + 0.5 * tw(t, 0.9))) + light(GREEN, trail_g * (0.5 + 0.5 * tw(t + 2, 0.9)))
        # fireworks
        for q, sh in shells:
            shell, rg, emb = sh(d, t)
            if not (shell.any() or rg.any() or emb.any()):
                continue
            col = (RED, GREEN, RED)[q]
            fr += light(GOLD, 0.6 * shell) + light(col, 1.3 * rg)
            g = gl(t, np.clip(1.6 * emb, 0, 0.8))
            fr += light(col, g)
        # sleigh bells: a sparkle over the house on every beat
        if t < BAR[STING]:
            bi = int(np.searchsorted(BEATS, t + 1e-6, side='right')) - 1
            if bi >= 0:
                e = np.exp(-(t - BEATS[bi]) / 0.1)
                fr += light(WHITE, 0.45 * e * snow(BEATS[bi], 0.06 * whole, 0.0, rate=1.0))
        out[f] = fr * (1 - smoothstep(END + 0.4, D, t)) if t > END + 0.4 else fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A brisk band: tuba and plucked basses on the oom, piano on the pah, sleigh bells shaking on every beat (eighths
    in the choruses). The tune: clarinet and flute in the first verse, oboe over violins in the second, trumpets over
    clarinets and violins in the choruses, and the third verse and its chorus with the whole band, trombones and
    tubular bells. Our harmony under the tune is on horns. Notes under about half a second are played on the recorded
    staccato and spiccato, longer ones held for their length, as players would. The sleigh: a roll of sleigh bells as it
    comes in and a soft thump at each bounce; claves for the hooves landing in the first verse and for "click! click!
    click!"; a harp glissando down the chimney; timpani under the fireworks and a crash on the stinger."""
    H = House(G)
    o = Orchestra(M, level=1.45, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.3, 'keys')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.28, 'bells')
    sleigh = M.hits('Percussion/Sleighbells_Hit*.wav')
    o.bus('sleigh', 0.55, 'kit')
    claves = M.hits('Percussion/Claves1_Hit*.wav')
    o.bus('claves', 0.32, 'kit')
    porch = H.pan_run('Porch Front')
    moves, S0 = plan(H)

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    def sec(t):
        s, n, k = where(t + 0.02)
        return s, n, k

    for t, dd, m, v, h, _ in MEL:
        s, n, k = sec(t)
        if s == 'sting':
            o.play('trumpets', m, t, 0.1, 118, porch, 0.6)
            o.play('trombones', m - 12, t, 0.1, 112, -0.1, 0.4)
            o.hit('crash', t, 118, gain=0.5)
            o.hit('bass drum', t, 120, gain=0.6)
        elif s == 'verse' and n == 0:
            blow('clarinets', m, t, dd, v, -0.15, 0.6)
            blow('flutes', m, t, dd, v - 12, -0.35, 0.22)
        elif s == 'verse' and n == 1:
            blow('oboes', m, t, dd, v, 0.3, 0.45)
            o.play('violins', m, t, 0.1 if dd < 0.45 else dd * 0.95, v - 8, 0.15, 0.35)
        else:
            full = n >= 2
            blow('trumpets', m, t, dd, v + (6 if full else 0), porch, 0.5)
            blow('clarinets', m - 12, t, dd, v - 10, -0.2, 0.3)
            o.play('violins', m, t, 0.1 if dd < 0.45 else dd * 0.95, v - 8, 0.25, 0.3 if full else 0.22)
            if dd >= 0.8:
                o.play('glock', m, t, dd, v - 26, porch, 0.12)
    for t, dd, m, v, h, _ in HAR:
        s, n, k = sec(t)
        if s == 'verse' and n < 2:
            blow('horns', m, t, dd, v - 12, -0.3, 0.32)
        else:
            blow('horns', m, t, dd, v - 4, -0.3, 0.45)
            if n >= 2:
                blow('trombones', m - 12, t, dd, v - 12, 0.15, 0.28)
    for t, dd, m, v, h, _ in BASS:
        hold = dd > 0.6
        o.play('tuba', m, t, dd if hold else 0.1, v - 2, 0.0, 0.5)
        o.play('basses', m, t, dd if hold else 0.1, v - 10, 0.1, 0.35)
    for t, dd, m, v, h, _ in CHD:
        M.add('piano', piano.play(m, v - 14, dur=min(dd, 0.25) if dd < 0.6 else dd, release=0.15), t, 0.5, 0.15)
    # sleigh bells: every beat, eighths in the choruses
    beats = list(BEATS)
    for i, t in enumerate(beats):
        s, n, k = sec(t)
        if s == 'sting':
            continue
        M.add('sleigh', sleigh.play(100 if i % 2 == 0 else 84), t, 0.5, 0.25 * np.sin(i))
    for b in range(C1, TAG + 2):
        s, n, k = where(BAR[b] + 0.01)
        if s == 'chorus':
            for q in range(4):
                M.add('sleigh', sleigh.play(66), BAR[b] + (q + 0.5) * (BAR[b + 1] - BAR[b]) / 4, 0.32, -0.2)
    # the sleigh comes in: a roll of bells moving in from the free end of Right, a cymbal as it lands
    t, k = 0.0, 0
    while t < BAR[IN + 3]:
        u = t / BAR[IN + 3]
        M.add('sleigh', sleigh.play(int(60 + 40 * u)), t, 0.25 + 0.2 * u, H.pan(H.L - (H.L - S0) * u))
        t += 0.105 + 0.02 * np.sin(k)
        k += 1
    o.hit('cymbal swell', BAR[IN + 2] - 0.9, 90, gain=0.22)
    for t0, t1, d0, d1, kind in moves:
        if kind == 'hop':
            o.hit('hoof soft', t1, 80, gain=0.35, pan=H.pan(d1), fx=True)
            M.add('sleigh', sleigh.play(78), t1, 0.3, H.pan(d1))
    # the hooves: claves as each lands in the first verse
    v1 = [n for n in MEL if V1 <= bar_of(n[0] + 1e-4) < C1]
    step = (S0 - 45 - (H.porch + 60)) / len(v1)
    for i, n in enumerate(v1):
        land = n[0] + min(n[1], 0.24)
        pos = S0 - 45 - step * (i + 1)
        M.add('claves', claves.play(92), land, 0.5, H.pan(pos))
        M.add('claves', claves.play(70), land + 0.06, 0.35, H.pan(pos + 34))
    for c in (C1, C2, C3):
        clicks = in_bar(c + 5)
        for q, n in enumerate(clicks):                  # click! click! click!
            at = (H.mid('Left'), H.porch, H.mid('Right'))[q % 3]
            M.add('claves', claves.play(118), n[0], 0.9, H.pan(at))
            o.hit('triangle', n[0], 88, gain=0.14, pan=H.pan(at))
    for bb in (C1 + 6, C2 + 6, C3 + 6, TAG):        # down the chimney: a harp glissando
        notes = in_bar(bb)
        t0, t1 = notes[0][0], notes[-1][0] + notes[-1][1]
        up = 2 if bb >= C3 else 0
        scale = [77, 76, 74, 72, 70, 69, 67, 65, 64, 62, 60, 58, 57, 55, 53]
        for q, mm in enumerate(scale):
            o.play('harp', mm + up, t0 + q * (t1 - t0) * 0.85 / len(scale), 0.5, 88 - 2 * q, porch, 0.45)
    # fireworks and the tubular bells of the last chorus
    for b in range(C3, TAG, 2):
        M.add('bells', bells.play(67 if (b - C3) % 4 else 74, 96), BAR[b], 0.45, porch)
    last = in_bar(C3 + 7)[-1][0]
    for q in range(3):
        o.hit('timpani', last + 0.08 * q, 108 - 6 * q, pitch=-2 * q, gain=0.32, pan=(-0.6, 0.0, 0.6)[q])
    o.hit('crash', last, 104, gain=0.3)
    o.hit('timpani roll', BAR[LIFT], 96, gain=0.32, pitch=0)
    o.hit('cymbal swell', BAR[LIFT] + 0.5, 100, gain=0.28)
    o.hit('crash', BAR[V3], 100, gain=0.25)
