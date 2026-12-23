"""O Come, O Come, Emmanuel: Veni Emmanuel in four verses, one more Advent candle lit each verse, every "Rejoice!" blooming gold and white from the porch.

Advent purple and deep blue. Four candles stand on the roofline like an Advent wreath laid along it, one on Right, one
on Left and two either side of the middle of Porch Front: a purple wax body each, dim until it is lit, then a flame
flickering in its middle (flame texture, amber with a hot core) that breathes a little brighter on every note. Under
them the night is deep blue with slow purple swells travelling along the runs and blue stars twinkling.

A drone alone, and the candles stand unlit. The first verse lights the candle on Right with the first note, struck like
a match; the night is lonely and wide, slow lavender stars come out over Left and Right, a soft halo travels out from
the candle every few seconds, and every note sends a violet glimmer drifting away from it along the roofline. The second
verse (O come, thou Rod of Jesse) lights the candle on Left, and on every line violet rods grow out of the lit candles,
further each line, glittering at their tips. The third (O come, thou Dayspring) lights the first porch candle: dark
clouds drift over the house and thin out as a violet dawn rises from the porch, and on "death's dark shadows put to
flight" gold dust flies out from the candles to the ends of the house. The fourth (O come, thou Key of David) lights the
last: the porch opens, a doorway of gold and white light at the middle of Porch Front widening line by line, and on
"make safe the way that leads on high" lights travel in from the two ends of the house to it.

Every "Rejoice! Rejoice!" blooms out from the porch, the first gold with a white edge, the second white with gold dust,
reaching further each verse until the last fills the whole house; the gold and white take the purple's place pixel by
pixel and give it back the same way as they fade; "Emmanuel shall come to thee" settles back as gold dust falling into
the purple. On the last "Israel" a fifth candle, white, is lit in the middle of Porch Front, a last bloom goes out from
it, and the house fades to the five candles.

The music is our arrangement of the tune as Helmore printed it (o_come_emmanuel.notes, transcribed to
o_come_emmanuel.musicxml and timed into o_come_emmanuel.score.json), in free rhythm, every note held into the next: a
solo oboe over a drone of low strings in the first verse, a horn over held strings in the second, violins and flute over
the string choir with a harp in the third, and in the fourth trumpets, horns and violins over the organ and the whole
orchestra, ending on an E major chord. A triangle rings with the Rejoices from the second verse, tubular bells from the
third, timpani in the fourth. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, flame, hash01, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH24'
TITLE = 'O Come, O Come, Emmanuel'
KIND = 'show'
DESCRIPTION = ("Veni Emmanuel in four verses, in Advent purple and deep blue: one more candle lit each verse, and "
               "every Rejoice blooming gold and white out from the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
BAR.setdefault(1, 0.0)
END = EX['seconds']
D = round(END + 3.0, 2)
MEL, HAR, BASS, CHD, DRN = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Drn'))
REJOICE, AFTER = 4, 5                         # the lines of a verse: four, then "Rejoice! Rejoice!", then the last

NIGHT = hexc('#0a1890')
NAVY = hexc('#050c50')
PURPLE = hexc('#6a10c0')
VIOLET = hexc('#a040ff')
WAX = hexc('#5a0aa8')
AMBER = hexc('#ff8a20')
CORE = hexc('#ffd890')
GOLD = hexc('#ffb030')
LAVENDER = hexc('#b080ff')
WHITE = hexc('#fff6ec')


def line_t(v, k):
    """When line k (0..5) of verse v (0..3) starts."""
    return BAR[2 + 6 * v + k]


def line_end(v, k):
    return BAR.get(3 + 6 * v + k, END)


def where(t):
    """(verse, line) at t; (-1, 0) in the drone before the first verse."""
    if t < BAR[2] - 0.05:
        return -1, 0
    i = max(b for b in BAR if BAR[b] <= t + 0.05 and b <= 25)
    return (i - 2) // 6, (i - 2) % 6


def notes_of(v, k):
    t0, t1 = line_t(v, k), line_end(v, k)
    return [n for n in MEL if t0 - 0.05 <= n[0] < t1 - 0.05]


def blooms(v):
    """The two "-joice" notes of a verse's Rejoice line: when each blooms."""
    ns = notes_of(v, REJOICE)
    return [ns[1][0], ns[3][0]]


