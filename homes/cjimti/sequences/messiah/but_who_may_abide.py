"""But Who May Abide: an earthquake, a cool violet calm, and the whole house on fire.

"Thus saith the Lord, the Lord of Hosts": the strings' dotted figures crack the house open, blocks of red and blue
swapping places on every stroke, and each word of the bass is an orange shock wave out from the porch. "And I will
shake": on the long run of "shake" it is an earthquake. The whole house is jolted from side to side by every
semiquaver, harder and harder as the run goes on, rubble and sparks flying, until "the heav'ns and the earth" splits it
with two great waves.

Then the alto's air, and calm: slow bands of violet, pink and blue swaying with the lilt, her voice in soft rings from
the porch. "But who may abide the day of His coming?" And the Prestissimo breaks in: "For He is like a refiner's
fire." The whole house burns. Flames climb from all along the street up to the porch, red, orange and gold, leaping
with every stroke of the basses, sparks streaming off them, and on the long runs of "refiner's" white-hot comets race
through the fire in both directions. Each "fire" is a burst of white. The Adagio stops it dead, violet again, with only
embers; and then "fire", and it all goes up at once, until the four hammered last chords strike the house white,
gold, orange and red.

The music is Handel's own: Messiah No. 5, the accompagnato from the start to "the heav'ns and the earth," and No. 6,
the ritornello's last chord and "But who may abide the day of His coming?" with the strings' echo, the Prestissimo's
first fourteen bars (two "refiner's fire"s), and the Adagio with the last Prestissimo to the end, transcribed from
Prout's full score (Novello, 1902) into but_who_may_abide.musicxml (No. 6 numbered on from No. 5: its bar n is bar
40 + n) and timed by scripts/score_excerpt.py, each tempo a little quicker than Prout's mark. Strings only, as Handel
scored them; the bass's line on cellos and a bassoon, the alto's on violas and a clarinet, a harpsichord continuo.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings, shake
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, flame, hash01

CODE = 'MS05'
TITLE = 'But Who May Abide'
KIND = 'show'
DESCRIPTION = ("\"I will shake the heavens\": an earthquake in red and blue. Then a violet calm, and the refiner's fire: the "
               "whole house in flames, white-hot comets racing through it.")
VOICEOVER = 'But who may abide the day of His coming? For He is like a refiner\'s fire.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Bass', 'Alto', 'Vn1', 'Vn2', 'Va', 'Bassi')}
BASS, ALTO = PART['Bass'], PART['Alto']
SEG = EX['segments']
T_LARGO = SEG[1]['start']                   # No. 6, the Larghetto
T_FIRE = SEG[2]['start']                    # the Prestissimo
T_ADAGIO = SEG[3]['start']
T_FIRE2 = BAR[191]                          # "fire." and the closing ritornello
T_SHAKE0, T_SHAKE1 = BAR[6], BAR[7] + 0.5 * (BAR[8] - BAR[7])       # the run on "shake"
T_HEAVENS = [n[0] for n in BASS if n[0] >= BAR[7] + 0.5 * (BAR[8] - BAR[7])][:1] + [BAR[8]]
T_HAMMER = BAR[197]                         # the four hammered chords
T_LAST = BAR[198]
FIRE_WORDS = [BAR[106], BAR[112]]           # "fire," in the Prestissimo
RUNS = [(BAR[105], BAR[106]), (BAR[109], BAR[112])]                # the runs of "refi---ner's"

RED = hexc('#ff0a08')
ORANGE = hexc('#ff5400')
AMBER = hexc('#ff8c00')                     # the bass
GOLD = hexc('#ffb818')
SUN = hexc('#ffe6a0')
WHITE = hexc('#fff8ec')
BLUE = hexc('#0430ff')
NAVY = hexc('#0414a0')
VIOLET = hexc('#7c14f8')
PINK = hexc('#ff2898')                      # the alto
FIRE = [hexc('#e00400'), hexc('#ff3000'), hexc('#ff7c00'), hexc('#ffc028'), WHITE]


def heat_at(t):
    """How hot the fire burns, 0..1: the strings' dynamics in the Prestissimo (p, the crescendo, f, p again)."""
    pts = [(T_FIRE, 0.62), (BAR[101], 0.66), (BAR[102] - 0.05, 0.82), (BAR[102] + 0.6, 0.98), (BAR[103], 0.72),
           (BAR[106] - 0.05, 0.8), (BAR[106] + 0.3, 1.0), (BAR[107], 0.74), (BAR[111], 0.85), (BAR[112] + 0.3, 1.0),
           (BAR[113], 0.95)]
    if T_FIRE2 <= t:
        pts = [(T_FIRE2, 1.0), (T_FIRE2 + 1.6, 0.9), (BAR[193], 0.85), (T_HAMMER, 0.95), (T_LAST, 1.0), (END, 0.9)]
    xs, ys = zip(*pts)
    return float(np.interp(t, xs, ys))


