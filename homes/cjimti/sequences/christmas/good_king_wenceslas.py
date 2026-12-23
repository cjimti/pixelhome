"""Good King Wenceslas: the old spring carol in Neale's five verses, footprints walking the roofline through the snow.

Every note of the tune is a footstep: a bright print set down a little further along the roofline, kicking up a spray
of glittering snow, and settling into a dint that sparkles as it fades. Ahead of the prints the king's lantern sways
gold, and at the end of each line, where the tune holds, it flares and throws a ring of light out across the snow.
Snowflakes drift along the whole house all through, glinting.

Each verse is its own night. The first walks from the outer end of Left in to the middle of the porch under the moon,
which rises pale on Porch Front, the snow deep and crisp and glittering. The second walks from the porch out to the free
end of Right under twinkling stars, while a chase of lights marches in along Left and Side on every beat, the peasant
gathering winter fuel. The third walks back in from there to a fire: flames lick out from the middle of Porch Front,
growing through the verse, and sparks shoot from it down Porch Left and Porch Right towards the street. The fourth is the
storm: the night darkens, the wind streaks the snowflakes along the house, gusts sweep glitter across it, the lantern
gutters and the prints fill in fast.

The fifth verse, a step higher, is "in his master's steps he trod": two walkers cross the whole house from Left to the
end of Right, the master in red and the page in green a few steps behind, and their prints stay warm, twinkling, where
they have trodden. A gold ring bursts from the porch at the start of every line, and through the last line the whole
house fills with twinkling red and green bulbs before the last chord bursts it into glitter.

The music is our arrangement of the tune (good_king_wenceslas.notes, transcribed to good_king_wenceslas.musicxml and
timed into good_king_wenceslas.score.json): a brass choir for the first verse, woodwinds for the second, strings for the
third, low strings and wind for the fourth, and the whole band with tubular bells for the fifth.
render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, onsets, part, porch_light, sections
from pixelhome.fx import DT, colormap, hexc, light, nframes, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, dissolve, flame, marquee, rank, ring

CODE = 'CH07'
TITLE = 'Good King Wenceslas'
KIND = 'show'
DESCRIPTION = ("Neale's five verses as footprints in glittering snow, a step a note, under the moon, the stars, by a "
               "fire throwing sparks and through a storm, until the last verse fills the house with twinkling bulbs.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [1, 18, 35, 52, 70]
LIFT = 69
STARTS = sorted([('intro', 1), ('lift', LIFT)] + [(f'v{i}', b) for i, b in enumerate(VERSES)], key=lambda s: s[1])

NIGHT = hexc('#03300f')
STORM = hexc('#021a30')
MOON = hexc('#cfe0ff')
GOLD = hexc('#ffb020')
SNOW = hexc('#e4eeff')
GREEN = hexc('#10d040')
RED = hexc('#ff2010')
FIRE = colormap([(0.0, (0, 0, 0)), (0.25, (0.5, 0.02, 0)), (0.55, (1.0, 0.12, 0.0)), (0.8, (1.0, 0.42, 0.02)),
                 (1.0, (1.0, 0.75, 0.25))])


def routes(H):
    """Each verse's walk along the roofline: (from, to) in path distance."""
    a, p, L = H.a['Left'], H.porch, H.L
    return [(a, p), (p, L), (L, p), (p, a), (a, L)]


def steps(H):
    """Every footprint: (t, place, verse, at a line's end)."""
    out = []
    route = routes(H)
    for v, b0 in enumerate(VERSES):
        notes = [n for n in MEL if b0 <= bar_of(n[0]) < b0 + 17]
        d0, d1 = route[v]
        for i, n in enumerate(notes):
            out.append((n[0], d0 + (i + 0.5) / len(notes) * (d1 - d0), v, n[1] > 0.8))
    return out