# Advent candles: a ball is lit each verse, the tree, then Right, then the porch, and "Rejoice!" blooms gold and white out of
# every one that burns; the ones still waiting keep a dim violet glow.
BALL_GLOW = [PURPLE, VIOLET]
_long = sorted({n[0] for n in MEL if n[1] > 1.2})
BALLS = [(0, balls.glow([PURPLE, NIGHT * 1.5], 0.5, 9.0), balls.stars([LAVENDER], 0.10, 0.5, 0.35))]
_bars = sorted(BAR)
for _k, _on in enumerate(('t', 'tr', 'tpr', 'tpr')):
    _v = [q for q in _bars if q > 1][0] + 6 * _k
    _off = ''.join(w for w in 'tpr' if w not in _on)
    _wait = (balls.glow([PURPLE, VIOLET], 0.5, 9.0, who=_off),) if _off else ()
    BALLS += [(BAR[_v], balls.candle([AMBER, CORE], 0.65 + 0.07 * _k, 'Mel', who=_on), *_wait, balls.stars([LAVENDER], 0.15 + 0.05 * _k, 0.6, 0.4)),
              (BAR[_v + 2], balls.ripple('Mel', [VIOLET, LAVENDER], speed=1.5, tau=1.2, lv=0.75, who=_on), balls.candle([AMBER, CORE], 0.6 + 0.07 * _k, 'Mel', who=_on), *_wait),
              (BAR[_v + REJOICE], balls.burst(_long, [GOLD, WHITE], 1.5, who=_on), balls.glow([GOLD, PURPLE], 0.6 + 0.06 * _k, 7.0),
               balls.shower('Mel', WHITE, 0.15 + 0.12 * _k, who=_on))]
    if BAR.get(_v + AFTER) and _k < 3:
        BALLS += [(BAR[_v + AFTER], balls.climb('Mel', [PURPLE, AMBER, CORE], tau=2.0, who=_on), *_wait, balls.stars([LAVENDER], 0.2, 0.6, 0.4))]