def burning(t):
    return T_FIRE <= t < T_ADAGIO or t >= T_FIRE2


# "I will shake": the balls' halves jolt red and blue on every stroke. Violet calm while the alto asks. Then the refiner's fire:
# all three burn from the bottom up, with a white-hot burst for every "fire".
BALL_GLOW = [VIOLET, NAVY]
BALLS = [(0, balls.halves('Vn1', RED, BLUE), balls.burst('Bass', [ORANGE], 0.4), balls.shower('Vn1', WHITE, 0.15)),
         (T_SHAKE0, balls.halves(balls.every(0.26, T_SHAKE0), RED, BLUE), balls.glitter(SUN, 0.16)),
         (T_SHAKE1, balls.burst(list(T_HEAVENS) + [T_SHAKE1], [WHITE, ORANGE], 0.8), balls.glow([RED, BLUE], 0.6), balls.glitter(SUN, 0.08)),
         (T_LARGO, balls.ripple('Alto', [PINK, VIOLET], speed=1.4, tau=1.2, lv=0.85), balls.glow([VIOLET, NAVY, PINK], 0.6, 7.0)),
         (T_FIRE, balls.fire(FIRE, 1.0, 1.0, 'Bassi'), balls.burst(list(FIRE_WORDS), [WHITE], 0.8), balls.glitter(SUN, 0.08)),
         (RUNS[0][0], balls.fire(FIRE, 1.0, 1.3, 'Bassi'), balls.orbit([WHITE], 0.6, 2, 0.5, 1.0, 0.9), balls.glitter(SUN, 0.12)),
         (RUNS[0][1], balls.burst([FIRE_WORDS[0]], [WHITE], 0.8), balls.fire(FIRE, 1.0, 1.0, 'Bassi'), balls.glitter(SUN, 0.08)),
         (RUNS[1][0], balls.fire(FIRE, 1.0, 1.35, 'Bassi'), balls.orbit([WHITE], 0.55, 2, -0.5, 1.0, 0.9), balls.glitter(SUN, 0.14)),
         (RUNS[1][1], balls.burst([FIRE_WORDS[1]], [WHITE], 1.0), balls.fire(FIRE, 1.0, 0.9), balls.glitter(SUN, 0.10)),
         (T_ADAGIO, balls.ember([RED, ORANGE], 0.75), balls.ripple('Alto', [VIOLET, PINK], speed=1.3, tau=1.2, lv=0.7), balls.glow([VIOLET], 0.45)),
         (T_FIRE2, balls.fire(FIRE, 1.0, 1.5, 'Bassi'), balls.glitter(SUN, 0.14)),
         (T_HAMMER, balls.burst('Vn1', [WHITE, GOLD, ORANGE, RED], 0.5), balls.glow([RED], 0.6), balls.shower('Vn1', WHITE, 0.5)),
         (T_LAST + 0.6, balls.ember([RED, ORANGE], 0.8), balls.glitter(ORANGE, 0.05))]


