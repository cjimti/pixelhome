"""O Little Town of Bethlehem: Redner's tune in four verses, a little town of warm amber windows lighting up along the house under a sky of slow stars, and "the everlasting light" rising from the porch.

The house is a deep indigo night with stars twinkling slowly between the windows and a few drifting by. In the first
verse the little town lights up window by window, a window (two warm panes either side of a dark bar) on every note,
from the two outer ends of the house in towards the porch, each lit with the flare of a match and then a candle's
flicker; the windows down Side come last. On "yet in thy dark streets shineth the everlasting Light" a warm white light
rises from the middle of Porch Front and spreads out along the porch, a little further with every note, and on "the
hopes and fears of all the years are met in thee tonight" every note sends a wave of light out from it through the
windows.

In the second verse a lamplighter's flame goes from window to window, out from the porch one way and then the other,
and on "O morning stars, together proclaim the holy birth" stars burst in pairs over the town on every note while
shooting stars cross the wings on the long ones. The third ("How silently, how silently") is hushed: the windows dim,
soft glitter drifts over the house and pale light breathes out of the porch on every note, until on "the dear Christ
enters in" a light comes in from the free end of Right, along Right and up Porch Right to the porch. The fourth, a step
higher, is the radiant one: every window full and gold, the everlasting light rising out of the porch through the whole
house at every line, a ring on every note, and on "our Lord Emmanuel" a glittering gold glow over the house that
settles back to the windows and the light on the porch, the last thing to fade.

The music is our arrangement of Redner's tune (o_little_town.notes, transcribed to o_little_town.musicxml and timed
into o_little_town.score.json), with our own harmony: a harp breaking the chords under clarinet in the first verse,
violins over a soft organ with horns in the second, flute over harp and hushed strings in the third, trumpets, violins,
trombones and the organ in the fourth; harp and a suspended cymbal under the rising light, a triangle for the morning
stars and a tubular bell at the top of every line in the last verse. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, organ, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH19'
TITLE = 'O Little Town of Bethlehem'
KIND = 'show'
DESCRIPTION = ("Redner's tune in four verses: a little town of warm amber windows lights up one by one along the house "
               "under slow stars, and the everlasting light rises from the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [2, 18, 34, 51]                         # each verse's first bar (its upbeat is the last beat before it)
LIFT = 50
STARTS = [('v0', 1), ('v1', 18), ('v2', 34), ('lift', LIFT), ('v3', 51)]

SKY = hexc('#0c1660')
STARW = hexc('#dde6ff')
AMBER = hexc('#ff9226')
PANE = hexc('#ffbe5c')
LIGHT = hexc('#fff0cc')
GOLD = hexc('#ffc23a')
PALE = hexc('#ffe2a0')


def where(t):
    """(verse 0..3, bar within the verse 0..15, beat in the bar); the upbeat on the last beat before a verse belongs to
    it (bar -1), and the lift bar is the fourth verse's bar -1."""
    b = bar_of(t)
    name, p = sections(STARTS, b)
    if name == 'lift':
        return 3, -1
    v = int(name[1])
    p = b - VERSES[v]
    if p == 15 and v < 2 and t >= BAR[b] + 0.75 * (BAR[b + 1] - BAR[b]) - 1e-3:
        return v + 1, -1                              # the next verse's upbeat
    return v, p


def lines(v):
    """The first note of each of a verse's four lines (bars 0, 4, 8, 12, from their upbeats)."""
    out = []
    for q in range(4):
        b = VERSES[v] + 4 * q
        out.append(max(n[0] for n in MEL if n[0] < BAR[b] - 1e-3))
    return out


