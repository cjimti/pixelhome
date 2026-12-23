"""Sinfony: the overture as thunder and lightning, then a fugue of four colours chasing round the house.

The Grave. A storm gathers: violet and deep blue clouds roll along the whole roofline, and every long dotted note of the
strings is a blow, a great wave of electric blue or magenta thrown from the porch out to both ends. The short notes
that snap after each one are lightning, jagged white forks jumping across the clouds. On the last chord the storm
holds, and the sparks fall out of it.

Then the fugue, and each string part comes in as a colour with a bouncing light for every note. The first violins are
gold, alone on the whole house: stripes that jump a step with each note of the subject, and bright balls that leap
out from the porch on both sides as high as the tune goes. The second violins answer in hot pink, the violas in
turquoise and the basses in green, and as each part arrives it takes its own runs of the house from the gold,
until four colours are bouncing at once. Then the music leaps to the fugue's last entry, fortissimo: a white flash, and
the four colours leave their runs and chase one another round the whole house. The Più lento pulls them together,
chord by chord, into great slow rings, and the last chord opens every colour out from the porch at once.

The music is Handel's own: Messiah No. 1, the Grave's bars 1-4 and 9-11 with its second-time chord (bar 12), the
fugue's exposition, bars 13-25 to the first cadence, and its end from the fortissimo entry at the letter F, bars
86-97 with the Più lento, transcribed from Prout's full score (Novello, 1902) into sinfony.musicxml and timed by
scripts/score_excerpt.py at Prout's marks, Grave crotchet 60 and Allegro moderato 116, the Più lento at 80. Strings
only, as Handel scored it, with a harpsichord continuo; the last chord is held.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, hash01

CODE = 'MS01'
TITLE = 'Sinfony'
KIND = 'show'
DESCRIPTION = ("The overture: thunder rolls out from the porch and lightning snaps after it, then the fugue's four voices "
               "chase round the house in gold, pink, turquoise and green.")
VOICEOVER = ("Messiah. Handel wrote it in twenty-four days, and its first performance raised money for prisoners "
             "and hospitals.")

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.5                                  # the last chord held
D = round(END + HOLD, 2)
PARTS = ('Vn1', 'Vn2', 'Va', 'Bassi')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in PARTS}
T_CHORD = BAR[12]                           # the Grave's second-time chord
T_FUGUE = BAR[13]
T_LAST = BAR[86]                            # the fortissimo entry at the letter F
T_TUTTI = BAR[87]
T_LENTO = BAR[95]
T_FINAL = BAR[97]
BEAT = (BAR[14] - BAR[13]) / 4
ENTRY = {p: next(n[0] for n in PART[p] if n[0] >= T_FUGUE - 0.01) for p in PARTS}

VIOLET = hexc('#6c10f0')
NAVY = hexc('#0414a0')
BLUE = hexc('#0840ff')
ELECTRIC = hexc('#10a0ff')
MAGENTA = hexc('#e808b0')
WHITE = hexc('#f0f6ff')
SUN = hexc('#ffe6a0')
GOLD = hexc('#ffac08')
PINK = hexc('#ff1078')
TURQ = hexc('#00d0c8')
GREEN = hexc('#18e030')
COLOUR = {'Vn1': GOLD, 'Vn2': PINK, 'Va': TURQ, 'Bassi': GREEN}
SHADE = {'Vn1': hexc('#b02800'), 'Vn2': hexc('#5008b0'), 'Va': hexc('#0828d0'), 'Bassi': hexc('#006078')}
RUNS = {'Vn1': ('Porch Front',), 'Vn2': ('Left', 'Side'), 'Va': ('Right',), 'Bassi': ('Porch Left', 'Porch Right')}


def grave_events():
    """The Grave's rhythm: (the long dotted notes' times, the short snaps' times)."""
    long_, short = set(), set()
    for p in PARTS:
        for t, d, *_ in PART[p]:
            if t < T_CHORD + 0.01:
                (long_ if d > 0.6 else short).add(round(t, 2))
    return sorted(long_), sorted(short - long_)


