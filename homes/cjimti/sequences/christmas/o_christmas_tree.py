"""O Christmas Tree: O Tannenbaum in three verses and a music-box verse, the house dressed as a Christmas tree.

The roofline is read as a tree: the two wings are its lowest branches, the porch runs rise from the street to the back
like its sides, and the middle of Porch Front is the top, where the star goes. Through the first verse an evergreen
garland grows up the tree from the outer ends of the wings to the top, warm fairy lights twinkling along it and
glass-ball ornaments (red, the odd one gold) appearing as it climbs, and when it reaches the top the gold star lights,
glittering. From then on every note of the tune flares the ornaments at its own height on the tree, low notes on the
wings and high notes up on the porch, each in a burst of glitter, and the long notes run green tinsel glitter along the
garland at that height. Side, down the left flank, holds the presents, red and green, from the second verse.

In the second verse a red chain of lights winds up the tree, a step on every beat. The music-box verse is softer, the
fairy lights twinkling slowly and one ornament sparkling wherever the glockenspiel strikes, and the last verse, a step
higher, is the tree in full: tinsel glitter waves running up it on every bar, comets of gold falling from the star at
the end of each line, and the star blazing into glitter over the whole tree on the final chord.

The music is our arrangement of the tune (o_christmas_tree.notes, transcribed to o_christmas_tree.musicxml and timed
into o_christmas_tree.score.json): a waltz with the tune on clarinet, then violins and flute, a music-box verse on
glockenspiel and harp, and the last verse for the whole band. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smooth_noise, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet

CODE = 'CH06'
TITLE = 'O Christmas Tree'
KIND = 'show'
DESCRIPTION = ("O Tannenbaum with the house dressed as a tree: a twinkling garland grows up the porch to a glittering "
               "star, every note flares the ornaments at its height, and a red chain of lights winds up the tree.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
INTRO, V1, V2, BOX, V3 = 2, 2, 14, 26, 38
STARTS = [('intro', 1), ('v1', V1), ('v2', V2), ('box', BOX), ('v3', V3)]

PINE = hexc('#0a8a26')
DEEP = hexc('#034010')
GOLD = hexc('#ffb020')
TINSEL = hexc('#70ff90')
RED = hexc('#ff1810')
FAIRY = hexc('#ffd8a0')


def height(m, key_up):
    """Where on the tree a note sits: 0 at the bottom of the wings to 1 at the top (D4 to E5 in G; a step up in A)."""
    return float(np.clip((m - key_up - 61) / 16.0, 0, 1))


# The balls are the tree's biggest ornaments: tinsel grows over them in the first verse, a red chain winds round them in the
# second, they are music boxes turning in the third, and glass ornaments blazing in the last.
BALL_GLOW = [PINE, FAIRY]
BALLS = [(0, balls.gather([PINE, PINE, RED, PINE, GOLD], 0.85, 0.0, 1.0, BAR[V2] - 0.4), balls.shower('Mel', FAIRY, 0.12)),
         (BAR[V2], balls.orbit([RED], src=balls.beats(BAR, V2, 3), n=2, tilt=0.6), balls.glow([PINE, DEEP], 0.6), balls.shower('Mel', GOLD, 0.2)),
         (BAR[BOX], balls.spin([RED, GOLD, PINE], balls.beats(BAR, BOX, 3), 6, soft=0.8, lv=0.65, accent=0.1), balls.shower('Mel', FAIRY, 0.12)),
         (BAR[V3], balls.climb('Mel', [PINE, TINSEL, GOLD, RED]), balls.glow([PINE], 0.6), balls.shower('Mel', GOLD, 0.3)),
         (BAR[V3 + 8], balls.ripple(balls.beats(BAR, V3 + 8, 3), [TINSEL, RED, GOLD]), balls.glitter(GOLD, 0.10)),
         (BAR[49], balls.burst([BAR[49]], [GOLD], 1.5), balls.glitter(GOLD, 0.25))]


def render(G, seed=6):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    tree = (j >= 0).astype(float)                                   # everything but Side
    needles = 0.7 + 0.3 * smooth_noise(rng, d, 18.0)
    # ornaments every ~38 units, a little irregular, each a soft ball
    pos = np.arange(10, H.L, 38.0) + rng.uniform(-8, 8, len(np.arange(10, H.L, 38.0)))
    near = np.argmin(np.abs(d[:, None] - pos[None, :]), axis=1)
    ball = np.exp(-((d - pos[near]) / 6.0) ** 2) * tree
    halo = np.exp(-((d - pos[near]) / 16.0) ** 2) * tree
    ball_col = np.stack([GOLD if k % 6 == 3 else RED for k in near])
    fairy = Twinkle(G.N, seed, rate=0.9)
    fairy_on = (np.arange(G.N) % 3 == 1) * tree                      # a fairy light every third pixel
    fairy_col = np.where(((np.arange(G.N) // 3) % 6 == 0)[:, None], FAIRY, RED)   # mostly red, a few warm white
    gl = Glitter(G.N, seed + 1, rate=9.0)
    tinsel = Glitter(G.N, seed + 2, rate=14.0)
    twinkle_pick = rng.integers(0, len(pos), len(MEL))
    presents = (np.floor(d / 45.0) % 2) * m['Side']
    ribbon = Twinkle(G.N, seed + 3, rate=0.5)
    from_porch = np.abs(d - H.porch)
    star = np.exp(-(from_porch / 9.0) ** 2)
    star_glit = np.exp(-(from_porch / 30.0) ** 2) * m['Porch Front']
    t_top = BAR[V2] - 0.5                                            # the garland reaches the top at the end of verse 1
    starts = np.array([n[0] for n in MEL])
    chain_beats = np.array(sorted({round(n[0], 4) for n in CHD if V2 <= bar_of(n[0]) < BOX}))
    falls = [n[0] + n[1] for n in MEL if bar_of(n[0]) >= V3 and n[1] > 0.55]
    last = MEL[-1][0]
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        name, p = sections(STARTS, b)
        up = 2 if name == 'v3' else 0
        g = 0.0 if t < BAR[V1] else smoothstep(BAR[V1], t_top, t) * 1.05
        grown = smoothstep(g + 0.02, g - 0.02, j) * tree
        lvl = {'intro': 0.1, 'v1': 0.3, 'v2': 0.3, 'box': 0.2, 'v3': 0.36}[name]
        fr = light(DEEP, 0.12 * tree * smoothstep(0, 1.5, t))
        fr += light(PINE, lvl * needles * grown)
        # the fairy lights along the garland
        rate = 0.35 if name == 'box' else 0.55
        fr += fairy_col * (0.6 * fairy(t, rate) * fairy_on * grown)[:, None] ** 2.2
        # ornaments on the grown garland, flaring with the tune
        orn = 0.4 * ball * grown
        burst = np.zeros(G.N)
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        for n in MEL[max(0, k - 3):k + 1]:
            age = t - n[0]
            if age < 0 or age > 1.2:
                continue
            e = np.exp(-age / 0.45)
            if name == 'box':                                        # the music box: one ornament a note
                pick = twinkle_pick[MEL.index(n)]
                orn = orn + 0.9 * e * ball * (near == pick)
                burst = burst + 0.6 * e * halo * (near == pick)
            else:
                h = height(n[2], up)
                at = np.exp(-((j - h) / 0.07) ** 2)
                orn = orn + 1.0 * e * ball * at * grown
                burst = burst + 0.5 * e * halo * at * grown
                if n[1] > 0.55:                                     # a long note: tinsel at that height
                    band = np.exp(-((j - h) / 0.1) ** 2) * grown
                    fr += light(TINSEL, 0.85 * tinsel(t, 0.5 * min(1, (age + 0.1) / 0.3) * np.exp(-age / 0.9) * band))
        fr += ball_col * (np.clip(orn, 0, 1.2) ** 2.2)[:, None]
        fr += light(RED, 0.9 * gl(t, np.clip(burst, 0, 0.7)))
        if name == 'v2':                                            # a gold chain winds up the tree on the beat
            kb = int(np.searchsorted(chain_beats, t + 1e-6, side='right'))
            if kb:
                beat = np.exp(-(t - chain_beats[kb - 1]) / 0.3)
                links = ((np.floor(j * 48).astype(int) - kb) % 6 == 0) * tree
                fr += light(RED, (0.45 + 0.5 * beat) * links)
        if name == 'v3':                                            # tinsel waves up the tree every bar
            ph = ((t - BAR[V3]) / (BAR[V3 + 1] - BAR[V3])) % 1
            wave = np.exp(-((j - ph) / 0.07) ** 2) * tree
            fr += light(TINSEL, 0.9 * tinsel(t, 0.55 * wave))
            for t0 in falls:                                        # comets fall from the star at each line's end
                a = t - t0
                if 0 <= a < 1.0:
                    core, tail = comet(j, 1 - a, 0.12, -1, 0.02)
                    fr += light(GOLD, (core + 0.6 * tail * (0.4 + 0.6 * gl(t, 0.7, sharp=1))) * tree * np.exp(-a / 0.6))
        # Side: the presents under the tree, red and green, their ribbons twinkling, from the second verse
        gifts = smoothstep(BAR[V2], BAR[V2] + 2, t) * m['Side']
        fr += light(RED, 0.35 * gifts * presents) + light(PINE, 0.4 * gifts * (1 - presents))
        fr += light(GOLD, 0.6 * gifts * ribbon(t, 0.15))
        # the star at the top, glittering
        s = smoothstep(t_top - 0.3, t_top + 0.8, t)
        blaze = smoothstep(BAR[V3 + 11], BAR[V3 + 11] + 0.8, t) if V3 + 11 in BAR else 0
        fade = 1 - smoothstep(END - 0.3, D, t)
        fr += light(GOLD, (0.75 + 0.25 * blaze) * s * star * (0.4 + 0.6 * fade))
        fr += light(GOLD, 0.9 * s * fade * gl(t, (0.3 + 0.3 * blaze) * star_glit))
        a = t - last
        if a >= 0:                                                  # the final chord: glitter over the whole tree
            fr += light(GOLD, 0.9 * gl(t, 0.5 * np.exp(-a / 1.0) * tree))
            fr += light(TINSEL, 0.6 * tinsel(t, 0.25 * np.exp(-a / 1.0) * tree))
        out[f] = fr * (0.35 + 0.65 * fade)
    return porch_light(np.clip(out, 0, 1), G, hexc('#a8ffb8'))


def score(M, G):
    """A waltz: cellos and basses pizzicato on the oom, harp and piano on the pah-pahs. The tune is on clarinet in the
    first verse, violins with flute in the second, glockenspiel and harp in the music-box verse (the band dropping to
    pizzicato), and violins with trumpet and glockenspiel in the last, horns taking the harmony."""
    H = House(G)
    o = Orchestra(M, level=3.0, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.45, 'keys')
    porch = H.pan_run('Porch Front')

    def sec(t):
        s = sections(STARTS, bar_of(t))[0]
        return 'v1' if s == 'intro' else s                  # the upbeat belongs to the first verse
    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s == 'intro':
            o.play('glock', m, t, dd, v - 6, porch, 0.4)
            o.play('harp', m, t, dd, v - 10, porch, 0.35)
        elif s == 'v1':
            o.play('clarinets', m, t, dd * 0.95, v - 4, -0.1, 0.55)
        elif s == 'v2':
            o.play('violins', m, t, dd * 0.95, v - 2, 0.15, 0.5)
            o.play('flutes', m + 12, t, dd * 0.9, v - 16, -0.3, 0.22)
        elif s == 'box':
            o.play('glock', m, t, dd, v - 2, porch, 0.45)
            o.play('harp', m, t, dd, v - 8, porch, 0.4)
        else:
            o.play('violins', m, t, dd * 0.95, v, 0.2, 0.5)
            o.play('trumpets', m, t, dd * 0.88, v - 6, porch, 0.35)
            o.play('glock', m, t, dd, v - 14, porch, 0.2)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        if s == 'box':
            o.play('flutes', m + 12, t, dd * 0.9, v - 22, -0.3, 0.2)
        else:
            o.play('horns', m, t, dd * 0.92, v - 8, -0.3, 0.4)
    for t, dd, m, v, h, _ in BASS:
        o.play('cellos', m + 12 if m < 43 else m, t, 0.2 if dd < 1 else dd, v - 8, -0.2, 0.45)
        if sec(t) != 'box':
            o.play('basses', m, t, 0.2 if dd < 1 else dd, v - 10, 0.2, 0.35)
    for t, dd, m, v, h, _ in CHD:
        if sec(t) == 'box':
            o.play('harp', m, t, 0.4, v - 22, 0.35, 0.3)
        else:
            M.add('piano', piano.play(m, v - 18, dur=min(dd, 0.35), release=0.15), t, 0.5, 0.1)
            o.play('harp', m + 12, t, 0.4, v - 24, 0.35, 0.22)
    o.hit('cymbal swell', BAR[V3] - 1.2, 96, gain=0.25)
    o.hit('triangle', BAR[V3], 90, gain=0.3)
    o.hit('timpani roll', BAR[V3 + 11], 92, pitch=0, gain=0.25)
