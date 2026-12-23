"""Pifa: the Pastoral Symphony, a flock of sheep skipping over glowing green hills to a siciliano.

The whole house is hills at night, emerald, teal and lime, rolling slowly under the music. Along them come the sheep:
round woolly white ones with dark faces, a flock on each side of the house, and they skip towards the porch on every
beat of the siciliano, long-short-long, squashing as they land. On the porch the drone is the shepherds' fire, orange
and gold flames that leap whenever the basses move. The tune flies over the hills as fireflies: every note of the first
violins is a gold burst on the left of the house and every note of the seconds a pink one on the right, farther out the
higher it is, scattering sparks.

In the middle section the hills turn to heather, purple and magenta, the flock grows, and as the strings swell the
fireflies fill the air. When the music turns to the minor the sky comes down over the hills, blue and violet, with
stars falling along the roofline. Then the tune comes home: green hills again, the flock crowds in around the fire on
the porch, and the last long chord rolls waves of green and gold out to both ends of the house.

The music is Handel's own: Messiah No. 13, the opening phrase over the C drone (bars 1-4), the middle section over
the G drone to its half close (bars 12 and 14-21; bar 13, a repeat of 14, left out), and the da capo's last two bars
(31-32) with their fermata, transcribed from Prout's full score (Novello, 1902) into pifa.musicxml and timed by
scripts/score_excerpt.py at Prout's Larghetto, quaver 132. Strings only, as Handel scored it, the violas doubling the
violins an octave below as Prout prints them, the drone on cellos and basses.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, flame, hash01

CODE = 'MS10'
TITLE = 'Pifa'
KIND = 'show'
DESCRIPTION = ("The Pastoral Symphony: a flock of woolly sheep skips along glowing green hills to the siciliano, with "
               "fireflies for the violins and the shepherds' fire on the porch.")
VOICEOVER = ('Handel called this music Pifa, after the shepherds who came down from the hills to play their pipes '
             'at Christmas.')

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.0
D = round(END + HOLD, 2)
PARTS = ('Vn1', 'Vn2', 'Va', 'Bassi')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in PARTS}
BEAT = (BAR[2] - BAR[1]) / 4                                    # a dotted crotchet, the siciliano's beat
T_MID = BAR[12]                                                 # the middle section, over the G drone
T_CRESC = BAR[15]
T_MINOR, T_DIM = BAR[17], BAR[19]
T_CLOSE = BAR[31]

EMERALD = hexc('#00c83c')
TEAL = hexc('#00a0a0')
LIME = hexc('#70e000')
FOREST = hexc('#007028')
PURPLE = hexc('#8010e0')
MAGENTA = hexc('#e010a0')
PLUM = hexc('#5008b0')
BLUE = hexc('#0838ff')
INDIGO = hexc('#2808c0')
CYAN = hexc('#20b8ff')
WOOL = hexc('#fff4e0')
GOLD = hexc('#ffb010')
PINK = hexc('#ff3080')
FIRE = [hexc('#ff2800'), hexc('#ff7800'), hexc('#ffc030')]
HILLS = {'green': [EMERALD, TEAL, LIME, FOREST], 'heather': [PURPLE, MAGENTA, PLUM, hexc('#ff4080')],
         'minor': [BLUE, INDIGO, CYAN, PLUM]}


# Fireflies and hills: the first violins' notes flit over the tree's ball in gold, the seconds' over Right's in pink, and the
# shepherds' fire burns in the porch ball on the drone.
BALL_GLOW = [EMERALD, TEAL]
_flies = lambda d: (balls.shower('Vn1', GOLD, d, 0.6, who='t'), balls.shower('Vn2', PINK, d, 0.6, who='r'))
_fire = lambda lv, h: balls.fire(FIRE, lv, h, 'Bassi', who='p')
_hills = lambda cols, lv=0.7: balls.glow(cols, lv, BEAT * 4, 0.9, who='tr')
BALLS = [(0, _hills([EMERALD, TEAL, LIME]), _fire(0.75, 0.7), *_flies(0.18), balls.ripple('Vn1', [LIME], speed=1.4, tau=1.0, lv=0.75, who='t'), balls.trio('swell')),
         (T_MID, _hills([PURPLE, MAGENTA, PLUM]), _fire(0.8, 0.8), *_flies(0.22), balls.trio('answer')),
         (T_CRESC, _hills([MAGENTA, PURPLE], 0.85), _fire(0.95, 1.0), *_flies(0.4), balls.glitter(GOLD, 0.05), balls.trio('wave')),
         (T_MINOR, balls.snow(CYAN, 0.16, 0.6, who='tr'), _hills([BLUE, INDIGO], 0.6), _fire(0.7, 0.6), balls.trio('swell')),
         (T_DIM, _hills([EMERALD, TEAL, LIME]), _fire(0.8, 0.8), *_flies(0.22), balls.ripple('Vn1', [LIME], speed=1.4, tau=1.0, lv=0.75, who='t')),
         (T_CLOSE, balls.toll(balls.every(BEAT, T_CLOSE), [LIME, EMERALD, GOLD], 1.0, turn=True), _hills([EMERALD, LIME], 0.65), _fire(0.8, 0.8), *_flies(0.2)),
         (END - 3.0, balls.ripple(balls.every(1.0, END - 3.0), [GOLD, LIME], speed=1.4, tau=1.4), balls.glow([EMERALD, GOLD], 0.7), balls.glitter(GOLD, 0.05))]


def render(G, seed=13):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    way = np.where(d < H.porch, -1, 1)
    porch_edge = H.porch_half                                   # where the fire ends, by distance from the middle
    glit, flies, stars = Glitter(G.N, seed, 9.0), Glitter(G.N, seed + 1, 6.0), Twinkle(G.N, seed + 2, 1.0)
    bass = Onsets(PART['Bassi'])
    tunes = [(Onsets(PART['Vn1']), PART['Vn1'], -1, GOLD), (Onsets(PART['Vn2']), PART['Vn2'], 1, PINK)]
    spot = {}                                                   # where each note's firefly lights, by distance
    for ons, notes, side, _ in tunes:
        top = {}
        for n in notes:
            top[round(n[0], 3)] = max(n[2], top.get(round(n[0], 3), 0))
        lo, hi = min(top.values()), max(top.values())
        spot[side] = [0.2 + 0.74 * (top[round(float(x), 3)] - lo) / max(1, hi - lo) for x in ons.t]
    fall = [(T_MINOR + 0.7 * BEAT * i, 0.95 - 0.17 * ((i * 3) % 5) / 5, -1 if i % 2 else 1) for i in range(22)]
    for f in range(F):
        t = f * DT
        b = t / BEAT
        k = int(b + 1e-6)
        fr_ = b - k                                             # 0..1 through the beat
        # ---- the hills: rolling colours, brighter on the crests, breathing with the beat ----
        minor = smoothstep(T_MINOR - 0.3, T_MINOR + 1.2, t) * (1 - smoothstep(T_CLOSE - 0.3, T_CLOSE + 1.0, t))
        ph = dist / 230.0 - 0.2 * t
        roll = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 290.0 + 0.14 * t) + 1.5 * np.sin(2 * np.pi * (d / 900.0 - 0.06 * t)))
        breath = np.exp(-fr_ * BEAT / 0.45)
        lv = smoothstep(0, 1.2, t) * (0.26 + 0.34 * roll + 0.14 * breath)
        # each change of colour sweeps out from the porch
        pal = cycle(HILLS['green'], ph, 1.0)
        for name, t0 in (('heather', T_MID), ('minor', T_MINOR), ('green', T_CLOSE)):
            a = t - t0
            if a > -0.1:
                w = smoothstep(a / 1.6 + 0.04, a / 1.6 - 0.04, far)[:, None]
                pal = pal * (1 - w) + cycle(HILLS[name], ph, 1.0) * w
        fr = light(pal, lv)
        for t0 in (T_MID, T_MINOR, T_CLOSE):
            a = t - t0
            if 0 <= a < 1.7:
                fr = over(fr, WOOL, np.exp(-((far - a / 1.6) / 0.03) ** 2), 0.95)
        fr += light(CYAN, 0.9 * minor * stars(t, 0.3))
        # ---- the minor: stars falling along the roofline towards the street ----
        for t0, at, side in fall:
            a = t - t0
            if 0 <= a < 1.5 and t < T_CLOSE:
                head = (0.12 + at * a / 1.5) * reach
                core, tail = comet(dist, head, 90.0, 1, 11.0)
                on = (way == side) * (1 - smoothstep(1.1, 1.5, a))
                fr = over(fr, WOOL, on * np.clip(core + 0.6 * tail, 0, 1), 1.0)
        # ---- the fireflies: a burst for every note, scattering sparks ----
        for ons, notes, side, c in tunes:
            for i, a in ons.recent(t, 1.1):
                at = spot[side][i] * reach
                away = np.abs(dist - at)
                mine = way == side
                burst = mine * np.exp(-((away - 110 * a) / (15 + 12 * a)) ** 2) * np.exp(-a / 0.35)
                fr = over(fr, c, np.clip(1.15 * burst, 0, 1), 1.0)
                fr += light(WOOL, 0.95 * glit(t, 0.6 * mine * (away < 30 + 110 * a) * np.exp(-a / 0.4), 1.5))
        if T_CRESC <= t < T_MINOR:
            u = smoothstep(T_CRESC, T_MINOR - 1, t)
            fr += light(GOLD, 0.95 * flies(t, 0.22 * u, 1.4))
        # ---- the flock: skipping towards the porch on every beat, squashing as they land ----
        hop = smoothstep(0.0, 0.42, fr_) * 0.62 + smoothstep(0.5, 0.78, fr_) * 0.38        # long, short
        squash = np.exp(-((fr_ - 0.42) / 0.07) ** 2) + np.exp(-((fr_ - 0.8) / 0.07) ** 2)
        n = 4 if t < T_MID else 6
        gap = 1.0 / n
        come = smoothstep(T_CLOSE, T_CLOSE + 4 * BEAT, t)
        x = far / gap + 0.36 * (k + hop) + (0.0 if way is None else 0.25 * (way > 0))
        idx = np.round(x)
        off = (x - idx) * gap * reach                           # + is behind it
        size = 21.0 + 7.0 * squash
        wool = smoothstep(size + 4, size - 4, np.abs(off))
        curl = 0.78 + 0.22 * np.sin(d / 3.4 + 9 * (idx % 3))
        face = np.exp(-((off + size + 3) / 6.5) ** 2)
        field = smoothstep(porch_edge - 10, porch_edge + 10, dist) * smoothstep(0.0, 1.5, t) * (1 - come)
        fr = over(fr, WOOL, field * wool * (1 - 0.15 * minor), curl)
        fr = fr * (1 - 0.97 * field * face)[:, None]
        # at the close they crowd in around the fire
        if come > 0:
            m = np.floor((dist - porch_edge) / 62.0)
            o2 = dist - porch_edge - (m + 0.5) * 62.0
            near = come * (dist > porch_edge) * (m < 4 * come)
            s2 = 20.0 + 5.0 * squash
            fr = over(fr, WOOL, near * smoothstep(s2 + 4, s2 - 4, np.abs(o2)), curl)
            fr = fr * (1 - 0.97 * near * np.exp(-((o2 + s2 + 3) / 6.5) ** 2))[:, None]
        # ---- the shepherds' fire on the porch: leaping when the basses move ----
        leap = 0.75 + 0.55 * bass.hit(t, 0.5)
        heat = flame(dist / porch_edge, t, seed, 1.25 * leap) * (dist <= porch_edge)
        lick = 0.62 + 0.38 * hash01(np.floor(dist / 9.0), int(t * 10), seed)
        fr = over(fr, cycle(FIRE, 1.55 * heat * lick, 1.0), smoothstep(0.02, 0.2, heat), lick)
        # the last chord: waves of green and gold rolling out to both ends
        if t >= BAR[32]:
            a = t - BAR[32]
            w = np.maximum(0, np.sin(2 * np.pi * (dist / 260.0 - 0.55 * a))) * smoothstep(a / 2.5 + 0.02, a / 2.5 - 0.02, far)
            fr = over(fr, GOLD, 0.85 * w * (dist > porch_edge + 62 * 4), 0.95)
            fr += light(WOOL, 0.9 * glit(t, 0.12 * (a > 0.2), 1.6))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G, 1.2)


def score(M, G):
    """The strings as Handel scored them, quietly: first violins and the upper violas left with the Left field,
    seconds and the lower violas right, the drone on cellos and basses from the porch."""
    o = Orchestra(M, level=5.0)
    for p in PARTS:
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (6 if dd < 0.2 else 2)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.16), vel, -0.4, 0.45)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.16), vel - 3, 0.4, 0.42)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.16), vel - 4, -0.25 if h == 0 else 0.25, 0.35)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.2), vel, 0.0, 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.25), vel - 8, 0.0, 0.34)
