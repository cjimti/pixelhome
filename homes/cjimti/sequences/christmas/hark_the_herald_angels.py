"""Hark! The Herald Angels Sing: Mendelssohn's tune in three verses, herald fanfares from the porch and every "Glory" a gold burst.

A bed of red and green bulbs twinkles along the house. The herald's fanfare that opens the piece and every "Hark! the
herald angels sing" ring out from the centre of Porch Front, where a gold strike flashes on each note: in the first
verse red and green comets race out from the porch both ways along the roofline with glittering tails, in the second
red and green rings spread out from it, and in the third both at once, out over Side too. Every "Glory to the newborn
King" bursts gold over the house: a gold ring sweeps out from the porch to both ends throwing red, green and gold
embers, each following note bursts red or green on a different run, and on "King" the house dissolves into twinkling
red and green bulbs. The last "Glory" of each verse is bigger: two shells climb from the wing ends and burst over the
porch first.

"Peace on earth and mercy mild, God and sinners reconciled" lights the house a bulb a note, red and green by turns, each
coming on with a flash and a spray of glitter and staying to twinkle: from the wing ends inward in the first verse, up
the porch runs from the street in the second (the wings twinkling brighter), and from both ends of the house to the
door in the third, each with a ring. "Joyful, all ye nations rise" sends comets in from the outer end of Left and the
free end of Right on every note, red from one wing and green from the other, reaching further for higher notes and
striking where they stop; the second verse swaps the colours and the third bursts each one like a firework. "With
th'angelic host proclaim" fills the house with a host of red and green glitter, thicker every note (slow twinkling
swells in the second verse, both in the third), and "Christ is born in Bethlehem" hangs a gold star over the centre of
Porch Front that sends a red or green ring out on every note. A trumpet call lifts into the third verse, a step higher,
brighter, with Side joining in and red and green snow over the house; the last chord holds the star over the
twinkling house.

The music is our arrangement of the tune (hark_the_herald_angels.notes, transcribed to hark_the_herald_angels.musicxml
and timed into hark_the_herald_angels.score.json), with our own harmony: an organ under it all, the herald's trumpets
on every "Hark!", the tune on horns, then violins with flute, then trumpets with the whole orchestra, with timpani and a
tubular bell on every "Glory". render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, organ, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH11'
TITLE = 'Hark! The Herald Angels Sing'
KIND = 'show'
DESCRIPTION = ("Mendelssohn's tune in red, green and gold: herald fanfares ring out from the porch, and every "
               "\"Glory to the newborn King\" bursts gold over the house.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
FANFARE = 1
VERSES = [5, 25, 46]
LIFT = 45
STARTS = [('fanfare', FANFARE), ('v0', VERSES[0]), ('v1', VERSES[1]), ('lift', LIFT), ('v2', VERSES[2])]
# the lines of a verse, by bar
GROUPS = [(0, 'hark'), (2, 'glory'), (4, 'peace'), (8, 'joy'), (12, 'host'), (14, 'christ'), (16, 'hark'),
          (18, 'glory2')]

RED = hexc('#ff1428')
GREEN = hexc('#00c83c')
GOLD = hexc('#ffb020')
WHITE = hexc('#fff2dc')


def where(t):
    """(verse -1..2, bar within the verse 0..19); the fanfare is verse -1 at the refrain's bars, the lift bar 20."""
    name, p = sections(STARTS, bar_of(t))
    if name == 'fanfare':
        return -1, 16 + p
    if name == 'lift':
        return 1, 20
    return int(name[1]), p


def group_of(p):
    if p >= 20:
        return 'lift'
    return [g for b0, g in GROUPS if p >= b0][-1]


def events():
    """Every melody note as (start, length, line, verse, index in its line, notes in its line, midi)."""
    lines = {}
    for n in MEL:
        v, p = where(n[0] + 1e-4)
        g = group_of(p)
        if g == 'hark' and p >= 16:
            g = 'hark2'
        lines.setdefault((v, g), []).append(n)
    out = []
    for (v, g), notes in lines.items():
        for i, n in enumerate(notes):
            out.append((n[0], n[1], g, v, i, len(notes), n[2] - (2 if v == 2 else 0)))
    return sorted(out)


