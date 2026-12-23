"""Ev'ry Valley: green hills, snowy peaks and deep blue valleys along the roofline, and the tenor moves them all.

The house is a relief map. Height is colour: the valleys deep blue and violet, the slopes green, the tops gold, the
peaks snow white; and the whole country bounces with the strings, rolling past the house. The tenor enters on the
porch, "Ev'ry valley", a ring of gold for every note. Then "exalted", and the land starts to lift: with every note of
the long run a wave of light leaves the porch and raises the ground behind it, blue to green, green to gold,
until even the porch, the deepest valley of all, is up.

"And ev'ry mountain and hill made low": the peaks shoot up, red and white like volcanoes, and on "low" they come down
in four great drops with the dust flying. "The crooked": the country breaks into zig-zags, red against yellow,
jumping from side to side twice a beat, and on "straight" they snap into one straight beam that shoots out to
both ends. "And the rough places": boulders of every colour clatter along the whole house, and through the long held
"plain" they are rolled out into smooth stripes of green and gold streaming away from the porch.

Then the air's Adagio close. "The crooked straight": the strings' hammered chords break it once more in red and yellow,
and the fermata pulls it straight. "And the rough places plain", slow and free: gold opens out from the porch note by
note over the green, and the closing ritornello sends the whole country rolling home in full colour.

The music is Handel's own: Messiah No. 3, the ritornello's opening, the tenor's first statement to the first
"exalted" (the second long run left out), "and ev'ry mountain" to the first long "plain", and the Adagio close with
the last bars of the closing ritornello, transcribed from Prout's full score (Novello, 1902) into every_valley.musicxml
and timed by scripts/score_excerpt.py, the Andante a little quicker than Prout's mark. Strings only, as Handel scored
it; the tenor's line on violins and an oboe.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, hash01

CODE = 'MS03'
TITLE = "Ev'ry Valley"
KIND = 'show'
DESCRIPTION = ("The roofline as a relief map: blue valleys rise to green and gold behind the tenor's voice, peaks come "
               "crashing down, zig-zags snap straight, and boulders are rolled out flat.")
VOICEOVER = "Ev'ry valley shall be exalted, and ev'ry mountain and hill made low."

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.0                                  # the last chord rings
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Tenor', 'Vn1', 'Vn2', 'Va', 'Bassi')}
TEN = PART['Tenor']
SEG = EX['segments']
BEAT = (BAR[2] - BAR[1]) / 4
T_MELISMA0, T_MELISMA1 = BAR[15], BAR[19]                                   # "exalt-----ed"
T_MOUNTAIN = SEG[2]['start'] + 0.5 * (BAR[25] - SEG[2]['start'])            # "and ev'ry moun-tain"
T_LOW = BAR[26]                             # "low"
T_CROOK = BAR[27] + 0.5 * (BAR[28] - BAR[27])                               # "the crook-ed"
T_STRAIGHT = BAR[28]
T_ROUGH = BAR[29]
T_PLAIN = BAR[30]
T_SPLICE = SEG[3]['start']                  # the Adagio close
T_CHORDS = BAR[73]                          # "crook-ed straight," the hammered chords and the fermata
T_ADAGIO = BAR[74]
T_LAST = BAR[76]                            # "plain." and the ritornello
T_CODA = SEG[4]['start']

VIOLET = hexc('#5010e8')
BLUE = hexc('#0830ff')
TEAL = hexc('#00a0a0')
GREEN = hexc('#08c830')
LIME = hexc('#80e000')
GOLD = hexc('#ffac08')
ORANGE = hexc('#ff5c00')
RED = hexc('#ff0c10')
SNOW = hexc('#f0f6ff')
SUN = hexc('#ffe6a0')
MAP = np.array([VIOLET, BLUE, TEAL, GREEN, LIME, GOLD, SNOW])               # by height, 0..1
ROCKS = np.array([ORANGE, LIME, BLUE, GOLD, hexc('#ff1080')])


def ground(h):
    """The map's colour at height h."""
    x = np.clip(h, 0, 1) * (len(MAP) - 1)
    i = np.minimum(x.astype(int), len(MAP) - 2)
    w = (x - i)[:, None]
    return MAP[i] * (1 - w) + MAP[i + 1] * w


