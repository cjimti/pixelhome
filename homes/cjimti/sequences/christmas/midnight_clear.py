"""It Came Upon the Midnight Clear: Willis's carol in four verses, angels gliding along the roofline under a clear sky of stars.

Midnight blue and silver. The house is a clear night sky, deep blue with slow swells moving through it and silver stars
twinkling on every run, more of them as the song goes on. An angel is a white light with silver wings beating on
either side of it and a glittering silver tail.

In the first verse an angel comes in from the free end of Right at the start of every line and glides along the
roofline to its place, one in the middle of Porch Front, two either side of it and the last all the way round on
Left, where each stays hovering as a halo, a soft chime as it settles; every note of the tune sets a glint on its
wings. In the second verse ("Still through the cloven skies they come") the four rise away in glitter and the
angels come out from the porch, one a bar, gliding to the two ends of the house in turn with long tails. The third
verse is the quiet one: the sky darkens, a light silver snow falls, and eight angels stand along the runs as halos
that breathe, each brightening in turn on the tune's notes. Glitter rises over the house into the fourth verse, a
step higher and brighter: on every line two angels set out from the two ends and cross over the porch, rings of
silver leave the porch, and the stars shimmer over the whole house.

Each verse's "Peace on the earth" has its own light: a silver ring from the porch in the first verse, a shimmering
wave that spreads out from the porch and back in the second, the whole sky breathing in the third, and rings on
every note in the fourth with the house flashing silver. In the tag, four angels glide in from the ends to the
middle of Porch Front and become one star; on the last note a ring of silver goes out from it over the house and
the sky fades round the star.

The music is our arrangement of Willis's tune (midnight_clear.notes, transcribed to midnight_clear.musicxml and timed
into midnight_clear.score.json): a harp rocking in quavers throughout; the tune on flute and harp (a clarinet an octave
below) in the first verse, violins with piano in the second, clarinet in the quiet third with horns holding the chords,
and horns and trumpets in the fourth over the organ, with timpani and tubular bells. render() and score() read the same
notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, hash01, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH18'
TITLE = 'It Came Upon the Midnight Clear'
KIND = 'show'
DESCRIPTION = ("Willis's carol in four verses, in midnight blue and silver: angels glide along the roofline, gather "
               "over the porch and cross the house under a clear sky of twinkling stars.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.5, 2)
MEL, HAR, BASS, CHD, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Arp'))
VERSES = (3, 19, 35, 52)
LIFT, TAG, LAST = 51, 68, 71
PEACE = 8                                                  # "Peace on the earth", bar 8 of the verse (from 0)

NIGHT = hexc('#0a1c66')
DEEP = hexc('#06104a')
SILVER = hexc('#c8d8ff')
WHITE = hexc('#f2f6ff')
ICE = hexc('#8cb8ff')


def where(t):
    """(verse 0..3, bar within it), or ('in'|'lift'|'tag', bar within it)."""
    b = bar_of(t)
    if b < VERSES[0]:
        return 'in', b - 1
    if b >= TAG:
        return 'tag', b - TAG
    if b == LIFT:
        return 'lift', 0
    v = max(i for i, v0 in enumerate(VERSES) if b >= v0)
    return v, b - VERSES[v]


def bt(v, r):
    return BAR[VERSES[v] + r]


def notes_in(t0, t1):
    return [n for n in MEL if t0 - 1e-6 <= n[0] < t1 - 1e-6]


def glide(t, t0, t1, d0, d1):
    """Where a gliding angel is at t: eased from d0 at t0 to d1 at t1 (None outside)."""
    if t < t0 or t > t1:
        return None
    u = (t - t0) / (t1 - t0)
    u = u * u * (3 - 2 * u)
    return d0 + (d1 - d0) * u


def arrivals(H):
    """The first verse's angels: (start, arrive, target) for each line, all in from the free end of Right."""
    targets = [H.porch, H.porch - 0.55 * H.porch_half, H.porch + 0.55 * H.porch_half, H.mid('Left')]
    return [(bt(0, 4 * k), bt(0, 4 * k + 3) + 0.5 * (bt(0, 4 * k + 4) - bt(0, 4 * k + 3)), targets[k])
            for k in range(4)]