# The balls are three more houses of the little town: amber windows coming on a cup at a time, a lamplighter's flame passing,
# and the everlasting light growing inside them.
BALL_GLOW = [AMBER, PANE]
BALLS = [(0, balls.gather([AMBER, PANE], 0.85, 0.0, 0.9, BAR[VERSES[0] + 8] - 0.7), balls.stars([STARW], 0.08, 0.5, 0.4)),
         (BAR[VERSES[0] + 8], balls.ember([LIGHT], 1.0, 'Mel', cups=0.55), balls.gather([AMBER, PANE], 0.65, 0.9)),
         (BAR[VERSES[0] + 12], balls.ripple('Mel', [LIGHT, PANE]), balls.gather([AMBER, PANE], 0.65, 0.9)),
         (BAR[VERSES[1]], balls.orbit([GOLD], src='Mel', tilt=0.5), balls.gather([AMBER, PANE], 0.65, 0.8, 1.0)),
         (BAR[VERSES[1] + 8], balls.burst('Mel', [STARW, GOLD], 0.7, turn=True), balls.stars([STARW, GOLD], 0.4, 0.8), balls.shower('Mel', STARW, 0.35)),
         (BAR[VERSES[2]], balls.candle([AMBER, PALE], 0.55, 'Mel'), balls.stars([STARW], 0.14, 0.55, 0.35)),
         (BAR[VERSES[2] + 12], balls.ember([LIGHT], 1.0, 'Mel', cups=0.6), balls.glow([AMBER], 0.45)),
         (BAR[LIFT], balls.rise([AMBER, GOLD, LIGHT], LIGHT), balls.glitter(STARW, 0.08)),
         (BAR[VERSES[3]], balls.climb('Mel', [AMBER, GOLD, LIGHT], fill=0.55), balls.shower('Mel', LIGHT, 0.2)),
         (BAR[VERSES[3] + 8], balls.ripple('Mel', [LIGHT, GOLD]), balls.gather([AMBER, PANE, GOLD], 0.8, 1.0), balls.glitter(STARW, 0.08)),
         (BAR[66], balls.gather([AMBER, PANE], 0.75, 1.0, 0.3), balls.stars([STARW], 0.15, 0.6))]