# Each ball is a little world: blue valleys at the bottom, green slopes, gold tops and snow at the pole. "Exalted" fills it with
# land, "made low" drops it, "crooked" breaks it into zig-zags and "straight" and "plain" smooth it out.
BALL_GLOW = [GREEN, BLUE]
_world = [BLUE, BLUE, GREEN, GREEN, GOLD, SNOW]
_zig = lambda: balls.halves(balls.every(BEAT / 2, 0), RED, GOLD)
BALLS = [(0, balls.climb('Vn1', _world, fill=0.6), balls.glow([BLUE, GREEN], 0.6), balls.shower('Vn1', SNOW, 0.12)),
         (TEN[0][0], balls.ripple('Tenor', [GOLD, SUN]), balls.glow([VIOLET, BLUE, TEAL], 0.65)),
         (T_MELISMA0, balls.rise(_world, SUN, 0.95), balls.shower('Tenor', SUN, 0.2)),
         (T_MELISMA1, balls.climb('Vn1', _world, fill=0.75), balls.glitter(SUN, 0.06)),
         (T_MOUNTAIN, balls.burst('Tenor', [RED, SNOW], 0.5), balls.glow([ORANGE, RED], 0.6), balls.shower('Tenor', SNOW, 0.4)),
         (T_LOW, balls.rise([GREEN, GOLD, RED], SUN, 0.95, down=True, over=3.4), balls.shower('Tenor', GOLD, 0.25)),
         (T_CROOK, _zig(), balls.glitter(SNOW, 0.05)),
         (T_STRAIGHT, balls.burst([T_STRAIGHT], [SUN], 1.2), balls.glow([GOLD], 0.8)),
         (T_ROUGH, balls.toll('Tenor', ROCKS, 0.35, turn=True), balls.bulbs(ROCKS, 0.7, 'Vn1')),
         (T_PLAIN, balls.spin([GREEN, LIME, GOLD, LIME], balls.every(BEAT, T_PLAIN), 4, 0.0, soft=1.0, accent=0.1), balls.glitter(SUN, 0.05)),
         (T_CHORDS, _zig(), balls.glitter(SNOW, 0.08)),
         (T_ADAGIO, balls.climb('Tenor', [GREEN, LIME, GOLD, SUN], tau=2.0, fill=0.7), balls.glitter(GOLD, 0.03)),
         (T_CODA, balls.spin([BLUE, GREEN, GOLD, SNOW], balls.every(BEAT, T_CODA), 8, 0.6), balls.glitter(SUN, 0.10))]