EVENTS = events()
LINES = {}
for _e in EVENTS:
    LINES.setdefault((_e[3], _e[2]), []).append(_e)


# Herald trumpets: every "Hark" is a ripple of red and green up the balls, every "Glory" a gold burst from the inside, and
# "Joyful, all ye nations" sets them spinning.
BALL_GLOW = [RED, GOLD]
BALLS = [(0, balls.ripple('Mel', [GOLD, RED, GREEN]), balls.shower('Mel', WHITE, 0.3))]
for _k, _v in enumerate(VERSES):
    _hark = [balls.ripple('Mel', [RED, GREEN]), balls.toll('Mel', [RED, GREEN], 0.6), balls.climb('Mel', [RED, GOLD, GREEN])][_k]
    BALLS += [(BAR[_v], _hark, balls.shower('Mel', GOLD, 0.25)),
              (BAR[_v + 2], balls.burst('Mel', [GOLD, RED, GREEN], 0.7), balls.stars([RED, GREEN], 0.45, 0.6), balls.shower('Mel', GOLD, 0.4)),
              (BAR[_v + 4], balls.gather([RED, GREEN], 0.85, 0.05, 1.0), balls.shower('Mel', WHITE, 0.25)),
              (BAR[_v + 8], balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8, 0.6), balls.glitter(GOLD, 0.06)),
              (BAR[_v + 12], balls.halves('Mel', RED, GREEN), balls.shower('Mel', WHITE, 0.3)),
              (BAR[_v + 16], _hark, balls.glitter(GOLD, 0.08)),
              (BAR[_v + 18], balls.burst('Mel', [GOLD, WHITE], 0.9), balls.glow([GOLD, RED], 0.6), balls.shower('Mel', GOLD, 0.6), balls.trio('together'))]
BALLS += [(BAR[LIFT], balls.rise([GREEN, RED, GOLD], WHITE), balls.glitter(WHITE, 0.12))]


