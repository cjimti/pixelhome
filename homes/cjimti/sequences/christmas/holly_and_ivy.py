"""The Holly and the Ivy: the Chipping Campden carol in six verses, dark green ivy creeping along the roofline and red berries popping on it.

Red and green, never on the same pixel: the ivy grows on every other pixel, the red berries and the bright green bulbs
on the pixels between. A dim bed of red bulbs twinkles under everything.

The organ plays the refrain's last line as the introduction, and two tips of ivy start in from the outer ends of the
wings (where Left meets Side, and the free end of Right). In the first verse they creep along the wings and up the porch
runs, a berry popping behind each tip on every note, to meet in the middle of Porch Front on "crown", where a crown of
holly rings out in red and green. The second verse is the blossom: the ivy full and breathing, white blossoms opening
along it a note at a time from the wing ends in, and a white flower bursting at the porch on "Saviour". The third is the
berry: on every note a berry bursts with a red ring, out from the porch to the ends of the house, and the berries stay,
so the house ends the verse thick with them. The fourth is the prickle: sharp red and green thorns jab along the runs on
every note, and a crisp chase steps along the bulbs on every beat in a band that travels in to the porch on one line and
out from it on the next. The fifth, the bark, is the quiet one: the ivy dark, red embers glowing slowly in it, sap
rising in slow green waves from the wing ends on every line. Glitter rises over the house into the sixth verse, a step
higher: red and green comets come in from both ends on every line, berries popping behind them, and fireworks burst over
the wings and the porch on "crown".

Every refrain has the same four pictures, each refrain its own way of showing them and each reaching further: "The
rising of the sun" comes up gold from the porch, taking the ivy's place pixel by pixel and giving it back the same way,
as a warm fill in the first two refrains, gold dust in the third, rays breaking out over the whole house in the fourth
and sixth and a soft glow in the quiet fifth; "the running of the deer" is a comet with a red and green tail running the
length of the house from the free end of Right (two deer from both ends meeting at the porch with a flash in the second
and fourth, a fawn following in the third, three in the sixth); "the playing of the merry organ" is organ pipes, red and
green: rising one at a time out from the porch as a chase with glitter at their mouths in the first, standing twinkling
columns ringing in turn in the second, a chase in from the wing ends in the third, a pair a note out from the porch,
staying, in the fourth, every third pipe breathing in the fifth and both chases at once in the sixth; and "sweet singing
in the choir" is rings out from the porch on every note (first and fourth), comets out to the ends (second), comets in
from the ends (third), a soft ring every other note (fifth) or rings and comets by turns (sixth). In the tag the rings
ring out again; on the last note red berries and green leaves sweep out from the porch over the whole house, and a crown
of holly is left over the porch as the house fades.

The music is our arrangement of the tune Cecil Sharp collected at Chipping Campden (holly_and_ivy.notes, transcribed to
holly_and_ivy.musicxml and timed into holly_and_ivy.score.json): the organ alone to begin; then the tune on oboe with
the harp, flute with glockenspiel, clarinet and violins over bouncing strings, violins and oboe over them, a solo horn
over low strings in the quiet fifth, and trumpets, horns and violins over the organ in the sixth. The organ joins every
refrain at "the playing of the merry organ", a glockenspiel rises with the sun and a harp runs with the deer. render()
and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, organ, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, hash01, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH23'
TITLE = 'The Holly and the Ivy'
KIND = 'show'
DESCRIPTION = ("The Chipping Campden carol in six verses: dark green ivy creeps along the roofline, red berries pop "
               "on it, and every refrain's rising sun comes up gold from the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
BAR.setdefault(1, 0.0)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.5, 2)
MEL, HAR, BASS, CHD, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd', 'Arp'))
VS = (6, 22, 38, 54, 70, 87)                 # each verse's first bar; its refrain is eight bars on
LIFT, TAG, LAST = 86, 103, 106

IVY = hexc('#0e8a26')
GREEN = hexc('#00d040')
RED = hexc('#ff1428')
DEEPRED = hexc('#b00818')
GOLD = hexc('#ffb428')
SUN = hexc('#ffa828')
SUNHOT = hexc('#ffc050')
WHITE = hexc('#fff4e8')


def where(t):
    """(kind, verse, bar within it): kind is 'in', 'verse', 'refrain', 'lift' or 'tag'."""
    b = bar_of(t)
    if b < VS[0]:
        return 'in', -1, b - 1
    if b == LIFT:
        return 'lift', 4, 0
    if b >= TAG:
        return 'tag', 5, b - TAG
    v = max(i for i, v0 in enumerate(VS) if b >= v0)
    r = b - VS[v]
    return ('verse', v, r) if r < 8 else ('refrain', v, r - 8)


def bt(v, r):
    return BAR[VS[v] + r]


def notes_in(t0, t1):
    return [n for n in MEL if t0 - 1e-6 <= n[0] < t1 - 1e-6]


def refrain_times(v):
    """(sun, deer, organ, choir) start times of a refrain's four pictures (each two bars, from the upbeat before)."""
    return [bt(v, 8 + 2 * k) for k in range(4)]