def render(G, seed=19):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    N = G.N
    whole = sum(m[r] for r in m)
    porch, L = H.porch, H.L
    s = d - porch
    fp = np.abs(s)
    side = m['Side'] > 0
    # the windows: two panes either side of a dark bar every 48 units, none in the middle of Porch Front, where the
    # everlasting light rises
    spacing, centres = 52.0, []
    for r in ('Side', 'Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right'):
        a, b = H.a[r], H.b[r]
        k = max(1, int((b - a) // spacing))
        for i in range(k):
            c = a + (i + 0.5) * (b - a) / k
            if abs(c - porch) > 30:
                centres.append(c)
    centres = np.array(centres)
    near = np.argmin(np.abs(d[:, None] - centres[None, :]), axis=1)
    off = d - centres[near]
    pane = np.exp(-((np.abs(off) - 6.0) / 3.2) ** 2) * (np.abs(off) < 14)
    win = np.where(pane > 0.05, near, -1)
    in_win = (win >= 0).astype(float)
    sky_px = (pane < 0.05) & (np.arange(N) % 2 == 0)
    # the order they light: the outer ends of the house first, in towards the porch, then Side from its front corner
    jc = np.interp(centres, np.sort(d), j[np.argsort(d)])
    on_side = centres < H.a['Left']
    key = np.where(on_side, 2 + (H.a['Left'] - centres) / 1000.0, jc)
    lorder = np.argsort(key)
    nw = len(centres)
    v1_notes = [n for n in MEL if where(n[0])[0] == 0]
    t_lit = np.empty(nw)
    for r, w in enumerate(lorder):
        t_lit[w] = v1_notes[int(r * len(v1_notes) / nw)][0]
    stars = Twinkle(N, seed, rate=0.22)
    flick = Twinkle(N, seed + 1, rate=2.2)
    tw = Twinkle(N, seed + 2, rate=1.1)
    gl = Glitter(N, seed + 3, rate=9.0)
    snow = Glitter(N, seed + 4, rate=2.5)
    order = rank(N, seed + 5)
    win_ph = np.random.default_rng(seed).random(nw) * 2 * np.pi
    starts = np.array([n[0] for n in MEL])
    info = [where(n[0]) for n in MEL]
    L4 = {v: lines(v) for v in range(4)}
    t_end = MEL[-1][0]

    def notes_in(v, p0, p1):
        return [n for n, (vv, p) in zip(MEL, info) if vv == v and p0 <= p < p1]

    def recent(times, t, life):
        lo = np.searchsorted(times, t - life)
        hi = np.searchsorted(times, t + 1e-6, side='right')
        return range(lo, hi)

    # the everlasting light: how far it has spread from the porch (j from 1 down), a step on each note of the line
    def spread(ns, j_to):
        ts = [ns[0][0] - 1e-3] + [n[0] + 0.3 for n in ns]
        js = [1.0] + [1 - (1 - j_to) * (i + 1) / len(ns) for i in range(len(ns))]
        return np.array(ts), np.array(js)
    rise = {v: spread(notes_in(v, 8, 12), (0.45, 0.6, 0.75, 0.0)[v]) for v in range(4)}
    waves = np.array([n[0] for v in (0, 3) for n in notes_in(v, 12, 16)])
    # verse 2: a lamplighter from window to window out from the porch; stars bursting in pairs; shooting stars
    lamp_notes = notes_in(1, -1, 8)
    lamp_t = np.array([n[0] for n in lamp_notes])
    by_porch = np.argsort(np.abs(centres - porch) + 1e4 * on_side)
    burst_notes = notes_in(1, 8, 16)
    burst_t = np.array([n[0] for n in burst_notes])
    rng = np.random.default_rng(seed + 9)
    burst_at = [porch + rng.uniform(150, 1100) * (1 if i % 2 else -1) for i in range(len(burst_notes))]
    shoot = [n for n in notes_in(1, 0, 16) if n[1] >= 1.4]
    shoot_t = np.array([n[0] for n in shoot])
    # verse 3: breaths of pale light out of the porch on every note; the light that enters on the last line
    v3_notes = notes_in(2, -1, 16)
    v3_t = np.array([n[0] for n in v3_notes])
    enter_ns = notes_in(2, 12, 16)
    enter_t = np.array([enter_ns[0][0] - 0.5] + [n[0] + 0.4 for n in enter_ns])
    enter_d = np.array([L] + [L - (L - porch) * (i + 1) / len(enter_ns) for i in range(len(enter_ns))])
    # verse 4: a ring on every note
    v4_notes = notes_in(3, 0, 16)
    v4_t = np.array([n[0] for n in v4_notes])
    for f in range(F):
        t = t_all[f]
        v, p = where(t)
        fade = 1 - smoothstep(END + 0.2, D, t)
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        age = t - MEL[k][0] if k >= 0 else 9.0
        pulse = np.exp(-age / 0.45)
        # the night: indigo, slow stars between the windows and a few drifting by
        dusk = smoothstep(-0.5, 1.0, t) * fade
        fr = light(SKY, 0.12 * whole * dusk)
        fr += light(STARW, 0.32 * stars(t, 0.14) * sky_px * dusk)
        for q in range(5):
            x = (q * 523.0 + 22.0 * t) % L
            fr += light(STARW, 0.55 * np.exp(-((d - x) / 3.0) ** 2) * (0.6 + 0.4 * np.sin(1.3 * t + q)) * dusk * (pane < 0.05))
        burst = 0.0 * d
        # the windows: lit with a match's flare, then a candle's flicker; each verse its own level
        lit = np.clip((t - t_lit) / 0.25, 0, 1)
        flare = np.where(t >= t_lit, np.exp(-np.maximum(t - t_lit, 0) / 0.5), 0.0)
        lvl = [0.6, 0.6, 0.28, 0.85][v]
        if v == 3:
            lvl = 0.55 + 0.3 * smoothstep(BAR[LIFT], BAR[VERSES[3]], t)
        if v == 2:
            lvl = 0.55 - 0.27 * smoothstep(BAR[VERSES[2]] - 1.5, BAR[VERSES[2]] + 1.0, t)
        wl = lit * lvl * (0.85 + 0.15 * np.sin(0.7 * t + win_ph))
        if v == 1:                                    # the town breathes: a slow wave of light through it
            wl = wl * (0.7 + 0.3 * np.sin(2 * np.pi * (t / 4.0 - centres / 700.0)))
        wf = flare.copy()
        if v == 1 and p < 8:
            # the lamplighter: one window at a time bright, out from the porch, alternating ways
            i = int(np.searchsorted(lamp_t, t + 1e-6, side='right')) - 1
            if i >= 0:
                a = t - lamp_t[i]
                w = by_porch[i % len(by_porch)]
                wf[w] = max(wf[w], np.exp(-a / 0.6))
                wl[w] = max(wl[w], 0.55 + 0.4 * np.exp(-a / 0.8))
        px_w = np.where(win >= 0, wl[np.maximum(win, 0)], 0.0) * pane
        px_f = np.where(win >= 0, wf[np.maximum(win, 0)], 0.0) * pane
        fr += light(AMBER, px_w * (0.7 + 0.45 * flick(t, 0.5)) * fade)
        fr += light(GOLD if v == 3 else PANE, 0.5 * px_w * fade)
        fr += light(LIGHT, 0.9 * px_f * fade)
        burst += 0.6 * px_f

        # the everlasting light rising out of the porch: a warm glow spreading out from the middle of Porch Front
        rt, rj = rise[v]
        if t >= rt[0] and v == 0:
            front = float(np.interp(t, rt, rj))
            hold = 1 - smoothstep(BAR[VERSES[v] + 15], BAR[VERSES[v] + 16] if v < 2 else BAR[LIFT], t)
            inside = (j >= front) * hold
            edge = np.exp(-((j - front) / 0.025) ** 2) * (j >= 0) * hold * (0.3 + 0.7 * pulse)
            g = (0.9, 1.0, 0.6)[v]
            fr += light(LIGHT, g * (0.08 + 0.45 * tw(t, 0.35)) * inside * (1 - in_win))
            fr += light(LIGHT, g * 0.9 * edge)
            burst += g * (0.6 * edge + 0.08 * inside)
        # the hopes and fears met in thee tonight: a wave out from the porch through the windows on every note
        for i in recent(waves, t, 3.0):
            a = t - waves[i]
            r = 380 * a
            rg = ring(d, porch, r, 40 + 20 * a) * np.exp(-a / 1.4)
            fr += light(LIGHT, 1.0 * rg * pane) + light(PALE, 0.5 * rg * (1 - in_win))
            burst += 0.5 * rg

        if v == 1:
            # morning stars bursting in pairs over the town
            for i in recent(burst_t, t, 1.8):
                a = t - burst_t[i]
                for c in (burst_at[i], 2 * porch - burst_at[i]):
                    rg = ring(d, c, 90 * a, 5 + 6 * a) * np.exp(-a / 0.6)
                    fl = np.exp(-((d - c) / 8.0) ** 2) * np.exp(-a / 0.15)
                    fr += light(STARW, 0.9 * rg + fl)
                    burst += 0.7 * rg
            # shooting stars across the wings on the long notes
            for i in recent(shoot_t, t, 2.2):
                a = t - shoot_t[i]
                if i % 2 == 0:
                    head, way = H.a['Left'] + 500 * a, 1
                    lim = (d <= H.b['Left'] + 5) * (d >= H.a['Side'])
                else:
                    head, way = L - 500 * a, -1
                    lim = (d >= H.a['Right'] - 5)
                core, tail = comet(d, head, 140, way, 4.0)
                fr += light(STARW, (core + 0.6 * tail * (0.3 + 0.7 * tw(t, 0.6))) * lim * np.exp(-a / 1.2))
                burst += 0.6 * tail * lim
        elif v == 2:
            # hushed: soft glitter drifting over the house, breaths of pale light out of the porch on every note
            burst += 0.05 * whole
            fr += light(STARW, 0.55 * snow(t, 0.05 * whole, 1.2))
            for i in recent(v3_t, t, 3.5):
                a = t - v3_t[i]
                r = 150 * a
                core, tail = comet(fp, r, 110, 1, 10.0)
                fr += light(PALE, 0.55 * (core + 0.5 * tail) * np.exp(-a / 1.3) * (1 - in_win))
            # the dear Christ enters in: a light from the free end of Right in to the porch
            if t >= enter_t[0]:
                pos = float(np.interp(t, enter_t, enter_d))
                go = 1 - smoothstep(BAR[LIFT], BAR[LIFT] + 0.8, t)
                core, tail = comet(d, pos, 200, -1, 6.0)
                fr += light(LIGHT, go * (1.0 * core + 0.45 * tail * (0.35 + 0.65 * tw(t, 0.6))))
                burst += go * (0.8 * core + 0.4 * tail)
        elif v == 3:
            # radiant: the everlasting light fills the town between the windows, more of it with every line, and
            # rises out of the porch through the whole house at the start of each
            fill = sum(smoothstep(t0, t0 + 3.0, t) for t0 in L4[3]) / 4 * (1 - smoothstep(t_end + 0.5, END + 0.8, t))
            fr += light(PALE, fill * (0.08 + 0.55 * tw(t, 0.45)) * (1 - in_win))
            burst += 0.06 * fill * whole
            for t0 in L4[3]:
                a = t - t0
                if 0 <= a < 5:
                    r = 300 * a
                    rg = ring(d, porch, r, 24 + 20 * a) * np.exp(-a / 2.2)
                    inside = (fp < r) * np.exp(-(r - fp) / 300.0) * np.exp(-a / 1.6)
                    fr += light(GOLD, 0.9 * rg) + light(LIGHT, 0.3 * inside * tw(t, 0.5) * (1 - in_win))
                    burst += 0.8 * rg + 0.2 * inside
            for i in recent(v4_t, t, 3.0):
                a = t - v4_t[i]
                rg = ring(d, porch, 300 * a, 12 + 14 * a) * np.exp(-a / 1.5)
                fr += light(LIGHT, 0.85 * rg)
                burst += 0.4 * rg
            # our Lord Emmanuel: a glittering gold glow over the house, settling back to the windows and the porch
            t0 = BAR[VERSES[3] + 12]
            if t >= t0:
                u = smoothstep(t0, t0 + 4.0, t) * (1 - smoothstep(t_end + 0.5, END + 0.8, t))
                fr += light(GOLD, (0.08 + 0.4 * tw(t, 0.4)) * dissolve(order, u, 0.15) * (1 - in_win))
                burst += 0.12 * u * whole
        # the light on the porch: always the heart of the town once it has risen, the last thing to fade
        heart = smoothstep(rise[0][0][0], rise[0][0][0] + 1.5, t) * (1 - smoothstep(END, D, t) * 0.6)
        fr += light(LIGHT, heart * (0.55 + 0.25 * pulse) * np.exp(-(fp / 12.0) ** 2))
        burst += 0.3 * heart * np.exp(-(fp / 40.0) ** 2) * m['Porch Front']
        fr += light(LIGHT, 0.85 * gl(t, np.clip(burst * fade, 0, 0.7)))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp breaking the chords under clarinet in the first verse, cellos and a soft bass on the roots. The second
    verse is violins over a soft organ, horns on our harmony; the third flute over the harp with violas holding the
    chords, clarinets on the harmony, hushed; the fourth trumpets with violins, trombones on the harmony and the organ
    full, a tubular bell at the top of every line and timpani under "our Lord Emmanuel". A harp spread and a soft
    suspended cymbal rise under the everlasting light, a triangle rings for each pair of morning stars. Notes under
    0.45 s are played from the recorded staccato and spiccato; longer ones are held for their full length."""
    H = House(G)
    o = Orchestra(M, level=2.8, produced=True)
    man, ped = organ(M, level=1.6 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.26, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.96, v, pan, gain)

    for t, dd, m, v, h, _ in MEL:
        vv, p = where(t)
        if bar_of(t) < VERSES[0] or vv == 0:
            blow('clarinets', m, t, dd, v + 6, -0.1, 0.6)
        elif vv == 1:
            blow('violins', m, t, dd, v + 2, 0.2, 0.55)
        elif vv == 2:
            blow('flutes', m + 12, t, dd, v + 12, -0.3, 0.45)
        else:
            blow('trumpets', m, t, dd, v - 8, porch, 0.42)
            blow('violins', m, t, dd, v - 8, 0.2, 0.35)
    for t, dd, m, v, h, _ in HAR:
        vv, p = where(t)
        sec = {1: 'horns', 2: 'clarinets'}.get(vv, 'trombones')
        blow(sec, m, t, dd, v - (6 if vv == 1 else 4 if vv == 2 else 14), -0.25, 0.4)
    for t, dd, m, v, h, _ in BASS:
        vv, p = where(t)
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.96, v - (8 if vv == 2 else 12), -0.2, 0.35)
        o.play('basses', m, t, dd * 0.96, v - 14, 0.2, 0.3)
        if vv in (1, 3):
            M.add('pedal', ped.play(m, v - 10, dd), t - 0.02, 1.0, 0.0)
    chords = {}
    for n in CHD:
        chords.setdefault(n[0], []).append(n)
    q = 60 / 84 / 2
    for t0, ns in sorted(chords.items()):
        vv, p = where(t0)
        dd = ns[0][1]
        tones = sorted(n[2] for n in ns)
        vel = ns[0][3]
        if vv in (1, 3):
            for mm in tones:
                M.add('organ', man.play(mm, vel - (16 if vv == 1 else 12), dd), t0 - 0.02, 1.0, 0.0)
        if vv in (0, 2):
            pat = tones + [tones[0] + 12] + tones[1:][::-1]
            k, t = 0, t0
            while t < t0 + dd - 1e-3:
                o.play('harp', pat[k % len(pat)], t, 0.1, vel - (4 if vv == 2 else 6), 0.35, 0.5)
                k += 1
                t += q
        if vv == 2:
            for mm in tones[1:]:
                o.play('violas', mm, t0, dd, vel - 14, -0.1, 0.3)
    # the everlasting light rising: a harp spreading up and a soft cymbal swell into it
    for v in range(4):
        t0 = lines(v)[2]
        up = 2 if v == 3 else 0
        for i, mm in enumerate((53, 57, 60, 65, 69, 72)):
            o.play('harp', mm + up, t0 + 0.05 * i, 0.1, 66 + 3 * i, porch, 0.35)
        o.hit('cymbal swell', t0 - 1.2, 80, gain=0.16)
    # the morning stars: a triangle for each pair
    for t, dd, m, v, h, _ in MEL:
        vv, p = where(t)
        if vv == 1 and 8 <= p < 16:
            M.add('perc', o.hits['triangle'].play(56 + int(10 * np.sin(t))), t, 0.08, 0.4 * np.sin(3 * t))
    # the last verse: a bell at the top of every line, a crash into it, timpani under "our Lord Emmanuel"
    for t0 in lines(3):
        M.add('bells', bells.play(67, 92), t0, 0.45, porch)
    o.hit('cymbal swell', BAR[LIFT] - 0.5, 92, gain=0.24)
    o.hit('crash', BAR[VERSES[3]] - 0.7, 92, gain=0.22)
    o.hit('timpani roll', BAR[VERSES[3] + 14], 86, pitch=5, gain=0.24)
    M.add('bells', bells.play(67, 100), MEL[-1][0], 0.5, porch)
