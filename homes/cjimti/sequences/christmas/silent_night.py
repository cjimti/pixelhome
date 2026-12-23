"""Silent Night: Gruber's carol in three verses by candlelight, under a star over the porch.

The house is a quiet night, deep blue along the wings and Side with stars twinkling slowly over the whole house, and candle flames standing along the roofline: at the
corners, along the wings and on Side, each flickering on its own. In the first verse they are lit one at a time, a bar
apiece, from the two ends of the house inwards to the porch, and on "Sleep in heavenly peace" a silver star
appears over the middle of Porch Front, a soft glimmer round it. Every note of the tune is a breath that brightens the flames a little, and the star
brightens with the high notes.

In the second verse light streams from the star: at the start of every line a soft gold glow leaves the star and runs
out both ways along the roofline, round the porch and down to the ends of the house, leaving a trail of gold dust. The third verse, a step higher, is
the radiant one: a warm shimmer rises over the whole house, every pixel swelling softly on its own with gold dust
glinting in it, slow rings of light pulse out from the star on its last line,
and the tag settles back to the candles and the star, which is the last thing to fade.

The music is our arrangement of Gruber's tune (silent_night.notes, transcribed to silent_night.musicxml and timed into
silent_night.score.json): a harp rocking in eighths under the tune on flute, then violins, then oboe with horns, a
cello holding the bass, and a glockenspiel on the last line. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, part, porch_light, sections
from pixelhome.fx import DT, Flicker, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH05'
TITLE = 'Silent Night'
KIND = 'show'
DESCRIPTION = ("Gruber's carol in three verses by candlelight: flames lit one by one along the roofline, a silver star "
               "over the porch, light streaming from it, and a warm glow over the house in the last verse.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Arp'))
V1, V2, LIFT, V3, TAG = 1, 13, 25, 26, 38
STARTS = [('intro', 1), ('v1', V1), ('v2', V2), ('lift', LIFT), ('v3', V3), ('tag', TAG)]

NIGHT = hexc('#0a1850')
FLAME = hexc('#ff9030')
CORE = hexc('#ffd890')
STAR = hexc('#e8f0ff')
GLOW = hexc('#ffc060')
WARM = hexc('#ffd8a8')


# The balls are lanterns, a candle breathing inside each. In the second verse gold drifts down them from the star, in the
# third they shimmer all over, and they end as they began.
BALL_GLOW = [FLAME, GLOW]
BALLS = [(0, balls.candle([FLAME, CORE], 0.6, 'Mel'), balls.stars([STAR], 0.10, 0.5, 0.35), balls.trio('swell')),
         (BAR[V1 + 8], balls.candle([FLAME, CORE], 0.65, 'Mel'), balls.stars([STAR], 0.22, 0.7, 0.4)),
         (BAR[V2], balls.candle([FLAME, CORE], 0.6, 'Mel'), balls.snow(GLOW, 0.12, 0.28, 0.75)),
         (BAR[LIFT], balls.rise([FLAME, GLOW, WARM], CORE, 0.75)),
         (BAR[V3], balls.glow([GLOW, WARM, FLAME], 0.75, 8.0), balls.stars([STAR, WARM], 0.35, 0.95, 0.5), balls.glitter(CORE, 0.012, 1.5)),
         (BAR[V3 + 8], balls.ripple([BAR[_b] for _b in range(V3 + 8, TAG)], [CORE], lv=0.9, speed=0.9, tau=2.0), balls.stars([STAR, GLOW], 0.35, 0.8, 0.5)),
         (BAR[TAG], balls.candle([FLAME, CORE], 0.55), balls.stars([STAR], 0.10, 0.5, 0.35))]


def render(G, seed=5):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d = H.m, H.d
    from_porch = np.abs(d - H.porch)
    # candles: along the wings, the corners and Side, in the order they are lit (outer ends first, towards the porch)
    pts = [(H.a['Left'] + 0.15 * (H.b['Left'] - H.a['Left'])), H.L - 0.1 * (H.b['Right'] - H.a['Right']),
           H.mid('Side'), H.mid('Left'), H.a['Right'] + 0.6 * (H.b['Right'] - H.a['Right']),
           H.b['Left'], H.a['Right'], H.a['Right'] + 0.3 * (H.b['Right'] - H.a['Right']),
           H.a['Porch Front'], H.b['Porch Front'], H.mid('Porch Left'), H.mid('Porch Right')]
    shapes = [np.exp(-((d - c) / 7.0) ** 2) for c in pts]
    halo = [np.exp(-((d - c) / 30.0) ** 2) for c in pts]
    flick = Flicker(rng, len(pts), 1.5, 5.0)
    slow = Flicker(rng, len(pts), 0.2, 0.7)
    star = np.exp(-(from_porch / 10.0) ** 2)
    rays = np.exp(-(from_porch / 70.0) ** 2) * m['Porch Front']
    breath = decay(t_all, [n[0] for n in MEL], 0.9)
    pitch = np.zeros(F)
    for n in MEL:
        pitch[t_all >= n[0] - 0.02] = n[2]
    line_starts = [BAR[b] for b in range(V2, V2 + 12, 2)]
    sky = Twinkle(G.N, seed, rate=0.25)                            # stars, slow
    sky_on = (np.arange(G.N) % 3 == 0)
    dust = Glitter(G.N, seed + 1, rate=4.0)                        # gold dust, gentle
    shimmer = Twinkle(G.N, seed + 2, rate=0.35)
    glim = np.exp(-(from_porch / 35.0) ** 2) * m['Porch Front']
    whole = sum(m[r] for r in m)
    t_star = BAR[V1 + 8]
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        name, p = sections(STARTS, b)
        dusk = smoothstep(0, 2.0, t) * (1 - smoothstep(END + 0.2, D, t))
        fr = light(NIGHT, 0.1 * (m['Left'] + m['Right'] + m['Side']) * dusk)
        fr += light(STAR, 0.32 * sky(t, 0.3) * sky_on * whole * dusk)
        # candles: lit one a bar through the first verse, the first as the song begins
        n_lit = min(len(pts), smoothstep(0.1, 1.2, t) + max(0.0, (t - BAR[V1]) / (BAR[V1 + 1] - BAR[V1])))
        fl = flick(t)
        sl = slow(t)
        level = 0.55 + 0.25 * breath[f]
        if name == 'v3' or name == 'tag':
            level += 0.15
        end_fade = 1 - smoothstep(END + 0.2, D, t)
        for i, (sh, ha) in enumerate(zip(shapes, halo)):
            on = np.clip(n_lit - i, 0, 1)
            if on <= 0:
                continue
            e = on * level * (1 + 0.12 * fl[i] + 0.08 * sl[i]) * end_fade
            fr += light(FLAME, e * ha * 0.5) + light(CORE, e * sh)
        # the star: from "Sleep in heavenly peace" on, brighter on the high notes
        s_on = smoothstep(t_star, t_star + 3.0, t)
        hi = np.clip((pitch[f] - 62) / 14.0, 0, 1)
        s_lvl = s_on * (0.6 + 0.3 * hi + 0.1 * breath[f])
        if name == 'v3':
            s_lvl += 0.15
        fr += light(STAR, s_lvl * star) + light(STAR, 0.35 * s_lvl * rays)
        fr += light(STAR, 0.8 * dust(t, 0.35 * s_lvl * glim, 1.5))      # a soft glimmer round the star
        # the second verse: light streams from the star at the start of every line
        if name == 'v2':
            for t0 in line_starts:
                age = t - t0
                if 0 <= age < 6:
                    r = 260 * age
                    head = np.exp(-((from_porch - r) / 30.0) ** 2)
                    tail = np.where(from_porch < r, np.exp(-(r - from_porch) / 160.0), 0)
                    fr += light(GLOW, (0.7 * head + 0.15 * tail) * np.exp(-age / 3.0))
                    fr += light(GLOW, 0.8 * dust(t, 0.5 * tail * np.exp(-age / 2.0), 1.5))
        # the third verse: a warm light over the house, rings from the star on the last line
        if name in ('v3', 'tag', 'lift'):
            rise = smoothstep(BAR[LIFT], BAR[V3 + 2], t) * (1 - 0.6 * smoothstep(BAR[TAG], END, t))
            fr += light(WARM, rise * whole * end_fade * (0.08 + 0.5 * shimmer(t, 0.4)))
            fr += light(GLOW, 0.7 * dust(t, 0.06 * rise * whole * end_fade, 1.5))
            if name == 'v3' and p >= 8:
                ph = ((t - BAR[V3 + 8]) / 2.2) % 1
                ring = np.exp(-((from_porch - ph * 900) / 45.0) ** 2) * (1 - ph)
                fr += light(GLOW, 0.5 * ring)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp rocking in eighths under the tune: flute in the first verse, violins in the second, oboe and violins in
    the third with horns holding the harmony; cellos and a soft bass on the roots, violas holding the chord in the
    later verses, a glockenspiel doubling the last line. Gentle throughout."""
    H = House(G)
    o = Orchestra(M, level=3.0, produced=True)
    porch = H.pan_run('Porch Front')

    def sec(t):
        return sections(STARTS, bar_of(t))
    for t, dd, m, v, h, _ in MEL:
        name, p = sec(t)
        v = v - 14
        if name == 'intro':
            o.play('flutes', m + 12, t, dd, v, porch, 0.4)
        elif name == 'v1':
            o.play('flutes', m + 12, t, dd * 0.98, v, -0.15, 0.5)
        elif name == 'v2':
            o.play('violins', m, t, dd * 0.98, v + 2, 0.15, 0.5)
        else:
            o.play('oboes', m, t, dd * 0.98, v, -0.1, 0.45)
            o.play('violins', m, t, dd * 0.98, v - 4, 0.2, 0.35)
            if p >= 8 or name == 'tag':
                o.play('glock', m + 12, t, dd, v - 6, porch, 0.18)
    for t, dd, m, v, h, _ in HAR:
        o.play('horns', m, t, dd, v - 20, -0.3, 0.35)
    for t, dd, m, v, h, _ in BASS:
        o.play('cellos', m + 12 if m < 43 else m, t, dd, v - 24, -0.2, 0.4)
        if sec(t)[0] in ('v2', 'v3', 'tag'):
            o.play('basses', m, t, dd, v - 26, 0.2, 0.3)
    for t, dd, m, v, h, _ in ARP:
        o.play('harp', m, t, max(dd, 0.6), v - 18, 0.35, 0.5)
    # violas hold the chord in the later verses: each half-bar's three arpeggio notes, the upper two held
    for i in range(0, len(ARP) - 2, 3):
        ns = ARP[i:i + 3]
        t0 = ns[0][0]
        if sec(t0)[0] in ('v2', 'v3', 'tag'):
            dur = ns[-1][0] + ns[-1][1] - t0
            for n in ns[1:]:
                o.play('violas', n[2] if n[2] >= 50 else n[2] + 12, t0, dur, n[3] - 30, -0.1, 0.22)
    M.add('perc', o.hits['triangle'].play(70), BAR[TAG + 1], 0.15, porch)
