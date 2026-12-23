"""Here We Come A-Wassailing: the Yorkshire Wassail Song as Stainer printed it, lantern carollers walking the roofline house to house in red and green.

A bed of red and green bulbs twinkles along the house. In the band's four bars three carollers' lanterns come in at the
free end of Right, one on each bar, and every verse they walk on along the roofline, a skip on each beat of the 6/8,
the lanterns swinging: down Right in the first verse, back along Porch Right to the middle of Porch Front in the second,
on along Porch Left to Left in the third, and out along Left in the fourth. At each stop they sing the refrain, and
the house they sang at stays lit behind them, a little fuller each time.

Each verse has its own look. "Among the leaves so green": red lanterns, a trail of green leaves twinkling behind them
and leaves rustling up at the front lantern on every note. "Our wassail cup": green lanterns, the cup passed between
them as a red spark on every note, and red rosemary berries left along the way. "From door to door": red and green
lanterns, a door every few steps along the run, each knocked on (it flashes) and lit with a red and green wreath as they
pass. "God bless the master of this house", a step higher: brighter lanterns and a red and green theatre chase running
along the whole house behind them.

The refrain changes metre, and the lights change with it: the walking stops and every note of "Love and joy come to
you" bursts in red and green glitter round the singers, the long notes sending rings of red and green out along the
house both ways and the high ones comets, the last note dissolving the house they stand at into red and green stripes.
The second refrain rings out from the middle of the porch to both wings, the third adds comets with glittering tails,
the fourth fireworks. The tag fills the whole house with twinkling red and green stripes, out from the singers.

The music is our arrangement of the tune (wassailing.notes, from Stainer and Bramley's print, transcribed to
wassailing.musicxml and timed into wassailing.score.json): a village band, oom-pah on tuba and plucked basses with the
pah on the piano, the tune a different colour each verse (fiddles, then clarinet and flute, oboe over pizzicato, the
whole band), tambourine on the jig, and the refrains broad on brass and strings with bass drum and bells. Short notes
are played staccato, as a brisk band plays. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, marquee, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH26'
TITLE = 'Here We Come A-Wassailing'
KIND = 'show'
DESCRIPTION = ("The Yorkshire Wassail Song in red and green: little groups of lantern carollers walk the roofline "
               "house to house, and every \"Love and joy come to you\" bursts in red and green glitter.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
STARTS = [('intro', 1), ('v0', 5), ('r0', 13), ('v1', 25), ('r1', 34), ('v2', 46), ('r2', 55), ('lift', 67),
          ('v3', 68), ('r3', 77), ('tag', 89)]
LAST = 92

RED = hexc('#ff1428')
GREEN = hexc('#00d040')
GOLD = hexc('#ffb428')
WHITE = hexc('#fff6e8')


def where(t):
    b = bar_of(t)
    name, p = sections(STARTS, b)
    return name, p


def section_span(name):
    i = [n for n, _ in STARTS].index(name)
    b0 = STARTS[i][1]
    b1 = STARTS[i + 1][1] if i + 1 < len(STARTS) else LAST
    return BAR[b0], BAR.get(b1, END)


def events():
    out, count = [], {}
    for n in MEL:
        s, p = where(n[0] + 1e-4)
        k = count.get(s, 0)
        count[s] = k + 1
        out.append(dict(t=n[0], d=n[1], m=n[2], s=s, p=p, k=k))
    for s in count:                                     # how many notes each section has, and which is the highest
        notes = [e for e in out if e['s'] == s]
        top = max(e['m'] for e in notes)
        for e in notes:
            e['n'], e['top'] = len(notes), e['m'] == top
    return out


EVENTS = events()
STARTS_T = np.array([e['t'] for e in EVENTS])


def steps(name):
    """The walking beats of a section: every dotted crotchet of its 6/8 bars (and the 3/8 bar's one)."""
    t0, t1 = section_span(name)
    out = []
    for b in range(1, LAST):
        if not (t0 - 1e-6 <= BAR[b] < t1 - 1e-6):
            continue
        dur = BAR.get(b + 1, END) - BAR[b]
        n = int(round(dur / 0.6))
        out += [BAR[b] + q * dur / max(n, 1) for q in range(n)]
    return out


def route(H):
    """Where the carollers stand at each refrain, along the path (they walk toward the start of the path)."""
    return [H.end + 40, H.end - 70, H.a['Right'] + 70, H.porch, H.b['Left'] - 70, H.a['Left'] + 110]


def walker(H):
    """The front lantern's path distance at any time: (times, positions) to interpolate, a skip a beat."""
    R = route(H)
    ts, ps = [0.0], [R[0]]
    legs = [('intro', R[0], R[1]), ('v0', R[1], R[2]), ('v1', R[2], R[3]), ('v2', R[3], R[4]), ('v3', R[4], R[5])]
    for name, a, b in legs:
        beats = steps(name)
        n = len(beats)
        for i, bt in enumerate(beats):
            nxt = beats[i + 1] if i + 1 < n else bt + 0.6
            x0 = a + (b - a) * i / n
            x1 = a + (b - a) * (i + 1) / n
            for q in np.linspace(0, 1, 6):                  # an eased skip within each beat
                ts.append(bt + q * (nxt - bt) * 0.85)
                ps.append(x0 + (x1 - x0) * (q * q * (3 - 2 * q)))
    ts.append(END + 10)
    ps.append(R[5])
    order = np.argsort(ts, kind='stable')
    return np.array(ts)[order], np.array(ps)[order]


# The balls are the carollers' lanterns, swinging as they walk, then in the refrain they are the wassail bowl: "Love and joy"
# bursts out of them, and the year turns round.
BALL_GLOW = [GOLD, RED]
_sec = dict(STARTS)
BALLS = [(0, balls.toll(balls.beats(BAR, 1, 2), [GOLD, RED, GREEN], 0.6, turn=True), balls.stars([RED, GREEN], 0.35, 0.5))]
for _k in range(4):
    _v, _r = _sec['v%d' % _k], _sec['r%d' % _k]
    _look = [(balls.ember([RED], 1.0, 'Mel', cups=0.6), balls.stars([GREEN], 0.4, 0.75)), (balls.toll('Mel', [RED, GREEN], 0.45, turn=True), balls.glow([GREEN], 0.55)),
             (balls.gather([RED, GREEN, GOLD], 0.85, 0.1), balls.shower('Mel', GOLD, 0.3)), (balls.spin([RED, GOLD, GREEN, GOLD], 'Mel', 8, 0.6), balls.glitter(WHITE, 0.05))][_k]
    BALLS += [(BAR[_v], *_look),
              (BAR[_r], balls.burst('Mel', [RED, GREEN], 0.6), balls.stars([RED, GREEN], 0.4, 0.55), balls.shower('Mel', WHITE, 0.3 + 0.05 * _k)),
              (BAR[_r + 4], balls.climb('Mel', [GREEN, GOLD, RED], fill=0.5), balls.shower('Mel', WHITE, 0.2)),
              (BAR[_r + 8], balls.halves('Mel', RED, GREEN), balls.shower('Mel', GOLD, 0.3))]
BALLS += [(BAR[_sec['lift']], balls.rise([GREEN, RED, GOLD], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[LAST - 1], balls.burst([BAR[LAST - 1]], [GOLD], 1.3), balls.gather([RED, GREEN], 0.85, 1.0), balls.glitter(WHITE, 0.14))]


def render(G, seed=26):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    house = (j >= 0).astype(float)
    side = m['Side']
    pi = G.pi
    red_bulb = (pi % 4 == 0).astype(float)                  # red and green never share a pixel
    green_bulb = (pi % 4 == 2).astype(float)
    leaf = ((pi % 4 == 1) | (pi % 4 == 2)).astype(float)
    bed = Twinkle(G.N, seed, rate=0.8)
    tw = Twinkle(G.N, seed + 1, rate=1.6)
    gl = Glitter(G.N, seed + 2, rate=11.0)
    snow = Glitter(G.N, seed + 3, rate=7.0)
    order = rank(G.N, seed + 4)
    stripe = (np.floor(d / 24.0) % 2).astype(bool)
    R = route(H)
    WT, WP = walker(H)
    SP = 26.0                                               # lantern spacing
    beat_all = sorted(sum((steps(n) for n in ('intro', 'v0', 'v1', 'v2', 'v3')), []))
    beat_all = np.array(beat_all)
    # the doors of the third verse, every 64 units along its walk
    doors = np.arange(R[4] + 20, R[3], 64.0)
    door_lit = np.zeros(len(doors))
    shells = []
    for e in EVENTS:
        if e['s'] == 'r3' and e['d'] > 0.5:
            at = R[5] + 60
            shells.append((Firework(e['t'] - 0.4, at + (300 if e['k'] % 2 else -250), at + (120 if e['k'] % 2 else 0),
                                    rise=0.4, reach=360, speed=520, life=2.0), e['k'] % 2))
    beat_r = {}                                             # the refrains' minim beats
    for name in ('r0', 'r1', 'r2', 'r3'):
        t0, t1 = section_span(name)
        bs = [BAR[b] + q * (BAR.get(b + 1, END) - BAR[b]) / 2 for b in range(1, LAST) if t0 - 1e-6 <= BAR[b] < t1 - 1e-6
              for q in range(2) if BAR.get(b + 1, END) - BAR[b] > 1.0]
        beat_r[name] = np.array(sorted(bs))
    deco = np.zeros(G.N)                                    # the houses already sung at, lit behind the singers
    trail_g = np.zeros(G.N)
    trail_r = np.zeros(G.N)
    wreath = np.zeros(G.N)

    for f in range(F):
        t = t_all[f]
        s, p = where(t)
        kind = s[0] if s[0] in 'rv' else s
        k = int(s[1]) if kind in ('r', 'v') else 0
        red = np.zeros(G.N)                                 # perceptual red and green; each pixel takes the stronger
        green = np.zeros(G.N)
        rg = np.zeros(G.N)                                  # red/green glitter density
        wh = np.zeros(G.N)                                  # white snow density
        gold = np.zeros(G.N)
        lvl = 0.26 + 0.03 * min(k, 3) * (kind in 'rv')
        red += (0.07 + lvl * bed(t, 0.7)) * red_bulb * (house + 0.6 * side)
        green += (0.07 + lvl * bed(t + 7.3, 0.7)) * green_bulb * (house + 0.6 * side)
        # the houses already sung at
        red += deco * red_bulb * (0.5 + 0.5 * tw(t, 0.7))
        green += deco * green_bulb * (0.5 + 0.5 * tw(t + 3.3, 0.7))
        # the carollers: the front lantern at x, the others behind it (toward the free end of Right)
        x = float(np.interp(t, WT, WP))
        bi = int(np.searchsorted(beat_all, t + 1e-6)) - 1
        since = t - beat_all[bi] if bi >= 0 else 9.0
        swing = 0.75 + 0.25 * np.exp(-since / 0.18) if kind in ('v', 'intro') else 1.0
        n_lit = 3 if s != 'intro' else min(3, 1 + int((t - BAR[1]) / max(BAR[2] - BAR[1], 1e-6)))
        cols = {'v0': 'rrr', 'v1': 'ggg', 'v2': 'rgr', 'v3': 'grg'}.get(s, 'rgr')
        if kind == 'r':
            cols = 'rgr' if k % 2 == 0 else 'grg'
        trail_g *= np.exp(-DT / 3.0)
        trail_r *= np.exp(-DT / 3.0)
        for i in range(n_lit):
            c = x + SP * i
            flick = 0.85 + 0.1 * np.sin(2 * np.pi * 5.3 * t + 1.7 * i) + 0.05 * np.sin(2 * np.pi * 8.9 * t + i)
            core = np.exp(-((d - c) / 4.5) ** 2) * house
            glow = np.exp(-((d - c) / 11.0) ** 2) * house
            lv = (0.95 if s == 'v3' else 0.85) * swing * flick
            if cols[i] == 'r':
                red += lv * core + 0.35 * glow * swing
            else:
                green += lv * core + 0.35 * glow * swing
            gold += 0.35 * np.exp(-((d - c) / 1.6) ** 2) * flick * house     # the candle in each lantern
            pool = np.exp(-((d - c) / 45.0) ** 2) * house * swing           # the pool of light round each
            if cols[i] == 'r':
                red += 0.3 * pool * red_bulb
            else:
                green += 0.3 * pool * green_bulb
        group = smoothstep(SP * 3 + 30, SP * 1.5, np.abs(d - (x + SP))) * house   # round the singers
        k_ev = int(np.searchsorted(STARTS_T, t + 1e-6, side='right')) - 1
        recent = EVENTS[max(0, k_ev - 10):k_ev + 1] if k_ev >= 0 else []
        behind = ((d > x + SP * 3) & (d < x + SP * 3 + 240)) * house
        # ---- the verses ----
        if s == 'v0':                                       # green leaves behind, rustling at the front on each note
            trail_g = np.maximum(trail_g, 0.45 * leaf * behind * smoothstep(x + SP * 3 + 240, x + SP * 3, d))
            for e in recent:
                age = t - e['t']
                if e['s'] == 'v0' and 0 <= age < 0.6:
                    rg_puff = np.exp(-((d - (x - 14)) / 16) ** 2) * np.exp(-age / 0.2) * house
                    green += 0.6 * rg_puff * leaf
                    rg += 0.5 * rg_puff
        elif s == 'v1':                                     # the cup passed as a red spark, red berries left behind
            trail_r = np.maximum(trail_r, 0.55 * red_bulb * behind)
            for e in recent:
                age = t - e['t']
                if e['s'] != 'v1' or age < 0 or age > max(e['d'], 0.3):
                    continue
                a_, b_ = e['k'] % 3, (e['k'] + 1) % 3
                u = min(1.0, age / max(e['d'] * 0.9, 0.15))
                hd = x + SP * (a_ + (b_ - a_) * u)
                core, tail = comet(d, hd, 14, 1 if b_ > a_ else -1, 2.5)
                red += (0.9 * core + 0.4 * tail) * house
                rg += 0.4 * tail * house
        elif s == 'v2':                                     # door to door: knock, and a wreath for every door passed
            for q, dc in enumerate(doors):
                if x <= dc + 4 and door_lit[q] == 0:
                    door_lit[q] = t
            wreath[:] = 0
            for q, dc in enumerate(doors):
                near = np.abs(d - dc) < 7
                if door_lit[q] > 0:
                    age = t - door_lit[q]
                    on = 0.45 + 0.4 * np.exp(-age / 0.4)
                    wreath = np.maximum(wreath, near * on)
                    rg += 0.6 * np.exp(-age / 0.3) * np.exp(-((d - dc) / 12) ** 2) * house
            ahead = [dc for dc in doors if dc < x - 2]
            for e in recent:
                age = t - e['t']
                if e['s'] == 'v2' and ahead and 0 <= age < 0.35:
                    dc = max(ahead)
                    knock = np.exp(-((d - dc) / 6) ** 2) * np.exp(-age / 0.12) * house
                    if e['k'] % 2:
                        red += 0.8 * knock
                    else:
                        green += 0.8 * knock
            red += wreath * (pi % 2 == 0) * (0.6 + 0.4 * tw(t, 0.9))
            green += wreath * (pi % 2 == 1) * (0.6 + 0.4 * tw(t + 1.1, 0.9))
        elif s == 'v3':                                     # a theatre chase over the whole house behind them
            mask = (d > x + SP * 3) * house
            bt = since if bi >= 0 else 0
            step = bi if bi >= 0 else 0
            ch = marquee(pi, -step, 6, 2)
            red += (0.35 + 0.35 * np.exp(-bt / 0.2)) * mask * ch * (pi % 12 < 6)
            green += (0.35 + 0.35 * np.exp(-bt / 0.2)) * mask * ch * (pi % 12 >= 6)
            wh += 0.02 * house
        red += trail_r * (0.5 + 0.5 * tw(t, 0.9))
        green += trail_g * (0.5 + 0.5 * tw(t + 2.2, 0.9))
        if s == 'intro':
            u = smoothstep(BAR[1], BAR[2], t)
            red *= u
            green *= u
        if s == 'lift':                                     # the lanterns flare, a ring of red and green
            age = t - BAR[67]
            red += 0.8 * ring(d, x + SP, 300 * age, 10) * np.exp(-age / 0.8) * house * (pi % 2 == 0)
            green += 0.8 * ring(d, x + SP, 300 * age, 10) * np.exp(-age / 0.8) * house * (pi % 2 == 1)
            rg += 0.4 * group
        # ---- the refrains: love and joy in red and green glitter ----
        if kind == 'r':
            for e in recent:
                age = t - e['t']
                if e['s'] != s or age < 0 or age > 3.6:
                    continue
                col_r = e['k'] % 2 == 0
                c = x + SP
                burst = np.exp(-((d - c) / (60 + 50 * age)) ** 2) * np.exp(-age / 0.5) * house
                rg += 1.0 * burst
                if col_r:
                    red += 0.8 * burst * (pi % 2 == 0)
                else:
                    green += 0.8 * burst * (pi % 2 == 1)
                if e['d'] > 0.5:                            # the long notes: rings out along the house both ways
                    speed = 600
                    rr = ring(d, c, speed * age, 22 + 10 * age) * np.exp(-age / 2.2) * (house + side)
                    rr = rr * (0.45 + 0.55 * ((pi % 2 == 0) if col_r else (pi % 2 == 1)))
                    inside = smoothstep(speed * age + 10, speed * age - 120, np.abs(d - c)) * np.exp(-age / 0.9) * house
                    if col_r:
                        red += 1.0 * rr
                    else:
                        green += 1.0 * rr
                    rg += 0.45 * inside * (1 + 0.4 * (k >= 1)) + 0.5 * rr
                    if k >= 2:                              # comets with glittering tails, both ways
                        for way in (-1, 1):
                            core, tail = comet(d, c + way * 420 * age, 90, way, 5)
                            amt = (core + 0.5 * tail) * np.exp(-age / 1.2) * house
                            if col_r:
                                green += 0.8 * amt
                            else:
                                red += 0.8 * amt
                            rg += 0.3 * tail * house * np.exp(-age / 1.0)
                if e['top'] or (e['m'] >= 76 and age < 1.2):   # the high notes: a flash of glitter over the run
                    rg += 0.35 * np.exp(-age / 0.3) * smoothstep(260, 120, np.abs(d - c)) * house
                if e['k'] == e['n'] - 1 and s != 'r3':     # the last "year": stripes dissolve round the house sung at
                    u = smoothstep(0, 0.8, age) * (1 - smoothstep(1.8, 3.0, age))
                    near = smoothstep(380, 200, np.abs(d - c)) * house
                    fill = dissolve(order, u, 0.08) * near
                    red += 0.65 * fill * stripe * (0.6 + 0.4 * tw(t, 0.8))
                    green += 0.65 * fill * ~stripe * (0.6 + 0.4 * tw(t, 0.8))
                    rg += 0.2 * fill
            # the march: on every minim the red bulbs, then the green, light in a wave out from the singers
            t0r, _ = section_span(s)
            mb = int(np.searchsorted(beat_r[s], t + 1e-6)) - 1
            dist = np.abs(d - (x + SP))
            for q in range(max(0, mb - 4), mb + 1):
                age = t - beat_r[s][q]
                front = np.exp(-((dist - 450 * age) / 90) ** 2) * np.exp(-age / 1.6) * (house + side)
                if q % 2 == 0:
                    red += 0.6 * front * red_bulb
                else:
                    green += 0.6 * front * green_bulb
            if k == 1:                                      # at the porch: Porch Front in red and green stripes
                beat = (t * 1.6) % 1
                pf = m['Porch Front'] * (0.3 + 0.25 * np.exp(-beat / 0.2))
                red += pf * (pi % 4 == 0)
                green += pf * (pi % 4 == 2)
            # the house just reached is decorated during the refrain
            lo, hi = sorted((R[k + 1], R[k + 2]))
            here = ((d >= lo - 40) & (d <= hi + 120)) * house
            t0, t1 = section_span(s)
            deco = np.maximum(deco, 0.42 * here * smoothstep(t0, t1, t))
        if s == 'tag':                                      # the whole house in twinkling red and green stripes
            t0 = BAR[89]
            age = t - t0
            reach = 500 * age
            near = smoothstep(reach + 60, reach - 60, np.abs(d - (x + SP))) * (house + side)
            u = smoothstep(0, 2.0, age)
            fill = near * dissolve(order, u, 0.1)
            moving = (np.floor((np.abs(d - (x + SP)) - 60 * age) / 24.0) % 2).astype(bool)   # stripes rolling outward
            red += 0.6 * fill * moving * (0.4 + 0.6 * tw(t, 0.9))
            green += 0.6 * fill * ~moving * (0.4 + 0.6 * tw(t, 0.9))
            rg += 0.3 * fill
            wh += 0.02 * fill
            for e in recent:
                ag = t - e['t']
                if e['s'] == 'tag' and 0 <= ag < 2:
                    rr = ring(d, x + SP, 300 * ag, 10) * np.exp(-ag / 0.9) * (house + side)
                    if e['k'] % 2:
                        red += 0.7 * rr
                    else:
                        green += 0.7 * rr
        for sh, cr in shells:
            shell, rgg, emb = sh(d, t)
            if shell.any() or rgg.any() or emb.any():
                gold += 0.5 * shell
                if cr:
                    red += 1.2 * rgg
                else:
                    green += 1.2 * rgg
                rg += 1.6 * emb
        # each pixel takes its stronger colour, so red and green never mix
        mask = red >= green
        fr = light(RED, np.clip(red, 0, 1) * mask) + light(GREEN, np.clip(green, 0, 1) * ~mask)
        g = gl(t, np.clip(rg, 0, 0.8))
        pick = gl.pick(t, 2)
        fr += np.where(pick[:, None] == 0, light(RED, g), light(GREEN, g))
        fr += light(GOLD, np.clip(gold, 0, 0.6))
        fr += light(WHITE, 0.7 * snow(t, np.clip(wh, 0, 0.3)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A village band. Oom-pah: tuba and plucked basses on the beats, the piano's pah between, tambourine on the jig's
    six quavers (struck on the beats). The tune takes a new colour each verse: violins (spiccato, as fiddlers play a
    jig), clarinet with flute, oboe over pizzicato strings and the harp, then trumpets and violins together in F;
    our held chord notes are on horns from the third verse. The refrains are broad, in common time: trumpets and
    violins on the tune, horns and violas on our harmony, trombones under, bass drum on one and three, a crash on
    the first "Love", tubular bells on each refrain's last note. Every short note uses the recorded staccato or
    spiccato; only notes of half a second or more are held."""
    H = House(G)
    o = Orchestra(M, level=1.5, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.3, 'keys')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.26, 'bells')
    o.bus('kit', 0.34, 'kit')
    tamb = M.hits('VSCO 1 Percussion/varWood/tambourine_up*.wav')
    tamb_d = M.hits('VSCO 1 Percussion/varWood/tambourine_down*.wav')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    def sec(t):
        return where(t + 1e-4)[0]

    WT, WP = walker(H)

    def pan_at(t):
        """The carollers' place on the house, as a stereo position."""
        return H.pan(float(np.interp(t, WT, WP)) + 26)

    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        pn = pan_at(t)
        if s == 'v0':
            blow('violins', m, t, dd, v + 4, pn, 0.6)
        elif s == 'v1':
            blow('clarinets', m, t, dd, v + 6, pn, 0.6)
            blow('flutes', m + 12 if m < 72 else m, t, dd, v - 4, pn, 0.35)
        elif s == 'v2':
            blow('oboes', m, t, dd, v + 8, pn, 0.6)
            o.play('harp', m, t, 0.4, v - 10, porch, 0.3)
        elif s == 'v3':
            blow('trumpets', m, t, dd, v + 4, pn, 0.5)
            blow('violins', m, t, dd, v, pn, 0.4)
        elif s == 'lift':
            blow('trumpets', m, t, dd, v, pn, 0.45)
        else:
            big = s in ('r3', 'tag')
            blow('trumpets', m, t, dd, v + (6 if big else 0), pn, 0.5)
            blow('violins', m, t, dd, v - 4, 0.25, 0.4)
            if s in ('r2', 'r3', 'tag'):
                blow('flutes', m + 12 if m < 72 else m, t, dd, v - 10, -0.3, 0.25)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        if s[0] == 'v' or s == 'lift':
            o.play('horns', m, t, max(dd * 0.97, 0.5), v - 16, -0.3, 0.3)
        else:
            blow('horns', m, t, dd, v - 4, -0.3, 0.45)
            blow('violas', m, t, dd, v - 10, -0.15, 0.3)
            if s in ('r1', 'r2', 'r3', 'tag'):
                blow('trombones', m - 12, t, dd, v - 12, 0.1, 0.28)
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        o.play('tuba', m, t, 0.1 if dd < 0.45 else dd * 0.9, v - 4, 0.0, 0.5)
        o.play('basses', m, t, 0.1, v - 10, 0.1, 0.35)
        if s[0] == 'r' or s == 'tag':
            o.play('cellos', m + 12 if m < 43 else m, t, 0.1 if dd < 0.45 else dd * 0.9, v - 14, -0.2, 0.25)
    for t, dd, m, v, h, _ in CHD:
        s = sec(t)
        M.add('piano', piano.play(m, v - 10, dur=min(dd, 0.2), release=0.12), t, 0.5, 0.15)
        if s == 'v2':
            o.play('violins', m + 12 if m < 60 else m, t, 0.1, v - 24, 0.3, 0.25)
    # the tambourine on the jig: struck on the beats, shaken lightly between
    for b in range(1, LAST):
        s, _ = where(BAR[b] + 1e-4)
        dur = BAR.get(b + 1, END) - BAR[b]
        if s in ('intro', 'v0', 'v1', 'v2', 'v3', 'lift'):
            n = int(round(dur / 0.2))
            for q in range(n):
                tt = BAR[b] + q * dur / max(n, 1)
                if q % 3 == 0:
                    M.add('kit', tamb_d.play(100 if q == 0 else 88), tt, 0.4, 0.3)
                elif s != 'intro' or b > 2:
                    M.add('kit', tamb.play(62), tt, 0.25, 0.3)
        elif s[0] == 'r' or s == 'tag':
            if dur > 1.0:                               # the common-time bars: bass drum on one and three
                o.hit('bass drum', BAR[b], 96, gain=0.35)
                o.hit('bass drum', BAR[b] + dur / 2, 84, gain=0.28)
    for name in ('r0', 'r1', 'r2', 'r3'):
        t0, t1 = section_span(name)
        o.hit('crash', t0 + 0.0, 92 if name != 'r3' else 108, gain=0.25 if name != 'r3' else 0.35)
    for e in EVENTS:
        if e['s'] in ('r0', 'r1', 'r2') and e['k'] == e['n'] - 1:
            M.add('bells', bells.play(64, 96), e['t'], 0.45, porch)
        if e['s'] == 'r3' and e['d'] > 0.5:
            o.hit('timpani', e['t'], 104, pitch=0, gain=0.3)
    o.hit('cymbal swell', BAR[67] - 0.6, 96, gain=0.25)
    o.hit('timpani roll', BAR[91], 100, pitch=1, gain=0.35)
    o.hit('crash', BAR[91], 104, gain=0.35)
    M.add('bells', bells.play(65, 100), BAR[91], 0.5, porch)