# Storm lanterns in the Grave: violet cloud turning in the balls, blue blows and forks of lightning. In the fugue each ball takes
# a voice, gold, pink and turquoise, and bounces its notes, until all three spin in every colour.
BALL_GLOW = [VIOLET, BLUE]
_blows = sorted({n[0] for p in PARTS for n in EX['notes'] if n[5] == p and n[1] > 1.0 and n[0] < T_FUGUE})
_snaps = sorted({n[0] for n in EX['notes'] if n[5] == 'Vn1' and n[1] < 0.4 and n[0] < T_CHORD})
_four = [GOLD, PINK, TURQ, GREEN]
BALLS = [(0, balls.burst(_blows, [ELECTRIC, MAGENTA], 0.9), balls.bolt(_snaps, WHITE), balls.glow([VIOLET, NAVY, BLUE], 0.65, 5.0, 1.0)),
         (T_CHORD, balls.glow([VIOLET, BLUE], 0.6, 5.0), balls.glitter(WHITE, 0.12)),
         (T_FUGUE, balls.climb('Vn1', [GOLD, SUN], fill=0.5), balls.shower('Vn1', SUN, 0.2)),
         (ENTRY['Vn2'], balls.climb('Vn1', [GOLD, SUN], fill=0.5, who='tp'), balls.climb('Vn2', [PINK, MAGENTA], fill=0.5, who='r'), balls.glitter(SUN, 0.05)),
         (ENTRY['Va'], balls.climb('Vn2', [PINK, MAGENTA], fill=0.5, who='t'), balls.climb('Vn1', [GOLD, SUN], fill=0.5, who='p'),
          balls.climb('Va', [TURQ, GREEN], fill=0.5, who='r'), balls.glitter(WHITE, 0.05)),
         (T_LAST, balls.halves('Vn1', GOLD, PINK), balls.shower('Vn1', WHITE, 0.3)),
         (T_TUTTI, balls.burst([T_TUTTI], [WHITE], 0.8), balls.spin(_four, balls.every(BEAT, T_TUTTI), 8, 0.8), balls.shower('Vn1', WHITE, 0.25)),
         (T_LENTO, balls.toll('Bassi', _four, 1.2), balls.glow(_four, 0.6)),
         (T_FINAL, balls.burst([T_FINAL], [SUN], 1.5), balls.spin(_four, balls.every(BEAT, T_FINAL), 4, soft=1.0, lv=0.8), balls.glitter(WHITE, 0.14))]


