"""Carol of the Bells: Leontovych's Shchedryk, his four voices note for note, as rings of icy light from the porch.

Every note of the four-note ostinato is a bell struck at the centre of Porch Front: a ring of light leaves the strike
both ways along the roofline, round the porch corners, down Porch Left and Porch Right towards the street and out along
the wings to the two ends, white for B flat, ice for A, blue for G, so the rings follow one another out across the
house as the bells repeat; from the second time through each ring leaves a wake of glitter. The altos' long falling
line (G, F, E flat, D) spreads twinkling blue frost along the two wings from the porch outwards behind a bright ice edge,
a little less far with each step down, and their pulses glitter over the wings. The tenors are the warm voice, a red
theatre chase on Porch Left and Porch Right, the two runs that come forward from the porch, stepping towards the street
on every note, and the basses twinkle on Side and glitter on every pulse.

When the sopranos climb to D the far porch glitters white, and the altos take over the bells, ringing out from the
middles of the wings. The sopranos' falling phrases drop down the porch runs as comets with glittering tails, high notes
far back and low notes near the front, while the basses ring the ostinato in red. Then the rising scales run along the
wings, from the outer end of Left and the free end of Right towards the porch, and the second time up the porch runs.
Leontovych's body plays three times, soft, fuller, then full, with the house brighter and more of it red each time,
silver glitter falling over it the third time. At the end the voices hold their G under a twinkling frost that melts
away pixel by pixel, the last bells strike slowly at the porch, and the final G is
one white point of light on Porch Front that goes out.

The notes are Leontovych's (carol_of_the_bells.notes, checked against the SATB score in Wikipedia's "Shchedryk (song)"
article, transcribed to carol_of_the_bells.musicxml and timed into carol_of_the_bells.score.json). There is no choir in
the sample library, so the voices are played on instruments: glockenspiel and harp ring the sopranos' bells at first,
strings carry the voices, and the third time the full orchestra comes in with brass, timpani and tubular bells. No
words: the English lyrics are still in copyright. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_times, decay, held, part, porch_light
from pixelhome.fx import DT, Flicker, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle, comet, dissolve, marquee, rank
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH01'
TITLE = 'Carol of the Bells'
KIND = 'show'
DESCRIPTION = ("Leontovych's Shchedryk, the tune behind Carol of the Bells, note for note in icy white, blue and red: "
               "every bell rings out from the porch across the house, each voice in its own place.")

EX = excerpt(__file__)
BAR = bar_times(EX)
END = EX['seconds']
D = round(END + 1.2, 2)
S, A, T, B = (part(EX, p) for p in ('S', 'A', 'T', 'B'))
PASSES = [(2, 0.6), (34, 0.82), (66, 1.0)]      # first bar of each time through, and how bright it plays
ENDING = 97

WHITE = hexc('#f4faff')
ICE = hexc('#8fd8ff')
BLUE = hexc('#2060ff')
DEEP = hexc('#061a5c')
RED = hexc('#ff1030')
SILVER = hexc('#b8c8dc')
TONE = {70: WHITE, 69: ICE, 67: BLUE, 58: WHITE, 57: ICE, 55: BLUE}     # the ostinato's three notes


def bar_of(t):
    ks = sorted(BAR)
    i = int(np.searchsorted([BAR[k] for k in ks], t + 1e-6, side='right')) - 1
    return ks[max(i, 0)]


def where(b):
    """(pass index or None, bar within the pass 0..30, or -1 for the first ending's bar)."""
    for k, (b0, _) in enumerate(PASSES):
        if b0 <= b < b0 + 31:
            return k, b - b0
        if b == b0 + 31 and k < 2:
            return k, -1
    return None, None


def energy(t):
    k, _ = where(bar_of(t))
    return PASSES[k][1] if k is not None else (0.6 if bar_of(t) < 2 else 0.8)


def tagged(notes, rows):
    """Notes that fall in the given rows (bars within a pass)."""
    out = []
    for n in notes:
        k, r = where(bar_of(n[0]))
        if k is not None and r in rows:
            out.append(n)
    return out


# The balls are three hand bells: the four-note ostinato is passed round them a note each, white, ice and blue. The altos
# toll all three, the sopranos' falls and scales run down and up them, and the tenors glow red inside.
BALL_GLOW = [BLUE, ICE]
BALLS = [(0, balls.toll('S', [WHITE, ICE, BLUE], 0.5, turn=True), balls.stars([BLUE], 0.3, 0.55))]
for _b, _e in PASSES:
    BALLS += [
        (BAR[_b], balls.toll('S', [WHITE, ICE, BLUE], 0.55, 0.8 + 0.2 * _e, turn=True), balls.stars([BLUE], 0.3, 0.5),
         balls.glitter(WHITE, 0.05 * _e)),
        (BAR[_b + 15], balls.toll('A', [ICE, WHITE, BLUE]), balls.shower('S', WHITE, 0.3)),
        (BAR[_b + 19], balls.ripple('S', [WHITE, ICE], up=False), balls.ember([RED], 1.0, 'B')),
        (BAR[_b + 23], balls.climb('S', [BLUE, ICE, WHITE]), balls.shower('S', WHITE, 0.25)),
        (BAR[_b + 27], balls.ripple('S', [WHITE, ICE, BLUE]), balls.ember([RED], 1.0, 'T'), balls.glitter(SILVER, 0.08 * _e))]
BALLS += [(BAR[ENDING], balls.stars([ICE, WHITE], 0.55, 0.9), balls.toll('T', [RED], 0.4, 0.7)),
          (BAR[ENDING + 3], balls.toll('S', [WHITE], 1.2))]


def render(G, seed=1):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    d, m, u = H.d, H.m, H.u
    from_porch = np.abs(d - H.porch)
    wings = m['Left'] + m['Right']
    sides = m['Porch Left'] + m['Porch Right']
    # how far each wing pixel is from its porch corner, 0..1 (inner = near the porch)
    inner = np.where(m['Left'] > 0, 1 - u, np.where(m['Right'] > 0, u, 0.0))
    back = H.back                                    # 0 at the street, 1 at the back of the porch
    glitter = Flicker(rng, G.N, 3.0, 9.0)
    twinkle = Flicker(rng, G.N, 0.4, 1.5)
    gl_sets = [rng.random(G.N) < 0.4 for _ in range(len(S))]
    gl = Glitter(G.N, seed + 1, rate=12.0)
    frost = Twinkle(G.N, seed + 2, rate=1.1)
    order = rank(G.N, seed + 3)
    pi = G.pi
    # along the porch runs from the back of the porch to the street, by path index, for the tenors' chase
    run_pi = np.where(m['Porch Left'] > 0, -pi, pi)

    # who rings the bells when: the sopranos (from the porch), altos (from the wing middles), basses and tenors (red)
    ring_rows = set(range(0, 15)) | set(range(27, 31)) | {-1}
    s_bells = [n for n in S if bar_of(n[0]) < 2 or where(bar_of(n[0]))[1] in ring_rows or bar_of(n[0]) >= ENDING]
    a_bells = tagged(A, set(range(15, 19)))
    b_bells = tagged(B, set(range(19, 23)))
    t_bells = tagged(T, set(range(23, 27))) + [n for n in T if bar_of(n[0]) >= ENDING]
    s_high = tagged(S, set(range(15, 19)))
    s_fall = tagged(S, set(range(19, 23)))
    s_scale = tagged(S, set(range(23, 27)))
    a_long = [n for n in A if n[1] > 0.9]           # the altos' held notes
    a_pulse = tagged(A, set(range(11, 15)) | set(range(19, 23)))
    t_long = [n for n in T if n[1] > 0.9 and bar_of(n[0]) < ENDING]
    t_pulse = tagged(T, set(range(11, 15)) | set(range(19, 23)))
    b_pulse = tagged(B, set(range(11, 19)))
    b_long = [n for n in B if n[1] > 0.9]
    a_held, t_held, b_held = held(t_all, a_long, 0.3), held(t_all, t_long, 0.3), held(t_all, b_long, 0.4)
    a_pl, t_pl, b_pl = (decay(t_all, [n[0] for n in x], 0.18) for x in (a_pulse, t_pulse, b_pulse))
    starts = lambda x: np.array([n[0] for n in x])

    def note_at(notes, t):
        i = int(np.searchsorted(starts(notes), t + 1e-6, side='right')) - 1 if notes else -1
        return notes[i] if i >= 0 else None

    def rings(fr, notes, t, origin_d, colour=None, speed=650.0, life=2.4, width=24.0, lv=1.0, wake=0.0):
        st = starts(notes)
        lo = np.searchsorted(st, t - life)
        hi = np.searchsorted(st, t + 1e-6, side='right')
        for n in notes[lo:hi]:
            age = t - n[0]
            r = speed * age
            c = colour if colour is not None else TONE.get(n[2], WHITE)
            for o in origin_d:
                dist = np.abs(d - o)
                shape = np.exp(-((dist - r) / width) ** 2) + 0.2 * np.exp(-((dist - r + 40) / 50) ** 2) * (dist < r)
                fr += light(c, lv * np.exp(-age / 1.3) * shape)
                if wake:
                    trail = (dist < r) * np.exp(-(r - dist) / 70.0) * np.exp(-age / 0.9)
                    fr += light(c, lv * gl(t, wake * trail, 2.0))

    t_last = S[-1][0]
    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        e = energy(t)
        k, r = where(b)
        fr = light(DEEP, (0.07 + 0.05 * e) * (1 + 0.15 * twinkle(t)))
        if b >= ENDING:
            # the held G under an icy glow, the last bells slow at the porch, the final point of light
            g = smoothstep(BAR[ENDING], BAR[ENDING] + 0.4, t)
            u = 1 - smoothstep(BAR[ENDING], BAR[ENDING + 3], t)          # the frost melts away pixel by pixel
            fr += light(ICE, (0.12 + 0.55 * frost(t, 0.5)) * g * dissolve(order, u, 0.1))
            fr += light(WHITE, 0.8 * gl(t, 0.25 * g * u))
            tb = [n for n in t_bells if n[0] <= t]
            fr += light(RED, 0.6 * decay(np.array([t]), starts(t_bells), 0.25)[0] * marquee(run_pi, len(tb), 4, 1) * sides)
            rings(fr, [n for n in S if n[0] >= BAR[ENDING + 3] and n[0] < t_last], t, [H.porch], lv=0.9)
            if t >= t_last:
                a = t - t_last
                fade = 1 - smoothstep(0, D - t_last, a)
                fr = fr * (1 - smoothstep(0, 0.6, a)) + light(WHITE, 0.9 * fade * np.exp(-(from_porch / 14) ** 2))
            out[f] = fr
            continue
        # the bells: rings from wherever the ostinato is, a glittering wake behind them from the second time
        wk = (0.0, 0.35, 0.55)[k] if k is not None else 0.0
        rings(fr, s_bells, t, [H.porch], lv=0.75 + 0.3 * e, wake=wk)
        rings(fr, a_bells, t, [H.mid('Left'), H.mid('Right')], ICE, lv=0.8 * e, wake=wk)
        rings(fr, b_bells, t, [H.a['Porch Front'], H.b['Porch Front']], RED, speed=500, lv=0.9 * e, wake=wk)
        rings(fr, t_bells, t, [H.a['Porch Front'], H.b['Porch Front']], RED, speed=500, lv=0.8 * e, wake=wk)
        # altos: frost spreading out along the wings from the porch, the higher the note the further, its edge bright
        n = note_at(a_long, t)
        if n is not None and a_held[f] > 0.01:
            ext = np.clip((n[2] - 58) / 10.0, 0.2, 1.0)
            fill = smoothstep(ext + 0.04, ext - 0.04, inner) * wings
            edge = np.exp(-((inner - ext) / 0.03) ** 2) * wings
            fr += light(BLUE, e * a_held[f] * (0.12 * fill + 0.7 * frost(t, 0.45) * fill))
            fr += light(ICE, 0.7 * e * a_held[f] * edge)
        fr += light(ICE, 0.9 * e * gl(t, 0.5 * a_pl[f] * wings))
        # tenors: a red theatre chase on the porch runs, stepping out towards the street on every note
        if k is not None:
            tn = note_at(T, t)
            step = T.index(tn) if tn is not None else 0
            chase = marquee(run_pi, step, 4, 1) * sides
            warm = RED if (k > 0 or t_pl[f] > 0) else ICE
            fr += light(warm, (0.45 * t_held[f] + 0.6 * t_pl[f]) * e * chase)
            fr += light(warm, 0.08 * (t_held[f] + t_pl[f]) * e * sides)
        # basses on Side: a slow twinkle, glittering on every pulse
        fr += light(BLUE, 0.6 * b_held[f] * e * frost(t, 0.5) * m['Side'])
        fr += light(WHITE, 0.8 * e * gl(t, 0.6 * b_pl[f] * m['Side']))
        # sopranos on high: the far porch glitters
        n = note_at(s_high, t)
        if n is not None and t - n[0] < 0.6:
            a = t - n[0]
            i = S.index(n)
            fr += light(WHITE, (0.9 * np.exp(-a / 0.25)) * e * m['Porch Front'] * (gl_sets[i] + 0.3 * (glitter(t) > 0.6)))
        # the falling phrases: drops down the porch runs, high notes far back
        n = note_at(s_fall, t)
        if n is not None and t - n[0] < 0.7:
            a = t - n[0]
            y = np.clip((n[2] - 64) / 16.0, 0, 1)
            core, tail = comet(back, y, 0.25, -1, 0.04)
            fr += light(WHITE, e * np.exp(-a / 0.35) * (0.95 * core + 0.6 * tail * (0.3 + 0.7 * gl(t, 0.7, 1.5))) * sides)
            if n[2] >= 77:
                fr += light(WHITE, 0.7 * e * np.exp(-a / 0.3) * m['Porch Front'])
        # the scales: up the wings towards the porch, the second time up the porch runs
        n = note_at(s_scale, t)
        if n is not None and t - n[0] < 0.5:
            a = t - n[0]
            y = np.clip((n[2] - 62) / 12.0, 0, 1)
            second = r in (25, 26)
            if second:
                pos = np.exp(-((back - y) / 0.08) ** 2) * sides
            else:
                pos = np.exp(-(((1 - inner) - (1 - y)) / 0.07) ** 2) * wings
            fr += light(ICE if n[2] < 72 else WHITE, 0.95 * e * np.exp(-a / 0.3) * pos)
        # the third time: silver glitter falling over everything
        if k == 2:
            fr += light(SILVER, 0.7 * gl(t, 0.05))
        out[f] = fr
    # start out of darkness
    out *= smoothstep(0, 0.4, t_all)[:, None, None]
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """Glockenspiel and harp ring the sopranos' bells the first time; strings carry the four voices throughout
    (sopranos on violins, altos on violas, tenors on cellos, basses on cellos and basses), with horns under the tenors
    and altos the second time. The third time is the full orchestra: trumpets on the sopranos' high phrases, trombones
    and tuba, timpani on the basses, tubular bells every four bars, a bass drum under the falling phrases. The last
    G is held with a timpani roll and a single tubular bell."""
    H = House(G)
    o = Orchestra(M, level=2.1, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.32, 'bells')
    porch, left, right = H.pan_run('Porch Front'), H.pan_run('Left'), H.pan_run('Right')

    def pass_of(t):
        k, _ = where(bar_of(t))
        return k if k is not None else (0 if bar_of(t) < 2 else 3)

    for t, dd, m, v, h, _ in S:
        p = pass_of(t)
        r = where(bar_of(t))[1]
        if p == 0 or bar_of(t) < 2:
            o.play('glock', m, t, dd, v, porch, 0.45)
            o.play('harp', m - 12, t, dd, v - 8, porch, 0.35)
        elif p == 1:
            o.play('violins', m, t, dd * 0.9, v - 2, -0.2, 0.5)
            o.play('glock', m, t, dd, v - 14, porch, 0.25)
        elif p == 2:
            o.play('violins', m, t, dd * 0.9, v, -0.2, 0.55)
            o.play('flutes', m + 12, t, dd * 0.9, v - 18, -0.35, 0.22)
            if r is not None and 15 <= r < 23:
                o.play('trumpets', m, t, dd * 0.88, v, porch, 0.45)
            o.play('glock', m, t, dd, v - 16, porch, 0.2)
        else:                                       # the ending
            o.play('glock', m, t, dd, v - 6, porch, 0.4)
            o.play('violins', m, t, dd, v - 10, -0.2, 0.4)
    for t, dd, m, v, h, _ in A:
        p = pass_of(t)
        o.play('violas', m, t, max(dd * 0.95, 0.12), v - 6, left, 0.5)
        if p >= 1 and dd > 0.9:
            o.play('horns', m, t, dd, v - 14, left * 0.5, 0.3)
        if p == 2:
            o.play('clarinets', m, t, max(dd * 0.9, 0.12), v - 12, left * 0.6, 0.25)
    for t, dd, m, v, h, _ in T:
        p = pass_of(t)
        o.play('cellos', m, t, max(dd * 0.95, 0.12), v - 4, right * 0.5, 0.5)
        if p >= 1 and dd > 0.9:
            o.play('horns', m, t, dd, v - 10, right * 0.5, 0.35)
        if p == 2:
            o.play('trombones', m, t, max(dd * 0.9, 0.15), v - 12, 0.15, 0.3)
    for t, dd, m, v, h, _ in B:
        p = pass_of(t)
        o.play('cellos', m, t, max(dd * 0.95, 0.12), v - 6, right, 0.35)
        o.play('basses', m - 12 if m >= 40 else m, t, max(dd * 0.95, 0.15), v - 6, right, 0.45)
        if p == 2:
            o.play('tuba', m - 12 if m >= 45 else m, t, max(dd * 0.9, 0.2), v - 10, 0.0, 0.35)
            if dd >= 0.3 or abs(t - BAR.get(bar_of(t), -9)) < 0.01:
                pc = (m - 2) % 12                   # the timpani sample is a D
                o.hit('timpani', t, min(118, v + 6), pitch=pc - 12 if pc > 6 else pc, gain=0.3)
    # tubular bells every four bars from the second time on, on G
    for b in range(PASSES[1][0], ENDING, 4):
        M.add('bells', bells.play(67, 92), BAR[b], 0.5, porch)
    # the third time: the swell into it, the crash, the bass drum under the falling phrases
    b3 = PASSES[2][0]
    o.hit('cymbal swell', BAR[b3] - 1.6, 104, gain=0.35)
    o.hit('timpani roll', BAR[b3] - 1.4, 100, pitch=0, gain=0.3)
    o.hit('crash', BAR[b3], 112, gain=0.45)
    for r in range(19, 27):
        o.hit('bass drum', BAR[b3 + r], 112, gain=0.5)
    o.hit('crash', BAR[b3 + 19], 104, gain=0.3)
    # the end: a roll under the held G, one bell for the last note
    o.hit('timpani roll', BAR[ENDING], 84, pitch=0, gain=0.25)
    M.add('bells', bells.play(67, 100), S[-1][0], 0.6, porch)