def render(G, seed=11):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L, P = H.a['Left'], H.L, H.porch
    house = (j >= 0).astype(float)
    side = m['Side']
    from_porch = np.abs(d - P)
    left_side = d <= P                                      # the half of the house on the porch's left
    bk, bspot = H.bulbs(16.0, 9.0)                          # the bed's bulbs, red and green by turns
    red_b = bspot * (bk % 2 == 0)
    green_b = bspot * (bk % 2 == 1)
    btw = Twinkle(int(bk.max()) + 2, seed, rate=0.5)
    tw = Twinkle(G.N, seed + 1, rate=1.4)
    gl = Glitter(G.N, seed + 2, rate=11.0)
    fine = Glitter(G.N, seed + 3, rate=16.0)
    swell = Twinkle(G.N, seed + 4, rate=1.1)
    order = rank(G.N, seed + 5)
    star = np.exp(-(from_porch / 9.0) ** 2)
    centres = [H.mid('Left'), H.mid('Right'), H.mid('Porch Left'), H.mid('Porch Right'), P - 100, P + 100]
    starts = np.array([e[0] for e in EVENTS])

    # the big Glorias: two shells from the wing ends burst over the porch on "Glo-"
    shells = []
    for (v, g), notes in LINES.items():
        if g == 'glory2':
            t0 = notes[0][0]
            for s in (a0, L):
                shells.append(Firework(t0 - 0.7, s, P, rise=0.7, reach=1050, speed=900 + 100 * v, life=2.0))
    # when each line ends (the next line's first note)
    line_end = {}
    keys = sorted(LINES, key=lambda k: LINES[k][0][0])
    for a, b in zip(keys, keys[1:] + [None]):
        line_end[a] = LINES[b][0][0] if b else END

    for f in range(F):
        t = t_all[f]
        v, p = where(t)
        vv = max(v, 0)
        bright = 1.15 if v == 2 else 1.0
        reach = house + (side if v == 2 else 0)
        R = np.zeros(G.N)
        Gr = np.zeros(G.N)
        Au = np.zeros(G.N)
        W = np.zeros(G.N)
        spark_r = np.zeros(G.N)                             # glitter densities, by colour
        spark_g = np.zeros(G.N)
        spark_au = np.zeros(G.N)
        # the bed of bulbs
        bed = 0.13 + 0.2 * btw(t, 0.45)[bk]
        R += bed * red_b
        Gr += bed * green_b
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        for e in EVENTS[max(0, k - 24):k + 1]:
            t0, dd, g, ev, i, cnt, mm = e
            a = t - t0
            if a < 0:
                continue
            red_first = i % 2 == 0
            if g in ('hark', 'hark2') and a < 2.2:
                strike = np.exp(-a / 0.15)
                Au += 0.9 * strike * np.exp(-(from_porch / 22.0) ** 2) * bright
                spark_au += 0.6 * strike * np.exp(-(from_porch / 60.0) ** 2)
                big = g == 'hark2' or ev == 2
                fade = np.exp(-a / (1.7 if big else 1.4))
                lim = house + (side if ev == 2 else 0)
                if ev in (-1, 0, 2) or g == 'hark2':        # comets out both ways from the porch
                    r = (560 if big else 480) * a
                    for way, col_red in ((-1, red_first), (1, not red_first)):
                        core, tail = comet(d, P + way * r, 140.0, way, 8.0)
                        lvl = (core + 0.55 * tail * (0.3 + 0.7 * fine(t, 0.6, 1.5))) * fade * lim
                        if col_red:
                            R += lvl * bright
                            spark_r += 0.3 * tail * fade * lim
                        else:
                            Gr += lvl * bright
                            spark_g += 0.3 * tail * fade * lim
                if ev in (1, 2) or g == 'hark2':            # rings out from the porch
                    r = 420 * a
                    rg = ring(d, P, r, 14.0) * np.exp(-a / 1.2) * lim
                    inside = (from_porch < r) * np.exp(-a / 0.6) * lim
                    if red_first:
                        R += 0.9 * rg * bright
                        spark_r += 0.25 * inside
                    else:
                        Gr += 0.9 * rg * bright
                        spark_g += 0.25 * inside
            elif g in ('glory', 'glory2'):
                big = g == 'glory2'
                if i == 0 and a < 3.0:                      # Glo-: a gold ring out over the whole house
                    r = (900 if big else 700) * a
                    fade = np.exp(-a / (1.0 if big else 0.8))
                    Au += (1.1 * ring(d, P, r, 16.0) * fade + 1.2 * np.exp(-a / 0.12) * np.exp(-(from_porch / 40) ** 2)) \
                        * (house + side) * bright
                    inside = (from_porch < r) * np.exp(-a / (0.9 if big else 0.6)) * (house + side)
                    spark_au += 0.35 * inside
                    spark_r += 0.3 * inside
                    spark_g += 0.3 * inside
                elif 0 < i < cnt - 1 and a < 1.2:           # each note bursts red or green on another run
                    c = centres[(i - 1 + 2 * max(ev, 0)) % len(centres)]
                    r = min(130.0, 420 * a)
                    lvl = (ring(d, c, r, 9.0) * np.exp(-a / 0.5) + np.exp(-((d - c) / 14.0) ** 2) * np.exp(-a / 0.1)) \
                        * bright
                    sp = (np.abs(d - c) < r) * np.exp(-a / 0.4)
                    if (i + max(ev, 0)) % 2:
                        R += lvl
                        spark_r += 0.5 * sp
                    else:
                        Gr += lvl
                        spark_g += 0.5 * sp
                if i == cnt - 1:                            # King: the house fills with twinkling bulbs
                    t_end = line_end[(ev, g)]
                    last = t_end >= END - 1e-3
                    off = 1 - smoothstep(t_end - t0 + 0.2, t_end - t0 + 1.2, a)
                    if last:
                        off = 1 - smoothstep(END - t0 + 0.5, D - t0, a)
                    bulbs = bspot > 0.3
                    if not big:                             # bulbs light outward from the porch behind a gold edge
                        front = 1150 * smoothstep(0, 0.9, a)
                        fill = smoothstep(front + 10, front - 60, from_porch) * off
                        Au += 0.8 * np.exp(-((from_porch - front) / 25.0) ** 2) * (a < 1.0) * (house + side) * off
                        flip = False
                    else:                                   # a dissolve, the bulbs swapping red and green each beat
                        fill = dissolve(order, smoothstep(0, 0.5, a) * off, 0.12)
                        flip = (not last) and int(a / 0.6) % 2 == 1
                    fill = fill * (house + side) * (0.45 + 0.55 * (tw if ev != 1 else swell)(t, 0.7)) * 0.75 * bright
                    R += fill * ((bk % 2 == 0) != flip) * bulbs
                    Gr += fill * ((bk % 2 == 1) != flip) * bulbs
                    spark_au += (0.12 if ev == 2 or last else 0.05) * fill
                    if last:
                        Au += (0.6 + 0.3 * tw(t, 0.8)) * star * off
            elif g == 'peace':                              # a bulb a note, staying to twinkle
                t_end = line_end[(ev, g)]
                if t > t_end + 1.0:
                    continue
                stay = 1 - smoothstep(t_end - t0, t_end - t0 + 1.0, a)
                q = (i + 0.5) / cnt
                if ev == 0:                                 # from the wing ends inward
                    spots = [(a0 + q * (H.b['Left'] - a0), i % 2 == 0), (L - q * (L - H.a['Right']), i % 2 == 1)]
                elif ev == 1:                               # up the porch runs from the street
                    spots = [(H.a['Porch Left'] + q * (H.b['Porch Left'] - H.a['Porch Left']), i % 2 == 0),
                             (H.b['Porch Right'] - q * (H.b['Porch Right'] - H.a['Porch Right']), i % 2 == 1)]
                else:                                       # from both ends of the house to the door
                    spots = [(a0 + q * (P - a0), i % 2 == 0), (L - q * (L - P), i % 2 == 1)]
                for c, is_red in spots:
                    near = np.abs(d - c)
                    bulb = np.exp(-(near / 7.0) ** 2)
                    lvl = (0.6 + 0.5 * np.exp(-a / 0.5)) * (0.65 + 0.35 * tw(t, 0.9)) * bulb * stay * bright
                    sp = np.exp(-(near / 30.0) ** 2) * np.exp(-a / 0.5)
                    if ev == 2 and a < 1.0:
                        lvl = lvl + 0.7 * ring(d, c, 160 * a, 7.0) * np.exp(-a / 0.4)
                    if is_red:
                        R += lvl
                        spark_r += 0.7 * sp
                    else:
                        Gr += lvl
                        spark_g += 0.7 * sp
            elif g == 'joy' and a < 1.4:                    # comets in from the wing ends, further for higher notes
                target = 0.25 + 0.7 * np.clip((mm - 65) / 7.0, 0, 1)
                hd = target * (1 - (1 - min(a / 0.35, 1)) ** 2)
                core, tail = comet(j, hd, 0.25, 1, 0.012)
                fade = np.exp(-max(a - 0.35, 0) / 0.4)
                lvl = (core + 0.5 * tail * (0.3 + 0.7 * fine(t, 0.6, 1.5))) * fade * house * bright
                hit = np.exp(-((j - target) / 0.03) ** 2) * house * np.exp(-max(a - 0.33, 0) / 0.3) * (a > 0.3)
                left_red = (ev == 0) or (ev == 2 and i % 2 == 0)
                lr = np.where(left_side, 1.0, 0.0)
                rr = 1 - lr
                Rl = lr if left_red else rr
                Gl = 1 - Rl
                R += lvl * Rl + 0.8 * hit * Rl
                Gr += lvl * Gl + 0.8 * hit * Gl
                spark_r += 0.8 * hit * Rl
                spark_g += 0.8 * hit * Gl
                if ev == 2 and a > 0.35:                    # the third verse bursts each like a firework
                    b = a - 0.35
                    pos = np.where(left_side, a0 + target * (P - a0), L - target * (L - P))
                    rg = np.exp(-((np.abs(d - pos) - 200 * b) / 7.0) ** 2) * np.exp(-b / 0.35) * house
                    R += rg * Rl
                    Gr += rg * Gl
            elif g == 'host' and a < 0.9:                  # an angel: a burst of glitter on a run each note
                c = centres[(i + 3 * max(ev, 0)) % len(centres)]
                burst = np.exp(-(np.abs(d - c) / 45.0) ** 2) * np.exp(-a / 0.3)
                flash = 0.6 * burst * np.exp(-a / 0.1)
                if i % 2 == 0:
                    spark_r += 0.9 * burst
                    R += flash
                else:
                    spark_g += 0.9 * burst
                    Gr += flash
            elif g == 'christ':                             # a gold star over the porch, a ring out each note
                t_end = line_end[(ev, g)]
                if i == 0 and t < t_end + 0.6:
                    s = smoothstep(0, 0.4, a) * (1 - smoothstep(t_end - t0, t_end - t0 + 0.6, a))
                    Au += (0.6 + 0.25 * tw(t, 0.8)) * star * s * bright
                    W += 0.25 * star * s
                    spark_au += 0.25 * np.exp(-(from_porch / 40.0) ** 2) * s
                if a < 1.6:
                    rg = ring(d, P, 560 * a, 12.0) * np.exp(-a / 1.0) * reach * bright
                    Au += 0.5 * np.exp(-a / 0.15) * star
                    if i % 2 == 0:
                        R += rg
                    else:
                        Gr += rg
            elif g == 'lift' and a < 1.5:                   # the trumpet call: rings out, glitter rising
                rg = ring(d, P, 500 * a, 10.0) * np.exp(-a / 0.6) * (house + side)
                if i % 2 == 0:
                    R += rg
                else:
                    Gr += rg
                Au += 0.8 * np.exp(-a / 0.15) * np.exp(-(from_porch / 22.0) ** 2)
        # the angelic host: thicker with every note of its line, going as the next line starts
        if k >= 0 and EVENTS[k][2] in ('host', 'christ'):
            e = EVENTS[k]
            notes = LINES[(e[3], 'host')] if (e[3], 'host') in LINES else []
            done = sum(1 for x in notes if x[0] <= t)
            t_end = line_end.get((e[3], 'host'), 0)
            if done:
                fade = 1 - smoothstep(t_end, t_end + 0.8, t)
                dens = (0.05 + 0.035 * done) * fade
                if e[3] != 1:
                    spark_r += 0.5 * dens * reach
                    spark_g += 0.5 * dens * reach
                if e[3] >= 1:
                    sw = swell(t, min(dens * 1.4, 0.45)) * reach * 0.7 * fade * bright
                    R += sw * (bk % 2 == 0)
                    Gr += sw * (bk % 2 == 1)
        # while the second verse's bulbs climb the porch runs, the wings twinkle brighter
        if k >= 0 and EVENTS[k][2] == 'peace' and EVENTS[k][3] == 1:
            wings = (m['Left'] + m['Right']) * (0.15 + 0.4 * btw(t + 5.0, 0.6)[bk])
            R += wings * red_b
            Gr += wings * green_b
        if p == 20:
            u = (t - BAR[LIFT]) / (BAR[LIFT + 1] - BAR[LIFT])
            spark_r += 0.25 * np.clip(u, 0, 1) * (house + side)
            spark_g += 0.25 * np.clip(u, 0, 1) * (house + side)
        for sh in shells:
            shell, rg, embers = sh(d, t)
            W += 0.8 * shell
            Au += 1.2 * rg * bright
            spark_r += 0.5 * embers
            spark_g += 0.5 * embers
        if v == 2:                                          # the last verse: red and green snow over the house
            spark_r += 0.03 * reach
            spark_g += 0.03 * reach
        # glitter: one flash per pixel, coloured by which density wins there
        dens = spark_r + spark_g + spark_au
        flash = gl(t, np.clip(dens, 0, 0.8))
        pick = gl.pick(t, 1000) / 1000.0 * np.maximum(dens, 1e-9)
        is_r = pick < spark_r
        is_g = ~is_r & (pick < spark_r + spark_g)
        is_au = ~is_r & ~is_g
        R = R + 0.95 * flash * is_r
        Gr = Gr + 0.95 * flash * is_g
        Au = Au + 0.8 * flash * is_au * (dens > 0)
        # red and green never share a pixel: the stronger takes it
        R, Gr, Au = 1.35 * R, 1.35 * Gr, 1.2 * Au                  # bold: everything up for the street
        win = R >= Gr
        fr = np.where(win[:, None], light(RED, R), light(GREEN, Gr)) + light(GOLD, Au) + light(WHITE, W)
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """An organ under everything (pedal on the bass), cellos and basses doubling the bass. The fanfare is trumpets and
    horns over the organ; the herald's trumpets call every "Hark!" from the porch. The tune is on horns in the first
    verse, violins with a flute above in the second and trumpets with violins in the third; our harmony on violas, then
    horns and trombones. A timpani stroke and a tubular bell on every "Glory", a roll and a crash under the big ones.
    Short notes are played from the recorded staccato; longer ones held for their length."""
    H = House(G)
    o = Orchestra(M, level=2.2, produced=True)
    man, ped = organ(M, level=2.0 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    line = {e[0]: e for e in EVENTS}
    for t, dd, m, v, h, _ in MEL:
        e = line.get(t)
        g, vv = (e[2], e[3]) if e else ('lift', 1)
        if vv == -1 or g == 'lift':
            blow('trumpets', m, t, dd, v + 10, porch, 0.55)
            continue
        if g in ('hark', 'hark2') and vv < 2:               # the herald's trumpets from the porch
            blow('trumpets', m, t, dd, v - 2, porch, 0.3)
        if vv == 0:
            blow('horns', m, t, dd, v + 4, -0.2, 0.6)
        elif vv == 1:
            blow('violins', m, t, dd, v, 0.2, 0.5)
            blow('flutes', m + 12, t, dd, v - 18, -0.3, 0.2)
        else:
            blow('trumpets', m, t, dd, v + 6, porch, 0.45)
            blow('violins', m, t, dd, v - 2, 0.2, 0.42)
    for t, dd, m, v, h, _ in HAR:
        vv = where(t + 1e-4)[0]
        if vv == -1:
            blow('horns', m, t, dd, v + 2, -0.3, 0.5)
        elif vv < 2:
            blow('violas', m, t, dd, v - 6, -0.15, 0.4)
        else:
            blow('horns', m, t, dd, v, -0.3, 0.45)
    for t, dd, m, v, h, _ in BASS:
        vv = where(t + 1e-4)[0]
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.95, v - 10, -0.2, 0.35)
        o.play('basses', m, t, dd * 0.95, v - 10, 0.2, 0.3)
        if vv in (-1, 2):
            o.play('trombones', m + 12 if m < 45 else m, t, dd * 0.92, v - 8, 0.1, 0.3)
        M.add('pedal', ped.play(m, v - 8, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in CHD:
        M.add('organ', man.play(m, v - 14, dd), t - 0.02, 1.0, 0.0)
    for (vv, g), notes in LINES.items():
        if g in ('glory', 'glory2'):
            t0 = notes[0][0]
            o.hit('timpani', t0, 108, pitch=0, gain=0.32)
            M.add('bells', bells.play(65 + (2 if vv == 2 else 0) + 12 * 0, 100), t0, 0.5, porch)
            if g == 'glory2':
                o.hit('timpani roll', t0 - 0.7, 92, pitch=0, gain=0.25)
                o.hit('crash', t0, 104, gain=0.3)
    o.hit('timpani roll', 0.0, 90, pitch=-2, gain=0.22)
    o.hit('cymbal swell', BAR[LIFT] - 0.6, 100, gain=0.28)
    o.hit('crash', BAR[VERSES[2]], 100, gain=0.3)
