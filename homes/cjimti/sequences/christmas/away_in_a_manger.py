"""Away in a Manger: Kirkpatrick's Cradle Song in three verses, a lullaby of soft red and green bulbs rocking gently
along the house, and the stars looking down over the porch.

The roofline is strung with big old bulbs, red and green by turns, each twinkling slowly on its own, and the whole
string rocks like a cradle: a soft swell of light sways from one end of the house to the other and back, once a bar.
Every note of the tune warms the bulbs at its own place, low notes out at the ends of the wings and high notes in by
the porch, so the melody can be watched rising and falling. The song begins with a red glow in the middle of Porch
Front, the manger; in the first verse the bulbs come on one at a time, a note at a time, out from the porch to the ends
of the house, and on "The stars in the bright sky looked down where he lay" stars come out over the porch, twinkling
on Porch Front around a bright one over the manger. Whenever the song comes back to that line the stars look down:
glints of starlight slide down Porch Left and Porch Right towards the street.

In the second verse two soft comets rock to and fro along Left and Right, a swing a bar, green and red, with glitter
in their tails, and a slow ring leaves the star at the start of every line. The third verse, a step higher, is the
fullest: the red bulbs and the green bulbs rock against each other, one set swelling as the other rests, gentle glitter
over them, and a ring of light leaves the star on every long note. In the tag the bulbs go out one at a time from the
ends of the house in to the porch, leaving the stars and the manger, and the star over the manger is the last light.

The music is our arrangement of Kirkpatrick's tune (away_in_a_manger.notes, transcribed to away_in_a_manger.musicxml
and timed into away_in_a_manger.score.json): a harp rocking in eighths under the tune on clarinet, then violins with a
low flute, then oboe and violins with horns beneath, cellos holding the bass and a soft glockenspiel on the stars.
render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, perc, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, ring

CODE = 'CH20'
TITLE = 'Away in a Manger'
KIND = 'show'
DESCRIPTION = ("Kirkpatrick's Cradle Song in three verses: soft red and green bulbs rocking like a cradle along the "
               "house, every note warming its own bulbs, and the stars looking down over the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.5, 2)
MEL, HAR, BASS, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Arp'))
V1, V2, LIFT, V3, TAG, LAST = 3, 19, 35, 36, 52, 55
STARTS = [('intro', 1), ('v1', V1), ('v2', V2), ('lift', LIFT), ('v3', V3), ('tag', TAG)]
VERSES = {'v1': V1, 'v2': V2, 'v3': V3}

RED = hexc('#ff1a0c')
GREEN = hexc('#00c83c')
STAR = hexc('#fff2d8')
MANGER = hexc('#ff2a10')


def sec(t):
    return sections(STARTS, bar_of(t))


def stars_bars():
    """When the stars look down: "The stars in the bright sky looked down where he lay" in each verse."""
    return [(BAR[b + 8], BAR[b + 10]) for b in (V1, V2, V3)]


# The balls rock like cradles, light swaying side to side once a bar, red and green by turns; the stars look down over them
# and slide away, and a small red glow stays inside.
BALL_GLOW = [RED, GREEN]
_rock = lambda bar, cols, lv: balls.toll(balls.beats(BAR, bar, 1), cols, 2.2, lv)
_stars = lambda: (balls.snow(STAR, 0.14, 0.3, 0.85), balls.ember([MANGER], 0.9))
BALLS = [(0, balls.ember([MANGER], 0.9)),
         (BAR[V1], balls.gather([RED, GREEN], 0.8, 0.0, 1.0, BAR[V1 + 8] - BAR[V1]), balls.ember([MANGER], 0.8, 'Mel')),
         (BAR[V1 + 8], *_stars()), (BAR[V1 + 12], _rock(V1, [RED, GREEN], 0.8), balls.bulbs([RED, GREEN], 0.55, 'Mel')),
         (BAR[V2], balls.orbit([GREEN, RED], BAR[2] - BAR[1], 2, 0.3, 0.9, 2.2), balls.bulbs([RED, GREEN], 0.5)),
         (BAR[V2 + 8], *_stars()), (BAR[V2 + 12], _rock(V1, [GREEN, RED], 0.85), balls.bulbs([RED, GREEN], 0.55, 'Mel')),
         (BAR[LIFT], balls.rise([RED, STAR, GREEN], STAR, 0.8)),
         (BAR[V3], balls.climb('Mel', [RED, STAR, GREEN], tau=2.0, lv=0.9), balls.bulbs([RED, GREEN], 0.6), balls.glitter(STAR, 0.02, 2.0)),
         (BAR[V3 + 8], *_stars(), balls.stars([STAR], 0.25, 0.8, 0.5)),
         (BAR[V3 + 12], balls.halves(balls.beats(BAR, V3, 1), RED, GREEN, 0.8, 2.0), balls.glitter(STAR, 0.02, 2.0)),
         (BAR[TAG], balls.ember([MANGER], 0.9), balls.stars([STAR], 0.2, 0.7, 0.4))]


def render(G, seed=20):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    N = G.N
    from_porch = np.abs(d - H.porch)
    # the bulbs: big soft spots every 18 units, red and green by turns, each twinkling on its own
    k_bulb, bulb = H.bulbs(18.0, 9.5)
    kb = k_bulb - k_bulb.min()
    nb = kb.max() + 1
    is_red = (k_bulb % 2 == 0)
    bcol = np.where(is_red[:, None], RED, GREEN)
    btw = Twinkle(nb, seed, rate=0.35)
    bulb_d = np.array([d[kb == i].mean() if (kb == i).any() else 0 for i in range(nb)])
    order_out = np.abs(bulb_d - H.porch)                        # bulbs light out from the porch
    rank_out = np.argsort(np.argsort(order_out)) / max(nb - 1, 1)
    bulb_red = np.zeros(nb, bool)
    bulb_red[kb] = is_red
    # the stars over the porch, between the bulbs on Porch Front, and the star over the manger
    star_pts = m['Porch Front'] * (bulb < 0.12) * (np.arange(N) % 2 == 0) * (from_porch > 12)
    star_tw = Twinkle(N, seed + 1, rate=0.3)
    stars_far = (m['Porch Left'] + m['Porch Right']) * (bulb < 0.12) * (np.arange(N) % 3 == 0) * (H.back > 0.4)
    star_core = np.exp(-(from_porch / 4.0) ** 2) * m['Porch Front']
    manger = np.clip(np.exp(-(from_porch / 16.0) ** 2) - star_core, 0, 1) * m['Porch Front'] * (bulb < 0.5)
    gl = Glitter(N, seed + 2, rate=3.0)
    dust = Glitter(N, seed + 3, rate=5.0)
    looks = stars_bars()
    t_stars = BAR[V1 + 8]
    # the melody: where each note sits on the house (low at the wing ends, high by the porch)
    starts = np.array([n[0] for n in MEL])
    lo, hi = min(n[2] for n in MEL), max(n[2] for n in MEL)
    long_notes = [n[0] for n in MEL if sec(n[0])[0] in ('v3',) and n[1] > 1.0]
    v1_notes = [n[0] for n in MEL if sec(n[0])[0] == 'v1']
    line_starts = [BAR[V2 + 4 * i] for i in range(4)]
    bars_t = np.array([BAR[b] for b in sorted(BAR)])

    def over(fr, col, lvl):
        a = np.clip(lvl, 0, 1)
        return fr * (1 - a)[:, None] + light(col, a)
    for f in range(F):
        t = t_all[f]
        name, p = sec(t)
        # the rocking: one swing a bar
        bi = np.searchsorted(bars_t, t, side='right') - 1
        bi = max(bi, 0)
        bdur = (bars_t[min(bi + 1, len(bars_t) - 1)] - bars_t[bi]) or 2.7
        ph = bi + (t - bars_t[bi]) / bdur
        rock = np.sin(np.pi * (ph - 0.5))
        pos = 0.7 * rock
        sway = 0.35 + 0.75 * np.exp(-((H.x - pos) / 0.6) ** 2)
        # how many bulbs are lit: out from the porch through the first half of verse 1, back in through the tag
        if t < BAR[V1]:
            lit_u = 0.0
        elif name == 'v1':
            k = int(np.searchsorted(v1_notes, t + 1e-6, side='right'))
            lit_u = min(1.0, k / 28.0)
        else:
            lit_u = 1.0
        if name == 'tag' or t >= BAR[TAG]:
            lit_u = 1.0 - smoothstep(BAR[TAG], END - 1.5, t)
        on_b = np.clip((lit_u - rank_out) * 12 + 1, 0, 1) if lit_u < 1 else np.ones(nb)
        if lit_u <= 0:
            on_b = np.zeros(nb)
        base = 0.48 + 0.42 * btw(t, 0.55)
        if name == 'v3':                                       # red and green rocking against each other
            swing = 0.5 + 0.5 * rock
            set_r = 0.2 + 0.8 * swing ** 1.5
            set_g = 0.2 + 0.8 * (1 - swing) ** 1.5
            base = base * np.where(bulb_red, set_r, set_g) * 1.5
        lvl_b = on_b * base
        lvl = lvl_b[kb] * bulb * sway
        # every note warms the bulbs at its place
        kn = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        for n in MEL[max(0, kn - 3):kn + 1]:
            age = t - n[0]
            if age < 0 or age > 3.0:
                continue
            h = 0.08 + 0.85 * (n[2] - lo) / max(hi - lo, 1)
            at = np.exp(-((j - h) / 0.07) ** 2) * (j >= 0)
            e = min(age / 0.12, 1.0) * np.exp(-age / 0.9)
            lvl = lvl + 0.7 * e * at * bulb * (on_b[kb] > 0.5)
        lvl = lvl * (1 - smoothstep(END - 0.4, END + 1.0, t))
        fr = bcol * perc(np.clip(lvl, 0, 1))[:, None]
        sparkle = 0.85 * gl(t, (0.06 + (0.12 if name == 'v3' else 0)) * (lvl > 0.1), sharp=2.0)
        fr += bcol * perc(sparkle)[:, None]
        # the manger: a red glow in the middle of Porch Front
        mg = smoothstep(0.3, 3.0, t) * (1 - smoothstep(END + 0.5, D, t))
        fr += light(MANGER, (0.5 + 0.08 * np.sin(2 * np.pi * t / 5.0)) * mg * manger)
        # the stars come out on "The stars in the bright sky", and stay
        s_on = smoothstep(t_stars, t_stars + 4.0, t) * (1 - smoothstep(END + 0.6, D, t))
        if s_on > 0:
            more = smoothstep(BAR[V3], BAR[V3] + 3.0, t) * (1 - smoothstep(BAR[TAG], END, t))
            pts = star_pts + more * stars_far
            fr += light(STAR, 0.8 * s_on * star_tw(t, 0.55) * pts)
            core = s_on * (0.75 + 0.1 * np.sin(2 * np.pi * t / 3.3))
            if name == 'v3':
                core += 0.15
            fr += light(STAR, core * star_core)
        # the stars look down: glints of starlight down the porch runs towards the street
        for t0, t1 in looks:
            if t0 <= t < t1 + 2.0:
                for q in range(4):
                    tq = t0 + q * (t1 - t0) / 4
                    a = t - tq
                    if 0 <= a < 2.2:
                        head = 1.0 - a / 1.8                    # from the back of the porch to the street
                        core_g, tail = comet(H.back, head, 0.25, -1, 0.04)
                        runs = m['Porch Left'] + m['Porch Right']
                        fade = np.exp(-a / 1.2)
                        fr += light(STAR, 0.75 * fade * core_g * runs)
                        fr += light(STAR, 0.5 * dust(t, 0.6 * fade * tail * runs, sharp=1.5))
        # verse 2: two comets rock to and fro along the wings, a ring from the star at every line
        if name == 'v2' or (name == 'lift'):
            env = smoothstep(BAR[V2], BAR[V2] + 2.0, t) * (1 - smoothstep(BAR[LIFT], BAR[V3], t))
            for run, c, sgn in (('Left', GREEN, 1), ('Right', RED, -1)):
                mid, half = H.mid(run), 0.42 * (H.b[run] - H.a[run])
                head = mid + sgn * half * rock
                vel = np.cos(np.pi * (ph - 0.5)) * sgn
                way = 1 if vel >= 0 else -1
                core_c, tail = comet(d, head, 120.0, way, 6.0)
                mm = m[run]
                fr = over(fr, c, env * mm * (core_c + 0.8 * tail * (0.45 + 0.55 * dust(t, 0.7, sharp=1))))
            for t0 in line_starts:
                a = t - t0
                if 0 <= a < 5.0:
                    rg = ring(d, H.porch, 160 * a, 36.0) * np.exp(-a / 2.2)
                    fr = over(fr, GREEN, 0.95 * rg * (0.5 + 0.5 * dust(t, 0.7, sharp=1)) * (from_porch > 8))
        # verse 3: a ring of light leaves the star on every long note
        for i, t0 in enumerate(long_notes):
            a = t - t0
            if 0 <= a < 4.0:
                rg = ring(d, H.porch, 200 * a, 34.0) * np.exp(-a / 1.8)
                c = RED if i % 2 else GREEN
                fr = over(fr, c, 0.95 * rg * (from_porch > 8) * (0.5 + 0.5 * dust(t, 0.7, sharp=1)))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp rocking in eighths under the tune: clarinet in the first verse, violins with a flute below them in the
    second, oboe and violins in the third with horns holding a line beneath, and clarinet again for the tag. Cellos hold
    the bass (soft basses joining from the second verse), violas hold the harmony in the second verse, and a soft
    glockenspiel touches the stars' line. Every note is held for its length: at this tempo none is short."""
    H = House(G)
    o = Orchestra(M, level=4.0, produced=True)
    porch = H.pan_run('Porch Front')
    for t, dd, mm, v, h, _ in MEL:
        name, p = sec(t)
        v = v - 10
        if name in ('intro', 'v1'):
            o.play('clarinets', mm, t, dd * 0.98, v, -0.1, 0.55)
        elif name in ('v2', 'lift'):
            o.play('violins', mm, t, dd * 0.98, v, 0.15, 0.5)
            o.play('flutes', mm, t, dd * 0.98, v - 10, -0.25, 0.3)
        elif name == 'v3':
            o.play('oboes', mm, t, dd * 0.98, v, 0.1, 0.45)
            o.play('violins', mm, t, dd * 0.98, v - 4, 0.2, 0.38)
        else:
            o.play('clarinets', mm, t, dd * 0.98, v, -0.1, 0.5)
            o.play('violins', mm, t, dd * 0.98, v - 10, 0.2, 0.25)
        if name in VERSES and p in (8, 9):
            o.play('glock', mm, t, dd, v - 14, porch, 0.12)
    for t, dd, mm, v, h, _ in HAR:
        name, p = sec(t)
        if name == 'v2':
            o.play('violas', mm, t, dd * 0.98, v - 22, -0.15, 0.3)
        elif name in ('v3', 'tag'):
            o.play('horns', mm, t, dd * 0.98, v - 20, -0.3, 0.32)
    for t, dd, mm, v, h, _ in BASS:
        name, p = sec(t)
        o.play('cellos', mm + 12 if mm < 43 else mm, t, dd, v - 22, -0.2, 0.4)
        if name not in ('intro', 'v1'):
            o.play('basses', mm, t, dd, v - 24, 0.2, 0.28)
    for t, dd, mm, v, h, _ in ARP:
        o.play('harp', mm, t, max(dd, 0.6), v - 14, 0.35, 0.55)
    M.add('perc', o.hits['triangle'].play(64), BAR[V1 + 8], 0.12, porch)
    M.add('perc', o.hits['triangle'].play(70), BAR[LAST], 0.15, porch)