# Holly balls: ivy creeps up them and a berry lights on every note; white blossom, red berries, sharp thorns and quiet bark in
# their verses, and at "the rising of the sun" gold climbs every one.
BALL_GLOW = [IVY, RED]
_ivy = lambda lv=0.55: balls.glow([IVY, IVY * 0.5, GREEN], lv, 7.0)
_look = [(balls.gather([IVY, IVY, RED], 0.8, 0.0, 1.0), balls.shower('Mel', RED, 0.3)),
         (balls.gather([IVY, WHITE, IVY], 0.85, 0.3, 1.0), balls.shower('Mel', WHITE, 0.3)),
         (balls.burst('Mel', [RED], 0.6, turn=True), balls.stars([RED], 0.45, 0.85), _ivy()),
         (balls.spin([RED, GREEN], balls.beats(BAR, VS[3], 3), 10, soft=0.1), balls.shower('Mel', WHITE, 0.25)),
         (balls.ember([DEEPRED], 0.85), balls.ripple('Mel', [IVY], speed=1.2, tau=1.4, lv=0.65)),
         (balls.climb('Mel', [GREEN, RED, GOLD], fill=0.5), balls.bulbs([IVY, GREEN, RED], 0.65), balls.glitter(WHITE, 0.08))]
BALLS = [(0, _ivy(0.6), balls.shower('Mel', RED, 0.25))]
for _k, _v in enumerate(VS):
    BALLS += [(BAR[_v], *_look[_k]),
              (BAR[_v + 8], balls.rise([RED, SUN, SUNHOT], WHITE, 0.95, over=BAR[_v + 11] - BAR[_v + 8]), _ivy(), balls.shower('Mel', GOLD, 0.25)),
              (BAR[_v + 12], balls.spin([GREEN, RED, GREEN, GOLD], 'Mel', 8, 0.5), balls.shower('Mel', WHITE, 0.15 + 0.04 * _k))]
