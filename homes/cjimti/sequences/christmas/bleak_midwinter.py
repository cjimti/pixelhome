"""In the Bleak Midwinter: Holst's Cranham in four verses, snow falling and frost growing along the runs in white and ice blue, until the last line turns the house to gold.

Snow white and ice blue. The house is a deep winter blue with slow swells drifting through it and white stars
twinkling on every run. Snow falls all through the song: flakes drift down the runs, out from the porch to the ends of
the house, a glittering white over the blue, nearer flakes faster than far ones.

In the first verse every note of the tune lets a big bright flake fall from the porch, one side then the other, so
the tune can be watched drifting out along the roofline; "Frosty wind made moan" is a gust of ice blue and flurries
blowing in from the free end of Right, and the snow thickens as "snow had fallen, snow on snow". In the second verse
frost grows along the runs, out from every corner and end towards the middle of each run, a step on every note, the
frost a crystalline ice blue with a bright crackling edge; on "Heaven and earth shall flee away" glints race out over
the frost from the porch. The third verse is hushed: the sky darkens, the frost dims to a glimmer, only a few slow
flakes fall, and a soft white glow breathes over the middle of Porch Front on every note, with quiet stars on Left and
Right. Glitter rises into the fourth verse, a step higher and the brightest: the frost sparkles everywhere, rings of
ice leave the porch at every line and each note sets off a burst of sparkle at its own place, low notes out at the ends
of the wings, high ones by the porch. On "Yet what I can I give Him: give my heart" the house turns warm gold, out
from the porch to the ends of the house, the snow still falling over it, and on the last held note the gold glows,
a warm ring leaves the porch, and it fades.

The music is our arrangement of Holst's tune (bleak_midwinter.notes, transcribed to bleak_midwinter.musicxml and timed
into bleak_midwinter.score.json): a harp in quavers throughout; the tune on flute in the first verse over soft strings,
violins with a horn below in the second, a lone clarinet in the hushed third with the harp and violas, and horns and
violins over the organ in the fourth. The tune is legato, every note held just into the next. A soft winter wind blows
with the first verse's gust, a triangle glints as the frost grows, and tubular bells ring the gold. render() and score()
read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, hash01, ring

CODE = 'CH29'
TITLE = 'In the Bleak Midwinter'
KIND = 'show'
DESCRIPTION = ("Holst's Cranham in four verses, in snow white and ice blue: snow drifting down the runs, frost "
               "growing along them, a hushed third verse, and the house turning warm gold for \"give my heart\".")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 3.0, 2)
MEL, HAR, BASS, CHD, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Arp'))
VERSES = (3, 19, 35, 52)
LIFT, LAST = 51, 67
GOLD_BAR = 11                                      # its last beat is "Yet what I can I give Him"

DEEP = hexc('#0a1f66')
NIGHT = hexc('#1a3c9a')
ICE = hexc('#7fb4ff')
FROST = hexc('#c4e2ff')
SNOW = hexc('#f2f6ff')
GOLD = hexc('#ffa020')
WARM = hexc('#ffc050')


def where(t):
    """(verse 0..3, bar within it), or ('in'|'lift', bar within it)."""
    b = bar_of(t)
    if b < VERSES[0]:
        return 'in', b - 1
    if b == LIFT:
        return 'lift', 0
    v = max(i for i, v0 in enumerate(VERSES) if b >= v0)
    return v, b - VERSES[v]


def tune():
    """Every note of the tune with its verse, line (0..7) and index in the verse: an upbeat belongs to what follows."""
    out, count = [], {}
    for n in MEL:
        v, r = where(n[0] + 0.9)
        if not isinstance(v, int):
            continue
        k = count.get(v, 0)
        count[v] = k + 1
        out.append(dict(t=n[0], d=n[1], m=n[2], v=v, line=min(r // 2, 7), k=k))
    return out


EVENTS = tune()


def gold_time():
    """When "Yet what I can I give Him" begins: the upbeat at the end of the last verse's twelfth bar."""
    b = VERSES[3] + GOLD_BAR
    return max(n[0] for n in MEL if BAR[b] <= n[0] < BAR[b + 1])


