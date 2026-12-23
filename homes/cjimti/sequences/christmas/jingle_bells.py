"""Jingle Bells: Pierpont's song at full length in classic red and green, the house ringing every word.

The band's four-bar vamp opens on dim candy-cane stripes with sleigh bells sparkling over the whole roofline. In the verses a sleigh dashes along the roofline: a gold lamp at the front, a red
body, and a spray of snow behind that settles into a glowing trail. It surges on every beat like a trotting horse and
jingles at the front on every note of the tune. In the first verse it enters at the free end of Right and runs the
whole house, round the porch and out along Left and Side; in the second it races in to the porch, turns there in a
burst of red and runs back out.

The choruses ring on the three runs that face the street: on "Jin-gle bells" the two wings are struck in turn like bells,
a ring of light running out from each one's middle with glitter behind it and its bulbs left lit, and Porch Front
answers with a glittering bloom from its centre in the other colour. "Jingle all the way" races candy stripes in from both wing ends to the porch and
holds them. "Oh what fun it is to ride" marches the stripes along the house a stripe a note. "One-horse open sleigh"
sends a comet along Left, Porch Left, Porch Front, Porch Right and Right one per note in red and green, each run left in
twinkling bulbs, and "hey!" flashes the whole house in stripes and glitter. Every stripe twinkles pixel by pixel. A two-bar lift sweeps stripes in from the ends, the last chorus rings a half-step higher with Side joining
in and a thin white stripe among the red and green, and the tag slows into a glow before the stinger. White is only
the sleigh bells' sparkle, the snow and the jingle at the sleigh's lamp.

The music is our arrangement of the tune (jingle_bells.notes, transcribed to jingle_bells.musicxml and timed into
jingle_bells.score.json), from the top after a four-bar vamp: a brass band with piano, sleigh bells and a trotting horse in the verses, brass on the
choruses, everything up a half-step for the last chorus. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_times, decay, onsets, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH02'
TITLE = 'Jingle Bells'
KIND = 'show'
DESCRIPTION = ("Pierpont's Jingle Bells in full, in classic red and green: a sleigh dashes along the "
               "roofline in the verses, and the choruses ring on the runs that face the street, every word its own flash.")

EX = excerpt(__file__)
BAR = bar_times(EX)
END = EX['seconds']
D = round(END + 1.6, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
# sections, by bar as numbered in jingle_bells.notes
VAMP, V1, C1, V2, C2, LIFT, C3, TAG, STING = 1, 5, 21, 37, 53, 69, 71, 87, 91
TAGIN = V1                                          # no intro line: the verse follows the vamp
CHORUSES = (C1, C2, C3)
BEATS = onsets(BASS + CHD)

RED = hexc('#ff1208')
GREEN = hexc('#00d040')
WHITE = hexc('#fff2dc')
GOLD = hexc('#ffb020')
SNOW = hexc('#dce8ff')


def bar_of(t):
    ks = sorted(BAR)
    i = int(np.searchsorted([BAR[k] for k in ks], t + 1e-6, side='right')) - 1
    return ks[max(i, 0)]


def actions():
    """What each note of the tune does: (t, d, kind, args)."""
    out = []
    by_bar = {}
    for n in MEL:
        by_bar.setdefault(bar_of(n[0]), []).append(n)
    for b, notes in sorted(by_bar.items()):
        for j, n in enumerate(notes):
            t, d = n[0], n[1]
            if V1 <= b < C1 or V2 <= b < C2:
                out.append((t, d, 'jingle', {}))
                continue
            if b >= STING:
                out.append((t, d, 'sting', {}))
                continue
            if LIFT <= b < C3:
                if b == LIFT:
                    out.append((t, d, 'run', dict(run=['Left', 'Right', 'Porch Front'][j], c=[RED, GREEN, RED][j], lv=0.85)))
                else:
                    out.append((t, d, 'sweep', dict(j=j)))
                continue
            if TAGIN <= b < V1:
                k = 12 + b - TAGIN
            elif TAG <= b < STING:
                k = 12 + b - TAG
            else:
                c0 = max(c for c in CHORUSES if c <= b)
                k = b - c0
            hi = b >= C3
            if k in (0, 1, 8, 9):
                wing, porch = [(RED, GREEN), (GREEN, RED), (GREEN, RED), (RED, GREEN)][(0, 1, 8, 9).index(k)]
                if j == 0:
                    out.append((t, d, 'run', dict(run='Left', c=wing, lv=0.9, side=hi)))
                elif j == 1:
                    out.append((t, d, 'run', dict(run='Right', c=wing, lv=0.9)))
                else:
                    out.append((t, d, 'bloom', dict(c=porch, lv=1.0, hi=hi)))
            elif k in (2, 10):
                out.append((t, d, 'race', dict(t0=BAR[b], t1=BAR[b + 1], hi=hi)))
            elif k in (3, 11):
                out.append((t, d, 'stripes', dict(hi=hi)))
            elif k in (4, 5, 12, 13):
                out.append((t, d, 'march', dict(hi=hi, back=k >= 12)))
            elif k in (6, 14):
                out.append((t, d, 'climb', dict(j=j, t1=BAR[b + 2] if b + 2 in BAR else END, hi=hi)))
            elif k == 7:
                out.append((t, d, 'climb', dict(j=4, t1=BAR[b + 1], hi=hi)) if j == 0 else (t, d, 'hey', dict(hi=hi)))
            elif k == 15:
                held = TAG <= b < STING
                out.append((t, d, 'home', dict(hi=hi, held=held)))
    return out


ACTS = actions()
CLIMB = ['Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right']


FULL = ('race', 'stripes', 'march', 'home', 'hey', 'sweep', 'sting')     # kinds that paint the whole house


def trot(t, t0, t1):
    """How far through t0..t1 the sleigh is (0..1), surging on every beat like a trotting horse."""
    bs = BEATS[(BEATS >= t0 - 1e-6) & (BEATS < t1 - 1e-6)]
    k = int(np.searchsorted(bs, t, side='right')) - 1
    if k < 0:
        return 0.0
    nxt = bs[k + 1] if k + 1 < len(bs) else t1
    f = np.clip((t - bs[k]) / (nxt - bs[k]), 0, 1)
    return (k + 0.5 * (1 - np.cos(np.pi * f ** 0.7))) / len(bs)


# The balls are sleigh bells and candy: candy canes turning in the vamp, bells jingled round them in the verses with snow
# falling, struck in turn in the choruses ("Jin-gle bells"), and spinning stripes to finish.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.spin([RED, WHITE], balls.beats(BAR, 1, 2), 6, 1.0), balls.glitter(WHITE, 0.08))]
for _v in (V1, V2):
    BALLS += [(BAR[_v], balls.toll('Mel', [GOLD, RED], 0.4, turn=True), balls.snow(SNOW, 0.22), balls.glitter(WHITE, 0.04)),
              (BAR[_v + 8], balls.spin([GOLD, RED], 'Mel', 6), balls.snow(SNOW, 0.2), balls.shower('Mel', WHITE, 0.25))]
for _c in CHORUSES:
    BALLS += [(BAR[_c], balls.toll('Mel', [RED, GREEN], 0.6, turn=True), balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', WHITE, 0.3)),
              (BAR[_c + 4], balls.spin([RED, WHITE, GREEN, WHITE], 'Mel', 8, 0.8), balls.glitter(WHITE, 0.06)),
              (BAR[_c + 8], balls.burst('Mel', [RED, GREEN], 0.5, turn=True), balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', GOLD, 0.35)),
              (BAR[_c + 12], balls.halves('Mel', RED, GREEN), balls.glitter(WHITE, 0.09))]
BALLS += [(BAR[LIFT], balls.rise([RED, WHITE, GREEN], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[TAG], balls.spin([RED, WHITE, GREEN, WHITE], balls.beats(BAR, TAG, 2), 8, 0.8), balls.glitter(WHITE, 0.12)),
          (BAR[STING], balls.burst([BAR[STING]], [WHITE], 1.2), balls.gather([RED, GREEN], 0.8, 1.0), balls.glitter(WHITE, 0.15))]


def render(G, seed=2):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    L = H.L
    m = H.m
    # stripes: a pattern index along the roofline, about 34 units a stripe
    W = 34.0
    stripe_k = np.floor(d / W).astype(int)
    sleighbells = onsets(BASS + CHD)
    sparkle_sets = [rng.random(G.N) < 0.05 for _ in range(len(sleighbells))]
    snow_tw = rng.random(G.N)
    tw_rate = rng.uniform(0.3, 0.9, G.N)
    bloom_d = np.abs(d - H.porch)
    t_all = np.arange(F) * DT
    bell_env = decay(t_all, sleighbells, 0.12)
    trail = np.zeros(G.N)
    march_phase = 0

    # the march: each march note steps the stripes one along
    march_steps = {}
    k = 0
    for (t0, dd, kind, a) in ACTS:
        if kind == 'march':
            k += -1 if a['back'] else 1
            march_steps[t0] = k

    tw = Twinkle(G.N, seed, rate=1.5)
    gl = Glitter(G.N, seed + 1, rate=12.0)
    bulb = (G.pi % 3 == 0).astype(float)
    tex = np.ones(G.N)

    def stripes(colours, phase=0, lv=0.7):
        idx = (stripe_k + phase) % len(colours)
        fr = np.zeros((G.N, 3))
        for i, c in enumerate(colours):
            fr += light(c, lv * (idx == i) * tex)
        return fr

    active = []
    ai = 0
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        fr = np.zeros((G.N, 3))
        tex = 0.7 + 0.3 * tw(t, 0.7)                    # every stripe twinkles a little, pixel by pixel
        while ai < len(ACTS) and ACTS[ai][0] <= t + 1e-6:
            active.append(ACTS[ai])
            ai += 1
        active = [a for a in active if t < a[0] + a[1] + 1.6]
        hi = b >= C3 or b >= TAG
        full = [a for a in active if a[2] in FULL]
        top = max(full, key=lambda a: a[0]) if full else None   # only the latest whole-house picture shows
        cover = top is not None
        cols = [RED, GREEN, RED, GREEN, WHITE] if hi else [RED, GREEN]

        # ---- the ground each section sits on
        if b < TAGIN:
            u = smoothstep(0, 1.5, t)
            fr += stripes([RED, GREEN], 0, 0.22 * u)
        elif V1 <= b < C1 or V2 <= b < C2:
            first = b < C1
            v0 = BAR[V1 if first else V2]
            v1 = BAR[C1 if first else C2]
            base = GREEN if first else RED
            body = RED if first else GREEN
            fr += light(base, 0.14 + 0.03 * np.sin(2 * np.pi * (tw_rate * t + snow_tw)))
            prog = trot(t, v0, v1)
            if first:                                   # the whole house, from the free end of Right
                p, way = L * (1 - prog) + 30 * (1 - prog), -1
            else:                                       # in to the porch and back out
                half = 0.5
                if prog < half:
                    p, way = L - (L - H.porch) * (prog / half), -1
                else:
                    p, way = H.porch + (L - H.porch) * ((prog - half) / half), 1
            behind = (d - p) * (-way)                   # distance behind the lamp, along the way it came
            lamp = np.exp(-((d - p) / 9.0) ** 2)
            bodym = ((behind > 6) & (behind < 70)).astype(float)
            spray = np.where(behind >= 70, np.exp(-(behind - 70) / 120.0), 0.0)
            trail = np.maximum(trail * np.exp(-DT / 6.0), 0.5 * np.exp(-np.maximum(behind, 0) / 60.0) * (behind > 0))
            fr += light(body, 0.35 * trail)
            fr += light(SNOW, 0.35 * spray * (0.6 + 0.4 * (rng.random(G.N) < 0.5)))
            fr += light(body, 0.95 * bodym)
            fr += light(GOLD, 1.0 * lamp)
            if not first and abs(prog - 0.5) < 0.04:   # the turn at the porch
                fr += light(RED, 0.6 * np.exp(-(bloom_d / 90.0) ** 2) * (1 - abs(prog - 0.5) / 0.04))
            for (t0, dd, kind, a) in active:
                if kind == 'jingle':
                    e = np.exp(-max(t - t0, 0) / 0.22)
                    fr += light(WHITE, 0.9 * e * np.exp(-((d - p) / 34.0) ** 2))
        else:
            trail[:] = 0
            if LIFT <= b < C3:
                fr += stripes([RED, GREEN], 0, 0.22)
            elif b < STING and not cover:
                ph = march_phase
                lv = 0.2 if not hi else 0.26
                fr += stripes(cols, ph, lv) * (1 - m['Side'][:, None] * (0 if hi else 0.6))

        # ---- the tune
        for act in active:
            t0, dd, kind, a = act
            if kind in FULL and act is not top:
                continue
            age = t - t0
            sounding = 1.0 if age < dd else np.exp(-(age - dd) / 0.25)
            strike = np.exp(-age / 0.35)
            if kind == 'run':                           # a bell rung in the middle of the run: a ring out, glitter behind
                lv = a['lv'] * (0.55 + 0.45 * strike) * sounding
                mask = m[a['run']] + (m['Side'] if a.get('side') else 0)
                mid = H.mid(a['run'])
                r = min(age / 0.22, 1) * 0.55 * (H.b[a['run']] - H.a[a['run']])
                inside = (np.abs(d - mid) <= r) * mask + (m['Side'] if a.get('side') else 0) * (age > 0.15)
                fr += light(a['c'], lv * (0.3 * inside * (0.5 + 0.5 * tw(t, 0.7)) + 0.6 * inside * bulb))
                fr += light(a['c'], 0.9 * sounding * ring(d, mid, r, 6) * mask * (age < 0.3))
                fr += light(a['c'], 0.9 * gl(t, 0.55 * strike * inside))
            elif kind == 'bloom':
                grow = np.clip(age / 0.18, 0, 1) * H.porch_half * 1.05
                shape = smoothstep(grow + 25, grow - 5, bloom_d) * m['Porch Front']
                lv = a['lv'] * (0.6 + 0.4 * strike) * sounding
                fr += light(a['c'], lv * shape * (0.6 + 0.4 * tw(t, 0.8)))
                fr += light(a['c'], 0.9 * gl(t, 0.6 * strike * shape))
                if a['hi']:
                    fr += light(a['c'], 0.5 * lv * (m['Porch Left'] + m['Porch Right']))
            elif kind == 'race':
                u = np.clip((t - a['t0']) / (a['t1'] - a['t0']), 0, 1)
                from_left = H.a['Left'] + u * (H.porch - H.a['Left'])
                from_right = L - u * (L - H.porch)
                lit = ((d >= H.a['Left']) & (d <= from_left)) | (d >= from_right)
                fr += stripes(cols, int(u * 6), 0.85) * lit[:, None]
                head = np.exp(-((d - from_left) / 12) ** 2) + np.exp(-((d - from_right) / 12) ** 2)
                fr += light(GREEN if int(u * 6) % 2 else RED, 0.9 * head)
                fr += light(WHITE, 0.8 * gl(t, 0.6 * (np.exp(-((d - from_left) / 30) ** 2) + np.exp(-((d - from_right) / 30) ** 2))))
            elif kind == 'stripes':
                sh = 0.85 + 0.15 * np.sin(2 * np.pi * (3 * t + snow_tw))
                fr += stripes(cols, 0, 0.8 * sh * sounding) * (1 if a['hi'] else (1 - m['Side'][:, None]))
            elif kind == 'march':
                march_phase = march_steps[t0]
                fr += stripes(cols, march_phase, 0.75 * (0.6 + 0.4 * strike) * min(sounding + 0.4, 1))
            elif kind == 'climb':
                end = a['t1']
                if t < end:                             # a comet along the run, which stays lit in twinkling bulbs
                    run = CLIMB[a['j']]
                    col = RED if a['j'] % 2 == 0 else GREEN
                    hd = H.a[run] + min(age / 0.3, 1) * (H.b[run] - H.a[run])
                    core, tail = comet(d, hd, 60.0, 1, 5.0)
                    fr += light(col, (core + 0.6 * tail) * m[run] * (age < 0.6))
                    fr += light(col, (0.35 + 0.35 * strike) * m[run] * (d <= hd) * (0.3 + 0.7 * bulb) * (0.6 + 0.4 * tw(t, 0.8)))
                    fr += light(col, 0.9 * gl(t, 0.5 * strike * m[run] * (d <= hd)))
                    if a['hi']:
                        fr += light(RED, 0.35 * strike * m['Side'])
            elif kind == 'hey':
                e = np.exp(-age / 0.5)
                fr += stripes([RED, GREEN], 0, 1.0 * e + 0.25)
                fr += light(WHITE, 0.35 * e * m['Porch Front'])
                fr += light(WHITE, 0.9 * gl(t, 0.5 * e))
            elif kind == 'home':
                u = np.clip(age / 0.25, 0, 1)
                fr += light(RED, 0.85 * m['Right'] * np.exp(-age / 1.2) * (0.3 + 0.7 * bulb) * (0.6 + 0.4 * tw(t, 0.8)))
                fr += light(RED, 0.9 * gl(t, 0.5 * np.exp(-age / 0.5) * m['Right']))
                if a['held']:                           # the tag's held chord: a warm glow swelling
                    sw = smoothstep(0, dd, age)
                    fr += stripes([RED, GREEN], 0, 0.35 + 0.4 * sw)
                else:
                    fr += stripes([RED, GREEN] if not a['hi'] else cols, 0, 0.7 * u * np.exp(-age / 1.0))
            elif kind == 'sweep':
                bt = BAR[LIFT + 1]
                u = np.clip((t - bt) / (BAR[C3] - bt), 0, 1)
                from_left = H.a['Left'] + u * (H.porch - H.a['Left'])
                from_right = L - u * (L - H.porch)
                lit = ((d >= H.a['Left']) & (d <= from_left)) | (d >= from_right)
                fr += stripes([RED, GREEN], 0, 0.5 + 0.4 * strike) * lit[:, None]
                if a['j'] == 2:
                    fr += stripes([GREEN, RED], 0, 0.8 * strike)
            elif kind == 'sting':
                e = np.exp(-age / 0.35)
                fr += stripes([RED, GREEN], 0, 1.0 * e)

        # ---- sleigh bells: a sparkle over the house on every shake
        i = int(np.searchsorted(sleighbells, t + 1e-6, side='right')) - 1
        if i >= 0 and b < STING:
            fr += light(WHITE, 0.4 * bell_env[f] * sparkle_sets[i])
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A brass band: tuba and plucked basses on the oom, piano on the pah, sleigh bells shaking on every beat (eighths
    in the choruses), a trotting horse through the verses. The tune moves from clarinet (first verse) to trumpets over
    clarinets and violins (choruses) and strings with oboe (second verse); horns take the harmony. Every short note is
    played from the instruments' recorded staccato, and only notes held a half-beat or more use the sustained samples,
    held for their full length, as players would: a sustained sample cut short is what makes a band sound like a toy.
    The last chorus is the full band with trombones and tubular bells, and the stinger is a crash."""
    H = House(G)
    o = Orchestra(M, level=1.4, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.32, 'keys')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    sleigh = M.hits('Percussion/Sleighbells_Hit*.wav')
    o.bus('sleigh', 0.55, 'kit')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    def sec(t):
        b = bar_of(t)
        if V1 <= b < C1:
            return 'v1'
        if V2 <= b < C2:
            return 'v2'
        if b >= C3 and b < STING:
            return 'c3'
        if b >= STING:
            return 'sting'
        if b < TAGIN:
            return 'vamp'
        return 'chorus'

    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s == 'v1':
            blow('clarinets', m, t, dd, v - 2, -0.1, 0.6)
        elif s == 'v2':
            o.play('violins', m, t, max(dd * 0.97, 0.26), v - 2, 0.2, 0.5)
            blow('oboes', m, t, dd, v - 14, -0.2, 0.25)
        elif s == 'sting':
            o.play('trumpets', m, t, 0.1, 118, porch, 0.6)
            o.play('trombones', m - 12, t, 0.1, 112, -0.1, 0.4)
            o.hit('crash', t, 118, gain=0.5, pan=0.0)
            o.hit('bass drum', t, 120, gain=0.6)
        else:
            full = s == 'c3'
            blow('trumpets', m, t, dd, v + (6 if full else 0), porch, 0.5)
            blow('clarinets', m - 12, t, dd, v - 10, -0.2, 0.3)
            o.play('violins', m, t, max(dd * 0.97, 0.26), v - 8, 0.25, 0.3 if full else 0.2)
            if dd >= 0.45 or full:
                o.play('glock', m, t, dd, v - 24, porch, 0.14)
    for t, dd, m, v, h, _ in HAR:
        full = sec(t) == 'c3'
        blow('horns', m, t, dd, v - 4, -0.25, 0.5 if full else 0.42)
        if full:
            blow('trombones', m - 12, t, dd, v - 10, 0.15, 0.3)
    for t, dd, m, v, h, _ in BASS:
        o.play('tuba', m, t, 0.1, v - 2, 0.0, 0.55)
        o.play('basses', m, t, 0.1, v - 10, 0.1, 0.35)
    for t, dd, m, v, h, _ in CHD:
        M.add('piano', piano.play(m, v - 12, dur=min(dd, 0.25), release=0.15), t, 0.5, 0.15)
    # sleigh bells: every beat, eighths in the choruses; the horse trots through the verses
    beats = list(BEATS)
    for i, t in enumerate(beats):
        s = sec(t)
        if s == 'sting':
            continue
        acc = 1.0 if i % 2 else 0.8
        M.add('sleigh', sleigh.play(int(100 * acc)), t, 0.5, 0.25 * np.sin(i))
        nxt = beats[i + 1] if i + 1 < len(beats) else t + 0.3
        if s in ('chorus', 'c3'):
            M.add('sleigh', sleigh.play(70), 0.5 * (t + nxt), 0.35, -0.2)
        if s in ('v1', 'v2'):
            o.hoof(t, pan=0.3 * np.cos(i * 0.4), v=92 if i % 2 else 78, gain=0.8)
    # tubular bells on the downbeats of the last chorus, and its first beat
    for b in range(C3, TAG, 2):
        M.add('bells', bells.play(68 if b % 4 == 3 else 75, 100), BAR[b], 0.5, 0.0)
    o.hit('crash', BAR[C3], 104, gain=0.35)
    o.hit('timpani roll', BAR[LIFT], 96, gain=0.35, pitch=0)
    o.hit('cymbal swell', BAR[LIFT] - 0.4, 100, gain=0.3)