BALLS += [(BAR[LIFT], balls.rise([IVY, GREEN, RED], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[TAG], balls.bulbs([GREEN, RED, GREEN, GOLD], 0.9, 'Mel'), balls.glitter(WHITE, 0.10)),
          (BAR[LAST], balls.burst([BAR[LAST]], [GOLD], 1.4), balls.bulbs([GREEN, RED], 0.8), balls.glitter(WHITE, 0.12))]


def render(G, seed=23):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    N, m, d, j, L = G.N, H.m, H.d, H.j, H.L
    pi = G.pi
    a0 = H.a['Left']
    side = m['Side']
    house = (j >= 0).astype(float)
    red_p = (pi % 4 == 0).astype(float)          # red berries and bulbs
    grn_p = (pi % 4 == 2).astype(float)          # bright green bulbs
    ivy_p = (pi % 2 == 1).astype(float)          # the ivy, between them
    from_porch = np.abs(d - H.porch)
    from_corner = H.b['Side'] - d                # along Side, from the front corner back
    side_len = H.b['Side'] - H.a['Side']
    leaf_k, leaf = H.bulbs(13.0, 10.0)
    leaf_tone = 0.55 + 0.45 * hash01(leaf_k, seed, 1)
    bed = Twinkle(N, seed, rate=0.7)
    rustle = Twinkle(N, seed + 1, rate=1.1)
    tw = Twinkle(N, seed + 2, rate=1.6)
    gl = Glitter(N, seed + 3, rate=10.0)
    sharp = Glitter(N, seed + 4, rate=14.0)
    lw = H.porch - a0
    rw = L - H.porch

    def jd(jj, s):
        """Path distance of the point jj (0 at a wing end, 1 at the middle of Porch Front) on the left (s=0) or right."""
        return a0 + jj * lw if s == 0 else L - jj * rw

    # how far the ivy has grown, wing ends to the porch (0..1), and down Side from the front corner (0..1)
    t_in, t_v1, t_crown = BAR[2], bt(0, 0), bt(0, 7)

    def reach(t):
        if t < t_v1:
            return 0.14 * smoothstep(t_in - 0.5, t_v1, t)
        return 0.14 + 0.86 * np.clip((t - t_v1) / (t_crown - t_v1), 0, 1)

    def side_reach(t):
        return smoothstep(bt(0, 8), bt(0, 16), t)

    # ---- berries: (time, place, width, level, life) popped by the notes; each verse its own ----
    pops = []
    for k, n in enumerate(notes_in(t_v1 - 0.6, t_crown)):                  # verse 1: behind the creeping tips
        pops.append((n[0], jd(max(reach(n[0]) - 0.03, 0.02), k % 2), 10.0, 1.0, 9.0))
    v3 = notes_in(bt(2, 0) - 0.3, bt(2, 8) - 0.3)
    for k, n in enumerate(v3):                                              # verse 3: out from the porch, staying
        jj = 1 - (k + 0.5) / len(v3)
        pops.append((n[0], jd(jj, k % 2), 14.0, 1.2, (bt(2, 16) - n[0]) + 1.5))
        if k % 3 == 2:
            pops.append((n[0], H.b['Side'] - side_len * hash01(k, seed, 7), 14.0, 1.0, (bt(2, 16) - n[0]) + 1.5))
    for k, n in enumerate(notes_in(bt(4, 0) - 0.3, bt(4, 8) - 0.3)):        # verse 5: dim embers
        pops.append((n[0], jd(0.1 + 0.85 * hash01(k, seed, 8), k % 2), 9.0, 0.5, 5.0))
    pops.sort()
    P_t = np.array([p[0] for p in pops])
    P_d = np.array([p[1] for p in pops])
    P_w = np.array([p[2] for p in pops])
    P_l = np.array([p[3] for p in pops])
    P_life = np.array([p[4] for p in pops])
    v3_ring = np.array([n[0] for n in v3])

    # verse 2's blossoms: one a note, from the wing ends in
    v2 = notes_in(bt(1, 0) - 0.3, bt(1, 8) - 0.3)
    B_t = np.array([n[0] for n in v2])
    B_d = np.array([jd(0.05 + 0.9 * (k // 2) / max(len(v2) // 2, 1), k % 2) for k in range(len(v2))])
    # verse 4's thorns: one a note, at scattered places
    v4 = notes_in(bt(3, 0) - 0.3, bt(3, 16) - 0.3)
    T_t = np.array([n[0] for n in v4])
    T_d = np.array([jd(0.03 + 0.94 * hash01(k, seed, 11), k % 2) for k in range(len(v4))])
    # verse 6: two comets a line, from both ends to the porch
    v6_lines = [(bt(5, 2 * k), bt(5, 2 * k + 2)) for k in range(4)]
    v6_pops = notes_in(bt(5, 0) - 0.3, bt(5, 8) - 0.3)
    shells = []
    tc6 = bt(5, 7)
    for k, (s, at) in enumerate(((a0, H.mid('Left')), (L, H.a['Right'] + 0.5 * (L - H.a['Right'])),
                                 (H.a['Porch Left'], H.porch), (H.b['Porch Right'], H.porch - 60))):
        shells.append((Firework(tc6 - 0.45 + 0.12 * k, s, at, rise=0.45, reach=330, speed=520, life=2.2),
                       RED if k % 2 == 0 else GREEN))
    tagN = BAR[LAST]
    for k, (s, at) in enumerate(((a0, H.mid('Left')), (L, H.mid('Right')))):
        shells.append((Firework(tagN - 0.5, s, at, rise=0.5, reach=380, speed=520, life=2.6), RED if k else GREEN))

    mel_t = np.array([n[0] for n in MEL])
    note_kick = decay(t_all, mel_t, 0.35)
    even = (pi % 2 == 0).astype(float)
    order = rank(N, seed + 9)
    k_p, pipe = H.bulbs(36.0, 12.0, H.porch)      # organ pipes, centred on the porch
    pipe_core = H.bulbs(36.0, 5.0, H.porch)[1]
    redpipe = (k_p % 2 == 0)
    pipe_k = np.abs(k_p)
    pipe_kmax = float(pipe_k.max())
    facing = m['Left'] + m['Porch Front'] + m['Right']

    def over(fr, col, lvl):
        """Paint col at lvl over what is there, replacing it (so red never lies on green and turns to mud)."""
        lvl = np.clip(lvl, 0, 1.5)
        a = np.clip(2.5 * lvl, 0, 1)
        return fr * (1 - a)[:, None] + light(col, lvl)

    def ivy(t, rj, sr, lvl):
        """The ivy where it has grown: leaves of different greens, rustling, a little brighter on each note."""
        grown = house * (j <= rj) + side * (from_corner <= sr * side_len)
        return light(IVY, lvl * grown * ivy_p * leaf_tone * (0.35 + 0.65 * leaf) * (0.7 + 0.5 * rustle(t, 0.35)))

    def crown(t, lvl):
        """A crown of holly over the porch: red and green bulbs twinkling round the middle of Porch Front."""
        near = np.exp(-(from_porch / 70.0) ** 2) * m['Porch Front']
        return (light(RED, lvl * near * red_p * (0.6 + 0.4 * tw(t, 0.7)))
                + light(GREEN, lvl * near * grn_p * (0.6 + 0.4 * tw(t + 3.1, 0.7))))

    for f in range(F):
        t = t_all[f]
        kind, v, r = where(t)
        size = (0.75, 0.8, 0.9, 0.95, 0.7, 1.15)[max(v, 0)] if kind != 'in' else 0.7
        rj, sr = reach(t), side_reach(t)
        fr = np.zeros((N, 3))
        rg = np.zeros(N)                         # red/green glitter density
        # the bed: red bulbs twinkling dimly where nothing else is, all through
        fr += light(DEEPRED, 0.32 * bed(t, 0.5) * red_p * (house + side))
        fr += light(GREEN, 0.14 * bed(t + 5.0, 0.3) * grn_p * (house + side) * (t > t_crown))

        # ---- the ivy ----
        lvl = {0: 0.62, 1: 0.8, 2: 0.6, 3: 0.45, 4: 0.5, 5: 0.75}.get(v, 0.6)
        if kind == 'in':
            lvl = 0.6
        fr += ivy(t, rj, sr, lvl * (1 + 0.25 * note_kick[f]))
        if t < t_crown + 0.5:                    # the creeping tips: bright, glittering
            tip = np.exp(-(((j - rj) * 1000.0) / 14.0) ** 2) * house * (rj < 0.995)
            fr += light(GREEN, 0.9 * tip) + light(GREEN, gl(t, 0.7 * np.exp(-(((j - rj) * 1000.0) / 40.0) ** 2)
                                                            * (j < rj) * house))
        if bt(0, 8) <= t < bt(0, 16) + 0.3:      # and one creeping down Side from the front corner
            st = np.exp(-((from_corner - sr * side_len) / 14.0) ** 2) * side
            fr += light(GREEN, 0.8 * st * (sr < 0.995))

        # ---- berries ----
        live = (P_t <= t) & (t < P_t + P_life)
        if live.any():
            age = t - P_t[live]
            env = (0.45 + 0.55 * np.exp(-age / 0.25)) * P_l[live] * (1 - smoothstep(P_life[live] - 1.5,
                                                                                   P_life[live], age))
            env = env * smoothstep(0, 0.04, age)
            berry = (np.exp(-((d[:, None] - P_d[live][None, :]) / P_w[live][None, :]) ** 4) * env[None, :]).max(1)
            fr = over(fr, RED, berry * (0.75 + 0.35 * tw(t, 0.4)) * (0.6 + 0.4 * even))
            fresh = np.exp(-age / 0.3)
            rg += (np.exp(-((d[:, None] - P_d[live][None, :]) / 25.0) ** 2) * fresh[None, :]).sum(1) * 0.6

        # ---- the introduction: the organ's pipes glinting faintly on its notes ----
        if kind == 'in':
            fr += light(GREEN, gl(t, 0.25 * note_kick[f] * np.exp(-(from_porch / 200.0) ** 2) * grn_p * 2))

        # ---- verse 1: on "crown" a crown of holly rings out at the porch ----
        if v == 0 and t >= t_crown - 0.05:
            a = t - t_crown
            fr += crown(t, 0.9 * min(1.0, 0.4 + np.exp(-a / 1.0)) * (1 - smoothstep(4.0, 8.0, a)))
            fr += light(RED, ring(d, H.porch, 220 * a, 14) * np.exp(-a / 1.0) * red_p * 1.6)
            fr += light(GREEN, ring(d, H.porch, 160 * a, 14) * np.exp(-a / 1.0) * grn_p * 1.6)

        # ---- verse 2: white blossoms opening along the ivy, a white flower at the porch on "Saviour" ----
        if v == 1:
            open_ = (B_t <= t)
            if open_.any() and kind == 'verse':
                age = t - B_t[open_]
                env = smoothstep(0, 0.35, age) * (0.55 + 0.45 * np.exp(-age / 0.6))
                bl = (np.exp(-((d[:, None] - B_d[open_][None, :]) / 8.0) ** 2) * env[None, :]).max(1)
                fr = over(fr, WHITE, 0.75 * bl * (0.4 + 0.6 * even))
                fr += light(GREEN, 0.6 * (np.exp(-((d[:, None] - B_d[open_][None, :]) / 18.0) ** 2)
                                          * np.exp(-age / 0.8)[None, :]).max(1) * grn_p)
            # a slow swell of the leaves, out along the runs from the porch
            wave = 0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / 420.0 - t / 3.2))
            fr += light(GREEN, 0.35 * wave * grn_p * house * (kind == 'verse'))
            if kind == 'verse' and t >= bt(1, 7) - 0.05:
                a = t - bt(1, 7)
                fl = np.exp(-(from_porch / (10 + 60 * min(a, 1.2))) ** 2) * m['Porch Front']
                fr += light(WHITE, 0.8 * fl * np.exp(-a / 1.4) * red_p) + light(GREEN, 0.7 * fl * grn_p)

        # ---- verse 3: berries bursting with red rings, out from the porch ----
        if v == 2 and kind == 'verse':
            k = np.searchsorted(v3_ring, t, side='right') - 1
            if k >= 0:
                a = t - v3_ring[k]
                c = P_d[np.argmin(np.abs(P_t - v3_ring[k]) + 1e3 * (P_w < 13))]
                fr = over(fr, RED, 1.1 * ring(d, c, 15 + 110 * a, 9) * np.exp(-a / 0.4))
            fr += light(GREEN, 0.4 * tw(t, 0.35) * grn_p * house)

        # ---- verse 4: thorns jabbing on every note, a crisp chase on every beat ----
        if v == 3:
            beat = BAR[bar_of(t)]
            step = int((t - beat) / (60 / 112)) + 3 * (bar_of(t) - VS[3])
            line0 = BAR[VS[3] + 2 * (r // 2)] if kind == 'verse' else BAR[VS[3] + 8 + 2 * (r // 2)]
            u = (t - line0) / (2 * 3 * 60 / 112)
            centre = (1 - u) if (r // 2) % 2 == 0 else u              # in from the porch, then out, by turns
            band = np.exp(-((j - centre) / 0.16) ** 2) * house * (kind == 'verse')
            chase = ((pi % 2 == 0) & (((pi // 2) - step) % 3 == 0)) * band
            bstrike = np.exp(-((t - beat) % (60 / 112)) / 0.18)
            fr = over(fr, RED, (0.45 + 0.6 * bstrike) * chase * (pi % 4 == 0))
            fr = over(fr, GREEN, (0.4 + 0.6 * bstrike) * chase * (pi % 4 == 2))
            k = np.searchsorted(T_t, t, side='right') - 1
            for q in range(max(k - 2, 0), k + 1):
                a = t - T_t[q]
                spike = np.clip(1 - np.abs(d - T_d[q]) / (34 * (1 + 2 * a)), 0, 1) ** 2 * np.exp(-a / 0.2)
                fr = over(fr, RED if q % 2 == 0 else GREEN, 1.2 * spike)
                rg += 1.5 * np.exp(-a / 0.15) * np.exp(-((d - T_d[q]) / 40.0) ** 2)
            fr += light(GREEN, sharp(t, 0.025 * house * grn_p * 2, 6.0))

        # ---- verse 5: the bark, dark; red embers, sap rising in slow green waves from the wing ends ----
        if v == 4 and kind == 'verse':
            fr += light(RED, 0.4 * tw(t * 0.5, 0.5) * red_p * (house + side))
            line0 = BAR[VS[4] + 2 * (r // 2)]
            u = (t - line0) / (BAR[VS[4] + 2 * (r // 2) + 2] - line0)
            sap = np.exp(-((j - u * 1.05) / 0.12) ** 2) * house
            fr += light(GREEN, 0.75 * sap * grn_p) + light(IVY, 0.5 * sap * ivy_p)

        # ---- the lift: glitter rising over the house, red and green ----
        if kind == 'lift':
            u = (t - BAR[LIFT]) / (BAR[LIFT + 1] - BAR[LIFT])
            rg += 0.5 * u * (house + side)
            fr += light(GREEN, 0.4 * u * tw(t, 0.6) * grn_p * (house + side))

        # ---- verse 6: comets from both ends to the porch, berries popping behind; fireworks on "crown" ----
        if v == 5 and kind == 'verse':
            for k, (t0, t1) in enumerate(v6_lines):
                if t0 <= t < t1 + 0.3:
                    u = min((t - t0) / (t1 - t0), 1.0)
                    for s in (0, 1):
                        hd = jd(u, s)
                        way = 1 if s == 0 else -1
                        core, tail = comet(d, hd, 160.0, way, 6.0)
                        col, px = (RED, red_p) if (s + k) % 2 == 0 else (GREEN, grn_p)
                        fr = over(fr, col, 1.1 * tail * (0.4 + 0.6 * gl(t, 0.7, 1.5)))
                        fr = over(fr, WHITE, 0.8 * core)
            k = int(np.searchsorted([n[0] for n in v6_pops], t, side='right')) - 1
            if k >= 0:
                a = t - v6_pops[k][0]
                line = min(int((v6_pops[k][0] - bt(5, 0) + 0.3) // (bt(5, 2) - bt(5, 0))), 3)
                t0, t1 = v6_lines[line]
                u = np.clip((v6_pops[k][0] - t0) / (t1 - t0), 0, 1)
                for s in (0, 1):
                    c = jd(max(u - 0.04, 0), s)
                    fr = over(fr, RED, 1.1 * np.exp(-((d - c) / 12.0) ** 4) * (0.5 + 0.5 * np.exp(-a / 0.3)))
            fr += light(GREEN, 0.35 * tw(t, 0.4) * grn_p * (house + side))
            if t >= tc6 - 0.05:
                fr += crown(t, 1.0)
        for sh, col in shells:
            shell, rgg, emb = sh(d, t)
            if rgg.any() or shell.any():
                fr = over(fr, col, 1.2 * rgg)
                fr = over(fr, WHITE, 0.9 * shell)
                rg += 2.0 * emb

        # ---- the refrain: the same four pictures every time, each refrain its own way of showing them ----
        if kind == 'refrain' or (kind == 'verse' and r == 7) or (kind == 'tag'):
            ts = refrain_times(v) if (v >= 0 and kind != 'tag') else None
            if ts is not None:
                up = ts[0] - (bt(v, 8) - bt(v, 7)) / 6         # the upbeat ("The") before the refrain's first bar
                # "The rising of the sun": gold from the porch, spreading out along the house, further every refrain;
                # where it arrives it replaces the ivy, so the gold stays clean
                if up <= t < ts[1] + 1.5:
                    u = smoothstep(up, ts[1], t)
                    stop = (0.55, 0.35, 0.18, 0.0, 0.6, -0.02)[v]        # how far out it reaches (j)
                    front = 1 - (1 - stop) * u
                    inside = smoothstep(front - 0.03, front + 0.03, j) * house
                    edge = np.exp(-((j - front) / 0.025) ** 2) * house * (u < 0.999)
                    fade = 1 - smoothstep(ts[1], ts[1] + 1.5, t)
                    style = ('fill', 'fill', 'dust', 'rays', 'glow', 'rays')[v]
                    if style == 'fill':                             # a warm fill, twinkling
                        tex = 0.6 + 0.4 * tw(t, 0.6)
                    elif style == 'rays':                           # the sun breaking as rays streaming out
                        tex = 0.12 + 0.88 * (0.5 + 0.5 * np.cos(2 * np.pi * (from_porch / 55.0 - t * 1.6))) ** 4
                    elif style == 'dust':                           # a shimmer of gold dust
                        tex = 0.15 + 1.1 * gl(t, 0.4, 1.5)
                    else:                                           # a soft glow, for the quiet fifth
                        tex = 0.45 + 0.25 * tw(t, 0.5)
                    # the sun takes the ivy's place pixel by pixel and gives it back the same way (a dissolve, never
                    # gold blended over green)
                    keep = inside * (order < fade)
                    rim = np.minimum(2 * fade, 1) * edge
                    cover = np.clip(np.maximum(keep, rim), 0, 1)
                    fr *= (1 - cover)[:, None]
                    body = 0.62 if style in ('rays', 'dust') else 0.85
                    fr += light(SUN, np.minimum(size, 1.0) * (body * keep * tex + 0.8 * rim))
                    sp = gl(t, 0.5 * edge * fade)
                    fr = fr * (1 - np.clip(3 * sp, 0, 1))[:, None] + light(SUNHOT, sp)
                # "the running of the deer"
                if ts[1] <= t < ts[2] + 0.4:
                    u = (t - ts[1]) / (ts[2] - ts[1])
                    runs = {0: [(L, a0 - 400, -1)], 1: [(a0, H.porch, 1), (L, H.porch, -1)],
                            2: [(L, a0 - 400, -1), (L + 260, a0 - 140, -1)], 3: [(a0, H.porch, 1), (L, H.porch, -1)],
                            4: [(L, a0 - 400, -1)], 5: [(L, a0 - 400, -1), (L + 300, a0 - 100, -1),
                                                        (a0 - 400, L, 1)]}[v]
                    lv = 0.65 if v == 4 else 1.0
                    for k, (s0, e, way) in enumerate(runs):
                        hd = s0 + (e - s0) * min(u, 1.0)
                        core, tail = comet(d, hd, 280.0, way, 8.0)
                        sp = 0.65 + 0.6 * gl(t + k, 0.7, 1.5)
                        fr = over(fr, RED if k % 2 == 0 else GREEN, lv * 1.3 * tail * sp * (pi % 4 < 2))
                        fr = over(fr, GREEN if k % 2 == 0 else RED, lv * 1.2 * tail * sp * (pi % 4 >= 2))
                        fr = over(fr, WHITE, lv * 1.1 * core)
                    if v in (1, 3) and u >= 1.0:
                        a = t - ts[2]
                        fr = over(fr, WHITE, 0.9 * np.exp(-(from_porch / 30.0) ** 2) * np.exp(-a / 0.25))
                        fr = over(fr, RED, 1.0 * ring(d, H.porch, 300 * a, 14) * np.exp(-a / 0.5))
                # "the playing of the merry organ": organ pipes, red and green, each refrain played its own way
                if ts[2] <= t < ts[3] + 0.6:
                    span = ts[3] - ts[2]
                    a_all = t - ts[2]
                    on = np.zeros(N)
                    mouth = np.zeros(N)
                    notes = [n for n in MEL if ts[2] - 0.2 <= n[0] < ts[3] - 0.2]
                    if v in (0, 2, 5):                              # pipes rising one at a time, a travelling chase
                        ways = [pipe_k / pipe_kmax] if v == 0 else [1 - j]
                        if v == 5:
                            ways = [pipe_k / pipe_kmax, 1 - np.clip(j, 0, 1)]
                        for o_ in ways:
                            a = a_all - 0.85 * span * o_
                            env = (a >= 0) * smoothstep(0, 0.08, a) * (np.exp(-np.maximum(a, 0) / 0.6)
                                                                    + 0.3 * np.exp(-np.maximum(a, 0) / 1.8))
                            on = np.maximum(on, env)
                            mouth = np.maximum(mouth, (a >= 0) * np.exp(-np.maximum(a, 0) / 0.5))
                        on = on * (house + side * (v == 5))
                    elif v == 1:                                    # standing columns, twinkling, ringing in turn
                        on = 0.4 * (0.4 + 0.6 * tw(t, 0.7)) * facing
                        for q, n in enumerate(notes):
                            a = t - n[0]
                            if 0 <= a < 1.5:
                                ringing = (pipe_k % 5 == q % 5) * facing
                                on = np.maximum(on, ringing * np.exp(-a / 0.45))
                                mouth = np.maximum(mouth, ringing * np.exp(-a / 0.3))
                    elif v == 3:                                    # a pair of pipes a note, out from the porch, staying
                        for q, n in enumerate(notes):
                            a = t - n[0]
                            if a >= 0:
                                pair = (np.abs(pipe_k - 2 * q) <= 1) * house
                                lvl = 0.3 * (0.5 + 0.5 * tw(t, 0.8)) + 0.7 * np.exp(-a / 0.4)
                                on = np.maximum(on, pair * lvl)
                                mouth = np.maximum(mouth, pair * np.exp(-a / 0.35))
                    else:                                           # the quiet fifth: every third pipe breathing
                        breathe = 0.5 + 0.5 * np.sin(2 * np.pi * (t / 1.6 - from_porch / 500.0))
                        on = (pipe_k % 3 == 0) * house * (0.12 + 0.3 * breathe)
                    on = on * (1 - smoothstep(span, span + 0.6, a_all))
                    lv = size * on * pipe
                    fr = over(fr, RED, 1.15 * lv * redpipe)
                    fr = over(fr, GREEN, 1.05 * lv * ~redpipe)
                    rg += 0.9 * mouth * pipe_core * (1 - smoothstep(span, span + 0.6, a_all))
                # "sweet singing in the choir": on every note, each refrain its own: rings, comets out, comets in
                if ts[3] <= t < ts[3] + 4.5:
                    cn = [n for n in MEL if ts[3] - 0.2 <= n[0] < bt(v, 16) - 0.6]
                    for q, n in enumerate(cn):
                        a = t - n[0]
                        if not 0 <= a < 2.2:
                            continue
                        col = RED if q % 2 == 0 else GREEN
                        if v in (0, 3) or (v == 5 and q % 2 == 0):  # rings out from the porch
                            fr = over(fr, col, 1.1 * size * ring(d, H.porch, 300 * a, 22) * np.exp(-a / 0.7))
                            if v == 3:
                                rg += 0.4 * np.exp(-a / 0.6) * smoothstep(300 * a + 30, 300 * a - 30, from_porch)
                        elif v == 1 or v == 5:                      # comets out to the ends
                            way = 1 if q % 2 else -1
                            core, tail = comet(d, H.porch + way * 420 * a, 200.0, way, 8.0)
                            fr = over(fr, col, size * (core + 0.8 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5)))
                                      * np.exp(-a / 1.0) * house)
                        elif v == 2:                                # comets in from the ends to the porch
                            s_ = q % 2
                            hd = jd(min(a / 1.4, 1.0), s_)
                            core, tail = comet(d, hd, 200.0, 1 if s_ == 0 else -1, 8.0)
                            fr = over(fr, col, size * (core + 0.8 * tail * (0.4 + 0.6 * gl(t, 0.6, 1.5)))
                                      * (1 - smoothstep(1.4, 2.0, a)) * house)
                        elif v == 4 and q % 2 == 0:                 # the quiet fifth: a soft ring every other note
                            fr = over(fr, col, 0.6 * ring(d, H.porch, 200 * a, 28) * np.exp(-a / 1.0))
                    if cn:
                        a = t - cn[-1][0]
                        if a >= 0:
                            fr += crown(t, 0.9 * size * np.exp(-a / 1.5))
            elif kind == 'tag':
                # the tag: rings on every note, and the last note leaves the crown over the porch
                for q, n in enumerate(notes_in(BAR[TAG] - 0.6, END)):
                    a = t - n[0]
                    if 0 <= a < 2.5:
                        fr = over(fr, RED if q % 2 == 0 else GREEN, 1.1 * ring(d, H.porch, 280 * a, 22)
                                  * np.exp(-a / 0.8))
                fr += light(GREEN, 0.4 * tw(t, 0.4) * grn_p * (house + side))
                if t >= tagN - 0.05:
                    a = t - tagN
                    fr += crown(t, 1.0)
                    rg += 0.6 * np.exp(-a / 1.0) * smoothstep(400 * a + 40, 400 * a - 40, from_porch)
                    swept = smoothstep(500 * a + 40, 500 * a - 40, from_porch) * (house + side)
                    lvf = swept * (1 - smoothstep(2.0, END - tagN + 1.0, a))
                    fr = over(fr, RED, 0.85 * lvf * red_p * (0.6 + 0.4 * tw(t, 0.8)))
                    fr = over(fr, GREEN, 0.8 * lvf * grn_p * (0.6 + 0.4 * tw(t + 2.0, 0.8)))

        g = gl(t, np.clip(rg, 0, 0.8))
        fr += light(RED, g * red_p) + light(GREEN, g * grn_p)
        fade = 1 - smoothstep(END + 0.3, D, t)
        if t > END + 0.3:                       # the crown fades last
            fr = fr * fade + crown(t, 0.6 * (1 - smoothstep(END + 1.2, D, t))) * (1 - fade)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """The organ alone plays the refrain's last line to begin. Then the tune: oboe with the harp in the first verse,
    flute with a glockenspiel on the blossoms in the second, clarinet and violins over bouncing strings in the third,
    violins and oboe over them in the fourth, a solo horn over low strings in the fifth, and trumpets, horns and violins
    over the organ in the sixth and the tag. In every refrain the organ joins at "the playing of the merry organ", a
    glockenspiel rises with the sun and a harp runs up with the deer. The tune is legato: every note held just into the
    next. A cymbal swell and timpani into the sixth verse, timpani with its fireworks, tubular bells on the last
    note."""
    H = House(G)
    o = Orchestra(M, level=2.3, produced=True)
    man, ped = organ(M, level=1.6 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.24, 'bells')
    porch = H.pan_run('Porch Front')
    beat = 60 / 112

    def blow(section, mm, t, dd, v, pan, gain):
        o.play(section, mm, t, dd + 0.06, v, pan, gain)

    def sec(t):
        kind, v, r = where(t + 0.2)                  # an upbeat belongs to what it leads into
        return kind, v, r

    def organ_on(kind, v, r):
        return kind == 'in' or (kind == 'refrain' and r >= 4) or v == 5 or kind in ('tag', 'lift')

    for t, dd, mm, v, h, _ in MEL:
        kind, vv, r = sec(t)
        if kind == 'in':
            M.add('organ', man.play(mm, v + 16, dd + 0.05), t - 0.02, 1.0, 0.0)
            continue
        if vv == 0:
            blow('oboes', mm, t, dd, v + 16, porch, 0.85)
        elif vv == 1:
            blow('flutes', mm, t, dd, v + 20, -0.3, 1.35)
        elif vv == 2:
            blow('clarinets', mm, t, dd, v + 12, -0.2, 0.7)
            blow('violins', mm, t, dd, v - 4, 0.25, 0.4)
        elif vv == 3:
            blow('violins', mm, t, dd, v + 12, 0.2, 1.05)
            blow('oboes', mm, t, dd, v - 2, porch, 0.35)
        elif vv == 4 and kind != 'lift':
            blow('horns', mm, t, dd, v + 12, -0.3, 0.36)
        else:
            blow('trumpets', mm, t, dd, v - 6, porch, 0.32)
            blow('horns', mm, t, dd, v - 2, -0.3, 0.36)
            blow('violins', mm, t, dd, v - 4, 0.25, 0.36)
        if kind == 'refrain' and vv < 5 and vv != 4:         # the flute joins the refrain an octave up in verse 1
            if vv == 0:
                blow('flutes', mm, t, dd, v + 4, -0.35, 0.5)
    for t, dd, mm, v, h, _ in HAR:
        kind, vv, r = sec(t)
        if vv in (2, 3):
            o.play('violas', mm, t, dd + 0.04, v - 14, -0.15, 0.32)
        elif vv == 1 and kind == 'refrain':
            o.play('clarinets', mm, t, dd + 0.04, v - 10, -0.1, 0.3)
        elif vv == 5 or kind == 'tag':
            o.play('trombones', mm - 12 if mm > 62 else mm, t, dd + 0.04, v - 8, 0.1, 0.3)
    for t, dd, mm, v, h, _ in BASS:
        kind, vv, r = sec(t)
        if organ_on(kind, vv, r):
            M.add('pedal', ped.play(mm, v - 6, dd + 0.05), t - 0.02, 1.0, 0.0)
        if kind == 'in':
            continue
        lo = mm + 12 if mm < 43 else mm
        if vv in (2, 3) and kind == 'verse':                 # bouncing strings: the bass on the beat, short
            n = int(round(dd / beat))
            for q in range(max(n, 1)):
                if q % 3 == 0 or n < 3:
                    o.play('cellos', lo, t + q * beat, 0.1, v - 12, -0.2, 0.4)
        else:
            o.play('cellos', lo, t, dd + 0.05, v - (14 if vv in (0, 1, 4) else 6), -0.2, 0.35)
            if vv >= 3 or kind == 'tag':
                o.play('basses', mm, t, dd + 0.05, v - 12, 0.2, 0.3)
    for t, dd, mm, v, h, _ in CHD:
        kind, vv, r = sec(t)
        if organ_on(kind, vv, r):
            M.add('organ', man.play(mm, v - (4 if kind == 'in' else 14), dd + 0.05), t - 0.02, 1.0, 0.0)
        if kind == 'in':
            continue
        if vv in (2, 3) and kind == 'verse':                 # bouncing strings: the chord on beats two and three
            n = int(round(dd / beat))
            for q in range(max(n, 1)):
                if q % 3 != 0 or n < 3:
                    o.play('violas' if mm < 62 else 'violins', mm, t + q * beat, 0.1, v - 14, 0.1, 0.3)
        elif vv in (0, 1):
            o.play('violas', mm, t, dd + 0.05, v - 30, 0.0, 0.2)
        elif vv == 4:
            o.play('violas' if mm < 60 else 'violins', mm, t, dd + 0.05, v - 20, 0.05, 0.25)
    for t, dd, mm, v, h, _ in ARP:
        kind, vv, r = sec(t)
        if kind == 'in' or vv in (3, 4):
            continue
        o.play('harp', mm, t, max(dd, 0.6), v - (6 if vv == 5 else 10), 0.35, 0.42)
    # blossoms: a glockenspiel on each, a chord tone, softly
    for n in notes_in(bt(1, 0) - 0.3, bt(1, 8) - 0.3):
        hs = [x for x in HAR if abs(x[0] - n[0]) < 0.3]
        o.play('glock', (hs[0][2] if hs else n[2] - 3) + 12, n[0] + 0.02, 0.2, 60, 0.0, 0.16)
    # each refrain: the sun's glockenspiel, the deer's harp, a triangle on "choir"
    for v in range(6):
        sun, deer, org, choir = refrain_times(v)
        up = 2 if v == 5 else 0
        for q, mm in enumerate((67, 71, 74, 79, 83)):
            o.play('glock', mm + up, sun + q * 0.16, 0.2, 58 + 6 * q, porch, 0.18 + 0.03 * (v == 5))
        scale = [55, 57, 59, 60, 62, 64, 66, 67, 69, 71, 72, 74, 76, 78, 79]
        for q, mm in enumerate(scale):
            o.play('harp', mm + up, deer + q * 0.09, 0.5, 70 + q, H.pan(H.L - q * 120), 0.35)
        o.hit('triangle', BAR[VS[v] + 15] + 0.02, 70, gain=0.12, pan=porch)
    # the crown of the first verse: a soft bell
    M.add('bells', bells.play(79, 80), bt(0, 7), 0.35, porch)
    # into the sixth verse
    o.hit('cymbal swell', BAR[LIFT] - 0.5, 92, gain=0.26)
    o.hit('timpani roll', BAR[LIFT], 88, pitch=-3, gain=0.24)
    for k in range(4):
        o.hit('timpani', bt(5, 2 * k), 100, pitch=2, gain=0.26)
    o.hit('timpani', bt(5, 7), 110, pitch=2, gain=0.34)
    o.hit('crash', bt(5, 7) + 0.02, 90, gain=0.16, pan=porch)
    M.add('bells', bells.play(81, 96), bt(5, 7), 0.45, porch)
    o.hit('timpani roll', BAR[LAST] - 0.8, 96, pitch=2, gain=0.28)
    M.add('bells', bells.play(81, 100), BAR[LAST], 0.5, porch)
    M.add('bells', bells.play(76, 90), BAR[LAST] + 0.04, 0.35, -0.3)
    o.hit('crash', BAR[LAST] + 0.02, 84, gain=0.14, pan=porch)