# Angels circle the balls, one each, a white light with a silver tail. They brighten on the tune, sing in turn in the hushed
# third verse, and "Peace on the earth" opens over all three.
BALL_GLOW = [ICE, NIGHT * 2]
BALLS = [(0, balls.stars([SILVER, WHITE], 0.3, 0.8)),
         (BAR[VERSES[0]], balls.orbit([WHITE], 4.0, 1, 0.45, 0.95, 1.8), balls.stars([SILVER], 0.25, 0.6), balls.shower('Mel', WHITE, 0.10)),
         (BAR[VERSES[1]], balls.orbit([WHITE, ICE], 3.0, 2, 0.6, 0.95, 2.0), balls.stars([SILVER], 0.3, 0.6), balls.shower('Mel', WHITE, 0.12)),
         (BAR[VERSES[2]], balls.toll('Mel', [ICE, SILVER], 1.1, 0.75, turn=True), balls.snow(SILVER, 0.10, 0.3, 0.7)),
         (BAR[LIFT], balls.rise([NIGHT * 2, ICE, WHITE], WHITE), balls.glitter(WHITE, 0.10)),
         (BAR[VERSES[3]], balls.orbit([WHITE, SILVER], 2.0, 3, 0.6), balls.stars([SILVER, ICE], 0.45, 0.8), balls.shower('Mel', WHITE, 0.25))]
for _k, _v in enumerate(VERSES):
    BALLS += [(BAR[_v + PEACE], balls.ripple('Mel', [WHITE, ICE], speed=1.6, tau=1.2, lv=0.8 + 0.06 * _k), balls.stars([SILVER], 0.3 + 0.05 * _k, 0.7)),
              (BAR[_v + PEACE + 4], balls.climb('Mel', [NIGHT * 2, ICE, WHITE], tau=1.8), balls.stars([SILVER], 0.3, 0.7), balls.shower('Mel', WHITE, 0.10 + 0.05 * _k))]
BALLS += [(BAR[TAG], balls.stars([SILVER, WHITE], 0.45, 0.9), balls.glitter(WHITE, 0.03))]