# Snow globes. Flakes fall down them all through, the wind blows it round, frost grows over them a cup at a time, and in the
# last line, "give my heart", a gold heart beats inside each.
BALL_GLOW = [ICE, NIGHT]
BALLS = [(0, balls.snow([SNOW, FROST], 0.18, 0.4, 0.85), balls.glow([NIGHT, DEEP * 2], 0.5, 9.0)),
         (BAR[VERSES[0] + 4], balls.orbit([ICE, SNOW], 1.5, 3, 0.5, 0.75, 1.6), balls.snow(SNOW, 0.22, 0.7), balls.glow([NIGHT], 0.5)),
         (BAR[VERSES[0] + 8], balls.snow([SNOW, FROST], 0.32, 0.45), balls.glow([NIGHT, DEEP * 2], 0.5, 9.0), balls.shower('Mel', SNOW, 0.12)),
         (BAR[VERSES[1]], balls.gather([ICE, FROST, NIGHT * 1.5], 0.85, 0.0, 1.0), balls.shower('Mel', SNOW, 0.2)),
         (BAR[VERSES[1] + 8], balls.ripple('Mel', [SNOW, ICE], up=False, speed=1.6, tau=1.1), balls.gather([ICE, NIGHT * 1.5], 0.65, 1.0)),
         (BAR[VERSES[2]], balls.ember([SNOW, FROST], 0.75, 'Mel', 0.9), balls.snow(SNOW, 0.08, 0.25, 0.7)),
         (BAR[LIFT], balls.rise([NIGHT * 1.5, ICE, SNOW], SNOW), balls.glitter(SNOW, 0.10)),
         (BAR[VERSES[3]], balls.ripple('Mel', [SNOW, ICE], speed=1.8, tau=1.1), balls.gather([ICE, FROST], 0.75, 1.0), balls.glitter(SNOW, 0.10)),
         (BAR[VERSES[3] + int(GOLD_BAR)], balls.ember([GOLD, WARM], 1.0, balls.beats(BAR, VERSES[3], 4), 0.6, cups=0.8), balls.glitter(WARM, 0.05)),
         (BAR[LAST], balls.glow([GOLD, WARM], 0.75, 5.0), balls.snow(SNOW, 0.10, 0.3))]