def render(G, seed=1):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit = Glitter(G.N, seed, 11.0)
    blows, snaps = (Onsets(x) for x in grave_events())
    on = {p: Onsets(PART[p], T_FUGUE - 0.02) for p in PARTS}
    notes = {p: [n for n in PART[p] if n[0] >= T_FUGUE - 0.02] for p in PARTS}
    span = {p: (min(n[2] for n in notes[p]), max(n[2] for n in notes[p])) for p in PARTS}
    home = {p: sum(H.m[r] for r in RUNS[p]) for p in PARTS}
    lento = Onsets([n for p in PARTS for n in PART[p]], T_LENTO)
    # along each part's own runs, 0 at the end nearest the porch's middle to 1 at the other
    along = {}
    for p in PARTS:
        m = home[p] > 0
        along[p] = np.zeros(G.N)
        along[p][m] = (dist[m] - dist[m].min()) / (dist[m].max() - dist[m].min())
    fork = np.floor(d / 13.0).astype(int)
    lap = {p: i for i, p in enumerate(PARTS)}

    def bounce(fr, p, t, where, mask, size):
        """A ball for part p, leaping to each note's pitch along `where` (0..1), squashed at the bottom of each hop."""
        k = on[p].count(t)
        if not k:
            return fr
        ns = [n for n in notes[p] if abs(n[0] - on[p].t[k - 1]) < 0.002]
        lo, hi = span[p]
        y = (max(n[2] for n in ns) - lo) / max(1, hi - lo)
        a = t - on[p].t[k - 1]
        y0 = y
        if k > 1:
            prev = [n for n in notes[p] if abs(n[0] - on[p].t[k - 2]) < 0.002]
            y0 = (max(n[2] for n in prev) - lo) / max(1, hi - lo)
        u = min(1.0, a / 0.09)
        c = 0.06 + 0.88 * (y0 + (y - y0) * u)
        held = 1.0 if a < max(n[1] for n in ns) + 0.05 else np.exp(-(a - max(n[1] for n in ns) - 0.05) / 0.25)
        ball = np.exp(-((where - c) / size) ** 2) * mask * held
        return over(fr, SUN, np.clip(1.3 * ball, 0, 1), 1.0)

    for f in range(F):
        t = f * DT
        if t < T_FUGUE:
            # ---- the Grave: storm clouds, a wave for every blow, lightning for every snap ----
            cloud = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 250.0 + 0.16 * t) + 1.8 * np.sin(2 * np.pi * (d / 610.0 - 0.07 * t)))
            fr = light(cycle([VIOLET, NAVY, BLUE, NAVY], d / 310.0 + 0.2 * t, 1.0), 0.24 + 0.36 * cloud)
            for i, a in blows.recent(t, 3.2):
                r = a / 1.25
                c = (ELECTRIC, MAGENTA)[i % 2]
                wave = smoothstep(r + 0.015, r - 0.015, far) * np.exp(-np.maximum(r - far, 0) / 0.20)
                fr = over(fr, c, np.clip(1.25 * wave * np.exp(-max(0, a - 1.2) / 0.7), 0, 1), 1.0)
                fr = over(fr, WHITE, np.exp(-((far - r) / 0.022) ** 2), 1.0)
            for i, a in snaps.recent(t, 0.45):
                z = int(a * 22)
                bolt = hash01(fork, i, z // 3, seed) < 0.30
                zone = np.abs(((d / H.L + 0.37 * i) % 1.0) - 0.5) < 0.30
                fr = over(fr, WHITE, bolt * zone * np.exp(-a / 0.16), 1.0)
            if t >= T_CHORD:
                a = t - T_CHORD
                fr += light(WHITE, 1.0 * glit(t, 0.45 * np.exp(-a / 1.4), 1.5))
                fr = fr * (1 - 0.9 * smoothstep(T_FUGUE - 0.8, T_FUGUE - 0.1, t))
        elif t < T_LAST:
            # ---- the fugue: each part takes its runs as it enters; before that the first violins have them all ----
            q = on['Vn1'].step(t, 0.08)
            e = on['Vn1'].hit(t, 0.18)
            fr = light(cycle([GOLD, SHADE['Vn1']], dist / 48.0 - 0.5 * q, 0.15), 0.42 + 0.45 * e)
            fr = bounce(fr, 'Vn1', t, far, 1.0, 0.035)
            for p in ('Vn2', 'Va', 'Bassi'):
                a = t - ENTRY[p]
                if a < -0.01:
                    continue
                q, e = on[p].step(t, 0.08), on[p].hit(t, 0.18)
                sweep = home[p] * smoothstep(a / 0.5 + 0.03, a / 0.5 - 0.03, along[p])
                fr = over(fr, cycle([COLOUR[p], SHADE[p]], dist / 48.0 - 0.5 * q, 0.15), sweep, 0.42 + 0.48 * e)
                fr = bounce(fr, p, t, along[p], sweep, 0.09)
                if a < 0.8:
                    fr += light(WHITE, 1.0 * glit(t, 0.7 * home[p] * np.exp(-a / 0.3), 1.4))
        elif t < T_LENTO:
            # ---- fortissimo: the four colours chase one another round the whole house ----
            a = t - T_LAST
            turn = a / BEAT * 0.5
            x = (d / H.L * 4 - turn) % 4
            fr = np.zeros((G.N, 3))
            for p in PARTS:
                i = lap[p]
                mine = ((np.floor(x) == i)).astype(float)
                u = x - i                                       # 0..1 across this part's quarter of the house
                q, e = on[p].step(t, 0.08), on[p].hit(t, 0.18)
                fr = over(fr, cycle([COLOUR[p], COLOUR[p], SHADE[p]], d / 40.0 - 0.5 * q, 0.15), mine, 0.5 + 0.5 * e)
                fr = bounce(fr, p, t, u, mine, 0.07)
                fr += light(WHITE, 1.0 * glit(t, 0.35 * mine * e, 1.5))
            fr = over(fr, WHITE, np.exp(-((((x % 1) + 0.5) % 1 - 0.5) / 0.03) ** 2), 0.9)        # the seams between them
            for tw in (T_LAST, T_TUTTI):
                z = t - tw
                if 0 <= z < 1.0:
                    fr = over(fr, WHITE, np.exp(-z / 0.13) * np.ones(G.N) if tw == T_LAST else np.exp(-((far - z / 0.7) / 0.05) ** 2), 1.0)
        else:
            # ---- Piu lento: great slow rings, chord by chord, and every colour at the end ----
            k, a = lento.count(t), lento.age(t)
            pal = [GOLD, PINK, VIOLET, TURQ]
            ph = dist / 180.0 - 0.5 * t
            fr = light(cycle(pal, ph, 0.7), 0.42 + 0.16 * np.sin(2 * np.pi * 2 * ph) + 0.25 * np.exp(-a / 0.4))
            r = a / 0.9
            fr = over(fr, pal[k % 4], smoothstep(r + 0.02, r - 0.02, far) * np.exp(-a / 0.8), 1.0)
            fr = over(fr, WHITE, np.exp(-((far - r) / 0.03) ** 2) * np.exp(-a / 1.0), 1.0)
            if t >= T_FINAL:
                z = t - T_FINAL
                r = z / 0.9
                inside = smoothstep(r + 0.02, r - 0.02, far)
                ph = dist / 85.0 - 1.1 * t
                fr = over(fr, cycle([GOLD, PINK, TURQ, GREEN, BLUE, MAGENTA], ph, 0.4), inside,
                          0.65 + 0.35 * np.sin(2 * np.pi * ph))
                fr = over(fr, WHITE, np.exp(-((far - r) / 0.06) ** 2), 1.0)
                fr += light(SUN, 1.0 * glit(t, inside * (0.12 + 0.4 * np.exp(-z / 1.2)), 1.5))
        out[f] = np.clip(fr, 0, 1)
    out *= smoothstep(0, 0.2, np.arange(F) * DT)[:, None, None]
    return finish(out, G)


def score(M, G):
    """The strings as Handel scored them, panned to their runs in the fugue: first violins from the porch, seconds
    left, violas right, basses from the porch runs; a harpsichord continuo; the last chord held."""
    o = Orchestra(M, level=2.9)
    pan = {'Vn1': 0.0, 'Vn2': -0.5, 'Va': 0.5, 'Bassi': 0.12}
    for p in PARTS:
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            grave = t < T_FUGUE - 0.01
            vel = v - (4 if dd < 0.2 else 0) - (0 if grave or t >= T_LAST - 0.01 else 4)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.12), vel, pan[p], 0.5)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.12), vel - 2, pan[p], 0.45)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel, pan[p], 0.5)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 8, pan[p], 0.35)
    # the continuo: the bass line, and in the Grave and the Più lento a chord on each beat from the parts sounding
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(96, v)), min(dd, 0.35)) for t, dd, m, v, h, _ in PART['Bassi']]
    upper = PART['Vn2'] + PART['Va']
    for t0, t1, beat in ((0.0, T_FUGUE - 0.1, 1.0), (T_LENTO, T_FINAL - 0.1, 0.75)):
        tb = t0
        while tb < t1:
            ch = sorted({n[2] for n in upper if n[0] <= tb + 0.02 < n[0] + n[1]})
            notes += [(tb, m, 62, 0.4) for m in ch if 52 <= m <= 76]
            tb += beat
    notes += [(END - 3.0 + 0.06 * i, m, 64, 3.0 + HOLD - 0.3) for i, m in enumerate((52, 55, 59, 64))]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.45, 0.0)