def render(G, seed=3):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit = Glitter(G.N, seed, 10.0)
    voice, violins, bass = Onsets(TEN), Onsets(PART['Vn1']), Onsets(PART['Bassi'])
    run = Onsets(TEN, T_MELISMA0, T_MELISMA1 + 0.1)
    slow = Onsets(TEN, T_ADAGIO)
    inland = smoothstep(0.55, 0.0, far)                            # the porch really is set back: the deepest valley
    stone = np.floor(d / 17.0).astype(int)
    for f in range(F):
        t = f * DT
        e = max(violins.hit(t, 0.16), 0.8 * bass.hit(t, 0.18))
        # ---- the country: hills rolling past, bouncing with the strings ----
        hills = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 265.0 - 0.17 * t)) * np.cos(2 * np.pi * (d / 620.0 + 0.05 * t))
        lift = min(1.0, run.step(t, 0.12) / max(1, len(run.t) - 1)) if t >= T_MELISMA0 else 0.0
        height = hills * (0.82 + 0.28 * e) * (1 - 0.75 * inland * (1 - lift))
        if lift > 0:
            rise = smoothstep(1.25 * lift + 0.05, 1.25 * lift - 0.25, far)           # the ground comes up behind the run
            height = np.maximum(height, rise * (0.56 + 0.24 * hills + 0.12 * e))
        level = 0.34 + 0.5 * height + 0.16 * e
        if T_MOUNTAIN <= t < T_CROOK:
            # the peaks shoot up, and come down in four drops
            a, z = t - T_MOUNTAIN, t - T_LOW
            up = smoothstep(0, 0.5 * (T_LOW - T_MOUNTAIN), a)
            drop = 0.0 if z < 0 else min(4, int(z / BEAT) + 1) - 1 + smoothstep(0, 0.14, z % BEAT if z < 4 * BEAT else 1.0)
            peak = np.abs(np.sin(np.pi * d / 190.0)) ** 1.5
            tall = up * (1 - 0.24 * drop)
            height = np.maximum(0.12 + 0.25 * hills, peak * 1.1 * tall)
            level = 0.4 + 0.6 * height
        fr = light(ground(height), level)
        if T_MOUNTAIN <= t < T_CROOK:
            hot = np.clip((height - 0.62) / 0.3, 0, 1)
            fr = over(fr, RED, hot * (0.5 + 0.5 * np.sin(2 * np.pi * (3.0 * t + d / 40.0))), 1.0)
            if z >= 0:
                for q in range(4):
                    y = z - q * BEAT
                    if 0 <= y < 0.7:
                        fr += light(SUN, 1.0 * glit(t, 0.6 * np.exp(-y / 0.2) * (peak > 0.4), 1.3))
                        fr = over(fr, ORANGE, np.exp(-((peak - (1 - 0.24 * (q + y / 0.2))) / 0.09) ** 2) * np.exp(-y / 0.25), 1.0)
        # the tenor: gold rings from the porch, and in the run a wave for every note
        if t < T_CROOK or T_SPLICE <= t < T_CHORDS:
            lv = 1.0 if t < T_MELISMA0 or t > T_MELISMA1 + 0.3 else 0.75
            fr = over(fr, GOLD, lv * rings(dist, t, voice, 700.0, 24.0, 2.0, 1.0, tail=40.0), 1.0)
            ripple = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 46.0 - 2.4 * t))
            fr = over(fr, GOLD, 0.9 * lv * H.m['Porch Front'] * voice.hit(t, 0.25), 0.4 + 0.6 * ripple)
        # ---- the crooked, and the straight ----
        bent = (T_CROOK <= t < T_STRAIGHT) or (T_CHORDS - 0.36 * (T_ADAGIO - T_CHORDS) <= t < T_CHORDS + 0.25 * (T_ADAGIO - T_CHORDS))
        if bent:
            q = int(t / (BEAT / 2))
            tri = np.abs(((d / 62.0) % 2) - 1)                       # a zig-zag along the house
            side = (tri > 0.5) ^ (q % 2 == 1)
            fr = light(np.where(side[:, None], RED, GOLD), np.where(side, 0.95, 0.75) * (0.6 + 0.4 * np.exp(-voice.age(t) / 0.2)))
            fr = fr * smoothstep(0.02, 0.12, np.abs(tri - 0.5))[:, None]
        for ts, dur in ((T_STRAIGHT, T_ROUGH - T_STRAIGHT), (T_CHORDS + 0.25 * (T_ADAGIO - T_CHORDS), 0.75 * (T_ADAGIO - T_CHORDS))):
            a = t - ts
            if 0 <= a < dur:
                r = a / 0.45
                beam = smoothstep(r + 0.02, r - 0.02, far)
                flow = 0.6 + 0.4 * np.sin(2 * np.pi * (dist / 90.0 - 2.2 * t))
                fr = over(fr, cycle([GOLD, SUN, LIME], dist / 180.0 - 1.1 * t, 1.0), beam, flow)
                fr = over(fr, SNOW, np.exp(-((far - r) / 0.05) ** 2), 1.0)
        # ---- the rough places, and plain ----
        if T_ROUGH <= t < T_SPLICE:
            a = t - T_PLAIN
            smooth = smoothstep(0.0, 4.5, a)
            q = int(t / (BEAT / 2))
            c = ROCKS[(hash01(stone, q, seed) * 5).astype(int) % 5]
            size = hash01(stone, q, seed + 1)
            rough = light(c, np.where(size > 0.35, 0.45 + 0.55 * size, 0.04) * (0.7 + 0.3 * np.exp(-(t % (BEAT / 2)) / 0.12)))
            ph = dist / 115.0 - 0.75 * t
            plain = light(cycle([GREEN, GOLD, LIME, TEAL], ph, 0.5), 0.6 + 0.2 * e + 0.15 * np.sin(2 * np.pi * ph))
            w = smoothstep(1.2 * smooth + 0.05, 1.2 * smooth - 0.05, far)[:, None]       # rolled flat, out from the porch
            fr = rough * (1 - w) + plain * w
            if 0 < smooth < 1:
                fr = over(fr, SNOW, np.exp(-((far - 1.2 * smooth) / 0.025) ** 2), 1.0)
        # ---- the Adagio: gold opening from the porch note by note, then the country rolling home ----
        if T_ADAGIO <= t < T_CODA:
            s = min(1.0, slow.step(t, 0.5) / max(1, len(slow.t) - 1))
            r = 0.15 + 0.95 * s
            ph = dist / 130.0 - 0.45 * t
            under = light(cycle([GREEN, TEAL, BLUE, TEAL], dist / 200.0 - 0.3 * t, 1.0), 0.5 + 0.15 * np.sin(2 * np.pi * (dist / 90.0 + 0.5 * t)))
            over_ = light(cycle([GOLD, ORANGE, SUN, LIME], ph, 0.7), 0.62 + 0.22 * np.sin(2 * np.pi * 2 * ph) + 0.16 * slow.hit(t, 0.4))
            w = smoothstep(r + 0.02, r - 0.02, far)[:, None]
            fr = under * (1 - w) + over_ * w
            fr = over(fr, SNOW, np.exp(-((far - r) / 0.03) ** 2) * (r < 1.05), 1.0)
            fr += light(SUN, 1.0 * glit(t, 0.06 + 0.3 * slow.hit(t, 0.3), 1.6))
        if t >= T_CODA:
            ph = dist / 95.0 - 1.1 * t
            fr = light(cycle([GREEN, GOLD, BLUE, ORANGE], ph, 0.35), 0.5 + 0.5 * e)
            if t >= END - 0.1:
                a = t - END + 0.1
                fr = over(fr, SUN, np.exp(-((far - a / 0.6) / 0.07) ** 2), 1.0)
            fr += light(SUN, 1.0 * glit(t, 0.1 + 0.25 * e, 1.5))
        out[f] = np.clip(fr, 0, 1)
    out *= smoothstep(0, 0.3, np.arange(F) * DT)[:, None, None]
    return finish(out, G)