def render(G, seed=5):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks, embers = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 8.0), Twinkle(G.N, seed + 2, 1.5)
    strokes = Onsets(PART['Vn1'])
    low = Onsets(PART['Bassi'])
    bass, alto = Onsets(BASS), Onsets(ALTO)
    hammers = [T_HAMMER + k * (T_LAST - T_HAMMER) / 4 for k in range(4)] + [T_LAST]
    # the fire burns in tongues along the whole house: how far up its own tongue each pixel is
    width = 74.0
    for f in range(F):
        t = f * DT
        if t < T_LARGO:
            # ---- the bass: cracked earth, and the earthquake ----
            shaking = T_SHAKE0 - 0.02 <= t < T_SHAKE1
            k = strokes.count(t) + (bass.count(t) if shaking else 0)
            grow = smoothstep(T_SHAKE0, T_SHAKE1, t) if shaking else 0.0
            jolt = (26.0 + 60.0 * grow) * (1 if k % 2 else -1) * np.exp(-bass.age(t) / 0.12) if shaking else 0.0
            x = d + jolt
            e = bass.hit(t, 0.14) if shaking else max(strokes.hit(t, 0.2), 0.0)
            size = 64.0 - 34.0 * grow
            b = shake(x, k, size)
            hot = cycle([RED, ORANGE], x / 130.0 + 0.4 * t, 0.6)
            cold = cycle([BLUE, VIOLET, NAVY], x / 170.0 - 0.3 * t, 0.8)
            rumble = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 120.0 + 0.8 * t))
            fr = light(hot * b[:, None] + cold * (1 - b)[:, None], np.where(b > 0, 0.42 + 0.5 * e, 0.26 + 0.2 * rumble + 0.2 * e))
            fr = fr * (0.15 + 0.85 * smoothstep(0.0, 0.08, np.abs((x / size) % 1 - 0.0)))[:, None]      # the cracks
            if shaking:
                fr += light(SUN, 1.0 * glit(t, 0.1 + 0.45 * grow * e, 1.4))
            fr = over(fr, AMBER, rings(dist, t, bass, 760.0, 34.0, 2.0, 0.9, tail=70.0) * (0.45 if shaking else 1.0), 1.0)
            fr = over(fr, AMBER, H.m['Porch Front'] * bass.hit(t, 0.2) * 0.9, 0.4 + 0.6 * np.sin(np.pi * (dist / 46.0 - 2.4 * t)) ** 2)
            for th in T_HEAVENS:
                a = t - th
                if 0 <= a < 1.6:
                    r = a / 0.8
                    fr = over(fr, SUN if th == T_HEAVENS[0] else BLUE, smoothstep(r + 0.02, r - 0.02, far) * np.exp(-a / 0.5), 1.0)
                    fr = over(fr, WHITE, np.exp(-((far - r) / 0.05) ** 2), 1.0)
        elif t < T_FIRE or T_ADAGIO <= t < T_FIRE2:
            # ---- the alto: calm, swaying violet and pink; in the Adagio with embers in it ----
            ada = t >= T_ADAGIO
            lilt = (t - T_LARGO) / (0.5 * (BAR[53] - BAR[52]))
            sway = 0.30 * lilt + 0.18 * np.sin(np.pi * lilt)
            band = 0.5 + 0.5 * np.cos(2 * np.pi * (dist / 210.0 - sway))
            fr = light(cycle([VIOLET, PINK, BLUE, VIOLET], dist / 260.0 - 0.6 * sway, 1.0), 0.26 + 0.42 * band + 0.1 * strokes.hit(t, 0.3))
            fr = over(fr, hexc('#ff70c0'), rings(dist, t, alto, 420.0, 24.0, 2.2, 1.1, tail=40.0), 0.95)
            if not ada and t >= BAR[56] + 1.2:                       # the strings' echo, forte, glitters
                fr += light(WHITE, 0.95 * glit(t, 0.3 * strokes.hit(t, 0.3), 1.5))
            if ada:
                u = smoothstep(T_ADAGIO, T_FIRE2, t)
                fr = over(fr, cycle([RED, ORANGE, GOLD], d / 37.0, 0.3), np.clip(2.0 * embers(t, 0.25 + 0.5 * u), 0, 1), 0.95)
                fr = over(fr, ORANGE, 0.75 * smoothstep(1.0 - 0.8 * u, 1.25 - 0.8 * u, far) * (0.6 + 0.4 * band), 0.8)   # it creeps back
        else:
            # ---- the fire ----
            h = heat_at(t)
            y = dist / width + 0.75 * t                              # the tongues roll in towards the porch
            up = np.abs(y - np.floor(y) - 0.5) * 2                    # 0 at a tongue's root, 1 where it meets the next
            surge = 0.62 + 0.38 * np.sin(2 * np.pi * (dist / 330.0 + 0.95 * t))       # and the whole fire in great waves
            tall = 0.6 + 0.8 * hash01(np.floor(y), seed + 9)
            leap = h * (0.85 + 0.6 * low.hit(t, 0.16)) * surge * tall
            heat = flame(up, t * 1.5, seed, 1.75 * leap)
            lick = 0.55 + 0.45 * hash01(np.floor(d / 7.0), int(t * 14), seed)
            x = np.clip(heat * lick * (0.75 + 0.5 * h), 0, 1) ** 1.5 * 3.4
            i = np.minimum(x.astype(int), 3)
            w = (x - i)[:, None]
            col = np.asarray(FIRE)[i] * (1 - w) + np.asarray(FIRE)[i + 1] * w
            fr = light(col, 0.14 + 0.86 * np.clip(1.35 * heat, 0, 1) * (0.7 + 0.3 * lick))
            # sparks streaming in towards the porch
            for j in range(3):
                y = (dist + (260.0 + 110.0 * j) * t + 37.0 * j) / 95.0
                s = np.exp(-(((y % 1) - 0.5) * 95.0 / 4.5) ** 2) * (hash01(np.floor(y), j, seed) < 0.45 * h)
                fr = over(fr, SUN, s, 1.0)
            fr += light(GOLD, 1.0 * sparks(t, 0.22 * h * low.hit(t, 0.2), 1.4))
            # "refi---ner's": white-hot comets racing through it, both ways
            for a0, a1 in RUNS:
                if a0 <= t < a1 + 0.2:
                    z = (t - a0) / 0.95
                    for way in (1, -1):
                        head = ((z if way > 0 else -z) % 1.0) * H.L
                        behind = ((head - d) * way) % H.L
                        tail = np.exp(-behind / 120.0)
                        fr = over(fr, GOLD, tail, 1.0)
                        fr = over(fr, WHITE, np.exp(-behind / 26.0), 1.0)
            for tw in FIRE_WORDS + [T_FIRE2]:
                a = t - tw
                if 0 <= a < 1.3:
                    r = a / 0.5
                    fr = over(fr, WHITE, smoothstep(r + 0.02, r - 0.02, far) * np.exp(-a / 0.22), 1.0)
                    fr = over(fr, GOLD, np.exp(-((far - r) / 0.07) ** 2), 1.0)
                    fr += light(SUN, 1.0 * glit(t, 0.6 * np.exp(-a / 0.5), 1.4))
            for i, th in enumerate(hammers):
                a = t - th
                if 0 <= a and (i == 4 or t < hammers[i + 1]):
                    c = (WHITE, GOLD, ORANGE, RED, GOLD)[i]
                    fr = over(fr, c, np.exp(-a / (0.25 if i < 4 else 0.7)) * np.ones(G.N), 1.0)
                    if i == 4:
                        fr += light(SUN, 1.0 * sparks(t, 0.5 * np.exp(-a / 1.0), 1.4))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Strings as Handel scored them, first violins left to basses right; the bass's line on cellos and a bassoon from
    the porch, the alto's on violas and a clarinet; a harpsichord continuo. Thunder under "I will shake", and the
    refiner's fire roaring and crackling under the Prestissimo."""
    o = Orchestra(M, level=2.9)
    o.effects([(0.0, -14.0), (T_LARGO, -40.0), (T_FIRE, -15.0), (T_ADAGIO, -40.0), (T_FIRE2, -13.0), (D, -16.0)])
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            fast = dd < 0.12
            vel = v - (6 if fast else 0)
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.1), vel - (4 if p == 'Vn1' else 7), pan[p], 0.38 if fast else 0.45)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.1), vel - 5, pan[p], 0.38 if fast else 0.45)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel - 2, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 10, pan[p], 0.34)
    for t, dd, m, v, h, _ in BASS:                                      # the bass, from the porch
        o.play('cellos', m, t, max(dd, 0.14), v + 10, 0.0, 0.6)
        o.play('bassoons', m, t, max(dd, 0.14), v - 2, 0.0, 0.32)
    for t, dd, m, v, h, _ in ALTO:                                      # the alto, from the porch
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('violas', m, t, max(dd, 0.14), v + 10, 0.05, 0.6)
        o.play('clarinets', m, t, max(dd, 0.14), v - 4, 0.05, 0.3)
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(92, v - 6)), min(dd, 0.4)) for t, dd, m, v, h, _ in PART['Bassi']
             if not burning(t)]
    chords = [(BAR[188] + 1.0, (55, 58, 62)), (BAR[188] + 2.0, (57, 62, 65)), (BAR[188] + 3.0, (55, 60, 64)),
              (BAR[189], (57, 62, 65)), (BAR[189] + 2.0, (55, 58, 62)), (BAR[190], (57, 62, 65)),
              (BAR[190] + 2.0, (57, 61, 64))]
    for tc, ms in chords:                                               # the Adagio's chords under the voice
        notes += [(tc + 0.02 * k, m, 62, 1.6) for k, m in enumerate(ms)]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.42, 0.0)
    # the staging: thunder and a timpani roll under "shake"; the fire's roar; a cymbal on each "fire"
    o.thunder(T_SHAKE0 + 0.1, near=0.5, pan=0.0, gain=0.7)
    o.hit('timpani roll', T_SHAKE0, 96, pitch=-5, gain=0.4)
    o.fire(T_FIRE, T_ADAGIO + 0.4, level=lambda tt: np.interp(tt, [T_FIRE, BAR[102], BAR[103], BAR[112], T_ADAGIO],
                                                               [0.25, 0.7, 0.4, 0.8, 0.6]), pan=0.0, crackle=14.0)
    o.fire(T_FIRE2, D, level=lambda tt: np.interp(tt, [T_FIRE2, T_LAST, D], [0.9, 0.7, 0.2]), pan=0.0, crackle=16.0,
           seed=11)
    for tw in FIRE_WORDS + [T_FIRE2]:
        o.hit('crash', tw, 92, gain=0.22, pan=0.0)
