"""There Were Shepherds: campfires in the fields, the angel's wings beating up the house, and a star over the porch.

Night in the fields. Campfires burn along the wings and down Side, real flames licking and throwing sparks, with
twinkling blue night between them, and every syllable the soprano sings is a silver-blue star bursting over the porch.

"And lo, the angel of the Lord came upon them": the strings' rising figures, four semiquavers to a beat, are the beat of
huge wings. Four steps a beat, light climbs from both ends of the house up to the porch, blue, then cyan, then
violet, then white, and each beat reaches farther and burns brighter until the fires have gone out and the whole house is
wings. "And the glory of the Lord shone round about them": the glory breaks out of the porch in gold, and floods over the
house in streaming bands of gold, orange and rose. "And they were sore afraid": red and violet, the whole house
shaking in jagged blocks twice a beat, and the strings' two forte chords are two lightning flashes with black behind them.

"And the angel said unto them, Fear not": calm. Rings of aqua and violet open out from the porch, one for every
note. "I bring you good tidings of great joy" turns them to every colour, and on "all people" the two chords light the
whole house in stripes. "For unto you is born this day, in the city of David": midnight blue, and the windows of the town
come on one by one, gold and orange. "A Saviour": the star comes out in the middle of Porch Front and its rays reach
over the roofs, longer with every word, until "Christ the Lord" bursts over the whole house in gold and white, blue
and rose, two sunbursts for the two closing chords, under a rain of sparks.

The music is Handel's own: Messiah No. 14, both recitatives ("There were shepherds" and the accompanied "And lo, the
angel of the Lord"), and No. 15, "And the angel said unto them", complete, transcribed from Prout's full score
(Novello, 1902) into there_were_shepherds.musicxml (numbered on through the three) and timed by
scripts/score_excerpt.py, the accompagnato at Prout's Andante, the seccos at crotchet 80. Strings as Handel scored
them, with the string chords Prout gives for the seccos and a harpsichord continuo; the soprano's line on a flute
with an oboe. A soft cymbal swell rises into the glory.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings, shake
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, flame, hash01

CODE = 'MS11'
TITLE = 'There Were Shepherds'
KIND = 'show'
DESCRIPTION = ("Campfires burn in the fields, the angel's wings beat up the whole house in blue and white, the glory "
               "breaks out in gold, and the star comes out over the town.")
VOICEOVER = 'There were shepherds abiding in the field, keeping watch over their flock by night.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 3.0
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Soprano', 'Vn1', 'Vn2', 'Va', 'Bassi')}
SOP = PART['Soprano']
SING = EX['singing']


def sung(word):
    """When the first phrase containing word starts."""
    return next(p[0] for p in SING if word in p[3])


def word_at(phrase_word, k):
    """Onset of the k-th note of the phrase containing phrase_word."""
    t0 = sung(phrase_word)
    return [n[0] for n in SOP if n[0] >= t0 - 0.01][k]


T_LO = BAR[5]                               # "And lo": the strings' figures
BEAT_LO = (BAR[6] - BAR[5]) / 4
T_GLORY = word_at('glory', 2)               # "glo-"
T_AFRAID = word_at('afraid', 0)             # "and they were sore afraid"
T_JOLT = [BAR[11], BAR[11] + BEAT_LO]       # the two forte chords
T_ANGEL = BAR[12]                           # No. 15
T_FEAR = sung('Fear')
T_TIDINGS = sung('tidings')
T_PEOPLE = [BAR[16] + 2 * (BAR[17] - BAR[16]) / 4, BAR[16] + 3 * (BAR[17] - BAR[16]) / 4]   # "all people" chords
T_BORN = BAR[17]
T_SAVIOUR = BAR[19]
T_CHRIST = BAR[20]
T_LORD = [BAR[20] + 2 * (END - BAR[20]) / 4, BAR[20] + 3 * (END - BAR[20]) / 4]       # the closing chords

NAVY = hexc('#0420a8')
BLUE = hexc('#0848ff')
CYAN = hexc('#10c8ff')
VIOLET = hexc('#8818ff')
AQUA = hexc('#00d8a8')
SILVER = hexc('#c8e0ff')                    # the soprano, the angel
SUN = hexc('#ffe6a0')
GOLD = hexc('#ffb010')
ORANGE = hexc('#ff6400')
ROSE = hexc('#ff1860')
RED = hexc('#ff0810')
FIRE = [hexc('#ff2000'), hexc('#ff7000'), hexc('#ffc030')]
JOY = [ROSE, ORANGE, GOLD, AQUA, BLUE, VIOLET]
FIRES = 125.0                               # the fires' spacing along the house


# Campfires in the balls; the angel's wings beat up them four steps to a beat; glory fills them with gold; two flashes for "sore
# afraid"; and at the end the star, white-gold, turns in each.
BALL_GLOW = [ORANGE, BLUE]
BALLS = [(0, balls.fire(FIRE, 0.75, 0.65), balls.toll('Soprano', [SILVER], 0.4, 0.7, turn=True), balls.glitter(SILVER, 0.02)),
         (T_LO, balls.rows(balls.every(BEAT_LO / 4, T_LO), [BLUE, CYAN, VIOLET, SILVER], 0.7, accent=0.25), balls.fire(FIRE, 0.45, 0.4)),
         (0.5 * (T_LO + T_GLORY), balls.rows(balls.every(BEAT_LO / 4, T_LO), [BLUE, CYAN, SILVER, SUN], 0.95), balls.glitter(SILVER, 0.08)),
         (T_GLORY, balls.burst([T_GLORY], [SUN], 1.2), balls.spin([GOLD, ORANGE, ROSE, GOLD], balls.every(BEAT_LO / 2, T_GLORY), 4, 0.8, soft=0.8), balls.glitter(SUN, 0.10)),
         (T_AFRAID, balls.halves(balls.every(BEAT_LO / 2, T_AFRAID), RED, VIOLET), balls.bolt(list(T_JOLT), SILVER), balls.glitter(RED, 0.06)),
         (T_JOLT[1] + 0.5, balls.ember([VIOLET, RED], 0.7)),
         (T_ANGEL, balls.ripple('Soprano', [AQUA, VIOLET], speed=1.6, tau=1.1), balls.glow([BLUE, AQUA], 0.6)),
         (T_TIDINGS, balls.ripple('Soprano', JOY), balls.glow(JOY, 0.6), balls.shower('Soprano', SUN, 0.2)),
         (T_PEOPLE[0], balls.burst(list(T_PEOPLE), [SUN, GOLD], 0.7), balls.spin(JOY, balls.every(0.4, T_PEOPLE[0]), 6), balls.glitter(SUN, 0.12)),
         (T_BORN, balls.gather([GOLD, ORANGE], 0.85, 0.05, 0.8), balls.glow([NAVY], 0.5), balls.shower('Soprano', SILVER, 0.12)),
         (T_SAVIOUR, balls.spin([SUN, NAVY], balls.every(0.55, T_SAVIOUR), 6, 0.6, soft=0.6), balls.ember([SUN], 1.0, cups=0.5), balls.glitter(SUN, 0.06)),
         (T_CHRIST, balls.ripple('Soprano', [SUN, GOLD]), balls.glow([GOLD, SUN], 0.75), balls.glitter(SUN, 0.10)),
         (T_LORD[0], balls.burst(list(T_LORD), [SUN], 1.4), balls.glow([GOLD], 0.85), balls.glitter(SUN, 0.16))]


def render(G, seed=11):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks, stars = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 7.0), Twinkle(G.N, seed + 2, 1.2)
    voice = Onsets(SOP)
    strings = Onsets(PART['Vn1'])
    porch = H.m['Porch Front']
    # the campfires, one every so often along the wings and Side: how far from the nearest
    fk = np.floor(dist / FIRES)
    fire_off = np.abs(dist - (fk + 0.5) * FIRES)
    outdoors = 1 - porch
    # the town's windows: which turn each one comes on in
    wk = np.floor(d / 24.0).astype(int)
    turn = hash01(wk, seed + 5)
    pane = smoothstep(0.12, 0.22, (d / 24.0) % 1) * smoothstep(0.88, 0.78, (d / 24.0) % 1)
    for f in range(F):
        t = f * DT
        if t < T_GLORY + 1.0:
            # ---- the fields: campfires in a blue night ----
            fr = light(cycle([NAVY, BLUE, VIOLET, NAVY], d / 260.0 - 0.12 * t, 1.0),
                       0.3 + 0.1 * np.sin(2 * np.pi * (d / 180.0 + 0.2 * t)))
            fr += light(SILVER, 0.9 * stars(t, 0.16))
            lit = smoothstep(0.0, 0.5, t - 0.25 * fk) * (1 - smoothstep(T_LO + 2, T_LO + 7, t))
            heat = flame(fire_off / 52.0, t, seed, 1.15 * lit) * outdoors
            lick = 0.6 + 0.4 * hash01(np.floor(dist / 9.0), int(t * 10), seed)
            fr = over(fr, cycle(FIRE, 1.55 * heat * lick, 1.0), smoothstep(0.02, 0.2, heat) * lit, lick)
            fr += light(GOLD, 0.95 * sparks(t, 0.25 * lit * outdoors * (fire_off < 45), 1.4))
            # the soprano: a star bursting over the porch for every syllable
            r = rings(dist, t, voice, 420.0, 26.0, 1.6, 0.7, tail=50.0)
            fr = over(fr, CYAN, r, 1.0)
            fr = over(fr, SILVER, porch * np.exp(-voice.age(t) / 0.4) * (0.5 + 0.5 * shake(d, voice.count(t), 22.0)), 1.0)
            if t >= T_LO:
                # ---- the angel's wings: four steps a beat, climbing from both ends to the porch ----
                a = t - T_LO
                q = int(a / BEAT_LO)
                grow = min(1.0, 0.45 + q / 14.0)
                feather = (1 - far) * 4.0                         # which quarter of the way in a pixel is
                in_step = np.floor(feather).clip(0, 3)
                c = np.asarray([BLUE, CYAN, VIOLET, SILVER])[(in_step.astype(int) + q) % 4]
                since = a - (q + in_step / 4) * BEAT_LO           # since this step's wing passed here, this beat
                since = np.where(since < 0, since + BEAT_LO, since)
                barb = 0.65 + 0.35 * np.sin(2 * np.pi * (dist / 26.0 + 2.5 * t))
                glow = grow * np.exp(-since / 0.30)
                come = smoothstep(0, 0.1, a)
                fr = fr * (1 - come * (0.35 + 0.6 * min(1.0, q / 10)))
                fr = over(fr, c, come * np.clip(1.3 * glow, 0, 1), np.clip(0.55 + 0.45 * barb, 0, 1))
                fr += light(SILVER, 0.95 * glit(t, 0.3 * grow * (since < 0.12), 1.6))
                fr = over(fr, SILVER, porch * (0.3 + 0.05 * q) * np.exp(-(a % BEAT_LO) / 0.35), 1.0)
        if T_GLORY <= t < T_ANGEL:
            # ---- the glory: gold breaking out of the porch and streaming over the house ----
            a = t - T_GLORY
            ph = dist / 160.0 - 1.1 * t
            g = light(cycle([GOLD, ORANGE, ROSE, ORANGE], ph, 0.8), 0.5 + 0.32 * np.sin(2 * np.pi * 2 * ph) +
                      0.25 * strings.hit(t, 0.15))
            g += light(SUN, 0.95 * glit(t, 0.12 + 0.2 * strings.hit(t, 0.2), 1.6))
            r = a / 1.0
            new = smoothstep(r + 0.02, r - 0.02, far)[:, None]
            fr = (fr if t < T_GLORY + 1.0 else g) * (1 - new) + g * new
            fr = over(fr, SUN, np.exp(-((far - r) / 0.05) ** 2), 1.0)
            if t >= T_AFRAID:
                # afraid: red and violet, shaking in blocks on every note, lightning on the two chords
                b = int(2 * (t - T_AFRAID) / BEAT_LO)
                jag = shake(d + 19 * np.sin(d / 31.0), b, 34.0)
                fr = light(cycle([RED, VIOLET], d / 110.0 + 0.8 * t, 0.5), 0.12 + 0.75 * jag)
                if t >= T_JOLT[0]:
                    z = t - (T_JOLT[0] if t < T_JOLT[1] else T_JOLT[1])
                    fr = fr * (0.12 * np.exp(-z / 0.5)) + light(SILVER, 1.0 * np.exp(-z / 0.16) * np.ones(G.N))
                    fr += light(VIOLET, 0.8 * np.exp(-z / 0.6) * (hash01(np.floor(d / 30.0), int(z * 12), 3) < 0.4))
                    fr += light(NAVY, 0.45 * smoothstep(0.3, 1.5, z) * np.ones(G.N))
                    fr += light(SILVER, 0.9 * smoothstep(0.5, 1.5, z) * stars(t, 0.3))
        elif t >= T_ANGEL:
            if t < T_BORN:
                # ---- "Fear not": rings from the porch, aqua and violet, then every colour ----
                joy = smoothstep(T_TIDINGS - 0.1, T_TIDINGS + 0.8, t)
                q = voice.step(t, 0.2)
                calm = cycle([BLUE, AQUA, VIOLET, AQUA], dist / 190.0 - 0.55 * q - 0.1 * t, 1.0)
                glad = cycle(JOY, dist / 120.0 - 0.8 * q - 0.35 * t, 0.7)
                band = 0.5 + 0.5 * np.cos(2 * np.pi * (dist / 95.0 - 0.8 * q))
                fr = light(calm * (1 - joy) + glad * joy, smoothstep(T_ANGEL, T_ANGEL + 0.6, t) * (0.35 + 0.35 * band + 0.25 * joy * voice.hit(t, 0.2)))
                fr = over(fr, SILVER, rings(dist, t, voice, 520.0, 20.0, 1.8, 0.9), 1.0)
                a = t - T_FEAR
                if 0 <= a < 1.6:
                    fr = over(fr, AQUA, np.exp(-((far - a / 1.0) / 0.08) ** 2), 1.0)
                for i, tp in enumerate(T_PEOPLE):
                    if 0 <= t - tp < 1.2:
                        a = t - tp
                        stripe = cycle(JOY, dist / 60.0 + 3 * i, 0.15)
                        fr = over(fr, stripe, np.exp(-a / 0.7), 1.0)
                        fr += light(SUN, 1.0 * glit(t, 0.6 * np.exp(-a / 0.35), 1.6))
            else:
                # ---- the town at midnight: windows coming on, and the star over it ----
                u = (t - T_BORN) / (T_SAVIOUR - T_BORN)
                fr = light(cycle([NAVY, VIOLET, BLUE, NAVY], d / 240.0 - 0.2 * t, 1.0), 0.36 + 0.12 * voice.hit(t, 0.3))
                fr += light(SILVER, 0.9 * stars(t, 0.18))
                on = turn < 0.12 + 0.62 * u
                blink = 0.7 + 0.3 * np.sin(2 * np.pi * (1.3 * t + 7 * turn))
                fr = over(fr, np.where((wk % 3 == 0)[:, None], ORANGE, GOLD), on * pane * outdoors, 0.9 * blink)
                # the star: rays reaching farther with every word
                grow = 0.07 + 0.1 * min(1, u) + 0.5 * smoothstep(T_SAVIOUR, T_CHRIST + 1.0, t)
                ray = smoothstep(-0.3, 0.6, np.sin(2 * np.pi * (dist / 70.0 - 1.7 * t)))
                fr = over(fr, GOLD, smoothstep(grow + 0.05, grow - 0.05, far) * ray, 1.0)
                fr = over(fr, SUN, np.exp(-(dist / (20 + 16 * voice.hit(t, 0.3))) ** 2), 1.0)
                # "the Lord": two sunbursts over the whole house
                for i, tl in enumerate(T_LORD):
                    a = t - tl
                    if a < 0 or (i == 0 and t >= T_LORD[1] + 1.2):
                        continue
                    r = a / 0.7
                    ph = dist / 140.0 - 1.5 * t
                    burst = cycle([GOLD, ROSE, SUN, BLUE] if i == 0 else [GOLD, ORANGE, SUN, ROSE], ph, 0.5)
                    inside = smoothstep(r + 0.02, r - 0.02, far)
                    fr = over(fr, burst, inside, 0.6 + 0.4 * np.sin(2 * np.pi * 2 * ph))
                    fr = over(fr, SUN, np.exp(-((far - r) / 0.06) ** 2), 1.0)
                    fr += light(SUN, 1.0 * glit(t, inside * (0.1 + 0.5 * np.exp(-a / 0.8)), 1.6))
        out[f] = np.clip(fr, 0, 1)
    return finish(out * smoothstep(0, 0.5, np.arange(F) * DT)[:, None, None], G)


def score(M, G):
    """Strings as Handel scored them, first violins left to the bassi right, a harpsichord continuo in the
    recitatives; the soprano on a flute with an oboe, from the porch. A soft cymbal swell into the glory."""
    o = Orchestra(M, level=4.1)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    lo = lambda t: T_LO - 0.01 <= t < BAR[12] - 0.01
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            if lo(t):
                vel = v + 6 if p in ('Vn1', 'Vn2') else v
            else:
                vel = v - (14 if dd > 1.0 else 0)                  # the seccos' held chords sit under the voice
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.1), vel - 6, pan[p], 0.4)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.1), vel - 4, pan[p], 0.42)
            else:
                o.play('cellos', m, t, max(dd, 0.12), vel, pan[p], 0.48)
                if not lo(t) or t >= BAR[11] - 0.01:
                    o.play('basses', m if m < 48 else m - 12, t, max(dd, 0.2), vel - 10, pan[p], 0.3)
    for t, dd, m, v, h, _ in SOP:                                     # the soprano, from the porch
        dd = dd + 0.6 if dd < 0.6 and any(abs(t + dd - p[1]) < 0.02 for p in SING) else dd
        o.play('flutes', m, t, max(dd, 0.18), v + 10, 0.0, 0.62)
        o.play('oboes', m, t, max(dd, 0.18), v - 6, 0.0, 0.26)
    hp = M.synth('Keys/Digi Harpsi')
    notes = []
    for t, dd, m, v, h, _ in PART['Bassi']:                            # the continuo: bass and the strings' chord
        if lo(t):
            continue
        notes.append((t, m + 12 if m < 40 else m, 84, min(dd, 0.6)))
        for p in ('Vn1', 'Vn2', 'Va'):
            for n in PART[p]:
                if n[0] <= t + 0.01 < n[0] + n[1]:
                    notes.append((t + 0.03, n[2], 70, 0.5))
    for p in ('Vn1', 'Vn2', 'Va'):                                     # and the chord's changes over a held bass
        for n in PART[p]:
            if not lo(n[0]) and not any(abs(n[0] - b[0]) < 0.02 for b in PART['Bassi']):
                notes.append((n[0] + 0.03, n[2], 66, 0.5))
    M.add('harp', hp.render(sorted(notes), D + 2.0), 0.0, 0.4, 0.0)
    o.hit('cymbal swell', T_GLORY - 1.7, 64, gain=0.14, pan=0.0)