def score(M, G):
    """The strings as Handel scored them, first violins left to basses right, a harpsichord continuo; the tenor on
    violins with an oboe, from the porch."""
    o = Orchestra(M, level=3.6)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (4 if dd < 0.2 else 0)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.12), vel - 4, pan[p], 0.45)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.12), vel - 6, pan[p], 0.4)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel - 4, pan[p], 0.45)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel - 2, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 10, pan[p], 0.32)
    for t, dd, m, v, h, _ in TEN:                                       # the tenor's line, from the porch
        o.play('violins', m + 12, t, max(dd, 0.14), v + 8, 0.0, 0.62)
        o.play('oboes', m + 12, t, max(dd, 0.14), v - 6, 0.0, 0.3)
        if dd >= 0.6:
            o.play('violas', m, t, dd, v - 10, 0.0, 0.25)
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(96, v - 6)), min(dd, 0.35)) for t, dd, m, v, h, _ in PART['Bassi']]
    tb = T_ADAGIO
    while tb < T_LAST - 0.1:                                             # the Adagio's chords under the tenor
        notes += [(tb, m, 60, 1.2) for m in (61, 64, 69)] if tb < BAR[75] else [(tb, m, 60, 1.2) for m in (63, 66, 71)]
        tb += 60 / 46 * 2
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.45, 0.0)
