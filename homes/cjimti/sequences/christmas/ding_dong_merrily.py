"""Ding Dong Merrily on High: Arbeau's dance in three verses, red and green bells swinging along the roofline and every Gloria a peal that travels the whole house.

The roofline is hung with bells, red and green by turns, each lighting its own stretch of the roofline in its colour, so
red and green never share a pixel. A struck bell flares, glitters and swings, its light rocking from side to
side and brightening at each end of the swing, as a bell sounds, before it slows and settles. Four bars in: the bells
ring rounds from the free end of Right in along the wing, twice, and the great bell at the centre of Porch Front is
struck, red then green, rings of light leaving it. In each verse "Ding! dong!" strikes the great bell, red then green;
"merrily on" strikes bells in threes stepping out from the porch to the wings, the long "high" sets every bell on the
house swinging, and "in heav'n the bells are" strikes them stepping back in, "ring-ing" striking the whole of Left and
then the whole of Right. The long "Glo-o-o-o-ria" is a peal: a bright head runs along the roofline a bell a note, each
bell it passes struck and left swinging behind it, so the peal travels and never flashes. In the first verse it comes in
from the free end of Right and runs round the porch to the end of Left; in the second it runs out from the porch both
ways; in the third it runs in from both wing ends to the porch. "Hosanna in excelsis" rings out from the great bell a
ring a note, and its last two notes send a wave out from the porch that strikes every bell as it passes. Under it all the
red and green stretches of the roofline drift slowly along the house, twinkling, kept off the ringing bells. The verses
build. In the first, struck bells only swing, "high" is a wave of swinging rolling out from the porch and "ring-ing"
sweeps in from each wing's outer end. In the second the colours swap, every struck bell sends a ring of light both ways,
"high" is two bright heads running out from the porch striking the bells they pass, and "ring-ing" spreads from the
middle of each wing with a ring. In the third (a step higher, after a bar of rounds running in from both wing ends) Side
joins, the bells hang wider and swing further with a gold spark at each crown, "high" runs in from the wing ends and
down Side, and a snow of red and green glitter falls. The tag strikes the great bell again, and the last chord rings
rounds out from the porch to the ends of the house.

The music is our arrangement of the tune (ding_dong_merrily.notes, transcribed to ding_dong_merrily.musicxml and timed
into ding_dong_merrily.score.json): tubular bells ringing rounds, then a dance band, its bass and chords an oom-pah on
spiccato strings, harp and horns; the tune on oboe and clarinet, then violins, then trumpets and violins, the Glorias on
violins and flutes, then trumpets, then everyone, every short note on the players' recorded staccato or spiccato. Every
bell the lights strike sounds on the tubular bells, and the third verse adds timpani and cymbals. render() and score()
read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH21'
TITLE = 'Ding Dong Merrily on High'
KIND = 'show'
DESCRIPTION = ("Arbeau's 16th-century dance in red and green: bells swing all along the roofline, the great bell is "
               "struck at the porch, and every Gloria rings as a peal that runs the whole house a bell a note.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD, BEL = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Bel'))
# sections, by bar as numbered in ding_dong_merrily.notes
INTRO, V1, V2, LIFT, V3, TAG, LAST = 1, 5, 21, 37, 38, 54, 55
VERSES = (V1, V2, V3)
MELISMA = 31                                    # notes in the Gloria's melisma; the rest of the Gloria is Hosanna

RED = hexc('#ff1428')
GREEN = hexc('#00d040')
GOLD = hexc('#ffb428')
WHITE = hexc('#fff4e0')

SP = 52.0                                       # bell spacing along the roofline, units
SWING = 1.0                                     # seconds for a bell's full swing


def verse_of(t):
    b = bar_of(t)
    if b >= V3:
        return 2
    if b >= V2:
        return 1
    return 0


def events():
    """What each note does: (t, d, kind, args). Kinds: strain (i: note of the line, 0..13, line 0/1), peal (i of
    MELISMA), hosanna (k, 0..8), rounds (q, 0..7, where: intro/lift/last), great (the vamp's ding-dongs)."""
    out = []
    groups = {}
    for n in MEL:
        b = bar_of(n[0] + 1e-4)
        if b >= TAG:
            groups.setdefault(('tag', 0), []).append(n)
            continue
        v = verse_of(n[0] + 1e-4)
        p = b - VERSES[v]
        groups.setdefault((v, 'strain', p // 4) if p < 8 else (v, 'gloria'), []).append(n)
    for key, notes in groups.items():
        for i, n in enumerate(notes):
            if key[0] == 'tag':
                out.append((n[0], n[1], 'hosanna', dict(v=3, k=i + 2, n=len(notes) + 2)))
            elif key[1] == 'strain':
                out.append((n[0], n[1], 'strain', dict(v=key[0], i=i, line=key[2])))
            elif i < MELISMA:
                out.append((n[0], n[1], 'peal', dict(v=key[0], i=i, frac=i / (MELISMA - 1))))
            else:
                out.append((n[0], n[1], 'hosanna', dict(v=key[0], k=i - MELISMA, n=len(notes) - MELISMA)))
    for n in BEL:
        b = bar_of(n[0] + 1e-4)
        if b in (3, 4):
            out.append((n[0], n[1], 'great', dict(c=int(round((n[0] - BAR[3]) / 1.0)) % 2)))
        else:
            where = 'intro' if b < 3 else 'lift' if b == LIFT else 'last'
            q = int(round((n[0] - BAR[b]) / (BAR.get(b + 1, END) - BAR[b]) * 8)) % 8
            out.append((n[0], n[1], 'rounds', dict(q=q, where=where, b=b)))
    return sorted(out, key=lambda e: e[0])


EVENTS = events()


class Bells:
    """The bells hung along the roofline: centre, which side of the porch, how far along the way in (j)."""

    def __init__(self, H):
        self.K = int(H.L // SP)
        self.sp = H.L / self.K
        self.c = (np.arange(self.K) + 0.5) * self.sp
        self.j = np.interp(self.c, H.d[np.argsort(H.d)], H.j[np.argsort(H.d)])
        self.left = self.c < H.porch
        self.run = np.array([H.seg[np.argmin(np.abs(H.d - c))] for c in self.c])
        self.porch = int(np.argmin(np.abs(self.c - H.porch)))

    def at_j(self, jv, sides=(True, False)):
        """The bell nearest the point jv along the way in, on each side asked for (j >= 0: not Side)."""
        out = []
        for s in sides:
            ok = (self.left == s) & (self.j >= -0.02)
            ks = np.where(ok)[0]
            out.append(int(ks[np.argmin(np.abs(self.j[ks] - jv))]))
        return out

    def near(self, d):
        return int(np.clip(np.floor(d / self.sp), 0, self.K - 1))


def plan(H, B):
    """Every bell strike and ring of light in the piece, worked out from the notes: strikes [(t, bell, strength)],
    rings [(t, centre, colour 0 red / 1 green, speed, life)], great-bell strikes [(t, colour)], peal heads per Gloria."""
    strikes, rings, great, heads, sweeps = [], [], [], {}, []
    P = H.porch
    for t0, dd, kind, a in EVENTS:
        if kind == 'great':
            great.append((t0, a['c']))
            rings.append((t0, P, a['c'], 420.0, 0.9))
        elif kind == 'rounds':
            q = a['q']
            if a['where'] == 'intro':                       # in along Right from its free end
                ks = [B.near(H.L - (q + 0.5) * (H.b['Right'] - H.a['Right']) / 8)]
            elif a['where'] == 'lift':                      # in from both wing ends
                ks = B.at_j(q / 8)
            else:                                           # out from the porch to the ends of the house, and Side
                ks = B.at_j(1 - q / 7) + ([B.near(H.a['Left'] * (1 - q / 7))] if q >= 5 else [])
            for k in ks:
                strikes.append((t0, k, 0.9))
        elif kind == 'strain':
            v, i = a['v'], a['i']
            if i in (0, 1):                                 # Ding! dong! on the great bell
                great.append((t0, i))
                rings.append((t0, P, i, 380.0, 0.8))
            elif 2 <= i <= 5:                               # merrily on: stepping out from the porch
                for k in B.at_j(0.85 - 0.15 * (i - 2)):
                    strikes += [(t0, k, 0.95), (t0 + 0.06, max(k - 1, 0), 0.6), (t0 + 0.06, min(k + 1, B.K - 1), 0.6)]
            elif i == 6:                                    # high: every bell set swinging, by verse
                if v == 0:                                  # a wave rolling out from the porch
                    for k in range(B.K):
                        if B.j[k] >= -0.02:
                            strikes.append((t0 + 1.3 * (1 - B.j[k]), k, 0.6))
                else:                                       # bright heads run out from the porch (in from the ends)
                    sweeps.append((t0, dd, 'out' if v == 1 else 'in'))
                    for k in range(B.K):
                        if B.j[k] >= -0.02 or v == 2:
                            u = 1 - B.j[k] if v == 1 else min(B.j[k], 0) * -1 + max(B.j[k], 0)
                            strikes.append((t0 + dd * min(u, 1.2) / 1.2, k, 0.75))
            elif 7 <= i <= 11:                              # in heav'n the bells are: stepping back in
                for k in B.at_j(0.05 + 0.2 * (i - 7)):
                    strikes += [(t0, k, 0.95), (t0 + 0.06, max(k - 1, 0), 0.6), (t0 + 0.06, min(k + 1, B.K - 1), 0.6)]
            else:                                           # ring-ing: the whole of Left, then the whole of Right
                run = 'Left' if i == 12 else 'Right'
                ks = np.where((B.run == run) | ((B.run == 'Side') & (run == 'Left') & (v == 2)))[0]
                outer = H.a['Left'] if run == 'Left' else H.L
                for k in ks:
                    if v == 1:                              # out from the middle of the run, a ring with it
                        lag = abs(B.c[k] - H.mid(run)) / 600
                    else:                                   # in from its outer end (with Side, in the last verse)
                        lag = abs(B.c[k] - outer) / 900
                    strikes.append((t0 + lag, int(k), 0.85))
                if v == 1:
                    rings.append((t0, H.mid(run), 0 if run == 'Left' else 1, 600.0, 0.5))
        elif kind == 'peal':
            heads.setdefault(a['v'], []).append((t0, dd, a['frac']))
        elif kind == 'hosanna':
            k = a['k']
            great.append((t0, k % 2))
            rings.append((t0, P, k % 2, 300.0 + 60 * k, 0.6 + 0.08 * k))
            if k >= a['n'] - 2:                              # excelsis: a wave strikes every bell from the porch
                for b in range(B.K):
                    if B.j[b] >= -0.02 or a['v'] >= 2:
                        strikes.append((t0 + abs(B.c[b] - P) / 900.0, b, 1.0))
    # the peals: a head runs along the roofline a bell a note; the bell it is on is struck on each note
    paths = {}
    for v, notes in heads.items():
        ts = [n[0] for n in notes] + [notes[-1][0] + notes[-1][1]]
        fs = [n[2] for n in notes] + [1.0]
        paths[v] = (np.array(ts), np.array(fs))
        for t0, dd, f in notes:
            for pos in peal_pos(H, v, f):
                strikes.append((t0, B.near(pos), 1.0))
    strikes.sort(key=lambda s: s[0])
    rings.sort(key=lambda r: r[0])
    great.sort(key=lambda g: g[0])
    return strikes, rings, great, paths, sweeps


def peal_pos(H, v, f):
    """Where the peal's heads are (path distances) at progress f through the melisma, by verse."""
    a0, L, P = H.a['Left'], H.L, H.porch
    if v == 0:                                      # in from the free end of Right, round the porch, out to the end of Left
        return [L - f * (L - a0)]
    if v == 1:                                      # out from the porch both ways
        return [P - f * (P - a0), P + f * (L - P)]
    return [a0 + f * (P - a0), L - f * (L - P)]     # in from both wing ends to the porch


# Three bells in the peal. Ding, dong goes from ball to ball, each one swinging its light; the long Gloria runs round and up
# them, and Hosanna rings out of the middle.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.toll('Bel', [RED, GREEN], 0.8, turn=True), balls.stars([RED, GREEN], 0.35, 0.5))]
for _k, _v in enumerate(VERSES):
    BALLS += [(BAR[_v], balls.toll('Mel', [RED, GREEN, GOLD], 0.9, turn=True), balls.stars([RED, GREEN], 0.35, 0.55), balls.shower('Mel', WHITE, 0.25)),
              (BAR[_v + 8], [balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8, 0.8), balls.climb('Mel', [GREEN, GOLD, RED], fill=0.5),
                             balls.rows('Mel', [RED, GOLD, GREEN, GOLD])][_k], balls.shower('Mel', WHITE, 0.25)),
              (BAR[_v + 14], balls.burst('Mel', [RED, GREEN], 0.8), balls.stars([RED, GREEN], 0.45, 0.6), balls.shower('Mel', GOLD, 0.5))]
BALLS += [(BAR[LIFT], balls.rise([GREEN, RED, GOLD], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[TAG], balls.toll(balls.beats(BAR, TAG, 4), [RED, GREEN], 0.8), balls.glitter(WHITE, 0.10)),
          (BAR[LAST], balls.burst([BAR[LAST]], [GOLD], 1.4), balls.gather([RED, GREEN], 0.85, 1.0), balls.glitter(WHITE, 0.15))]


def render(G, seed=21):
    H = House(G)
    B = Bells(H)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d = H.m, H.d
    pi = G.pi
    gzone = np.abs(d - H.porch) < 50                        # where the great bell hangs
    floor_tw = Twinkle(G.N, seed + 4, rate=1.1)
    house = 1 - m['Side']
    facing = m['Left'] + m['Porch Front'] + m['Right']
    bed = Twinkle(G.N, seed, rate=0.7)
    tw = Twinkle(G.N, seed + 1, rate=1.5)
    gl = Glitter(G.N, seed + 2, rate=12.0)
    snow = Glitter(G.N, seed + 3, rate=5.0)
    strikes, rings, great, paths, sweeps = plan(H, B)
    st_t = np.array([s[0] for s in strikes])
    kp = np.clip(np.floor(d / B.sp).astype(int), 0, B.K - 1)   # each pixel's bell
    amp0 = np.zeros(B.K)
    ts = np.full(B.K, -99.0)
    phase = np.where(np.arange(B.K) % 2 == 0, 1.0, -1.0)
    si = 0
    gi = 0
    great_t, great_c = -99.0, 0
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        v = verse_of(t) if b >= V1 else 0
        while si < len(strikes) and st_t[si] <= t + 1e-6:
            _, k, s = strikes[si]
            cur = amp0[k] * np.exp(-(t - ts[k]) / 2.2)
            amp0[k] = min(1.0, max(cur, s) + 0.15 * cur)
            ts[k] = strikes[si][0]
            si += 1
        while gi < len(great) and great[gi][0] <= t + 1e-6:
            great_t, great_c = great[gi]
            gi += 1
        third = b >= V3 and b < LAST
        swap = V2 <= b < LIFT                               # the second verse's bells swap colours
        ga = t - great_t
        # red lives in the red bells' stretches of the roofline, green in the green ones'; never both on one pixel
        is_red = (kp % 2 == 0) != swap
        if 0 <= ga < 2.5:                                   # the great bell's stretch takes its colour while it rings
            is_red = np.where(gzone, great_c == 0, is_red)
        even = is_red.astype(float)
        odd = 1 - even
        # ---- the bells
        age = t - ts
        a = amp0 * np.exp(-np.maximum(age, 0) / 1.5)
        sw = np.sin(2 * np.pi * age / SWING)
        width = 21.0 if third else 18.0
        idle = 3.0 * np.sin(2 * np.pi * t / 2.6 + 0.9 * np.arange(B.K))   # resting bells sway a little
        off = (11.0 if third else 8.0) * a * sw * phase + idle
        flash = np.exp(-np.maximum(age, 0) / 0.25) * (age >= 0)
        swingglow = a * np.abs(sw) ** 6                     # a bell brightens at each end of its swing, as it sounds
        hung = facing if v == 0 or b < V1 else (house if v == 1 else house + m['Side'])
        lvk = 1.2 * flash + 0.9 * a + 0.7 * swingglow
        spot = np.exp(-((d - B.c[kp] - off[kp]) / width) ** 2)
        lvp = spot * (lvk[kp] + 0.06 * hung)
        tex = 0.5 + 0.5 * tw(t, 0.8)
        fr = light(RED, lvp * even * tex) + light(GREEN, lvp * odd * tex)
        # ---- the bed: red and green stretches drifting slowly along the house, twinkling, kept off the ringing bells
        drift = (np.floor((d - 22.0 * t) / 40.0) % 2 == 0)
        clear = np.clip(1 - 4 * lvp, 0, 1)
        bedlv = 0.22 if b < V1 else (0.24, 0.28, 0.34)[v]
        span = (house + (m['Side'] if third else 0.3 * m['Side'])) * clear
        swell = 0.18 + 0.11 * np.sin(2 * np.pi * (d / 420.0 - t / 4.0))      # a slow swell rolling along it
        swell = swell * (0.45 + 0.55 * floor_tw(t, 0.6)) + bedlv * bed(t, 0.3)
        fr += light(RED, swell * drift * span) + light(GREEN, swell * ~drift * span)
        if third:                                           # a gold spark at the crown of each ringing bell
            crown = np.exp(-((d - B.c[kp] - off[kp]) / 3.0) ** 2) * (flash[kp] + 0.5 * swingglow[kp])
            fr += light(GOLD, 0.55 * crown * (pi % 4 == 3))
        dens = spot * (0.7 * flash[kp] + 0.25 * a[kp])     # glitter where a bell is struck and while it swings
        # ---- the great bell at the centre of Porch Front
        if 0 <= ga < 3.0:
            gsw = np.sin(2 * np.pi * ga / 1.2)
            gamp = np.exp(-ga / 1.2)
            gc = H.porch + 18 * gamp * gsw
            gspot = np.exp(-((d - gc) / 30.0) ** 2) * m['Porch Front']
            glv = (0.95 * np.exp(-ga / 0.3) + 0.5 * gamp + 0.4 * gamp * abs(gsw) ** 6) * gspot
            col, par = (RED, even) if great_c == 0 else (GREEN, odd)
            fr += light(col, glv * par * tex)
            dens += 0.6 * np.exp(-ga / 0.3) * gspot
        # ---- rings of light: from the great bell, and in the second and third verses from every struck bell
        for t0, c, col, speed, life in rings:
            if t0 > t:
                break
            ra = t - t0
            if ra > life * 2.5:
                continue
            r = ring(d, c, speed * ra, 9 + 10 * ra) * np.exp(-ra / life) * (house + (m['Side'] if third else 0))
            fr += light(RED, (0.85 if col == 0 else 0.45) * r * even) + light(GREEN, (0.85 if col == 1 else 0.45) * r * odd)
            dens += 0.3 * r
        if v >= 1 and b >= V1 and b < LAST:
            ring_lv = np.exp(-np.maximum(age, 0) / 0.45) * (age >= 0) * (amp0 > 0.7)
            near_k = np.where(ring_lv > 0.05)[0]
            for k in near_k[:24]:
                rr = ring(d, B.c[k], 200 * age[k], 8) * ring_lv[k] * (np.abs(d - B.c[k]) < 160)
                fr += light(RED, 0.9 * rr * even) + light(GREEN, 0.9 * rr * odd)
                dens += 0.3 * rr
        # ---- the peal: a bright head running a bell a note, its tail the bells left swinging behind it
        if v in paths and b >= V1:
            tp, fp = paths[v]
            if tp[0] <= t <= tp[-1] + 0.3:
                fnow = float(np.interp(t, tp, fp))
                fade = 1 - smoothstep(tp[-1], tp[-1] + 0.3, t)
                pos = peal_pos(H, v, fnow)
                ways = {0: [-1], 1: [-1, 1], 2: [1, -1]}[v]
                for p_, w_ in zip(pos, ways):
                    core, tail = comet(d, p_, 160.0, w_, 9.0)
                    k = B.near(p_)
                    red_k = (k % 2 == 0) != swap
                    fr += light(RED if red_k else GREEN, 1.0 * core * (even if red_k else odd) * fade)
                    fr += light(WHITE, 0.45 * core * (pi % 6 == 5) * fade)
                    dens += 0.8 * tail * fade
                    fr += light(RED, 0.4 * tail * even * fade) + light(GREEN, 0.4 * tail * odd * fade)
        # ---- the "high" sweeps of the second and third verses
        for t0, dd, mode in sweeps:
            if t0 <= t <= t0 + dd + 0.3:
                u = smoothstep(t0, t0 + dd, t)
                fade = 1 - smoothstep(t0 + dd, t0 + dd + 0.3, t)
                if mode == 'out':
                    heads = [(H.porch - u * (H.porch - H.a['Left']), -1), (H.porch + u * (H.L - H.porch), 1)]
                else:
                    heads = [(H.a['Left'] * (1 - u) + u * H.porch, 1), (H.L - u * (H.L - H.porch), -1), (H.a['Left'] * (1 - u), -1)]
                for p_, w_ in heads:
                    core, tail = comet(d, p_, 120.0, w_, 8.0)
                    fr += light(RED, core * even * fade) + light(GREEN, core * odd * fade)
                    fr += light(WHITE, 0.5 * core * (pi % 6 == 5) * fade)
                    dens += 0.6 * tail * fade
        # ---- the lift's glitter rising, the third verse's snow
        if b == LIFT:
            u = (t - BAR[LIFT]) / (BAR[V3] - BAR[LIFT])
            dens += 0.35 * u * (house + m['Side'])
        if third:
            dens += 0.03 * (house + m['Side'])
        g = gl(t, np.clip(dens, 0, 0.8))
        fr += light(RED, 0.9 * g * even) + light(GREEN, 0.9 * g * odd)
        if third:
            fr += light(WHITE, 0.5 * snow(t, 0.006 * (house + m['Side'])))
        if t < 0.6:
            fr *= smoothstep(0, 0.6, t)
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """Tubular bells ring rounds over a held G, then a dance band: spiccato cellos and basses on the oom (tuba too in
    the third verse), harp, spiccato violas and staccato horns on the pah. The tune on oboe over clarinet in the first
    verse, violins in the second, trumpets with violins in the third, with our second voice on violas, clarinets and
    horns; the Glorias on violins and flutes, then trumpets and violins, then everyone. Every short note is played from
    the players' recorded staccato or spiccato and only notes held a beat or more use the sustained samples, held for
    their length. The bells the lights strike all sound: the great bell on "Ding! dong!" and every Hosanna note, the
    peal's bell on the strong beats of the melisma, the rounds in the intro, the lift and the last chord. The third
    verse adds timpani on the ding-dongs and cymbals at its start and end."""
    H = House(G)
    B = Bells(H)
    o = Orchestra(M, level=1.9, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.32, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, mm, t, dd, v, pan, gain, short=0.45):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(section, mm, t, 0.1, v, pan, gain)
        else:
            o.play(section, mm, t, dd * 0.95, v, pan, gain)

    def where(t):
        b = bar_of(t + 1e-4)
        if b >= TAG:
            return 'tag', 0
        if b < V1:
            return 'intro', 0
        if b == LIFT:
            return 'lift', 0
        v = verse_of(t + 1e-4)
        return ('gloria' if b - VERSES[v] >= 8 else 'strain'), v

    for t, dd, mm, v, h, _ in MEL:
        s, vv = where(t)
        if s == 'strain':
            if vv == 0:
                blow('oboes', mm, t, dd, v, 0.3, 0.5)
                blow('clarinets', mm - 12, t, dd, v - 8, -0.2, 0.35)
            elif vv == 1:
                blow('violins', mm, t, dd, v, 0.25, 0.55)
            else:
                blow('trumpets', mm, t, dd, v, porch, 0.5)
                blow('violins', mm, t, dd, v - 6, 0.25, 0.4)
        elif s == 'gloria':
            blow('violins', mm, t, dd, v, 0.25, 0.5)
            if vv == 0:
                blow('flutes', mm, t, dd, v - 6, -0.35, 0.4)
            if vv >= 1:
                blow('trumpets', mm, t, dd, v - (4 if vv == 1 else 0), porch, 0.45)
            if vv == 2:
                blow('flutes', mm + 12, t, dd, v - 14, -0.35, 0.25)
        else:                                               # the tag
            blow('trumpets', mm, t, dd, v, porch, 0.5)
            blow('violins', mm, t, dd, v - 4, 0.25, 0.45)
            blow('horns', mm - 12, t, dd, v - 6, -0.3, 0.4)
    for t, dd, mm, v, h, _ in HAR:
        s, vv = where(t)
        if s == 'tag' or vv == 2:
            blow('horns', mm, t, dd, v - 6, -0.3, 0.45)
            blow('violas', mm, t, dd, v - 10, -0.15, 0.3)
        else:
            blow('violas' if s == 'strain' else 'clarinets', mm, t, dd, v - 8, -0.15, 0.4)
    for t, dd, mm, v, h, _ in BASS:
        s, vv = where(t)
        if dd > 1.0:                                        # the held pedal under the rounds, and the last chord
            o.play('cellos', mm + 12, t, dd, v - 14, -0.2, 0.35)
            o.play('basses', mm, t, dd, v - 14, 0.2, 0.3)
            if s == 'tag':
                o.play('tuba', mm, t, dd, v - 8, 0.0, 0.4)
            continue
        if s == 'strain' and vv == 0 or s == 'intro':
            o.play('bassoons', mm + 12, t, 0.1, v - 4, 0.15, 0.4)
        o.play('cellos', mm + 12 if mm < 43 else mm, t, 0.1, v - 6, -0.2, 0.45)
        o.play('basses', mm, t, 0.1, v - 8, 0.2, 0.35)
        if vv == 2 or s in ('lift', 'tag'):
            o.play('tuba', mm, t, 0.1, v - 6, 0.0, 0.4)
    for t, dd, mm, v, h, _ in CHD:
        s, vv = where(t)
        if dd > 1.0:
            o.play('horns', mm, t, dd, v - 10, -0.3, 0.35)
            o.play('violas', mm, t, dd, v - 14, -0.15, 0.25)
            continue
        o.play('harp', mm + 12, t, 0.3, v - 12, 0.4, 0.45)
        if vv >= 1 or s in ('lift', 'tag'):
            o.play('violas', mm, t, 0.1, v - 12, -0.15, 0.35)
        if vv == 2 or s == 'tag':
            o.play('horns', mm, t, 0.1, v - 10, -0.3, 0.3)
    # the bells: rounds, the great bell, the peal
    for t, dd, mm, v, h, _ in BEL:
        q = int(round((t - BAR[bar_of(t + 1e-4)]) / 0.25)) % 8
        M.add('bells', bells.play(mm, 92 if q in (0, 7) else 82), t, 0.42, 0.7 - 0.2 * q if t < BAR[3] else 0.5 * np.sin(q))
    for t0, dd, kind, a in EVENTS:
        if kind == 'great':
            M.add('bells', bells.play(67 if a['c'] == 0 else 62, 96), t0, 0.5, porch)
        elif kind == 'strain' and a['i'] in (0, 1):
            up = 2 if a['v'] == 2 else 0
            M.add('bells', bells.play((67 if a['i'] == 0 else 62) + up, 104), t0, 0.5, porch)
            if a['v'] == 2:
                o.hit('timpani', t0, 110, pitch=(0 if a['i'] == 0 else -5) + up, gain=0.32)
        elif kind == 'strain' and a['i'] in (12, 13):
            up = 2 if a['v'] == 2 else 0
            M.add('bells', bells.play(67 + up, 88), t0, 0.35, H.pan_run('Left' if a['i'] == 12 else 'Right'))
        elif kind == 'peal' and a['i'] % 6 in (0, 2) and a['i'] < MELISMA - 1:
            # the peal's bell on the strong beats of the melisma, panned to where its head is
            up = 2 if a['v'] == 2 else 0
            mm = [n for n in MEL if abs(n[0] - t0) < 1e-4][0][2]
            pos = peal_pos(H, a['v'], a['frac'])
            M.add('bells', bells.play(mm - 12 if mm > 74 else mm, 90), t0, 0.32, H.pan(pos[0]) if len(pos) == 1 else 0.0)
        elif kind == 'hosanna':
            mm = [n for n in MEL if abs(n[0] - t0) < 1e-4][0][2]
            if a['k'] >= a['n'] - 2:
                M.add('bells', bells.play(mm, 108), t0, 0.5, porch)
                if a['v'] >= 2:
                    o.hit('timpani', t0, 116, pitch=2, gain=0.35)
    o.hit('cymbal swell', BAR[LIFT] - 0.6, 100, gain=0.28)
    o.hit('crash', BAR[V3], 108, gain=0.32)
    o.hit('timpani roll', BAR[LAST], 104, pitch=2, gain=0.3)
    o.hit('crash', BAR[LAST], 112, gain=0.38)
