"""Comfort Ye: a bright patchwork quilt spreads over a snowy blue house, then a highway runs out through the desert.

The house is out in the cold: deep blue and ice, snow blowing along the whole roofline, and the strings' quiet repeated
chords are gusts that pile it brighter. The tenor sings "Comfort ye" from the porch, and with every long note a quilt
spreads out from the middle of Porch Front over the cold: patches of red, orange, gold and pink, stitched with white,
plumping up on every chord of the strings. The first "comfort ye" covers the porch, the second, "comfort ye my people",
reaches out along the wings, and on the last one, sung alone, it covers the whole house to both ends, fold after fold.

Then the recitative. "The voice of him that crieth in the wilderness": the desert at sunset, dunes of magenta, purple
and orange drifting past, and every syllable he cries is a shock of light running out from the porch across them.
"Prepare ye the way of the Lord": the road appears, its white dashes coming on one by one from the porch to the ends.
"Make straight in the desert a highway": it starts to move, the dashes racing, red and white lights streaming along it,
faster with every word, and "for our God" turns the whole road to gold, rushing in to the porch under a shower of sparks.

The music is Handel's own: Messiah No. 2, the strings' opening and the tenor's first "Comfort ye" to the ad lib.
"Comfort ye" (bars 1-8), and the recitative from "The voice of him that crieth" to "for our God" (bars 30-37),
transcribed from Prout's full score (Novello, 1902) into comfort_ye.musicxml and timed by scripts/score_excerpt.py,
the Larghetto a little quicker than Prout's mark. Strings only, as Handel scored it; the tenor's line on violins and
an oboe, a harpsichord continuo in the recitative.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, hash01

CODE = 'MS02'
TITLE = 'Comfort Ye'
KIND = 'show'
DESCRIPTION = ("A patchwork quilt of red, orange and gold spreads over a snowy blue house with every \"comfort ye\", then "
               "a highway of racing lights runs through a desert sunset.")
VOICEOVER = 'Comfort ye, comfort ye my people, saith your God.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.5                                  # the last chord rings
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Tenor', 'Vn1', 'Vn2', 'Va', 'Bassi')}
TEN = PART['Tenor']
STRINGS = sorted({round(n[0], 3) for p in ('Vn1', 'Vn2', 'Va', 'Bassi') for n in PART[p]})
S_ON = np.array(STRINGS)
T_ADLIB = BAR[8]                            # "Comfort ye," ad lib., the strings silent
T_RECIT = BAR[30]
SING = EX['singing']
T_COMFORT = [BAR[4], TEN[[i for i, n in enumerate(TEN) if n[0] >= BAR[5]][0]][0], T_ADLIB]    # each "comfort ye"
T_PREPARE = [s[0] for s in SING if s[3].startswith('Prepare')][0] - 0.4      # its upbeat "Pre-" is in the bar before
T_STRAIGHT = [s[0] for s in SING if s[3].startswith('make straight')][0]
T_HIGHWAY = [s[0] for s in SING if s[3].startswith('a highway')][0]
T_GOD = [s[0] for s in SING if s[3].startswith('for our God')][0]

NAVY = hexc('#0424b0')
BLUE = hexc('#0858ff')
ICE = hexc('#30b0ff')
SNOW = hexc('#e8f4ff')
RED = hexc('#ff1428')
ORANGE = hexc('#ff6400')
GOLD = hexc('#ffb010')
PINK = hexc('#ff2880')
MAGENTA = hexc('#e00890')
PURPLE = hexc('#7010e0')
SUN = hexc('#ffe6a0')
QUILT = np.array([RED, GOLD, PINK, ORANGE, MAGENTA, GOLD])
DUNES = [MAGENTA, ORANGE, PURPLE, hexc('#ff3040')]
PATCH = 58.0                                # a patch's width


# The balls are out in the snow; each "Comfort ye" wraps them in the quilt, a patch a cup, plumping up on the strings. Then the
# desert at sunset turns in them and the highway's lights race round.
BALL_GLOW = [ICE, BLUE]
BALLS = [(0, balls.snow(SNOW, 0.24), balls.glow([BLUE, NAVY], 0.6), balls.ember([ICE], 0.7, S_ON.tolist())),
         (T_COMFORT[0], balls.gather(QUILT, 0.85, 0.05, 0.4, 3.0), balls.snow(SNOW, 0.18), balls.glow([BLUE, NAVY], 0.5)),
         (T_COMFORT[1], balls.gather(QUILT, 0.9, 0.4, 0.8, 4.0), balls.snow(SNOW, 0.12), balls.glow([BLUE], 0.5)),
         (T_ADLIB, balls.gather(QUILT, 0.95, 0.8, 1.0, 2.5), balls.shower('Tenor', SUN, 0.2)),
         (T_RECIT, balls.ripple('Tenor', [SUN, GOLD]), balls.glow([MAGENTA, PURPLE, ORANGE], 0.75, 5.0, 1.0)),
         (T_PREPARE, balls.gather([SNOW, ORANGE], 0.9, 0.05, 0.6), balls.glow([PURPLE, MAGENTA], 0.6), balls.shower('Tenor', SUN, 0.25)),
         (T_STRAIGHT, balls.orbit([SNOW, RED], 1.4, 4, 0.0, 1.0, 1.2), balls.glow([PURPLE, MAGENTA], 0.5)),
         (T_HIGHWAY, balls.orbit([SNOW, RED], 0.7, 4, 0.0, 1.0, 1.2), balls.glow([MAGENTA], 0.5), balls.glitter(SUN, 0.06)),
         (T_GOD, balls.burst('Tenor', [SUN, GOLD], 1.0), balls.glow([GOLD, ORANGE], 0.85), balls.glitter(SUN, 0.16))]


def render(G, seed=2):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, flakes = Glitter(G.N, seed, 10.0), Glitter(G.N, seed + 1, 5.0)
    strings = Onsets(STRINGS)
    voice = Onsets(TEN)
    # how far the quilt reaches: a fold farther on every note of each "comfort ye"
    goals = [(T_COMFORT[0], T_COMFORT[1], 0.0, 0.34), (T_COMFORT[1], T_ADLIB, 0.34, 0.68), (T_ADLIB, T_RECIT, 0.68, 1.06)]
    folds = []
    for a, b, r0, r1 in goals:
        ts = [n[0] for n in TEN if a - 0.01 <= n[0] < b - 0.01]
        folds += [(x, r0 + (r1 - r0) * (i + 1) / len(ts)) for i, x in enumerate(ts)]
    pk = np.floor(dist / PATCH).astype(int)
    pu = dist / PATCH - pk
    way = np.where(d < H.porch, 0, 3)
    stitch = np.exp(-(np.minimum(pu, 1 - pu) / 0.055) ** 2)
    weave = 0.5 + 0.5 * np.sin(2 * np.pi * dist / 11.0)
    for f in range(F):
        t = f * DT
        if t < T_RECIT:
            # ---- the cold: snow blowing along a blue house, gusting on every chord ----
            gust = strings.hit(t, 0.35)
            drift = cycle([NAVY, BLUE, ICE, BLUE], d / 200.0 - 0.3 * t, 1.0)
            fr = light(drift, smoothstep(0, 0.6, t) * (0.28 + 0.2 * np.sin(2 * np.pi * (d / 150.0 - 0.4 * t)) + 0.3 * gust))
            for i in range(5):                                        # flakes blowing past, each at its own speed
                sp = 60.0 + 34.0 * i
                x = (d - sp * t + 77.0 * i) / 120.0
                lane = np.exp(-(((x % 1) - 0.5) * 120.0 / 5.0) ** 2)
                fr = over(fr, SNOW, lane * (hash01(np.floor(x), i, seed) < 0.6), 0.9)
            fr += light(SNOW, 0.8 * flakes(t, 0.05 + 0.25 * gust, 1.6))
            # ---- the quilt ----
            r = 0.0
            for j, (ta, ra) in enumerate(folds):
                if t >= ta:
                    prev = folds[j - 1][1] if j else 0.0
                    u = min(1.0, (t - ta) / 0.7)
                    r = prev + (ra - prev) * (1 - (1 - u) ** 3)
            if r > 0:
                plump = 0.62 + 0.38 * np.exp(-strings.age(t) / 0.4) if t < T_ADLIB else 0.62 + 0.38 * np.exp(-voice.age(t) / 1.0)
                turn = strings.count(t) if t < T_ADLIB else len(S_ON[S_ON < T_ADLIB]) + int((t - T_ADLIB) / 0.5)
                lit = ((pk + turn) % 2 == 0)                        # patches take turns to plump up
                col = QUILT[(pk * 5 + way) % 6]
                lv = np.where(lit, plump, 0.5) * (0.82 + 0.18 * weave) * (0.7 + 0.3 * np.sin(np.pi * pu))
                cover = smoothstep(r + 0.008, r - 0.008, far)
                q = light(col, lv + 0.08)
                q = over(q, SUN, stitch * 0.85 * (0.5 + 0.5 * weave), 0.9)
                fr = fr * (1 - cover)[:, None] + q * cover[:, None]
                fr = over(fr, SUN, np.exp(-((far - r) / 0.018) ** 2) * (r < 1.03), 1.0)
                # the voice: a warm ripple over the quilt for every note
                fr = over(fr, SUN, 0.8 * rings(dist, t, voice, 420.0, 20.0, 2.4, 1.3) * cover, 1.0)
                if t >= T_ADLIB:
                    fr += light(SUN, 0.95 * glit(t, 0.12 * cover, 1.6))
        else:
            # ---- the desert at sunset, every syllable a shock of light across it ----
            a = t - T_RECIT
            ph = d / 230.0 + 0.28 * t
            dune = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 310.0 + 0.2 * t) + 1.2 * np.sin(2 * np.pi * d / 540.0))
            fr = light(cycle(DUNES, ph, 1.0), smoothstep(0, 0.4, a) * (0.28 + 0.4 * dune + 0.25 * strings.hit(t, 0.4)))
            road = smoothstep(T_PREPARE, T_STRAIGHT - 0.4, t)
            on = smoothstep(road * 1.1 + 0.02, road * 1.1 - 0.02, far + 0.05) if t >= T_PREPARE else 0 * far
            if t < T_STRAIGHT + 1.0:
                fr = over(fr, SUN, rings(dist, t, voice, 900.0, 34.0, 1.6, 0.8, tail=80.0) * (1 - 0.5 * on), 1.0)
            if t >= T_PREPARE:
                # the road: black, white dashes; then racing, with red and white lights streaming along it
                go = max(0.0, t - T_STRAIGHT)
                run = 0.5 * 1.1 * go ** 2 if go < 3 else 4.95 + 3.3 * (go - 3)
                gold = smoothstep(T_GOD, T_GOD + 0.5, t)
                mark = (((dist / 46.0 + run) % 1) < 0.42).astype(float)
                lane = light(PURPLE, 0.22 * np.ones(G.N))
                lane = over(lane, SUN * (1 - gold) + GOLD * gold, mark, 0.95)
                if go > 0:
                    cars = smoothstep(0, 1.5, go)
                    for i, c in enumerate((RED, SNOW, RED, ORANGE)):
                        x = (far + (0.23 + 0.05 * i) * (run / 5 + go * 0.4) + 0.25 * i) % 1.0
                        away = x * reach
                        beam = np.where(away < 120, np.exp(-away / 45.0), 0.0)
                        lane = over(lane, c * (1 - gold) + SUN * gold, cars * beam, 1.0)
                fr = fr * (1 - on)[:, None] + lane * on[:, None]
                if t >= T_HIGHWAY:
                    fr += light(SUN, 0.95 * glit(t, 0.1 + 0.25 * voice.hit(t, 0.3), 1.6))
                if t >= T_GOD:
                    b = t - T_GOD
                    stream = cycle([GOLD, ORANGE, GOLD, RED], dist / 100.0 + 2.2 * t, 0.7)
                    cover = smoothstep(1 - b / 0.8 - 0.02, 1 - b / 0.8 + 0.02, far)
                    fr = over(fr, stream, cover, 0.6 + 0.4 * np.sin(2 * np.pi * (dist / 50.0 + 2.2 * t)))
                    for tl in [T_GOD] + [x for x in voice.t if x > T_GOD + 0.2]:
                        z = t - tl
                        if 0 <= z < 1.2:
                            fr = over(fr, SUN, np.exp(-((far - z / 0.8) / 0.05) ** 2), 1.0)
                    fr += light(SUN, 1.0 * glit(t, 0.22 * cover, 1.6))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """The strings as Handel scored them, first violins left to basses right; the tenor on violins with an oboe, from
    the porch; a harpsichord continuo under the recitative's chords."""
    o = Orchestra(M, level=4.0)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (4 if dd < 0.2 else 0)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.14), vel - 4, pan[p], 0.45)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.14), vel - 6, pan[p], 0.4)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.14), vel - 4, pan[p], 0.45)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel - 2, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 10, pan[p], 0.32)
    for t, dd, m, v, h, _ in TEN:                                       # the tenor's line, from the porch
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('violins', m + 12, t, max(dd, 0.16), v + 8, 0.0, 0.62)
        o.play('oboes', m + 12, t, max(dd, 0.16), v - 6, 0.0, 0.3)
        if dd >= 0.6:
            o.play('violas', m, t, dd, v - 10, 0.0, 0.25)
    # the continuo: in the recitative a chord with every string chord, from the parts sounding
    hp = M.synth('Keys/Digi Harpsi')
    notes = []
    for tb in S_ON[S_ON >= T_RECIT - 0.01]:
        ch = sorted({n[2] for p in ('Vn2', 'Va') for n in PART[p] if abs(n[0] - tb) < 0.02})
        bass = [n[2] for n in PART['Bassi'] if abs(n[0] - tb) < 0.02]
        dur = 1.2 if tb < END - 0.5 else HOLD + 0.8
        notes += [(tb + 0.02 * k, m, 70, dur) for k, m in enumerate(bass + ch)]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.45, 0.0)
