"""We Wish You a Merry Christmas: the West Country carol as a waltz, five times through, the house a party in red and
green with fireworks for every New Year.

The house is strung with party bulbs, red and green by turns, twinkling, the outer ends swelling on every bar's oom and
glitter sparkling on Porch Front on the pah-pahs. The verse's three rising "We wish you a merry Christmas" phrases take
the three runs that face the street in turn, Left, Porch Front, then Right: every note fires a comet along the run from
its outer end, trailing glitter, and the run fills bulb by bulb behind it. "And a happy New Year" launches fireworks up
from the ends of the house, and "Year" bursts a big one over the porch, a ring of the other colour spreading over the
whole house and falling away as glitter.

In the refrain the good tidings are carried to the door: "Good tidings we bring to you and your kin" marches a red,
green and white theatre chase up Porch Left and Porch Right, a step a note; "good tidings for Christmas" fills Porch
Front with red, sparkling pixels coming on at random, with a burst of white glitter on the high "Christ-"; "and a
happy New Year" sets off fireworks along the house, a burst a note, until "Year" throws glitter over all of it. The
verses alternate red and green (green for the figgy pudding), and in "We won't go until we get some" every note stamps
the house, wings and porch by turns, in a flash of glitter. A two-bar lift races comets in from both ends, the last
time through is a step higher with Side joining in, and the last chord holds the house in turning candy stripes.

The music is our arrangement of the tune (we_wish_you.notes, transcribed to we_wish_you.musicxml and timed into
we_wish_you.score.json): a waltzing band, tuba and pizzicato on the oom, piano and pizzicato on the pah-pah, the tune
on violins, then clarinet, oboe and bassoon, trumpets for the stamping verse and everyone for the last.
render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, by_bar, decay, onsets, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank

CODE = 'CH04'
TITLE = 'We Wish You a Merry Christmas'
KIND = 'show'
DESCRIPTION = ("The carol as a waltz, five times through, in party red and green: comets race along the house on "
               "every rising phrase, a marquee carries the good tidings to the door, and every New Year is fireworks.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [2, 18, 34, 50, 67]                       # where each time through starts (bars in we_wish_you.notes)
LIFT, LAST = 66, 82
STARTS = sorted([('intro', 1), ('lift', LIFT)] + [(f'v{i}', b) for i, b in enumerate(VERSES)], key=lambda s: s[1])

RED = hexc('#ff1208')
GREEN = hexc('#00d040')
WHITE = hexc('#fff2dc')
GOLD = hexc('#ffb020')
VCOL = [RED, GREEN, RED, GREEN, RED]
EMBERS = np.array([RED, GREEN, GOLD, RED, GREEN])


def OTHER(c):
    return GREEN if c is RED else RED


STREET = ['Left', 'Porch Front', 'Right']


def events():
    """What each note does: (t, d, kind, args)."""
    out = []
    for b, notes in sorted(by_bar(MEL, bar_of).items()):
        name, p = sections(STARTS, b)
        if name == 'intro':                         # the opening upbeat
            out += [(n[0], n[1], 'upbeat', dict(v=0)) for n in notes]
            continue
        if name == 'lift':
            continue
        v = int(name[1:])
        for i, n in enumerate(notes):
            last_in_bar = i == len(notes) - 1 and len(notes) > 1
            if p < 6:                               # the three rising phrases
                bars = [by_bar(MEL, bar_of).get(b - (p % 2) + q, []) for q in (0, 1)]
                out.append((n[0], n[1], 'strike', dict(run=STREET[p // 2], v=v, stamp=v == 3, k=len(out),
                                                        i=i + (len(bars[0]) if p % 2 else 0),
                                                        n=len(bars[0]) + len(bars[1]))))
            elif p < 8:                             # and a happy New Year
                if p == 7 and i == 0:
                    out.append((n[0], n[1], 'year', dict(v=v)))
                elif p == 7:
                    out.append((n[0], n[1], 'upbeat', dict(v=v)))
                else:
                    out.append((n[0], n[1], 'gold', dict(run=STREET[i % 3], v=v)))
            elif p < 12:                            # good tidings we bring to you and your kin
                out.append((n[0], n[1], 'carry', dict(v=v, p=p, i=i, n=len(notes))))
            elif p < 14:                            # good tidings for Christmas
                out.append((n[0], n[1], 'fill', dict(v=v, p=p, i=i, n=len(notes), high=n[2] >= 74)))
            else:                                   # and a happy New Year
                kind = 'burst' if p == 15 and i == 0 else 'upbeat' if p == 15 else 'stripes'
                out.append((n[0], n[1], kind, dict(v=v)))
    return out


EVENTS = events()


# The balls are party lights: a waltz turning a third at a time in the verses, fireworks on every New Year, and in the
# refrain the good tidings climb them.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.toll('Mel', [RED, GREEN], 0.4, turn=True), balls.glitter(WHITE, 0.05))]
for _k, _v in enumerate(VERSES):
    _a, _b = (GREEN, RED) if _k % 2 else (RED, GREEN)
    BALLS += [(BAR[_v], balls.spin([_a, WHITE, _b], balls.beats(BAR, _v, 3), 6), balls.shower('Mel', WHITE, 0.2)),
              (BAR[_v + 6], balls.burst('Mel', [_a, GOLD], 0.6), balls.stars([_b], 0.4, 0.5), balls.shower('Mel', GOLD, 0.5), balls.trio('together', cols=[RED, GREEN, GOLD]))]
    if _k < 4:
        BALLS += [(BAR[_v + 8], balls.climb('Mel', [GREEN, WHITE, RED]), balls.glitter(WHITE, 0.05), balls.trio('answer')),
                  (BAR[_v + 14], balls.burst('Mel', [GOLD, _b], 0.6), balls.shower('Mel', WHITE, 0.5))]
BALLS += [(BAR[LIFT], balls.rise([RED, GREEN], WHITE), balls.glitter(WHITE, 0.12)),
          (BAR[VERSES[4] + 8], balls.spin([RED, WHITE, GREEN, WHITE], balls.beats(BAR, 75, 3), 8, 0.8), balls.glitter(WHITE, 0.12)),
          (BAR[LAST], balls.burst([BAR[LAST]], [GOLD], 1.2), balls.glitter([RED, GREEN, WHITE], 0.25))]


def render(G, seed=4):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    from_porch = np.abs(d - H.porch)
    oom = decay(t_all, onsets(BASS), 0.35)
    pah = decay(t_all, onsets(CHD), 0.15)
    tw = Twinkle(G.N, seed, rate=0.7)
    gl = Glitter(G.N, seed + 1, rate=8.0)
    pop = Glitter(G.N, seed + 2, rate=12.0)
    order = rank(G.N, seed)
    k_bulb, bulb = H.bulbs(12.0, 5.0)
    alt = (k_bulb % 2 == 0)
    party = np.where(alt[:, None], RED, GREEN)
    ends = np.clip(1 - j / 0.2, 0, 1) * (j >= 0) + m['Side']
    stripe_k = np.floor(d / 24.0).astype(int)
    # where each run's comets start and which way they go (from the outer end in towards the porch)
    launch = {'Left': (H.a['Left'], 1), 'Right': (H.L, -1)}
    # the fireworks: "and a happy New Year" launches from the ends; the refrain's New Year bursts along the house
    shows = []
    spots = [H.mid('Left'), H.porch, H.mid('Right'), H.a['Left'] + 30, H.L - 60, H.mid('Porch Left'),
             H.mid('Porch Right')]
    for (t0, dd, kind, a) in EVENTS:
        if kind == 'gold':
            left = len(shows) % 2 == 0
            shows.append((Firework(t0, H.a['Left'] if left else H.L, spots[0] if left else spots[2], rise=0.35,
                                   reach=90, life=1.2), VCOL[a['v']]))
        elif kind in ('year', 'burst'):
            shows.append((Firework(t0 - 0.3, H.a['Porch Front'], H.porch, rise=0.3, reach=H.L, speed=600,
                                   life=2.2), OTHER(VCOL[a['v']])))
        elif kind == 'stripes':
            at = spots[int(rng.integers(len(spots)))]
            shows.append((Firework(t0, at, at, rise=0.01, reach=110, life=1.1), [RED, GREEN, GOLD][len(shows) % 3]))
    lit = {}                                        # how far each run has filled in the verse, and in what colour
    starts = np.array([e[0] for e in EVENTS])
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        name, p = sections(STARTS, b)
        v = int(name[1:]) if name.startswith('v') else (0 if name == 'intro' else 4)
        # the party bulbs, twinkling, the ends swelling on the oom, glitter on the pah-pahs
        lvl = (0.03 + 0.3 * tw(t, 0.25)) * bulb + (0.4 * oom[f]) * bulb * ends
        fr = party * lvl[:, None]
        fr += light(WHITE, 0.7 * gl(t, 0.18 * pah[f] * m['Porch Front']))
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        if name == 'lift':                          # comets race in from both ends
            u = smoothstep(BAR[LIFT], BAR[LIFT + 1], t)
            for head, way in ((H.a['Left'] + u * (H.porch - H.a['Left']), 1), (H.L - u * (H.L - H.porch), -1)):
                core, tail = comet(d, head, 90.0, way, 4.0)
                fr += light(RED, core + 0.7 * tail * (0.4 + 0.6 * gl(t, 0.7, sharp=1)))
            lit.clear()
        recent = [e for e in EVENTS[max(0, k - 14):k + 1] if e[0] <= t]
        carries = [e for e in recent if e[2] == 'carry']
        for (t0, dd, kind, a) in recent:
            if kind == 'carry' and t0 != carries[-1][0]:      # only the latest step of the chase
                continue
            age = t - t0
            strike = np.exp(-age / 0.3)
            col = VCOL[a['v']]
            side = m['Side'] if a['v'] == 4 else 0
            if kind == 'strike':
                if a['stamp']:                      # we won't go: wings and porch stamp by turns, in glitter
                    runs = (m['Left'] + m['Right']) if a['k'] % 2 else (m['Porch Front'] + m['Porch Left'] +
                                                                       m['Porch Right'])
                    if age < 0.5:
                        c = col if a['k'] % 2 else OTHER(col)
                        fr += light(c, 0.75 * strike * (runs + side) * bulb)
                        fr += light(WHITE, pop(t, 0.5 * strike * (runs + side)))
                else:
                    run = a['run']
                    n_in, i_in = a['n'], a['i']
                    lit[run] = (a['v'], (i_in + 1) / n_in)
                    if age < 0.7:                   # a comet along the run, trailing glitter
                        u = min(age / 0.45, 1.0)
                        if run == 'Porch Front':
                            heads = [(H.a[run] + u * H.porch_half, 1), (H.b[run] - u * H.porch_half, -1)]
                        else:
                            a0, way = launch[run]
                            span = H.b[run] - H.a[run]
                            heads = [(a0 + way * u * span, way)]
                        for head, way in heads:
                            core, tail = comet(d, head, 50.0, way, 3.0)
                            fade = np.exp(-max(age - 0.45, 0) / 0.12)
                            fr += light(WHITE, 0.9 * core * fade * (m[run] + side))
                            fr += light(col, 0.9 * fade * (m[run] + side) * tail * (0.35 + 0.65 * gl(t, 0.8, sharp=1.5)))
            elif kind == 'gold' and age < 0.5:
                fr += light(OTHER(col), 0.5 * strike * bulb * (j >= 0))
            elif kind == 'year':
                if age < 0.1:
                    lit.clear()
            elif kind == 'upbeat' and age < 0.4:
                fr += light(WHITE, 0.8 * gl(t, 0.4 * strike * m['Porch Front']))
            elif kind == 'carry' and age < 1.0:      # the good tidings march up the porch runs to the door
                steps_in = (a['p'] - 8) * 3 + a['i']
                grp = np.floor((1 - H.street) * 36).astype(int) - steps_in        # bands of the chase, moving to the door
                runs = m['Porch Left'] + m['Porch Right']
                cols = np.stack([RED, GREEN, np.zeros(3)])[grp % 3]
                fr += cols * ((0.6 + 0.4 * strike) * runs)[:, None]
                fr += light(WHITE, 0.8 * strike * runs * (grp % 3 == 2) * (H.back > 0.85))
                fr += light(col, 0.3 * (m['Left'] + m['Right']) * bulb)
            elif kind == 'fill' and age < 1.0:      # good tidings for Christmas: Porch Front fills with sparkle
                frac = ((a['p'] - 12) + (a['i'] + 1) / a['n']) / 2
                on = dissolve(order, frac, 0.05) * m['Porch Front']
                fr += light(RED, (0.5 + 0.3 * strike) * on * (0.6 + 0.4 * gl(t, 0.6, sharp=1)))
                fr += light(GREEN, 0.3 * (m['Porch Left'] + m['Porch Right']) * bulb)
                if a['high']:
                    fr += light(WHITE, pop(t, 0.7 * strike * m['Porch Front']))
            elif kind == 'burst' and age < 2.5:
                e = np.exp(-age / 0.9)
                fr += light(GOLD, 0.9 * pop(t, 0.45 * e))
        for run, (vv, frac) in lit.items():         # the verse's runs fill bulb by bulb and stay lit
            if run == 'Porch Front':
                filled = from_porch >= H.porch_half * (1 - frac)
            else:
                a0, way = launch[run]
                filled = (d - a0) * way <= frac * (H.b[run] - H.a[run]) + 1
            c = m[run] * filled + (m['Side'] if vv == 4 else 0)
            fr += light(VCOL[vv], 0.6 * c * bulb * (0.7 + 0.3 * tw(t, 0.6)))
        for fw, c in shows:                         # fireworks
            shell, rg, emb = fw(d, t)
            if shell.any() or rg.any() or emb.any():
                fr += light(GOLD, shell) + light(c, np.clip(1.3 * rg, 0, 1))
                fr += EMBERS[pop.pick(t, len(EMBERS))] * pop(t, np.clip(1.5 * emb, 0, 0.9), sharp=1.5)[:, None]
        if b >= LAST:                               # the last chord: candy stripes turning, then let go
            u = smoothstep(BAR[LAST], BAR[LAST] + 0.5, t) * (1 - smoothstep(END - 0.4, D, t))
            ph = int((t - BAR[LAST]) * 6)
            sk = (stripe_k + ph) % 2 == 0
            cand = np.where(sk[:, None], RED, GREEN) * (0.8 * (0.75 + 0.25 * tw(t, 0.6)))[:, None]
            fr = fr * (1 - u) + cand * u + light(WHITE, 0.6 * u * gl(t, 0.08))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A waltzing band: tuba and pizzicato basses on the oom, piano and pizzicato violins on the pah-pah. The tune is on
    violins in the first verse, clarinet with flute for the figgy pudding, oboe with bassoon
    an octave down for the third, trumpets for "We won't go" (with a bass drum on every downbeat), and everyone for the
    last, with sleigh bells. Horns take the refrain's harmony; a cymbal swells into the last time through."""
    H = House(G)
    o = Orchestra(M, level=2.15, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.32, 'keys')
    sleigh = M.hits('Percussion/Sleighbells_Hit*.wav')
    o.bus('kit', 0.4, 'kit')
    left, right, porch = H.pan_run('Left'), H.pan_run('Right'), H.pan_run('Porch Front')

    def verse(t):
        name, p = sections(STARTS, bar_of(t))
        return (0 if name == 'intro' else 4 if name == 'lift' else int(name[1:])), p
    for t, dd, m, v, h, _ in MEL:
        k, p = verse(t)
        pan = [left, porch, right, 0.0][min(p // 2, 3)] if p < 8 else porch
        if k == 0:
            o.play('violins', m, t, dd * 0.92, v - 2, pan, 0.5)
        elif k == 1:
            o.play('clarinets', m, t, dd * 0.9, v - 2, pan, 0.55)
            o.play('flutes', m + 12, t, dd * 0.9, v - 18, pan, 0.2)
        elif k == 2:
            o.play('oboes', m, t, dd * 0.9, v - 2, pan, 0.5)
            o.play('bassoons', m - 12, t, dd * 0.9, v - 8, pan, 0.4)
        elif k == 3:
            o.play('trumpets', m, t, dd * 0.85, v + 4, pan, 0.55)
        else:
            o.play('trumpets', m, t, dd * 0.88, v + 4, porch, 0.5)
            o.play('violins', m, t, dd * 0.92, v, 0.25, 0.42)
            o.play('glock', m, t, dd, v - 12, porch, 0.22)
    for t, dd, m, v, h, _ in HAR:
        o.play('horns', m, t, dd * 0.9, v - 6, -0.3, 0.42)
    for t, dd, m, v, h, _ in BASS:
        o.play('tuba', m, t, min(dd, 0.35) if dd < 1 else dd, v - 6, 0.0, 0.5)
        o.play('basses', m, t, 0.2 if dd < 1 else dd, v - 8, 0.1, 0.4)
        if verse(t)[0] == 3 and bar_of(t) >= VERSES[3]:
            o.hit('bass drum', t, 104, gain=0.45)
    for t, dd, m, v, h, _ in CHD:
        M.add('piano', piano.play(m, v - 16, dur=min(dd, 0.3), release=0.15), t, 0.5, 0.15)
        o.play('violins', m, t, 0.12, v - 22, -0.2, 0.22)
    for t in onsets(BASS + CHD):
        if bar_of(t) >= VERSES[4] and t < BAR[LAST]:
            M.add('kit', sleigh.play(86), t, 0.5, 0.2)
    o.hit('cymbal swell', BAR[LIFT] - 0.4, 100, gain=0.3)
    o.hit('crash', BAR[VERSES[4]], 104, gain=0.3)
    o.hit('timpani roll', BAR[LAST], 96, pitch=-5, gain=0.3)