def render(G, seed=18):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L = H.m, H.d, H.j, H.L
    N = G.N
    whole = np.ones(N)
    house = (j >= 0).astype(float)
    side = m['Side']
    from_porch = np.abs(d - H.porch)
    sky = Twinkle(N, seed, rate=0.5)
    sky2 = Twinkle(N, seed + 1, rate=0.9)
    star_rank = hash01(np.arange(N), seed, 2)
    gl = Glitter(N, seed + 3, rate=10.0)
    snow = Glitter(N, seed + 4, rate=3.0)
    tw = Twinkle(N, seed + 5, rate=1.4)
    breath = decay(t_all, [n[0] for n in MEL], 0.7)
    lw, rw = H.b['Left'] - H.a['Left'], H.b['Right'] - H.a['Right']

    def angel(head, way, t, lvl=1.0, tail_len=160.0, ph=0.0):
        """An angel at path distance head flying `way`: a white body, silver wings beating, a glittering tail."""
        body = np.exp(-((d - head) / 5.0) ** 2)
        span = 15 + 7 * np.sin(2 * np.pi * 1.6 * t + ph)
        wings = np.exp(-((np.abs(d - head) - span) / 5.5) ** 2)
        _, tail = comet(d, head, tail_len, way, 5.0)
        tail = tail * (np.abs(d - head) > span)
        return (light(WHITE, lvl * body) + light(SILVER, lvl * 0.75 * wings)
                + light(SILVER, lvl * tail * (0.15 + 0.85 * gl(t, 0.55, 1.6))))

    def halo(c, t, lvl, ph):
        """A hovering angel: bobbing a little, wings beating slowly."""
        head = c + 5 * np.sin(0.9 * t + ph)
        body = np.exp(-((d - head) / 5.0) ** 2)
        span = 13 + 5 * np.sin(2 * np.pi * 0.7 * t + ph)
        wings = np.exp(-((np.abs(d - head) - span) / 6.0) ** 2)
        glow = np.exp(-((d - head) / 40.0) ** 2)
        return light(WHITE, lvl * body) + light(SILVER, lvl * (0.6 * wings + 0.18 * glow))

    arr = arrivals(H)
    v1_notes = notes_in(bt(0, 0) - 0.4, bt(1, 0) - 0.4)
    # verse 2: an angel a bar from the porch, out to the ends in turn
    v2_launch = [(bt(1, r), 1 if r % 2 == 0 else -1, r % 4 == 3) for r in range(12)]
    v2_launch += [(bt(1, r), w, True) for r in range(12, 16) for w in (1, -1)]       # the last line, both ways
    # verse 3: eight halos along the runs, one appearing a bar
    h3 = np.array([H.a['Right'] + 0.7 * rw, H.a['Left'] + 0.3 * lw, H.mid('Porch Right'), H.mid('Porch Left'),
                   H.porch + 0.5 * H.porch_half, H.porch - 0.5 * H.porch_half, H.a['Right'] + 0.25 * rw,
                   H.a['Left'] + 0.75 * lw])
    h3_t = np.array([bt(2, r) for r in range(8)])
    h3_ph = hash01(np.arange(8), seed, 9) * 6.28
    v3_notes = notes_in(bt(2, 0) - 0.4, BAR[LIFT] - 0.4)
    v3_t = np.array([n[0] for n in v3_notes])
    # verse 4: two angels a line, crossing over the porch from the two ends
    a_left = H.a['Left']
    v4_lines = [(bt(3, 4 * k), bt(3, 4 * k + 4)) for k in range(4)]
    # each verse's "Peace on the earth"
    peace = [bt(v, PEACE) for v in range(4)]
    peace4 = notes_in(bt(3, PEACE), bt(3, PEACE + 1))
    # the tag: four angels in to the porch, one star
    tag0, tagN = BAR[TAG], BAR[LAST]
    tag_from = [L, a_left, H.a['Right'] + 0.5 * rw, H.a['Left'] + 0.5 * lw]

    for f in range(F):
        t = t_all[f]
        v, r = where(t)
        vi = v if isinstance(v, int) else (-1 if v == 'in' else (2.5 if v == 'lift' else 4))
        dusk = smoothstep(0, 3.0, t) * (1 - smoothstep(END + 0.2, D, t))

        # the sky: deep blue with slow swells moving through it; silver stars, more of them as the song goes on
        dark3 = 1 - 0.25 * (v == 2)
        bright4 = 1 + 0.4 * (vi >= 3)
        swell = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 900.0 - t / 11.0)) * np.sin(2 * np.pi * (d / 370.0 + t / 17.0))
        fr = light(NIGHT, (0.09 + 0.12 * swell) * whole * dusk * dark3 * bright4)
        fr += light(DEEP, 0.05 * whole * dusk)
        share = np.clip(0.25 + 0.75 * (t - BAR[1]) / (bt(0, 4) - BAR[1]), 0.25, 1.0) * (0.75 if v == 2 else 1.0)
        share = share + 0.25 * (vi >= 3)
        on = (star_rank < 0.55 * share).astype(float)
        fr += light(SILVER, (0.45 + 0.12 * (vi >= 3)) * sky(t, 0.16) * on * dusk)
        fr += light(WHITE, 0.6 * sky2(t, 0.03) * on * dusk)

        # ---- verse 1: an angel a line, in from the free end of Right to its place, hovering there ----
        if v == 0 or (v == 1 and r < 2):
            for k, (t0, t1, c) in enumerate(arr):
                pos = glide(t, t0, t1, L, c)
                if pos is not None:
                    fr += angel(pos, -1, t, 1.0, 180.0, k)
                elif t > t1:
                    settle = np.exp(-(t - t1) / 0.6)
                    lvl = 0.75 + 0.5 * settle
                    if v == 1:                              # the second verse: they rise away in glitter
                        u = (t - bt(1, 0)) / (bt(1, 2) - bt(1, 0))
                        lvl *= 1 - smoothstep(0, 1, u)
                        fr += light(SILVER, gl(t, 0.9 * (1 - u) * np.exp(-((d - c) / (20 + 90 * u)) ** 2)))
                    fr += halo(c, t, lvl, k) + light(WHITE, 0.8 * settle * ring(d, c, 120 * (t - t1), 8))
            # every note a glint on the wings of the angel in flight (or the last to settle)
            if v == 0:
                k = min(max(r // 4, 0), 3)
                t0, t1, c = arr[k]
                pos = glide(t, t0, t1, L, c) if t <= t1 else c
                kick = decay(np.array([t]), [n[0] for n in v1_notes], 0.35)[0]
                fr += light(WHITE, gl(t, 0.9 * kick * np.exp(-((d - pos) / 45.0) ** 2)))

        # ---- verse 2: angels out from the porch, a bar apiece, to the two ends in turn ----
        if v == 1:
            for t0, way, ice in v2_launch:
                age = t - t0
                if 0 <= age < 6.5:
                    head = H.porch + way * 260 * age
                    if head < 0 or head > L:
                        continue
                    fade = 1 - smoothstep(5.0, 6.5, age)
                    fr += angel(head, way, t, fade, 230.0, t0)
                    if ice:                                 # every fourth (and the last line's) trails ice blue
                        _, tl = comet(d, head, 320.0, way, 5.0)
                        fr += light(ICE, 0.5 * fade * tl * (0.4 + 0.6 * tw(t, 0.6)))
                if 0 <= age < 0.8:                          # each leaves the porch with a flash
                    fr += light(WHITE, 0.7 * np.exp(-age / 0.25) * np.exp(-(from_porch / 25.0) ** 2))

        # ---- verse 3: halos standing along the runs, breathing, brightening in turn on the notes; snow ----
        if v == 2:
            for k in range(8):
                if t >= h3_t[k]:
                    hit = v3_t[k::8]
                    flare = decay(np.array([t]), hit, 0.6)[0] if len(hit) and t >= hit[0] else 0.0
                    come = smoothstep(h3_t[k], h3_t[k] + 1.0, t)
                    c = h3[k] + 18 * np.sin(0.35 * t + h3_ph[k])          # drifting a little along the run
                    fr += halo(c, t, come * (0.55 + 0.2 * np.sin(1.3 * t + h3_ph[k]) + 0.5 * flare), h3_ph[k])
                    fr += light(SILVER, gl(t, 0.8 * flare * np.exp(-((d - c) / 35.0) ** 2)))
                    if len(hit) and t >= hit[0]:                          # and a small ring as it brightens
                        a = t - hit[np.searchsorted(hit, t, side='right') - 1]
                        fr += light(ICE, 0.7 * ring(d, c, 25 + 70 * a, 7) * np.exp(-a / 0.6))
            fr += light(SILVER, 0.7 * snow(t, 0.07 * whole, 1.5))

        # ---- the lift: glitter rising over the whole house ----
        if v == 'lift' or (v == 3 and r == 0):
            u = np.clip((t - BAR[LIFT]) / (bt(3, 0) - BAR[LIFT]), 0, 1.3)
            fr += light(SILVER, gl(t, 0.5 * min(u, 1) * (1 - smoothstep(1.0, 1.3, u)) * whole))
            fr += light(ICE, 0.25 * min(u, 1) * (1 - smoothstep(1.0, 1.3, u)) * whole * tw(t, 0.5))

        # ---- verse 4: two angels a line from the two ends, crossing over the porch; rings; shimmering stars ----
        if v == 3:
            fr += light(SILVER, 0.36 * tw(t, 0.32) * (house + side))
            fr += light(ICE, 0.12 * (0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / 500.0 - t / 4.0))) * whole)
            for k, (t0, t1) in enumerate(v4_lines):
                a = t - t0
                if 0 <= a < (t1 - t0) + 1.0:
                    u = a / (t1 - t0)
                    fade = 1 - smoothstep(1.0, 1.0 + 1.0 / (t1 - t0), u)
                    fr += angel(L - (L - a_left) * u, -1, t, fade, 220.0, k)
                    fr += angel(a_left + (L - a_left) * u, 1, t, fade, 220.0, k + 0.5)
                if 0 <= a < 3.5:
                    fr += light(WHITE, ring(d, H.porch, 420 * a, 24) * np.exp(-a / 1.5))
                    fr += light(ICE, ring(d, H.porch, 260 * a, 18) * np.exp(-a / 1.3))
                    fr += light(SILVER, gl(t, 0.5 * np.exp(-a / 1.2) * smoothstep(420 * a + 30, 420 * a - 30,
                                                                                 from_porch)))

        # ---- "Peace on the earth": each verse its own ----
        if isinstance(v, int) and PEACE <= r < PEACE + 4:
            a = t - peace[v]
            if v == 0 and a < 4.5:
                fr += light(WHITE, ring(d, H.porch, 240 * a, 24) * np.exp(-a / 1.8))
                fr += light(ICE, 0.8 * ring(d, H.porch, 150 * a, 18) * np.exp(-a / 1.5))
                fr += light(SILVER, gl(t, 0.5 * np.exp(-a / 1.5) * smoothstep(240 * a + 30, 240 * a - 30, from_porch)))
            elif v == 1:
                span_ = bt(1, PEACE + 4) - peace[1]
                u = a / span_
                reach = 1300 * np.sin(np.pi * min(u, 1))         # out from the porch and back in
                inside = smoothstep(reach + 40, reach - 40, from_porch)
                edge = np.exp(-((from_porch - reach) / 30.0) ** 2)
                fr += light(SILVER, inside * (0.08 + 0.35 * tw(t, 0.5))) + light(WHITE, 0.7 * edge)
                fr += light(WHITE, gl(t, 0.25 * inside + 0.6 * edge))
            elif v == 2:
                b = 0.5 - 0.5 * np.cos(2 * np.pi * a / 3.2)
                fr += light(ICE, 0.22 * b * whole * (0.4 + 0.6 * tw(t, 0.5)))
                fr += light(SILVER, 0.8 * snow(t, (0.04 + 0.08 * b) * whole, 1.5))
            elif v == 3:
                for n in peace4:
                    a2 = t - n[0]
                    if 0 <= a2 < 3.0:
                        fr += light(WHITE, 0.9 * ring(d, H.porch, 380 * a2, 18) * np.exp(-a2 / 1.2))
                flash = np.exp(-max(a, 0) / 0.8)
                fr += light(SILVER, 0.7 * flash * whole * (0.5 + 0.5 * tw(t, 0.6)))
                fr += light(WHITE, gl(t, 0.3 * flash * whole))

        # ---- the tag: four angels in to the porch; one star; the last ring ----
        if v == 'tag' or t >= tagN:
            fr += light(SILVER, 0.18 * tw(t, 0.3) * (house + side) * (1 - smoothstep(tagN, END + 1.0, t)))
            for k, d0 in enumerate(tag_from):
                t0 = tag0 + 0.5 * k * (BAR[TAG + 1] - tag0)
                pos = glide(t, t0, tagN, d0, H.porch + (12 if k % 2 else -12) * (1 + k // 2))
                if pos is not None:
                    fr += angel(pos, -1 if d0 > H.porch else 1, t, 0.9, 200.0, k)
            gather = smoothstep(tagN - 1.5, tagN, t)
            star = np.exp(-(from_porch / 7.0) ** 2)
            rays = np.exp(-(from_porch / 70.0) ** 2) * m['Porch Front']
            lvl = gather * (1 - smoothstep(END + 1.0, D, t))
            fr += light(WHITE, lvl * star) + light(SILVER, 0.5 * lvl * rays * (0.6 + 0.4 * tw(t, 0.6)))
            if t >= tagN:
                a = t - tagN
                fr += light(WHITE, ring(d, H.porch, 500 * a, 20 + 10 * a) * np.exp(-a / 1.8))
                fr += light(SILVER, gl(t, 0.4 * np.exp(-a / 2.0) * smoothstep(500 * a + 40, 500 * a - 40, from_porch)))

        out[f] = fr * (1 - smoothstep(END + 0.6, D, t)) if t > END + 0.6 else fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp rocking in quavers throughout. The tune: flute (its long notes held) with the harp in the first verse,
    violins with a piano in the second, clarinet in the third with horns holding the chords, horns and trumpets over
    violins in the fourth and the tag, the organ under them with its pedal. Our harmony is on violas, then horns, then
    trombones. The tune is legato: every note is held just into the next. A soft chime as each angel of the first
    verse settles, a cymbal swell into the fourth verse, tubular bells with its rings, and timpani and bells on the last
    note."""
    H = House(G)
    o = Orchestra(M, level=2.1, produced=True)
    man, ped = organ(M, level=1.7 / 3.5, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.3, 'keys')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.26, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.25):
        """Legato, as the carol is sung: every note is held just into the next, so the line connects; only notes too
        short to carry a sustained sample (under a quarter of a second) use the staccato."""
        if dd < short:
            o.play(section, m, t, 0.1, v - 6, pan, gain)
        else:
            o.play(section, m, t, dd + 0.06, v, pan, gain)

    def sec(t):
        v, r = where(t + 0.4)                          # an upbeat belongs to the verse it leads into
        return v
    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s == 0 or s == 'in':
            blow('flutes', m, t, dd, v + 16, -0.3, 1.1)
            o.play('harp', m, t, max(dd, 0.5), v + 2, porch, 0.6)
            blow('clarinets', m - 12, t, dd, v - 6, -0.1, 0.3)
        elif s == 1:
            blow('violins', m, t, dd, v + 8, 0.2, 0.7)
            M.add('piano', piano.play(m, v, dur=max(dd, 0.3), release=0.3), t, 0.75, -0.1)
        elif s == 2:
            blow('clarinets', m, t, dd, v + 12, -0.2, 0.6)
            o.play('harp', m, t, max(dd, 0.5), v - 8, porch, 0.25)
        else:
            blow('horns', m, t, dd, v + 4, -0.3, 0.55)
            blow('trumpets', m, t, dd, v - 2, porch, 0.4)
            blow('violins', m, t, dd, v - 2, 0.25, 0.4)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        if s == 1:
            o.play('violas', m, t, dd * 0.98, v - 18, -0.15, 0.35)
        elif s == 2:
            o.play('horns', m, t, dd * 0.98, v - 22, -0.3, 0.3)
        elif s in (3, 'tag', 'lift'):
            o.play('trombones', m - 12, t, dd * 0.98, v - 8, 0.1, 0.3)
            o.play('horns', m, t, dd * 0.98, v - 10, -0.3, 0.3)
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        full = s in (3, 'tag', 'lift')
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.98, v - (8 if full else 20), -0.2, 0.35)
        if s != 0 and s != 'in':
            o.play('basses', m, t, dd * 0.98, v - (10 if full else 24), 0.2, 0.3)
        if full:
            M.add('pedal', ped.play(m, v - 10, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in CHD:
        s = sec(t)
        if s == 1:
            o.play('violins' if m >= 62 else 'violas', m, t, dd * 0.98, v - 30, 0.0, 0.25)
        elif s == 2:
            o.play('horns', m, t, dd * 0.98, v - 30, -0.3, 0.22)
            o.play('violas', m, t, dd * 0.98, v - 30, 0.1, 0.2)
        elif s in (3, 'tag', 'lift'):
            M.add('organ', man.play(m, v - 14, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in ARP:
        s = sec(t)
        quiet = 12 if s in (0, 'in', 2) else 8
        o.play('harp', m, t, max(dd, 0.6), v - quiet, 0.35, 0.45)
    # the first verse's angels: a soft chime as each settles
    for k, (t0, t1, c) in enumerate(arrivals(H)):
        o.hit('triangle', t1, 62 + 4 * k, gain=0.12, pan=H.pan(c))
    o.hit('cymbal swell', BAR[LIFT] - 0.6, 96, gain=0.28)
    o.hit('timpani roll', BAR[LIFT], 90, pitch=-2, gain=0.25)
    for k in range(4):
        M.add('bells', bells.play((72, 67, 69, 72)[k], 92), bt(3, 4 * k), 0.45, porch)
    o.hit('timpani', bt(3, 0), 104, pitch=0, gain=0.3)
    o.hit('timpani', bt(3, PEACE), 100, pitch=2, gain=0.25)
    o.hit('timpani roll', BAR[LAST] - 0.8, 96, pitch=0, gain=0.28)
    M.add('bells', bells.play(72, 100), BAR[LAST], 0.5, porch)
    M.add('bells', bells.play(67, 90), BAR[LAST] + 0.04, 0.35, -0.3)
    o.hit('triangle', BAR[LAST] + 0.02, 80, gain=0.18, pan=porch)