def render(G, seed=29):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j, L = H.m, H.d, H.j, H.L
    N = G.N
    whole = np.ones(N)
    side = m['Side']
    from_porch = np.abs(d - H.porch)
    lr = np.where(d < H.porch, 0, 1)                    # which side of the porch
    sky = Twinkle(N, seed, rate=0.5)
    tw = Twinkle(N, seed + 1, rate=1.2)
    gl = Glitter(N, seed + 2, rate=9.0)
    glint = Glitter(N, seed + 3, rate=4.0)
    star_rank = hash01(np.arange(N), seed, 4)
    # frost: how far along its run each pixel is from the nearer end (0 at a corner or free end, 0.5 mid-run), with
    # a ragged edge; and a crystalline level of its own
    to_end = np.minimum(H.u, 1 - H.u)
    frost_at = to_end + 0.06 * hash01(np.arange(N), seed, 5)
    crystal = 0.35 + 0.65 * hash01(np.arange(N), seed, 6) ** 0.7
    ev_t = np.array([e['t'] for e in EVENTS])
    v2 = [e for e in EVENTS if e['v'] == 1]
    v2_t = np.array([e['t'] for e in v2])
    v1 = [e for e in EVENTS if e['v'] == 0]
    v3_t = np.array([e['t'] for e in EVENTS if e['v'] == 2])
    v3_lines = [BAR[VERSES[2] + 2 * k] for k in range(8)]
    v4 = [e for e in EVENTS if e['v'] == 3]
    for q, e in enumerate(v4):
        e['first'] = q == 0 or v4[q - 1]['line'] != e['line']
    t_gold = gold_time()
    t_last = BAR[LAST]
    lo_m = min(e['m'] for e in EVENTS)
    hi_m = max(e['m'] for e in EVENTS)
    gust0, gust1 = BAR[VERSES[0] + 2], BAR[VERSES[0] + 4]
    heavy0, heavy1 = BAR[VERSES[0] + 8], BAR[VERSES[0] + 12]
    race0, race1 = BAR[VERSES[1] + 8], BAR[VERSES[1] + 12]

    def flakes(t, density, speed, size, key, sharp=0.2):
        """Snowflakes drifting down the runs, out from the porch: a glittering speck every so often."""
        s = (from_porch - speed * t) / size
        c = np.floor(s)
        f = s - c
        on = hash01(c, lr, key) < density
        ph = hash01(c, lr, key + 1)
        bright = 0.55 + 0.45 * np.sin(2 * np.pi * (0.7 * t + ph)) ** 2
        return on * np.exp(-((f - 0.5) / sharp) ** 2) * bright

    for f in range(F):
        t = t_all[f]
        v, r = where(t)
        vi = v if isinstance(v, int) else (-1 if v == 'in' else 2.5)
        dawn = smoothstep(0, 3.0, t)
        hush = 1 - 0.45 * (v == 2) * smoothstep(BAR[VERSES[2]] - 1, BAR[VERSES[2]] + 2, t) \
            * (1 - smoothstep(BAR[LIFT] - 2, BAR[LIFT], t))
        gold_u = smoothstep(t_gold, t_last, t)          # how far the gold has spread (0..1)
        reach = gold_u * (max(H.porch, L - H.porch) + 60)
        golden = smoothstep(reach + 60, reach - 60, from_porch) * (t >= t_gold)
        cold = 1 - golden                           # where the gold arrives it replaces the blue

        # the winter sky: deep blue, slow swells drifting along the runs, white stars
        swell = 0.5 + 0.5 * np.sin(2 * np.pi * (from_porch / 650.0 - t / 9.0)) * np.sin(2 * np.pi * (d / 410.0 + t / 23.0))
        bright4 = 1 + 0.15 * (vi >= 3)
        fr = light(DEEP, (0.09 + 0.08 * swell) * whole * dawn * hush * bright4 * cold)
        fr += light(NIGHT, (0.02 + 0.12 * swell) * whole * dawn * hush * cold)
        on = (star_rank < (0.3 if v == 2 else 0.45)).astype(float)
        fr += light(SNOW, 0.42 * sky(t, 0.18) * on * dawn * cold * (1.2 if v == 2 else 1.0))

        # snow, all through: two layers, the nearer faster; heavier in places, sparse in the hushed verse
        amt = 0.5 if v == 2 else 1.0
        if heavy0 <= t < heavy1 + 2:
            amt = 1.0 + 1.2 * smoothstep(heavy0, heavy0 + 2, t) * (1 - smoothstep(heavy1, heavy1 + 2, t))
        if vi >= 3:
            amt = 1.25
        sn = flakes(t, 0.11 * amt, 28.0, 15.0, seed + 10) + 0.8 * flakes(t, 0.08 * amt, 46.0, 19.0, seed + 20)
        fr += light(SNOW, 0.8 * sn * dawn * (0.6 if v == 2 else 1.0))
        fr += light(SNOW, gl(t, np.clip(0.5 * sn, 0, 0.6)))

        # ---- verse 1: a big flake falls from the porch on every note; the gust; ----
        if v == 0 or (v == 1 and r < 2):
            for q, e in enumerate(v1):
                a = t - e['t']
                if 0 <= a < 5.0:
                    way = 1 if q % 2 == 0 else -1
                    head = H.porch + way * (20 + 95 * a - 6 * a * a)
                    core, tail = comet(d, head, 70.0, way, 6.0)
                    fade = np.exp(-a / 2.2) * smoothstep(0, 0.15, a)
                    fr += light(SNOW, 1.1 * fade * core) + light(ICE, 1.0 * fade * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5)))
            if gust0 - 0.5 <= t < gust1 + 1.0:           # "Frosty wind made moan": a gust in from the free end of Right
                u = (t - (gust0 - 0.5)) / (gust1 + 1.0 - gust0 + 0.5)
                front = L - u * (L + 200)
                env = np.exp(-((d - front) / 260.0) ** 2) * np.sin(np.pi * u)
                fr += light(ICE, 0.55 * env * (0.5 + 0.5 * tw(t, 0.7)))
                fr += light(SNOW, gl(t, 0.55 * env))

        # ---- verse 2: frost grows along the runs, a step on every note ----
        k2 = int(np.searchsorted(v2_t, t + 1e-6, side='right')) - 1
        if vi >= 1:
            if v == 1:
                ease = smoothstep(0, 0.4, t - v2_t[k2]) if k2 >= 0 else 0.0
                front = 0.5 * ((max(k2, 0) + ease) / len(v2)) ** 0.8 if k2 >= 0 else 0.0
            else:
                front = 0.56
            frozen = smoothstep(front + 0.005, front - 0.02, frost_at)
            edge = np.exp(-((frost_at - front) / 0.012) ** 2) * (v == 1)
            lvl = {1: 0.42, 2: 0.15, 2.5: 0.22, 3: 0.22}.get(vi, 0.22)
            shimmer = 0.35 + 0.65 * tw(t, 0.6)
            fr += light(ICE, lvl * frozen * crystal * shimmer * cold * hush)
            fr += light(FROST, 0.6 * lvl * frozen * glint(t, 0.05) * cold)
            if v == 1 and k2 >= 0:
                crack = np.exp(-(t - v2_t[k2]) / 0.35)
                fr += light(SNOW, (0.55 + 0.45 * crack) * edge) + light(SNOW, gl(t, 0.7 * crack * edge))
            if race0 <= t < race1:                       # "Heaven and earth shall flee away": glints race out
                for q in range(4):
                    a = (t - race0 - q * (race1 - race0) / 4) % ((race1 - race0) / 2)
                    hd = 40 + 520 * a
                    for sgn in (-1, 1):
                        c_, tl = comet(d, H.porch + sgn * hd, 150.0, sgn, 6.0)
                        fr += light(SNOW, (c_ + 0.6 * tl * (0.3 + 0.7 * gl(t, 0.6, 1.5))) * frozen * 0.9)

        # ---- verse 3: hushed; a soft glow breathes over the middle of Porch Front; quiet stars on Left and Right ----
        if v == 2:
            breath = decay(np.array([t]), v3_t, 1.4)[0] if len(v3_t) and t >= v3_t[0] else 0.0
            glow = np.exp(-(from_porch / 45.0) ** 2)
            fr += light(SNOW, (0.25 + 0.45 * breath) * glow * (0.45 + 0.55 * tw(t, 0.6)))
            fr += light(FROST, 0.35 * breath * np.exp(-(from_porch / 120.0) ** 2) * (0.5 + 0.5 * tw(t + 2.0, 0.6)))
            for t0 in v3_lines:                          # a slow soft ring of frost from it at every line
                a = t - t0
                if 0 <= a < 7.0:
                    fr += light(FROST, 0.55 * ring(d, H.porch, 40 + 110 * a, 22) * np.exp(-a / 3.0)
                                * (0.5 + 0.5 * tw(t, 0.6)))
            wings = m['Left'] + m['Right']
            fr += light(SNOW, 0.4 * sky(t + 3.3, 0.22) * wings)

        # ---- the lift: glitter rising over the house, a ring of ice ----
        if v == 'lift' or (v == 3 and r == 0):
            u = np.clip((t - BAR[LIFT]) / (BAR[VERSES[3]] - BAR[LIFT]), 0, 1.4)
            fr += light(SNOW, gl(t, 0.4 * min(u, 1) * (1 - smoothstep(1.0, 1.4, u)) * whole))
            fr += light(ICE, ring(d, H.porch, 300 * max(t - BAR[LIFT], 0), 26) * np.exp(-max(t - BAR[LIFT], 0) / 2.0))

        # ---- verse 4: rings of ice at every line, sparkle bursts at each note's place; then the gold ----
        if v == 3:
            for e in v4:
                a = t - e['t']
                if a < 0 or a > 3.0:
                    continue
                y = 0.05 + 0.9 * (e['m'] - lo_m) / max(hi_m - lo_m, 1)
                burst = np.exp(-((j - y) / 0.06) ** 2) * (j >= 0) * np.exp(-a / 0.9) * cold
                fr += light(FROST, 0.7 * burst * (0.5 + 0.5 * tw(t, 0.8))) + light(SNOW, gl(t, 0.7 * burst))
                fr += light(SNOW, 0.9 * ring(j * 400, y * 400, 60 * a, 5) * (j >= 0) * np.exp(-a / 0.7) * cold)
                if e['t'] < t_gold and e['first']:
                    fr += light(ICE, 1.3 * ring(d, H.porch, 320 * a, 28) * np.exp(-a / 1.8) * cold)
                    fr += light(SNOW, 1.0 * ring(d, H.porch, 230 * a, 16) * np.exp(-a / 1.4) * cold)
        if t >= t_gold:                                  # "give my heart": the house turns gold, out from the porch
            flick = 0.7 + 0.3 * tw(t, 0.7)
            glow = 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * (from_porch / 320.0 - (t - t_gold) / 2.8)))
            fr += light(GOLD, 0.56 * golden * flick * glow)
            fr += light(WARM, 0.45 * golden * sky(t + 9.1, 0.2))
            fr += light(WARM, gl(t, 0.06 * golden))
            edge = np.exp(-((from_porch - reach) / 40.0) ** 2) * (gold_u < 1)
            fr += light(WARM, 0.9 * edge) + light(WARM, gl(t, 0.5 * edge))
            if t >= t_last:                              # the last note: a warm ring leaves the porch
                a = t - t_last
                fr += light(WARM, ring(d, H.porch, 260 * a, 30) * np.exp(-a / 3.0))
                fr += light(SNOW, 0.6 * np.exp(-a / 1.5) * np.exp(-(from_porch / 20.0) ** 2))

        end_fade = 1 - smoothstep(END - 1.0, D, t) if t > END - 1.0 else 1.0
        out[f] = fr * end_fade
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp in quavers throughout. The tune: flute in the first verse over soft held strings, violins with a horn an
    octave below in the second, a lone clarinet in the hushed third, horns and violins in the fourth over the organ and
    its pedal; our harmony on violas, then horns, then clarinets, then trombones. Every note of the tune is held just
    into the next, as it is sung; only notes too short to carry a sustained sample use the staccato. A winter wind
    with the first verse's gust, a triangle as the frost grows, a cymbal swell into the fourth verse, and tubular
    bells on "Yet what I can I give Him" and the last note."""
    H = House(G)
    o = Orchestra(M, level=2.35, produced=True)
    man, ped = organ(M, level=1.8 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.27, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.25):
        """Legato: each note held just into the next; only notes under a quarter of a second use the staccato."""
        if dd < short:
            o.play(section, m, t, 0.1, v - 6, pan, gain)
        else:
            o.play(section, m, t, dd + 0.06, v, pan, gain)

    def sec(t):
        v, r = where(t + 0.9)                        # an upbeat belongs to the verse it leads into
        return v

    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s in (0, 'in'):
            blow('flutes', m, t, dd, v + 16, -0.3, 1.1)
        elif s == 1:
            blow('violins', m, t, dd, v + 8, 0.2, 0.7)
            blow('horns', m - 12, t, dd, v - 10, -0.3, 0.3)
        elif s == 2:
            blow('clarinets', m, t, dd, v + 16, -0.2, 0.75)
        else:
            blow('horns', m, t, dd, v + 4, -0.3, 0.55)
            blow('violins', m, t, dd, v - 2, 0.25, 0.45)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        if s in (0, 'in'):
            o.play('violas', m, t, dd + 0.06, v - 24, -0.15, 0.3)
        elif s == 1:
            o.play('horns', m, t, dd + 0.06, v - 20, -0.3, 0.3)
        elif s == 2:
            o.play('clarinets', m - 12 if m > 62 else m, t, dd + 0.06, v - 14, 0.1, 0.25)
        else:
            o.play('trombones', m - 12, t, dd + 0.06, v - 10, 0.1, 0.3)
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        full = s in (3, 'lift')
        o.play('cellos', m + 12 if m < 43 else m, t, dd + 0.06, v - (10 if full else 20), -0.2, 0.35)
        if s not in (2, 'in'):
            o.play('basses', m, t, dd + 0.06, v - (12 if full else 24), 0.2, 0.3)
        if full:
            M.add('pedal', ped.play(m, v - 12, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in CHD:
        s = sec(t)
        if s in (0, 'in'):
            o.play('violins' if m >= 62 else 'violas', m, t, dd + 0.06, v - 34, 0.0, 0.22)
        elif s == 1:
            o.play('violas', m, t, dd + 0.06, v - 30, 0.1, 0.22)
            o.play('violins', m + 12, t, dd + 0.06, v - 36, 0.25, 0.18)
        elif s == 2:
            o.play('violas', m, t, dd + 0.06, v - 30, 0.0, 0.18)
        else:
            M.add('organ', man.play(m, v - 14, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in ARP:
        s = sec(t)
        quiet = 14 if s == 2 else (10 if s in (0, 'in') else 8)
        o.play('harp', m, t, max(dd, 0.6), v - quiet, 0.35, 0.45)
    # the gust in the first verse, and the frost growing
    g0, g1 = BAR[VERSES[0] + 2], BAR[VERSES[0] + 4]
    o.wind(g0 - 0.5, g1 + 1.0, level=0.25, pan=0.5)
    for e in EVENTS:
        if e['v'] == 1 and e['k'] % 4 == 0:
            o.hit('triangle', e['t'], 58 + (e['k'] % 8), gain=0.08, pan=0.4 * np.sin(e['k']))
    o.hit('cymbal swell', BAR[LIFT] - 0.6, 96, gain=0.26)
    o.hit('timpani roll', BAR[LIFT], 88, pitch=-2, gain=0.22)
    o.hit('timpani', BAR[VERSES[3]], 100, pitch=0, gain=0.26)
    tg = gold_time()
    M.add('bells', bells.play(74, 90), tg, 0.42, porch)
    o.hit('cymbal swell', tg - 0.8, 84, gain=0.18)
    o.hit('timpani roll', BAR[LAST] - 1.0, 92, pitch=-1, gain=0.26)
    M.add('bells', bells.play(67, 96), BAR[LAST], 0.48, porch)
    M.add('bells', bells.play(74, 84), BAR[LAST] + 0.05, 0.3, -0.3)
    o.hit('triangle', BAR[LAST] + 0.02, 74, gain=0.15, pan=porch)
