"""God Rest Ye Merry, Gentlemen: the minor carol in four driving verses, stamping chases along the runs and "comfort and joy" bursting over the house.

A bed of red and green bulbs twinkles along the house and kicks on every beat. The band stamps in from the free end of
Right, a strike a beat stepping along the run, red and green by turns, Left joining from its outer end. "God rest ye
merry, gentlemen, let nothing you dismay" stamps red along Left from its outer end and on up Porch Left, a note a step:
each lands with a flash and a spray of glitter and leaves a footprint glowing behind it. "Remember Christ our Saviour"
answers in green from the free end of Right up Porch Right. Each verse stamps its own way: footprints in the first,
comets dashing from step to step in the second, rings bursting out from every landing in the third, and in the fourth
both wings at once, mirrored. "To save us all from Satan's power" is a theatre chase round the house, a step a note, the
steps red and green by turns, with a bright train running through it and the high notes striking the centre of Porch
Front; the train runs one way, then the other, then in from both ends at once.

The refrain spreads the news: on every note of "O tidings" a comet runs out from the porch to the wing ends (rings in
the second and fourth verses), and its "joy" bursts red and green shells over both wings. "Comfort and joy" stamps across
Porch Front and bursts from its centre, and the last "comfort and joy" sends two shells from the wing ends to burst
over the porch, the house dissolving into twinkling red and green bulbs that swap colours on the beat. The fourth verse,
a step higher, is the brightest, with Side joining in and red and green snow over the house, and ends on a major chord
held over the whole house.

The music is our arrangement of the tune (god_rest_ye_merry.notes, transcribed to god_rest_ye_merry.musicxml and timed
into god_rest_ye_merry.score.json), with our own harmony: cellos and basses driving quavers under strings chopping the
chords, the tune on horns, then violins with oboe, then clarinets and flute, then trumpets with the whole orchestra,
timpani on the stamps and a crash on every "joy". render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH13'
TITLE = 'God Rest Ye Merry, Gentlemen'
KIND = 'show'
DESCRIPTION = ("The minor carol in four driving verses of red and green: stamping chases along the runs, and every "
               "\"tidings of comfort and joy\" bursting over the house.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
INTRO = 1
VERSES = [5, 24, 43, 63]
LIFT = 62
STARTS = [('intro', INTRO), ('v0', 5), ('v1', 24), ('v2', 43), ('lift', LIFT), ('v3', 63)]
# the lines of a verse by where they start (bars into the verse, with the beat as a fraction; upbeats belong ahead)
LINES = [(-0.25, 'rest'), (3.75, 'remember'), (7.75, 'save'), (11.5, 'tidings'), (14.5, 'comfort'),
         (15.5, 'tidings2')]

RED = hexc('#ff1428')
GREEN = hexc('#00c83c')
GOLD = hexc('#ffb020')
WHITE = hexc('#fff2dc')


def place(t):
    """(verse -1..3, position in the verse in bars from 0); an upbeat counts as the start of the next verse."""
    b = bar_of(t)
    name, p = sections(STARTS, b)
    nxt = BAR.get(b + 1, END)
    x = p + (t - BAR[b]) / max(nxt - BAR[b], 1e-6)
    if name == 'intro':
        return (0, x - 4) if x >= 3.75 - 1e-3 else (-1, x)
    if name == 'lift':
        return (3, x - 1) if x >= 0.75 - 1e-3 else (2, 19 + x)
    v = int(name[1])
    if x >= 18.75 - 1e-3 and v < 3:
        return v + 1, x - 19
    return v, x


def line_of(x):
    return [g for x0, g in LINES if x >= x0 - 1e-3][-1]


def events():
    """Every melody note as (start, length, line, verse, index in its line, notes in its line, midi)."""
    lines = {}
    for n in MEL:
        v, x = place(n[0] + 1e-4)
        lines.setdefault((v, line_of(x)), []).append(n)
    out = []
    for (v, g), notes in lines.items():
        for i, n in enumerate(notes):
            out.append((n[0], n[1], g, v, i, len(notes), n[2] - (2 if v == 3 else 0)))
    return sorted(out)


EVENTS = events()
BYLINE = {}
for _e in EVENTS:
    BYLINE.setdefault((_e[3], _e[2]), []).append(_e)


def beats():
    """Every beat of the piece."""
    out = []
    ks = sorted(BAR)
    for a, b in zip(ks, ks[1:]):
        out += list(np.linspace(BAR[a], BAR[b], 5)[:4])
    return np.array(out)


BEATS = beats()


# The band stamps: the balls' two halves change places red and green on the beat, the theatre chase runs round them, and
# "comfort and joy" bursts.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.halves(balls.beats(BAR, 1, 4), RED, GREEN, 0.85), balls.glitter(WHITE, 0.05))]
for _k, _v in enumerate(VERSES):
    _stamp = [balls.toll('Mel', [RED], 0.45, turn=True), balls.orbit([RED], src='Mel', n=2), balls.ripple('Mel', [RED, GOLD]), balls.rows('Mel', [RED, GREEN])][_k]
    _answer = [balls.toll('Mel', [GREEN], 0.45, turn=True), balls.orbit([GREEN], src='Mel', n=2, way=-1), balls.ripple('Mel', [GREEN, GOLD], up=False),
               balls.rows('Mel', [GREEN, RED], way=-1)][_k]
    BALLS += [(BAR[_v] - 0.48, _stamp, balls.stars([RED, GREEN], 0.35, 0.5), balls.shower('Mel', WHITE, 0.25)),
              (BAR[_v + 4] - 0.48, _answer, balls.stars([RED, GREEN], 0.35, 0.5), balls.shower('Mel', WHITE, 0.25)),
              (BAR[_v + 8] - 0.48, balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8, 0.6 * (-1) ** _k, way=(-1) ** _k), balls.glitter(WHITE, 0.05)),
              (BAR[_v + 11] + 0.95, balls.ripple('Mel', [GOLD, RED, GREEN]), balls.shower('Mel', GOLD, 0.3)),
              (BAR[_v + 14] + 0.95, balls.burst('Mel', [RED, GREEN, GOLD], 0.6), balls.stars([RED, GREEN], 0.45, 0.6), balls.shower('Mel', WHITE, 0.55))]
BALLS += [(BAR[LIFT], balls.rise([RED, GOLD, GREEN], WHITE), balls.glitter(WHITE, 0.12))]


def render(G, seed=13):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L, P = H.a['Left'], H.L, H.porch
    house = (j >= 0).astype(float)
    side = m['Side']
    from_porch = np.abs(d - P)
    left_side = (d <= P).astype(float)
    pf = m['Porch Front']
    bk, bspot = H.bulbs(16.0, 9.0)
    bulbs = bspot > 0.3
    red_b, green_b = bspot * (bk % 2 == 0), bspot * (bk % 2 == 1)
    btw = Twinkle(int(bk.max()) + 2, seed, rate=0.6)
    tw = Twinkle(G.N, seed + 1, rate=1.6)
    gl = Glitter(G.N, seed + 2, rate=12.0)
    fine = Glitter(G.N, seed + 3, rate=16.0)
    order = rank(G.N, seed + 4)
    # where a stamp lands: a path distance for the left run (Left from its outer end, then up Porch Left) and the
    # right run (Right from its free end, then up Porch Right)
    lrun = (a0, H.b['Porch Left'])
    rrun = (L, H.a['Porch Right'])

    def at(run, q):
        return run[0] + q * (run[1] - run[0])

    shells = []
    for (v, g), notes in BYLINE.items():
        last = notes[-1]
        if g == 'tidings':                                  # joy: shells over both wings
            for s, to in ((a0, H.mid('Left')), (L, H.mid('Right'))):
                shells.append((Firework(last[0] - 0.45, s, to, rise=0.45, reach=260, speed=620, life=1.6),
                               s == a0, 0.9))
        elif g == 'comfort':                                # joy: from the porch corners to its centre
            for s in (H.a['Porch Front'], H.b['Porch Front']):
                shells.append((Firework(last[0] - 0.35, s, P, rise=0.35, reach=380, speed=700, life=1.6),
                               (s < P) == (v % 2 == 0), 0.9))
        elif g == 'tidings2':                               # the last joy: from the wing ends over the porch
            for s in (a0, L):
                shells.append((Firework(last[0] - 0.6, s, P, rise=0.6, reach=1100, speed=900, life=2.2),
                               s == a0, 1.2))
    # the house dissolving into bulbs on each verse's last "joy", until the next verse's first line
    holds = []
    for (v, g), notes in BYLINE.items():
        if g == 'tidings2':
            t0 = notes[-1][0]
            nxt = [BYLINE[(v + 1, 'rest')][1][0]] if (v + 1, 'rest') in BYLINE else [END + 0.5]
            holds.append((t0, nxt[0], v))
    stamps = np.array([e[0] for e in EVENTS])
    line_end = {}                                           # when each line ends: the next line's first note
    order_lines = sorted(BYLINE, key=lambda q: BYLINE[q][0][0])
    for q0, q1 in zip(order_lines, order_lines[1:] + [None]):
        line_end[q0] = BYLINE[q1][0][0] if q1 else END
    lmask = m['Left'] + m['Porch Left']
    rmask = m['Right'] + m['Porch Right']
    for f in range(F):
        t = t_all[f]
        v, x = place(t)
        bright = 1.15 if v == 3 else 1.0
        reach = house + (side if v == 3 else 0)
        R = np.zeros(G.N)
        Gr = np.zeros(G.N)
        Au = np.zeros(G.N)
        W = np.zeros(G.N)
        sr = np.zeros(G.N)                                  # glitter densities by colour
        sg = np.zeros(G.N)
        sa = np.zeros(G.N)
        # the bed: twinkling bulbs that kick on every beat
        kb = int(np.searchsorted(BEATS, t + 1e-6, side='right')) - 1
        kick = np.exp(-(t - BEATS[kb]) / 0.12) if 0 <= kb and t < END else 0.0
        bed = (0.12 + 0.2 * btw(t, 0.45)[bk]) * (1 + 0.8 * kick)
        R += bed * red_b
        Gr += bed * green_b

        def put(lvl, red, spark=None):
            nonlocal R, Gr, sr, sg
            if red:
                R = R + lvl
                if spark is not None:
                    sr = sr + spark
            else:
                Gr = Gr + lvl
                if spark is not None:
                    sg = sg + spark

        # the intro: the band stamps in from the free end of Right, Left joining from its outer end
        if v == -1 and t < BAR[VERSES[0]]:
            for kk in range(max(0, kb - 6), kb + 1):
                a = t - BEATS[kk]
                q = kk / 16.0
                for run, is_r in ((rrun, kk % 2 == 0), (lrun, kk % 2 == 1)):
                    if run is lrun and kk < 8:
                        continue
                    c = at(run, 0.55 * q)
                    near = np.abs(d - c)
                    lvl = (0.25 + 0.85 * np.exp(-a / 0.15)) * np.exp(-(near / 9.0) ** 2) * np.exp(-a / 1.2)
                    put(lvl, is_r, 0.8 * np.exp(-(near / 35.0) ** 2) * np.exp(-a / 0.35))
        k = int(np.searchsorted(stamps, t + 1e-6, side='right')) - 1
        for e in EVENTS[max(0, k - 20):k + 1]:
            t0, dd, g, ev, i, cnt, mm = e
            a = t - t0
            if a < 0:
                continue
            notes = BYLINE[(ev, g)]
            if g in ('rest', 'remember') and t < line_end[(ev, g)] + 0.6:     # stamps along the runs, a step a note
                stay = 1 - smoothstep(line_end[(ev, g)], line_end[(ev, g)] + 0.6, t)
                q = 0.62 * (i + 1) / cnt
                red = g == 'rest'
                pairs = [(lrun if red else rrun, red)]
                if ev == 3:                                 # the last verse: both wings at once, mirrored
                    pairs = [(lrun, red), (rrun, not red)]
                for run, is_r in pairs:
                    c = at(run, q)
                    near = np.abs(d - c)
                    hot = np.exp(-a / 0.12)
                    foot = np.exp(-(near / 8.0) ** 2) * (0.55 + 0.7 * hot) * (0.6 + 0.4 * tw(t, 0.9)) * stay
                    W += 0.35 * hot * np.exp(-(near / 5.0) ** 2)
                    spray = np.exp(-(near / 35.0) ** 2) * np.exp(-a / 0.35)
                    if ev == 1 and i > 0 and a < 0.3:       # a comet dashing from the last step to this one
                        c0 = at(run, 0.62 * i / cnt)
                        u = min(a / 0.12, 1.0)
                        way = 1 if c > c0 else -1
                        core, tail = comet(d, c0 + u * (c - c0), abs(c - c0) + 20, way, 5.0)
                        put((core + 0.6 * tail * (0.3 + 0.7 * fine(t, 0.6, 1.5))) * np.exp(-a / 0.25) * bright, is_r,
                            0.4 * tail * np.exp(-a / 0.25))
                    if ev == 2 and a < 1.0:                 # a ring bursting out from each landing
                        foot = foot + 0.9 * ring(d, c, 220 * a, 7.0) * np.exp(-a / 0.35)
                    put(foot * bright, is_r, 0.8 * spray)
            elif g == 'save' and a < 1.5:                   # a theatre chase round the house, a step a note
                nxt = notes[i + 1][0] if i + 1 < cnt else t0 + dd
                if t < nxt + 0.15 or i == cnt - 1:
                    step = 9.0 * i
                    fade = np.exp(-max(t - nxt, 0) / 0.1) if i < cnt - 1 else np.exp(-a / 0.6)
                    u = (i + min(a / max(dd, 1e-3), 1.0)) / cnt     # the train's head, moving with the notes
                    if ev == 0:                             # a train round the house one way
                        pos = d - step
                        behind = (L - a0) * u + a0 - d
                        span = L - a0
                    elif ev == 1:                           # then the other
                        pos = d + step
                        behind = d - (L - (L - a0) * u)
                        span = L - a0
                    else:                                   # then in from both ends at once
                        pos = np.where(d <= P, d - a0, L - d) - step
                        behind = u - j
                        span = 1.0
                    train = np.where(behind >= 0, np.exp(-behind / (0.3 * span)), np.exp(behind / (0.01 * span)))
                    lit = ((pos % 36.0) < 11.0) * (0.45 + 0.35 * tw(t, 0.8) + 0.4 * np.exp(-a / 0.2))
                    red = (i % 2 == 0) != (ev == 1)
                    put(lit * reach * fade * bright * (0.2 + 0.8 * train), red,
                        0.4 * lit * reach * train * np.exp(-a / 0.2))
                    if mm >= 74:                            # the high notes strike the centre of Porch Front
                        hit = np.exp(-(from_porch / 30.0) ** 2) * np.exp(-a / 0.3)
                        Au += 0.9 * hit
                        sa += 0.6 * np.exp(-(from_porch / 80.0) ** 2) * np.exp(-a / 0.4)
            elif g in ('tidings', 'tidings2') and i < cnt - 1 and a < 1.6:
                red = i % 2 == 0
                if ev in (0, 2, 3):                         # comets out from the porch to the wing ends
                    hd = min(a / 0.7, 1.0)
                    core, tail = comet(j, 1 - hd, 0.35, -1, 0.02)
                    lvl = (core + 0.55 * tail * (0.3 + 0.7 * fine(t, 0.6, 1.5))) * house * np.exp(-a / 1.2)
                    put(lvl * bright, red, 0.35 * tail * house * np.exp(-a / 0.6))
                if ev in (1, 3):                            # rings out from the porch
                    rg = ring(d, P, 600 * a, 14.0) * np.exp(-a / 1.0) * reach
                    put(0.9 * rg * bright, not red, 0.3 * (from_porch < 600 * a) * reach * np.exp(-a / 0.5))
                Au += 0.6 * np.exp(-a / 0.12) * np.exp(-(from_porch / 18.0) ** 2)
            elif g == 'comfort' and i < cnt - 1 and a < 1.2:  # comfort: stamps across Porch Front
                c = H.a['Porch Front'] + (i + 1) / cnt * (H.b['Porch Front'] - H.a['Porch Front'])
                if ev % 2:
                    c = H.a['Porch Front'] + H.b['Porch Front'] - c
                near = np.abs(d - c)
                put((0.3 + 0.8 * np.exp(-a / 0.12)) * np.exp(-(near / 9.0) ** 2) * np.exp(-a / 1.1) * bright,
                    i % 2 == 1, 0.8 * np.exp(-(near / 30.0) ** 2) * np.exp(-a / 0.3))
                # the wings stay lit while the porch has the focus
                put(0.45 * (m['Left'] + m['Right']) * (0.4 + 0.6 * tw(t, 0.5)) * np.exp(-a / 0.8), i % 2 == 0)
        # while a run is stamped, the other wing twinkles in the other colour, and every downbeat glitters the run
        if k >= 0 and EVENTS[k][2] in ('rest', 'remember') and v != 3:
            e = EVENTS[k]
            red = e[2] == 'rest'
            other = rmask if red else lmask
            put(0.28 * other * tw(t + 3.1, 0.5) * bright, not red)
            bar0 = BAR[bar_of(t)]
            put(0.0, red, 0.35 * (lmask if red else rmask) * np.exp(-(t - bar0) / 0.25))
        for sh, red, size in shells:
            shell, rg, embers = sh(d, t)
            if not (shell.any() or rg.any() or embers.any()):
                continue
            W += 0.7 * shell
            put(1.1 * rg * size * bright, red, 0.6 * embers)
            Au += 0.35 * rg * (size > 1)
            sa += 0.15 * embers * (size > 1)
            a = t - sh.burst
            if 0 <= a < 0.15:
                Au += 1.0 * np.exp(-a / 0.05) * np.exp(-(np.abs(d - sh.at) / 25.0) ** 2)
        for t0, t1, hv in holds:                            # the house dissolves into bulbs that swap on the beat
            if t0 <= t <= t1 + 1.0:
                a = t - t0
                last = t1 >= END
                off = 1 - smoothstep(t1 - 0.1, t1 + 0.6, t) if not last else 1 - smoothstep(END + 0.3, D, t)
                fill = dissolve(order, smoothstep(0.3, 1.0, a) * off, 0.12) * (house + side) * bulbs
                flip = (not last) and kb % 2 == 1
                lvl = fill * (0.35 + 0.65 * tw(t, 0.7)) * 0.6 * bright * (1 + 0.5 * kick)
                R += lvl * ((bk % 2 == 0) != flip)
                Gr += lvl * ((bk % 2 == 1) != flip)
                if last:
                    sa += 0.1 * fill
                    Au += 0.5 * np.exp(-(from_porch / 9.0) ** 2) * off
        if v == 2 and x >= 19:                              # the lift: glitter rising over the whole house
            u = x - 19
            sr += 0.3 * u * (house + side)
            sg += 0.3 * u * (house + side)
        if v == 3:
            sr += 0.03 * reach
            sg += 0.03 * reach
        dens = sr + sg + sa
        flash = gl(t, np.clip(dens, 0, 0.8))
        pick = gl.pick(t, 1000) / 1000.0 * np.maximum(dens, 1e-9)
        is_r = pick < sr
        is_g = ~is_r & (pick < sr + sg)
        R = R + 0.95 * flash * is_r
        Gr = Gr + 0.95 * flash * is_g
        Au = Au + 0.8 * flash * (~is_r & ~is_g) * (dens > 0)
        R, Gr, Au = 1.35 * R, 1.35 * Gr, 1.2 * Au                  # bold: everything up for the street
        win = R >= Gr                                       # red and green never share a pixel
        fr = np.where(win[:, None], light(RED, R), light(GREEN, Gr)) + light(GOLD, Au) + light(WHITE, W)
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """Cellos and basses drive quavers from their recorded spiccato, violas chop the chords a beat, horns hold them
    from the second verse. The tune is on horns in the first verse, violins with an oboe in the second, clarinets with a
    flute in the third and trumpets with violins in the fourth; our harmony on violas, then bassoons, then horns and
    trombones. Timpani on the stamping intro and on every line's first stamp, a crash and a timpani stroke on every
    "joy", a roll, a crash and a tubular bell on the last. Short notes are played from the recorded staccato; longer
    ones held for their length."""
    H = House(G)
    o = Orchestra(M, level=2.0, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')
    lpan, rpan = H.pan_run('Left'), H.pan_run('Right')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    info = {e[0]: e for e in EVENTS}
    for t, dd, m, v, h, _ in MEL:
        e = info[t]
        g, vv = e[2], e[3]
        pan = lpan * 0.5 if g == 'rest' else (rpan * 0.5 if g == 'remember' else 0.0)
        if vv == 0:
            blow('horns', m, t, dd, v + 6, pan - 0.1, 0.62)
        elif vv == 1:
            blow('violins', m, t, dd, v + 2, pan + 0.15, 0.5)
            blow('oboes', m, t, dd, v - 12, -0.2, 0.25)
        elif vv == 2:
            blow('clarinets', m, t, dd, v + 4, pan - 0.1, 0.55)
            blow('flutes', m + 12, t, dd, v - 16, 0.3, 0.2)
        else:
            blow('trumpets', m, t, dd, v + 8, porch, 0.5)
            blow('violins', m, t, dd, v, 0.2, 0.4)
    for t, dd, m, v, h, _ in HAR:
        vv = place(t + 1e-4)[0]
        if vv == 1:
            blow('violas', m, t, dd, v - 4, -0.15, 0.42)
        elif vv == 2:
            blow('bassoons', m, t, dd, v - 2, 0.2, 0.45)
        else:
            blow('horns', m, t, dd, v, -0.3, 0.45)
            blow('trombones', m - 12, t, dd, v - 8, 0.1, 0.25)
    for t, dd, m, v, h, _ in BASS:
        vv = place(t + 1e-4)[0]
        if dd > 1.0:                                        # the last chord
            o.play('cellos', m + 12, t, dd, 96, -0.2, 0.4)
            o.play('basses', m, t, dd, 96, 0.2, 0.35)
            o.play('tuba', m, t, dd, 90, 0.0, 0.3)
            continue
        o.play('cellos', m + 12 if m < 43 else m, t, 0.1, v + 4 if vv == 3 else v - 2, -0.2, 0.42)
        o.play('basses', m, t, 0.1, v - 4, 0.2, 0.35)
    for t, dd, m, v, h, _ in CHD:
        vv = place(t + 1e-4)[0]
        if dd > 1.0:
            o.play('violas', m, t, dd, 90, -0.15, 0.3)
            o.play('horns', m, t, dd, 92, -0.3, 0.3)
            continue
        o.play('violas', m, t, 0.1, v - 6, -0.15, 0.22)
    # horns hold the chords under the second verse on (a chord a bar, from the first beat's chord)
    for t, dd, m, v, h, _ in CHD:
        vv, x = place(t + 1e-4)
        if vv >= 1 and dd < 1.0 and abs(x - round(x)) < 0.02 and vv != 2 and t < BAR[VERSES[3] + 18]:
            bl = BAR.get(bar_of(t) + 1, END) - t
            o.play('horns', m, t, bl * 0.97, v - 22, -0.3, 0.18)
    # the stamping intro: timpani on every beat, Left's joining louder
    for kk, t in enumerate(BEATS):
        if t >= BAR[VERSES[0]]:
            break
        o.hit('timpani', t, 96 if kk % 4 == 0 else 80, pitch=0 if kk % 2 == 0 else -5, gain=0.26,
              pan=rpan if kk < 8 else 0.0)
    for (vv, g), notes in BYLINE.items():
        if g in ('rest', 'remember'):
            o.hit('timpani', notes[0][0], 100, pitch=0, gain=0.24, pan=lpan * 0.5 if g == 'rest' else rpan * 0.5)
        if g in ('tidings', 'comfort'):
            o.hit('crash', notes[-1][0], 92 if g == 'comfort' else 100, gain=0.22)
            o.hit('timpani', notes[-1][0], 104, pitch=0, gain=0.28)
        if g == 'tidings2':
            o.hit('timpani roll', notes[-1][0] - 0.6, 94, pitch=0, gain=0.24)
            o.hit('crash', notes[-1][0], 106, gain=0.3)
            M.add('bells', bells.play(64 + (2 if vv == 3 else 0), 100), notes[-1][0], 0.45, porch)
    o.hit('cymbal swell', BAR[LIFT] - 0.4, 100, gain=0.28)
    o.hit('crash', BAR[VERSES[3]], 100, gain=0.28)