# A night for each verse: snow falls on the balls in moonlight, then stars, then they are the fire at the forest fence, then
# the storm streaks round them, and in the last verse the master's red and the page's green step up them.
BALL_GLOW = [MOON, GOLD]
BALLS = [(0, balls.snow([SNOW, MOON], 0.28), balls.ember([GOLD], 0.8, 'Mel')),
         (BAR[VERSES[1]], balls.stars([MOON, SNOW], 0.4, 0.85), balls.ember([GOLD], 0.9, 'Mel'), balls.toll('Bass', [GREEN], 0.3, 0.5, who='t')),
         (BAR[VERSES[2]], balls.fire([hexc('#ff2a00'), hexc('#ff7a08'), GOLD], 0.85, 0.75, 'Mel'), balls.snow(SNOW, 0.10, who='tr')),
         (BAR[VERSES[2] + 8], balls.fire([hexc('#ff2a00'), hexc('#ff7a08'), GOLD], 1.0, 1.1, 'Mel'), balls.glitter(GOLD, 0.05)),
         (BAR[VERSES[3]], balls.orbit([SNOW, MOON], 0.9, 3, 0.5, 0.85, 1.4), balls.glow([hexc('#1040a0')], 0.45), balls.glitter(SNOW, 0.10)),
         (BAR[LIFT], balls.rise([RED, GREEN], GOLD), balls.glitter(SNOW, 0.08)),
         (BAR[VERSES[4]], balls.rows('Mel', [RED, RED, GREEN, GREEN]), balls.shower('Mel', SNOW, 0.25)),
         (BAR[VERSES[4] + 8], balls.spin([RED, GOLD, GREEN, GOLD], 'Mel', 8, 0.6), balls.glitter(SNOW, 0.10)),
         (BAR[86], balls.glow([GOLD, RED, GREEN], 0.8), balls.glitter(GOLD, 0.10))]