def render(G, seed=24):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    N, m, d, j, L = G.N, H.m, H.d, H.j, H.L
    a0 = H.a['Left']
    side = m['Side']
    house = (j >= 0).astype(float)
    whole = house + side
    from_porch = np.abs(d - H.porch)
    lw, rw = H.b['Left'] - H.a['Left'], H.b['Right'] - H.a['Right']
    # the candles: Right, Left, then either side of the middle of Porch Front; the fifth, white, in the middle
    C = np.array([H.a['Right'] + 0.42 * rw, H.a['Left'] + 0.58 * lw,
                  H.porch - 0.55 * H.porch_half, H.porch + 0.55 * H.porch_half])
    C_lit = np.array([MEL[0][0]] + [line_t(v, 0) for v in range(1, 4)])
    W, REACH = 46.0, 20.0                       # half the wax body, and how far a flame licks
    last = MEL[-1]
    t_last = last[0]
    stars = Twinkle(N, seed, rate=0.45)
    tw = Twinkle(N, seed + 1, rate=1.0)
    gl = Glitter(N, seed + 2, rate=9.0)
    dust = Glitter(N, seed + 3, rate=4.0)
    star_on = hash01(np.arange(N), seed, 4)
    mel_t = np.array([n[0] for n in MEL])
    breath = decay(t_all, mel_t, 0.9)
    cloud_ph = hash01(np.arange(8), seed, 5) * 6.28

    def over(fr, col, lvl):
        """Paint col at lvl in place of what is there, so gold and white never sit muddy over the purple."""
        lvl = np.clip(lvl, 0, 1.5)
        a = np.clip(5 * lvl, 0, 1)
        return fr * (1 - a)[:, None] + light(col, lvl)

    def sparkle(fr, col, g):
        """Glitter that replaces the pixels it lands on."""
        return fr * (1 - np.clip(4 * g, 0, 1))[:, None] + light(col, g)

    def candle(fr, t, k, c, lit_at, colour=AMBER, core=CORE, f=0, shimmer=None):
        """A candle at c: its purple wax, and once lit at lit_at its flame. Worked out only on the pixels near it."""
        idx = np.flatnonzero(np.abs(d - c) < 160)
        dist = np.abs(d[idx] - c)
        sub = fr[idx]
        on = t >= lit_at
        wax = (dist <= W) * (dist >= 0.45 * REACH) * smoothstep(W, W - 8, dist)
        lvl_w = (0.42 if on else 0.16) * (0.75 + 0.25 * shimmer[idx]) * (1 + 0.15 * breath[f] * on)
        sub = over(sub, WAX, wax * lvl_w)
        if on:
            a = t - lit_at
            grow = smoothstep(0, 0.9, a)
            heat = flame(dist / REACH, t, seed + 10 + k, (0.8 + 0.35 * breath[f]) * grow) * (dist < 3 * REACH)
            sub = over(sub, colour, 0.95 * heat)
            sub += light(core, 0.9 * heat ** 3)
            sub += light(colour, 0.12 * grow * np.exp(-(dist / 70.0) ** 2))
            if a < 2.5:
                match = np.zeros(N)
                match[idx] = 0.9 * np.exp(-a / 0.4) * np.exp(-(dist / 45.0) ** 2)
                sub += light(WHITE, gl(t, match)[idx])          # the match
        fr[idx] = sub
        return fr

    # verse 1: a glimmer drifting away from the Right candle on every note, out by turns
    slow = Twinkle(N, seed + 6, rate=0.3)
    order = rank(N, seed + 7)
    halos = np.arange(C_lit[0] + 1.0, line_t(1, 0) + 2.0, 4.6)
    g1 = [(n[0], 1 if i % 2 == 0 else -1) for i, n in enumerate(n for k in range(6) for n in notes_of(0, k))]
    # verse 4: lights in from the ends to the porch, one a note, on the second and third lines
    w4 = [(n[0], i % 2) for i, n in enumerate(notes_of(3, 1) + notes_of(3, 2))]

    for f in range(F):
        t = t_all[f]
        v, k = where(t)
        fade_in = smoothstep(0, 2.5, t)
        fr = np.zeros((N, 3))

        # ---- the night: deep blue, slow purple swells travelling along the runs, blue stars ----
        dim = (1.0, 0.95, 1.0, 1.1, 1.25)[v + 1]
        swell = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 700.0 + t / 13.0)) * np.sin(2 * np.pi * (d / 290.0 - t / 19.0))
        fr += light(NIGHT, (0.075 + 0.06 * swell) * whole * fade_in * dim)
        fr += light(PURPLE, (0.02 + 0.17 * swell ** 2) * whole * fade_in * dim)
        share = (0.25, 0.3, 0.4, 0.5, 0.6)[v + 1]
        fr += light(VIOLET, 0.42 * stars(t, 0.25) * (star_on < share) * whole * fade_in)

        # ---- verse 1: glimmers drifting away from the candle ----
        if v == 0 or (v == 1 and k == 0):
            hush = 1 - smoothstep(line_t(1, 0), line_end(1, 0), t)
            # slow stars filling Left and Right, and a soft halo travelling out from the candle every few seconds
            fr += light(LAVENDER, 0.45 * hush * slow(t, 0.4) * (m['Left'] + m['Right']) * smoothstep(1.5, 5.0, t))
            for h0 in halos:
                a = t - h0
                if 0 <= a < 9.0:
                    fr = over(fr, LAVENDER, 0.45 * hush * ring(d, C[0], W + 85 * a, 45) * np.exp(-a / 3.5)
                              * smoothstep(0, 1.0, a))
            for t0, way in g1:
                a = t - t0
                if 0 <= a < 10.0:
                    hd = C[0] + way * (W + 105 * a)
                    core_, tail = comet(d, hd, 150.0, way, 7.0)
                    lv = np.exp(-a / 4.5) * smoothstep(0, 0.4, a)
                    fr = over(fr, VIOLET, lv * (1.2 * core_ + 0.7 * tail * (0.4 + 0.6 * gl(t, 0.5, 1.5))))

        # ---- verse 2: rods growing out of the lit candles, further each line ----
        if v == 1:
            for line in range(4):
                t0, t1 = line_t(1, line), line_end(1, line)
                if t < t0:
                    continue
                u = np.clip((t - t0) / (t1 - t0), 0, 1)
                length = (90 + 50 * line) * smoothstep(0, 1, u)
                for c in C[:2]:
                    out_ = np.abs(d - c) - W
                    rod = (out_ >= 0) * (out_ <= length) * (0.25 + 0.75 * (out_ / max(length, 1)) ** 2)
                    tip = np.exp(-((out_ - length) / 8.0) ** 2) * (u < 1)
                    keep = 1 - smoothstep(line_end(1, 3), line_end(1, 5), t) * 0.7
                    fr = over(fr, VIOLET, (0.55 * rod * (0.5 + 0.5 * tw(t, 0.6)) + 0.9 * tip) * keep)
                    fr += light(WHITE, gl(t, 0.5 * tip))

        # ---- verse 3: clouds drifting and thinning as a violet dawn rises from the porch; gold dust put to flight ----
        if v == 2:
            u = np.clip((t - line_t(2, 0)) / (line_end(2, 3) - line_t(2, 0)), 0, 1)
            cover = np.zeros(N)
            for q in range(6):
                cx = (q / 6.0) * L + 60 * t + 200 * np.sin(cloud_ph[q])
                cx = cx % L
                cover = np.maximum(cover, np.exp(-((d - cx) / 120.0) ** 2))
            fr *= (1 - 0.75 * cover * (1 - u))[:, None]
            dawn = smoothstep(1 - 1.1 * u - 0.15, 1 - 1.1 * u + 0.15, j) * house
            fr += light(VIOLET, 0.35 * dawn * (0.6 + 0.4 * tw(t, 0.5)))
            if k == 3:
                for i, n in enumerate(notes_of(2, 3)):
                    a = t - n[0]
                    if 0 <= a < 4.0:
                        for q, c in enumerate(C[:3]):
                            way = 1 if (i + q) % 2 == 0 else -1
                            hd = c + way * (W + 380 * a)
                            core_, tail = comet(d, hd, 160.0, way, 6.0)
                            fr = over(fr, GOLD, np.exp(-a / 1.6) * (core_ + 0.6 * tail * gl(t, 0.7, 1.2)))

        # ---- verse 4: the porch opens, a doorway of gold and white light; lights in from the ends ----
        if v == 3:
            k4 = min(k, 3)
            u = np.clip((t - line_t(3, k4)) / (line_end(3, k4) - line_t(3, k4)), 0, 1)
            half = 14 + 22 * k4 + 22 * smoothstep(0, 1, u) if k <= 3 else 100
            door = smoothstep(half + 6, half - 6, from_porch) * m['Porch Front']
            fr = over(fr, GOLD, 0.6 * door * (0.6 + 0.4 * tw(t, 0.8)))
            fr = sparkle(fr, WHITE, gl(t, 0.35 * door))
            for t0, s in w4:
                a = t - t0
                span = (H.porch - a0) if s == 0 else (L - H.porch)
                dur = 3.2
                if 0 <= a < dur:
                    hd = a0 + span * (a / dur) ** 0.8 if s == 0 else L - span * (a / dur) ** 0.8
                    way = 1 if s == 0 else -1
                    core_, tail = comet(d, hd, 220.0, way, 6.0)
                    fr = over(fr, VIOLET, 1.0 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5)) * house)
                    fr = over(fr, WHITE, 0.9 * core_ * house)

        # ---- the candles ----
        shimmer = tw(t, 0.6)
        for q in range(4):
            fr = candle(fr, t, q, C[q], C_lit[q], f=f, shimmer=shimmer)
        if t >= t_last - 0.05:                                  # the fifth, white, on the last "Israel"
            fr = candle(fr, t, 4, H.porch, t_last, colour=GOLD, core=WHITE, f=f, shimmer=shimmer)

        # ---- Rejoice! Rejoice!: blooms out from the porch, gold then white, further each verse ----
        if v >= 0 and k >= REJOICE:
            for q, tb in enumerate(blooms(v)):
                a = t - tb
                if a < -0.05:
                    continue
                reach = (520, 780, 1050, 1500)[v] * (1 - np.exp(-a / 0.9))
                fade = np.exp(-max(a - 0.6, 0) / (2.2 + 0.3 * v))
                inside = smoothstep(reach + 40, reach - 40, from_porch) * (whole if v == 3 else house)
                edge = np.exp(-((from_porch - reach) / 22.0) ** 2) * (whole if v == 3 else house)
                body, rim = (GOLD, WHITE) if q == 0 else (WHITE, GOLD)
                lvl = (0.75 + 0.08 * v)
                # gold and white take the purple's place pixel by pixel, and the purple comes back the same way as
                # they fade (a dissolve, never a blend of the two)
                keep = inside * ((order if q == 0 else 1 - order) < fade)
                rim_on = edge * fade
                cover = np.clip(np.maximum(keep, 2 * rim_on), 0, 1)
                fr *= (1 - cover)[:, None]
                fr += light(body, keep * lvl * (0.5 + 0.35 * tw(t, 0.7)) * (0.6 if q else 1.0))
                fr += light(rim, 0.95 * np.minimum(2 * rim_on, 1) * edge)
                fr = sparkle(fr, rim, gl(t, 0.6 * fade * inside))
        if v >= 0 and k == AFTER:                                # settling: gold dust falling into the purple
            u = (t - line_t(v, AFTER)) / (line_end(v, AFTER) - line_t(v, AFTER))
            fr = sparkle(fr, GOLD, dust(t, (0.12 + 0.05 * v) * (1 - u) * house, 2.0))

        # ---- the end: a last bloom from the white candle, then only the candles ----
        if t >= t_last:
            a = t - t_last
            fr = over(fr, WHITE, 0.9 * ring(d, H.porch, 420 * a, 26) * np.exp(-a / 2.0) * whole)
            fr = sparkle(fr, GOLD, gl(t, 0.4 * np.exp(-a / 2.5) * smoothstep(420 * a + 40, 420 * a - 40, from_porch)))
            calm = smoothstep(t_last + 2.0, END, t)
            near = np.zeros(N)
            for c in list(C) + [H.porch]:
                near = np.maximum(near, np.exp(-((d - c) / (W + 30)) ** 2))
            fr = fr * (1 - 0.8 * calm * (1 - near))[:, None]
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A drone of low strings on E and B. The tune, every note held just into the next: a solo oboe over the drone in the
    first verse; a horn in the second, over violas and cellos holding our chords; violins and a flute over the string
    choir in the third, a harp spreading each chord; trumpets, horns and violins over the organ and the whole orchestra
    in the fourth, the trombones on the voice under the tune, the last chord E major. A triangle with the Rejoices from
    the second verse, tubular bells from the third, timpani in the fourth, a cymbal swell into it."""
    H = House(G)
    o = Orchestra(M, level=2.2, produced=True)
    man, ped = organ(M, level=1.6 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.24, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, mm, t, dd, v, pan, gain):
        o.play(section, mm, t, dd + 0.08, v, pan, gain)

    def verse(t):
        return where(t + 0.05)[0]

    for t, dd, mm, v, h, _ in MEL:
        s = verse(t)
        if s == 0:
            blow('oboes', mm, t, dd, v + 18, porch, 0.8)
        elif s == 1:
            blow('horns', mm, t, dd, v + 12, -0.25, 0.58)
        elif s == 2:
            blow('violins', mm, t, dd, v + 10, 0.2, 1.1)
            blow('flutes', mm, t, dd, v + 6, -0.35, 0.55)
        else:
            blow('trumpets', mm, t, dd, v - 8, porch, 0.3)
            blow('horns', mm, t, dd, v - 4, -0.3, 0.34)
            blow('violins', mm, t, dd, v - 2, 0.25, 0.42)
    for t, dd, mm, v, h, _ in HAR:
        s = verse(t)
        if s == 1:
            o.play('violas', mm, t, dd + 0.08, v - 16, -0.1, 0.3)
        elif s == 2:
            o.play('violas', mm, t, dd + 0.08, v - 10, -0.15, 0.35)
            o.play('clarinets', mm, t, dd + 0.08, v - 12, -0.1, 0.25)
        elif s == 3:
            o.play('trombones', mm - 12 if mm > 60 else mm, t, dd + 0.08, v - 10, 0.1, 0.3)
            o.play('violas', mm, t, dd + 0.08, v - 10, -0.15, 0.3)
    for t, dd, mm, v, h, _ in BASS:
        s = verse(t)
        if s == 1:
            o.play('cellos', mm + 12 if mm < 43 else mm, t, dd + 0.1, v - 16, -0.2, 0.32)
        elif s == 2:
            o.play('cellos', mm + 12 if mm < 43 else mm, t, dd + 0.1, v - 10, -0.2, 0.36)
            o.play('basses', mm, t, dd + 0.1, v - 14, 0.2, 0.3)
        elif s == 3:
            M.add('pedal', ped.play(mm, v - 6, dd + 0.08), t - 0.02, 1.0, 0.0)
            o.play('cellos', mm + 12 if mm < 43 else mm, t, dd + 0.1, v - 8, -0.2, 0.36)
            o.play('basses', mm, t, dd + 0.1, v - 10, 0.2, 0.3)
            o.play('tuba', mm, t, dd + 0.1, v - 18, 0.0, 0.25)
    for t, dd, mm, v, h, _ in CHD:
        s = verse(t)
        if s == 1:
            o.play('violas' if mm < 60 else 'violins', mm, t, dd + 0.1, v - 22, 0.05, 0.26)
        elif s == 2:
            o.play('violins' if mm >= 60 else 'violas', mm, t, dd + 0.1, v - 16, 0.1, 0.3)
            o.play('harp', mm, t + 0.05 * (mm % 3), max(dd, 0.8), v - 16, 0.35, 0.35)
        elif s == 3:
            M.add('organ', man.play(mm, v - 12, dd + 0.08), t - 0.02, 1.0, 0.0)
            o.play('horns', mm, t, dd + 0.1, v - 24, -0.3, 0.2)
    for t, dd, mm, v, h, _ in DRN:
        s = verse(t)
        if s <= 0:                                              # the drone: the intro and the first verse
            o.play('cellos', mm, t, dd + 0.4, 62, -0.2, 0.4)
            o.play('basses', mm - 12, t, dd + 0.4, 60, 0.2, 0.32)
            o.play('violas', mm + 12, t, dd + 0.4, 46, 0.0, 0.18)
    # the Rejoices: from the second verse, a triangle and tubular bells on each bloom
    for v in range(1, 4):
        for q, tb in enumerate(blooms(v)):
            o.hit('triangle', tb + 0.01, 64 + 6 * v, gain=0.12, pan=porch)
            if v >= 2:
                M.add('bells', bells.play((74, 71)[q], 84 + 6 * (v - 2)), tb, 0.4, porch)
    o.hit('cymbal swell', line_t(3, 0) - 2.2, 90, gain=0.24)
    o.hit('timpani roll', line_t(3, 0) - 1.0, 84, pitch=0, gain=0.22)
    o.hit('timpani', line_t(3, 0), 100, pitch=0, gain=0.3)
    for tb in blooms(3):
        o.hit('timpani', tb, 104, pitch=0, gain=0.3)
    last = MEL[-1][0]
    o.hit('timpani roll', last - 1.2, 92, pitch=0, gain=0.26)
    M.add('bells', bells.play(76, 100), last, 0.5, porch)
    M.add('bells', bells.play(64, 88), last + 0.04, 0.35, -0.3)
    o.hit('triangle', last + 0.02, 78, gain=0.16, pan=porch)