def render(G, seed=7):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d = H.m, H.d
    snow = Glitter(G.N, seed, rate=5.0)
    kick = Glitter(G.N, seed + 1, rate=10.0)
    dint = Glitter(G.N, seed + 2, rate=3.0)
    stars = Twinkle(G.N, seed + 3, rate=0.45)
    warmth = Twinkle(G.N, seed + 4, rate=0.8)
    embers = Glitter(G.N, seed + 5, rate=7.0)
    STEPS = steps(H)
    st = np.array([s[0] for s in STEPS])
    sp = np.array([s[1] for s in STEPS])
    sv = np.array([s[2] for s in STEPS])
    from_porch = np.abs(d - H.porch)
    corners = (H.a['Porch Front'], H.b['Porch Front'])
    order = rank(G.N, seed)
    k_bulb, bulb = H.bulbs(14.0, 6.0)
    bulb_col = np.where((k_bulb % 2 == 0)[:, None], RED, GREEN)
    # snowflakes drifting along the house; the storm's wind carries them
    nf = 16
    f0, fv = rng.uniform(0, H.L, nf), rng.uniform(3, 9, nf) * rng.choice([-1, 1], nf)
    storm = smoothstep(BAR[VERSES[3]], BAR[VERSES[3]] + 2, t_all) * (1 - smoothstep(BAR[LIFT] - 1, BAR[LIFT], t_all))
    wind = storm * (130 + 70 * np.sin(2 * np.pi * t_all / 5.3) * np.sin(2 * np.pi * t_all / 2.1))
    drift = np.cumsum(wind) * DT
    gust_rng = np.random.default_rng(seed + 1)
    gusts = sorted(BAR[VERSES[3]] + gust_rng.uniform(0, BAR[LIFT] - BAR[VERSES[3]] - 2) for _ in range(10))
    chase_beats = onsets([n for n in CHD if VERSES[1] <= bar_of(n[0]) < VERSES[2]])
    spark_beats = onsets([n for n in CHD if VERSES[2] <= bar_of(n[0]) < VERSES[3]])
    sparks = [(t0, i % 2) for i, t0 in enumerate(spark_beats) if rng.random() < 0.6]
    flurries = onsets([n for n in BASS if VERSES[3] <= bar_of(n[0]) < LIFT])
    bells = [BAR[VERSES[4] + k] for k in (0, 4, 8, 12)]
    t_fill, t_last = BAR[VERSES[4] + 12], MEL[-1][0]
    warm = np.zeros((G.N, 3))                      # the fifth verse's prints, which stay warm
    left_in = (m['Left'] + m['Side']) > 0
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        name, p = sections(STARTS, b)
        v = int(name[1:]) if name.startswith('v') else -1
        s = storm[f]
        # the night and its snow
        fr = light(NIGHT, np.full(G.N, 0.17 * (1 - 0.4 * s))) + light(STORM, np.full(G.N, 0.1 * s))
        fr += light(SNOW, 0.5 * snow(t, 0.02 + 0.04 * s + (0.015 if v == 0 else 0), sharp=3.0))
        fx = (f0 + fv * t + drift[f]) % H.L
        dd = d[:, None] - fx[None, :]
        if s > 0.05:                                # streaks on the wind
            ahead = dd
            flake = (np.exp(-(ahead / 2.5) ** 2) + np.where(ahead < 0, np.exp(ahead / (8 + 30 * s)), 0) * 0.6)
        else:
            flake = np.exp(-(dd / 2.5) ** 2)
        tw = 0.55 + 0.45 * np.sin(2 * np.pi * (0.7 * t + np.arange(nf) / 7.0))
        fr += light(SNOW, 0.32 * (flake * tw).max(axis=1))
        # the moon over the porch in the first verse, stars in the first two
        if v in (0, 1) or name == 'intro':
            moon = smoothstep(BAR[VERSES[0]], BAR[VERSES[0] + 3], t) * (1 - smoothstep(BAR[VERSES[1]], BAR[VERSES[1] + 2], t))
            fr += light(MOON, 0.42 * moon * np.exp(-(from_porch / 45.0) ** 2) * m['Porch Front'])
            fr += light(SNOW, 0.6 * stars(t, 0.1) * (1 - m['Porch Front']) * (1 - s))
        if v == 1:                                  # gathering winter fuel: a chase marching in on the beat
            k = np.searchsorted(chase_beats, t + 1e-6, side='right')
            if k:
                beat = np.exp(-(t - chase_beats[k - 1]) / 0.25)
                ch = marquee(G.pi, k, 4, 1) * left_in
                fr += light(GOLD, (0.3 + 0.55 * beat) * ch)
        if v == 2:                                  # the fire on the porch, and its sparks
            grow = 0.35 + 0.65 * smoothstep(BAR[VERSES[2]], BAR[VERSES[3]] - 1, t)
            heat = flame(from_porch / H.porch_half, t, seed, grow) * m['Porch Front']
            fr += FIRE(heat) * 0.95
            glow = 0.6 + 0.4 * flame(np.full(G.N, 0.3), t, seed + 9)       # firelight on the wings
            fr += light(hexc('#ff5a10'), 0.22 * grow * glow * (m['Left'] + m['Right']) * np.exp(-(from_porch / 260.0) ** 2))
            near = np.exp(-(np.minimum(np.abs(d - corners[0]), np.abs(d - corners[1])) / 40.0) ** 2)
            fr += light(GOLD, 0.8 * embers(t, 0.18 * grow * near * (m['Porch Left'] + m['Porch Right'])))
            for t0, side in sparks:
                a = t - t0
                if 0 <= a < 1.0:
                    run = 'Porch Left' if side == 0 else 'Porch Right'
                    way = -1 if side == 0 else 1
                    span = H.b[run] - H.a[run]
                    head = corners[side] + way * span * 0.9 * (1 - (1 - a) ** 2)
                    core, tail = comet(d, head, 18.0, way, 2.5)
                    fr += light(GOLD, (core + 0.6 * tail) * np.exp(-a / 0.5) * m[run])
        if v == 3:                                  # the storm: gusts of glitter, flurries on the bass
            for t0 in gusts:
                a = t - t0
                if 0 <= a < 2.2:
                    x = (a / 2.2) * (H.L + 300) - 150
                    band = np.exp(-((d - x) / 90.0) ** 2)
                    fr += light(SNOW, 0.85 * kick(t, 0.55 * band))
            k = np.searchsorted(flurries, t + 1e-6, side='right')
            if k:
                fr += light(SNOW, 0.7 * kick(t, 0.22 * np.exp(-(t - flurries[k - 1]) / 0.2)))
        # the footprints: a flash and a spray of snow, then a sparkling dint
        k = int(np.searchsorted(st, t + 1e-6, side='right'))
        first = int(np.searchsorted(sv, max(v - 1, 0))) if v >= 0 else max(0, k - 40)
        sparkle = 0.4 + 0.6 * dint(t, 0.7, sharp=1.0)
        for i in range(first, k):
            t0, place, vv, held = STEPS[i]
            a = t - t0
            gone = 0.0
            if vv < 4 and vv + 1 < len(VERSES):     # a verse's trail dissolves into glitter as the next begins
                gone = smoothstep(BAR[VERSES[vv + 1]], BAR[VERSES[vv + 1]] + 2.0, t)
                if gone >= 1:
                    continue
            shape = np.exp(-((d - place) / 10.0) ** 2)
            col = RED if vv in (0, 2, 4) else GREEN
            settle_tau = 1.5 if vv == 3 else 40.0
            trail = 0.5 * np.exp(-a / settle_tau) * sparkle
            if gone > 0:
                keep = dissolve(order, 1 - gone, 0.08)
                fr += light(SNOW, 0.8 * kick(t, 0.5 * shape * (1 - keep) * (keep > 0)))
                trail = trail * keep
            fr += light(col, 1.0 * np.exp(-a / 0.3) * shape + trail * shape)
            if a < 0.7:
                spray = np.exp(-((d - place) / 16.0) ** 2)
                fr += light(SNOW, kick(t, 0.75 * np.exp(-a / 0.22) * spray))
            if held and a < 1.6:                    # the lantern flares at a line's end
                fr += light(GOLD, 0.8 * ring(d, place, 170 * a, 6 + 10 * a) * np.exp(-a / 0.5))
            if vv == 4:                             # the last verse: the prints stay warm, the page behind
                warm = np.maximum(warm, 0.55 * shape[:, None] * RED)
                pp = place - 60
                page = np.exp(-((d - pp) / 10.0) ** 2)
                if a > 0.25:
                    warm = np.maximum(warm, 0.55 * page[:, None] * GREEN)
                    fr += light(GREEN, 0.9 * np.exp(-(a - 0.25) / 0.3) * page)
        if v >= 0 and k:                            # the lantern, a little ahead of the walker
            i = k - 1
            if sv[i] == v and i + 1 < len(STEPS) and sv[i + 1] == v:
                u = np.clip((t - st[i]) / max(st[i + 1] - st[i], 1e-3), 0, 1)
                pos = sp[i] + (sp[i + 1] - sp[i]) * u
            else:
                pos = sp[i]
            way = np.sign(routes(H)[v][1] - routes(H)[v][0])
            flick = 0.75 + 0.25 * np.sin(2 * np.pi * 5.3 * t) * np.sin(2 * np.pi * 3.1 * t)
            if v == 3:
                flick *= 0.55 + 0.45 * (np.sin(2 * np.pi * 9.7 * t) > -0.6)
            lamp = np.exp(-((d - pos - 12 * way) / 3.0) ** 2) + 0.35 * np.exp(-((d - pos - 12 * way) / 22.0) ** 2)
            fr += light(GOLD, 0.9 * flick * lamp)
        if name == 'lift':                          # a gold comet sweeps the whole house
            a = (t - BAR[LIFT]) / (BAR[LIFT + 1] - BAR[LIFT])
            core, tail = comet(d, H.a['Left'] + a * (H.L - H.a['Left']), 140.0, 1, 4.0)
            fr += light(GOLD, core + 0.5 * tail * (0.4 + 0.6 * kick(t, 0.6, sharp=1)))
        if v == 4:
            fr += warm * (0.55 + 0.45 * warmth(t, 0.5))[:, None]
            for tb in bells:                        # a gold ring from the porch at every line
                a = t - tb
                if 0 <= a < 2.0:
                    fr += light(GOLD, 0.85 * ring(d, H.porch, 260 * a, 8 + 14 * a) * np.exp(-a / 0.7))
                    fr += light(GOLD, 0.8 * embers(t, 0.4 * (from_porch < 260 * a) * np.exp(-a / 0.6)))
            u = smoothstep(t_fill, t_last, t)       # the last line fills the house with twinkling bulbs
            if u > 0:
                lit = dissolve(order, u * 1.05, 0.05)
                fr += bulb_col * (lit * bulb * (0.5 + 0.5 * warmth(t, 0.6)))[:, None]
            a = t - t_last
            if a >= 0:                              # the last chord bursts into glitter
                fr += light(GOLD, 0.9 * kick(t, 0.6 * np.exp(-a / 0.8)))
                fr += light(SNOW, 0.6 * np.exp(-a / 0.15) * np.ones(G.N))
        fr *= 1 - 0.85 * smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """The tune on trumpet over a brass choir (horns and trombones) in the first verse, flute and oboe over clarinets and
    bassoons in the second, violins over the string section in the third, violas and cellos over low strings with
    storm wind and timpani in the fourth, and trumpets, violins and glockenspiel over everyone in the fifth, with
    tubular bells at the start of each line. The bass walks in two."""
    H = House(G)
    o = Orchestra(M, level=2.45, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')

    def verse(t):
        name, p = sections(STARTS, bar_of(t))
        return name, p
    for t, dd, m, v, h, _ in MEL:
        name, _ = verse(t)
        if name == 'intro':
            o.play('glock', m, t, dd, v - 8, porch, 0.35)
            o.play('flutes', m + 12, t, dd * 0.9, v - 18, -0.2, 0.25)
        elif name == 'v0':
            o.play('trumpets', m, t, dd * 0.88, v - 2, porch, 0.5)
        elif name == 'v1':
            o.play('flutes', m + 12, t, dd * 0.9, v - 10, -0.3, 0.4)
            o.play('oboes', m, t, dd * 0.9, v - 6, 0.2, 0.4)
        elif name == 'v2':
            o.play('violins', m, t, dd * 0.92, v - 2, 0.2, 0.55)
        elif name == 'v3':
            o.play('violas', m, t, dd * 0.95, v - 2, -0.1, 0.5)
            o.play('cellos', m - 12, t, dd * 0.95, v - 6, 0.1, 0.4)
        else:
            o.play('trumpets', m, t, dd * 0.88, v + 2, porch, 0.5)
            o.play('violins', m, t, dd * 0.92, v - 2, 0.25, 0.42)
            o.play('glock', m, t, dd, v - 14, porch, 0.2)
    for t, dd, m, v, h, _ in HAR:
        name, _ = verse(t)
        sec = {'v1': 'clarinets', 'v2': 'violas', 'v3': 'cellos'}.get(name, 'horns')
        o.play(sec, m, t, dd * 0.92, v - 8, -0.25, 0.4)
    for t, dd, m, v, h, _ in BASS:
        name, _ = verse(t)
        o.play('basses', m, t, dd * 0.9, v - 8, 0.15, 0.42)
        o.play('bassoons' if name == 'v1' else 'cellos', m, t, dd * 0.9, v - 12, -0.1, 0.3)
        if name in ('v0', 'v4'):
            o.play('tuba', m, t, dd * 0.9, v - 12, 0.0, 0.3)
    for t, dd, m, v, h, _ in CHD:
        name, _ = verse(t)
        if name in ('v0', 'v4'):
            o.play('horns', m, t, 0.35, v - 16, -0.3, 0.3)
            o.play('trombones', m - 12, t, 0.3, v - 20, 0.2, 0.22)
        elif name == 'v1':
            o.play('clarinets', m, t, 0.3, v - 20, -0.2, 0.25)
        elif name in ('v2', 'v3', 'intro'):
            o.play('violins' if m >= 55 else 'violas', m, t, 0.3, v - 22, 0.1, 0.22)
    # the fourth verse's wind and timpani; tubular bells starting each line of the fifth
    o.wind(BAR[VERSES[3]], BAR[LIFT], level=0.8, pan=0.0)
    o.effects([(0, -6.0), (BAR[VERSES[3]], -10.0), (BAR[LIFT], -10.0)])
    for b in range(VERSES[3], LIFT, 4):
        o.hit('timpani roll', BAR[b], 80, pitch=-5, gain=0.2)
    for k in (0, 4, 8, 12):
        M.add('bells', bells.play(69, 96), BAR[VERSES[4] + k], 0.5, porch)
    o.hit('cymbal swell', BAR[LIFT] - 0.3, 100, gain=0.3)
    o.hit('timpani roll', BAR[VERSES[4] + 16], 100, pitch=2, gain=0.3)
