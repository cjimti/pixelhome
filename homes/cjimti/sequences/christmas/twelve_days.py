"""The Twelve Days of Christmas: Austin's tune in all twelve verses, every gift counted out along the house in red and
green, the list piling up verse by verse, and the five gold rings ringing out in gold every time.

Every gift has its own place on the roofline, a row of its own little lights: the partridge in its pear tree at the
middle of Porch Front (a green tree, a red bird), and the rest by turns either side of it, further out the later they
come, so the countdown in each verse sweeps in from the ends of the house to the porch: the two turtle doves just right
of the tree, the three French hens just left, then calling birds, gold rings, geese, swans, maids, ladies, lords and
pipers, out to the twelve drummers along Right. When a gift is sung its lights are counted out one by one along its
row, from the outer end in, so the street can count them, and each gift does its own thing while it is sung: the doves
coo (a slow swell), the hens peck (blinking by turns), the calling birds send out little rings, the geese each lay an
egg, the swans glide to and fro, the maids milk (half and half), the ladies twirl, the lords leap, the pipers trill
and the drummers strike on every note. After its verse a gift stays lit, low and twinkling, so the house fills up day
by day, and by the twelfth verse all seventy-eight gifts are along the roofline.

Each verse's "On the nth day of Christmas, my true love sent to me" has its own look, by turns a red and green theatre
chase along the three runs that face the street, comets racing in from both ends with glittering tails, bursts of
sparkle on Left, Porch Front and Right, and rings spreading from the porch, a step a note; on "sent to me" the day's
new gift comes in from the free end of Right as a comet in its colour and lands at its place in a burst. From the
fifth verse "five gold rings" is the gold moment: the five rings light one by one, each sending out a ring of gold,
and on "Rings" gold rings spread over the whole house from the porch and from every ring with gold glitter falling.
In the last verse Austin's flourish sends a ring from the porch on every note, and on the final "Tree" every gift on
the house blazes and glitters, then goes out from the ends in, leaving the partridge.

The music is our arrangement of Austin's tune (twelve_days.notes, transcribed to twelve_days.musicxml and timed into
twelve_days.score.json): an oom-pah band that grows verse by verse, the "On the nth day" lines passing from clarinet
to oboe, flute, violins, trumpet and on, and every gift with its own instrument each time it comes round (the doves on
clarinet, the hens on oboe, calling birds on flute, gold rings on trumpets and horns with tubular bells, geese on
bassoon, swans on cellos and harp, maids on violas, ladies on violins, lords on trombones, pipers on flute and piccolo,
drummers on horns with timpani), so the countdown can be heard as well as seen. render() and score() read the same
notes."""
import os
import runpy

import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, decay, onsets, part, porch_light
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, ring

CODE = 'CH15'
TITLE = 'The Twelve Days of Christmas'
KIND = 'show'
DESCRIPTION = ("All twelve verses, every gift counted out light by light along the house in red and green, the list "
               "piling up day by day until seventy-eight gifts line the roofline, and five gold rings ringing out in "
               "gold every time.")

EX = excerpt(__file__)
BAR = bar_times(EX)
_bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
PLAN = runpy.run_path(os.path.splitext(__file__)[0] + '.notes')['PLAN']      # (bar, verse, kind, gift)
INFO = {b: (v, k, g) for b, v, k, g in PLAN}
LASTBAR = max(INFO)

RED = hexc('#ff1208')
GREEN = hexc('#00d040')
GOLD = hexc('#ffb020')
WHITE = hexc('#fff2dc')
EGG = hexc('#fff0d0')
# each gift's colour: the right of the porch (2, 4, ... 12) and the left (3, 5, ... 11) alternate down each side
COL = {1: GREEN, 2: RED, 3: GREEN, 4: GREEN, 5: GOLD, 6: RED, 7: RED, 8: GREEN, 9: GREEN, 10: RED, 11: RED,
       12: GREEN}
RIGHT_ARM, LEFT_ARM = [2, 4, 6, 8, 10, 12], [3, 5, 7, 9, 11]
TREE_HALF, GAP = 30.0, 14.0


def bt(b):
    return BAR.get(b, 0.0)


def bar_at(t):
    return 1 if t < BAR[2] - 1e-6 else _bar_of(t)


def where(n):
    """(verse, kind, gift) of a note of the tune; the "On the" at the end of a "Tree" bar belongs to the next verse."""
    b = bar_at(n[0])
    v, k, g = INFO[b]
    if k == 'tree' and n[0] > bt(b) + 0.01:
        return v + 1, 'pickup', 0
    return v, k, g


def occurrences():
    """Every time each gift is sung: {gift: [(t0, t1, verse, tc)]}, tc the end of its counting (its first bar)."""
    occ = {g: [] for g in range(1, 13)}
    for v in range(1, 13):
        for g in range(1, 13):
            bars = [b for b, vv, k, gg in PLAN if vv == v and gg == g and k in ('gift', 'tree')]
            if bars:
                occ[g].append((bt(min(bars)), bt(max(bars) + 1), v, bt(min(bars) + 1)))
    return occ


OCC = occurrences()
VERSE_AT = sorted((bt(b), v) for b, v, k, g in PLAN if k == 'day')
INTRO = {v: [] for v in range(1, 13)}                 # the notes of each verse's "On the nth day ... sent to me"
for _n in MEL:
    _v, _k, _g = where(_n)
    if _k in ('pickup', 'day', 'sent') and _v <= 12:
        INTRO[_v].append(_n)
SENT = {v: [n for n in MEL if where(n)[:2] == (v, 'sent')] for v in range(1, 13)}
RINGS = [(o[0], o[3], o[2]) for o in OCC[5]]          # (five, rings, verse)
GOLDS = [n for n in MEL if where(n)[2] == 5 and n[2] >= 71 and any(o[0] < n[0] < o[3] - 0.01 for o in OCC[5])]
TREES = [n[0] for n in MEL if INFO[bar_at(n[0])][1] == 'tree' and abs(n[0] - bt(bar_at(n[0]))) < 0.01]
FINAL = bt(LASTBAR)
VEND = {v: bt(max(b for b, vv, k, g in PLAN if vv == v) + 1) for v in range(1, 13)}     # the end of each verse


def verse_at(t):
    v = 1
    for t0, vv in VERSE_AT:
        if t >= t0 - 0.25:
            v = vv
    return v


def zones(H):
    """Where each gift's lights are: {gift: (centres in counting order, from the outer end in; pitch)}."""
    c = H.porch
    out = {1: ([c], 2 * TREE_HALF)}
    for arm, way, length in ((RIGHT_ARM, 1, H.L - 6 - c), (LEFT_ARM, -1, c - 6)):
        pitch = (length - TREE_HALF - GAP * len(arm)) / sum(arm)
        s = TREE_HALF + GAP
        for k in arm:
            cs = [c + way * (s + (i + 0.5) * pitch) for i in range(k)]
            out[k] = (cs[::-1], pitch)
            s += k * pitch + GAP
    return out


# The balls count. On "On the nth day" each shows a twelfth more of its cups lit for every day gone by; each gift is a turn for
# the next ball; and the five gold rings circle all three.
BALL_GLOW = [RED, GREEN]
BALLS = [(0, balls.ripple('Mel', [RED, GREEN]), balls.glitter(WHITE, 0.05))]
for (_t, _n), (_a, _t0, _t1) in zip(VERSE_AT, [(k, min(n[0] for n in INTRO[k + 1]), VEND[k + 1]) for k in range(12)]):
    _gifts = SENT[_n][-1][0] + SENT[_n][-1][1]
    BALLS += [(_t0, balls.gather([RED, GREEN], 0.9, (_n - 1) / 12, _n / 12, 1.0), balls.shower('Mel', WHITE, 0.2)),
              (_gifts, balls.toll('Mel', [RED, GREEN, WHITE], 0.45, turn=True), balls.gather([RED, GREEN], 0.6, _n / 12, _n / 12), balls.shower('Mel', WHITE, 0.2))]
for _a, _b, _n in RINGS:
    BALLS += [(_a, balls.orbit([GOLD], 1.1, 2, 0.7, tail=2.2), balls.burst([n[0] for n in GOLDS], [GOLD], 0.9), balls.glitter(WHITE, 0.10),
               balls.trio('together', [n[0] for n in GOLDS], [GOLD, GOLD, GOLD])),
              (_b, balls.toll('Mel', [RED, GREEN, WHITE], 0.45, turn=True), balls.gather([RED, GREEN], 0.6, _n / 12, _n / 12), balls.shower('Mel', WHITE, 0.2))]
BALLS += [(FINAL, balls.burst([FINAL], [GOLD], 1.0), balls.gather([RED, GREEN], 0.9, 1.0), balls.glitter(WHITE, 0.16))]


def render(G, seed=12):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d = H.m, H.d
    N = G.N
    from_porch = np.abs(d - H.porch)
    facing = m['Left'] + m['Porch Front'] + m['Right']
    Z = zones(H)
    # which gift light each pixel belongs to
    cen, gif, idx, pit = [], [], [], []
    for g, (cs, p) in Z.items():
        for i, c in enumerate(cs):
            cen.append(c), gif.append(g), idx.append(i), pit.append(p)
    cen, gif, idx, pit = map(np.array, (cen, gif, idx, pit))
    near = np.argmin(np.abs(d[:, None] - cen[None, :]), axis=1)
    g_of, i_of, off = gif[near], idx[near], d - cen[near]
    u = off / pit[near]
    inzone = np.where(g_of == 1, np.abs(off) <= TREE_HALF, np.abs(u) <= 0.5)
    g_of = np.where(inzone, g_of, 0)
    spot = np.exp(-(u / 0.3) ** 2) * (g_of >= 2)
    bird = np.exp(-(off / 4.5) ** 2) * (g_of == 1)
    tree = np.clip(np.exp(-(off / 26.0) ** 2) - bird, 0, 1) * (g_of == 1)
    ringshape = np.exp(-((np.abs(u) - 0.2) / 0.08) ** 2) * (g_of == 5)
    cols = np.stack([COL.get(g, GREEN) for g in g_of])
    cols[(g_of == 1) & (bird > tree)] = RED
    masks = {g: (g_of == g) for g in range(1, 13)}
    centre_of = {g: float(np.mean(Z[g][0])) for g in Z}
    pi = G.pi.astype(int)
    # texture
    tw = Twinkle(N, seed, rate=0.6)
    gl = Glitter(N, seed + 1, rate=9.0)
    pop = Glitter(N, seed + 2, rate=14.0)
    trill = Glitter(N, seed + 3, rate=22.0)
    k_bulb, bulb = H.bulbs(9.0, 5.0)
    bed_col = np.where((k_bulb % 2 == 0)[:, None], RED, GREEN)
    first = {g: OCC[g][0][0] for g in OCC}
    occ_notes = {g: [[n for n in MEL if o[0] - 0.01 <= n[0] < o[1] - 0.01] for o in OCC[g]] for g in OCC}
    eighth = 30.0 / 138
    oom = decay(t_all, onsets(BASS), 0.3)
    wing = np.where(H.j >= 0, np.clip(1 - H.j / 0.45, 0, 1), 1.0)       # the wings and Side, fading towards the porch

    def over(fr, col, lvl):
        a = np.clip(lvl, 0, 1)
        return fr * (1 - a)[:, None] + light(col, a)

    for f in range(F):
        t = t_all[f]
        v = verse_at(t)
        grow = (v - 1) / 11.0
        listed = 0.36 + 0.14 * grow
        lv = np.zeros(N)                              # each pixel's gift light, perceptual
        extra = np.zeros(N)
        eggs = np.zeros(N)
        occupied = np.zeros(N)
        for g in range(1, 13):
            if t < first[g] - 0.01:
                continue
            k = max(i for i, o in enumerate(OCC[g]) if o[0] <= t + 0.01) if any(o[0] <= t + 0.01 for o in OCC[g]) else -1
            mg = masks[g]
            base = np.full(N, listed) if (k > 0 or t >= OCC[g][0][1]) else np.zeros(N)
            t0, t1, vv, tc = OCC[g][k]
            span = 0.0 if g == 1 else (0.45 * (tc - t0) if g == 5 else 0.85 * (tc - t0))
            n_items = len(Z[g][0])
            order = i_of
            popt = t0 + order / n_items * span
            started = (t >= popt) & mg
            hold = 1.0 if t < t1 else float(np.exp(-(t - t1) / 0.25))
            sung, lit_v = 1.0, 0.72
            if t < t1:
                target = sung
            elif t < VEND[vv]:
                target = lit_v + (sung - lit_v) * np.exp(-(t - t1) / 0.3)
            else:
                target = listed + (lit_v - listed) * np.exp(-(t - VEND[vv]) / 0.5)
            flash = np.exp(-np.maximum(t - popt, 0) / 0.18) * started
            lvl = np.where(started, np.maximum(base, target) + 0.5 * flash, base)
            act = hold if t >= t0 else 0.0
            if t >= t0 and t < VEND[vv] + 1.0:          # sparkle in the gift's row while it is sung, and after
                sp = 0.45 * act + 0.12 * (t < VEND[vv])
                extra += 0.8 * gl(t, sp * mg * (t >= popt), sharp=2.0)
            notes = occ_notes[g][k]
            ons = [n[0] for n in notes if n[0] <= t + 1e-6]
            age_n = t - ons[-1] if ons else 9.0
            kn = len(ons) - 1
            if g == 1:                                # the pear tree and its partridge
                tr_l = (0.25 + 0.55 * act) * (0.6 + 0.4 * tw(t, 0.6)) * tree
                lv += np.where(mg, tr_l + (0.3 + 0.15 * tw(t, 0.8) + 0.6 * act * (0.6 + 0.4 * np.exp(-age_n / 0.25)))
                               * bird, 0)
                if act > 0.05:
                    extra += 0.9 * gl(t, 0.5 * act * tree) * (g_of == 1)
                occupied += mg
                continue
            shape = ringshape if g == 5 else spot
            if act > 0.02:
                if g == 2:                            # the doves coo
                    lvl = lvl * (0.65 + 0.35 * np.sin(np.pi * 1.6 * (t - t0)) ** 2)
                elif g == 3:                          # the hens peck, by turns
                    lvl = lvl + 0.6 * act * np.exp(-age_n / 0.12) * ((order % 2) == (kn % 2))
                elif g == 4:                          # the calling birds call: little rings
                    r = min(age_n * 1.6, 0.5)
                    extra += 0.8 * act * np.exp(-age_n / 0.35) * np.exp(-((np.abs(u) - r) / 0.07) ** 2) * mg
                elif g == 6:                          # the geese lay
                    s = np.clip(age_n / 0.35, 0, 1)
                    eggs += act * (1 - s) * np.exp(-((np.abs(u) - 0.42 * s) / 0.06) ** 2) * (u > 0) * mg
                elif g == 7:                          # the swans glide
                    sh = 0.2 * np.sin(2 * np.pi * 0.9 * (t - t0) + order)
                    shape = np.where(mg, np.exp(-((u - sh) / 0.22) ** 2), shape)
                    extra += 0.6 * act * gl(t, 0.5 * np.exp(-((u + sh) / 0.3) ** 2) * mg)
                elif g == 8:                          # the maids milk, half and half
                    ph = int((t - t0) / eighth) % 2
                    shape = shape * np.where((u < 0) == bool(ph), 1.0, 0.2 * (1 - act) + 0.2)
                elif g == 9:                          # the ladies twirl
                    step = int((t - t0) * 12)
                    wide = np.exp(-(u / 0.4) ** 2) * mg
                    shape = np.where(mg, wide * (((pi + step) % 3) == 0) * act + shape * (1 - act), shape)
                elif g == 10:                         # the lords leap
                    hop = np.sin(np.pi * np.clip(age_n / 0.3, 0, 1)) * (1 if kn % 2 else -1)
                    shape = np.where(mg, np.exp(-((u - 0.28 * hop * act) / 0.24) ** 2), shape)
                elif g == 11:                         # the pipers trill
                    wide = np.exp(-(u / 0.4) ** 2) * mg
                    shape = np.where(mg, shape * (1 - act) + act * wide * (0.3 + 0.9 * trill(t, 0.5)), shape)
                elif g == 12:                         # the drummers strike
                    lvl = lvl + 0.6 * act * np.exp(-age_n / 0.1)
                    extra += 0.5 * act * np.exp(-age_n / 0.12) * pop(t, 0.6 * mg)
            lv += np.where(mg, lvl * shape * (0.7 + 0.3 * tw(t, 0.7)) * (1 + 0.25 * oom[f]), 0)
            occupied += mg * (base > 0) * np.clip(shape * 3, 0, 1)
            if t < t1 + 0.5 and t >= t0:
                occupied += mg * np.clip(shape * 3, 0, 1)
        occupied = np.clip(occupied, 0, 1)
        # the bed: red and green bulbs, twinkling low, where no gift is lit
        bed = ((0.16 + 0.05 * grow + 0.32 * tw(t, 0.35)) * bulb + 0.55 * oom[f] * bulb * wing) * (1 - occupied)
        bed = bed * smoothstep(0, 1.0, t)
        fr = bed_col * light(np.ones(3), bed)
        fr += cols * light(np.ones(3), np.clip(lv, 0, 1.2))
        fr += cols * light(np.ones(3), np.clip(extra, 0, 1))
        fr += light(EGG, 0.8 * np.clip(eggs, 0, 1))
        # each verse's "On the nth day of Christmas, my true love sent to me": its own look, a step a note
        vi = v
        notes = [n for n in INTRO.get(vi, []) if n[0] <= t + 1e-6]
        style = (vi - 1) % 4
        for kk in range(max(0, len(notes) - 3), len(notes)):
            n = notes[kk]
            age = t - n[0]
            if age > 1.1:
                continue
            c = RED if kk % 2 else GREEN
            e = np.exp(-age / 0.4)
            if style == 0 and kk == len(notes) - 1:   # a theatre chase on the runs that face the street
                lit = (((pi - kk) % 3) == 0) * facing
                fr = over(fr, c, e * lit)
                fr = over(fr, WHITE, 0.5 * pop(t, 0.3 * e * lit))
            elif style == 1:                          # comets in from both ends
                if kk % 2:
                    head, way = H.L - 1100 * age, -1
                else:
                    head, way = H.a['Left'] + 1000 * age, 1
                core, tail = comet(d, head, 200.0, way, 5.0)
                lvl = (core + 0.75 * tail * (0.35 + 0.65 * gl(t, 0.8, sharp=1.5))) * (H.j >= 0) * np.exp(-age / 0.5)
                fr = over(fr, c, lvl)
                fr = over(fr, WHITE, 0.6 * core * np.exp(-age / 0.4) * (H.j >= 0))
            elif style == 2:                          # bursts of sparkle on Left, Porch Front and Right in turn
                run = ['Left', 'Porch Front', 'Right'][kk % 3]
                fr = over(fr, c, pop(t, 0.9 * e * m[run], sharp=1.2) + 0.55 * e * m[run] * bulb)
            elif style == 3:                          # rings from the porch
                rg = ring(d, H.porch, 650 * age, 40.0) * np.exp(-age / 0.9)
                fr = over(fr, c, rg * (0.6 + 0.4 * gl(t, 0.8, sharp=1)))
        # "sent to me": the new gift comes in from the free end of Right and lands at its place
        if vi in SENT and SENT[vi] and vi <= 12:
            ts = SENT[vi][2][0] if len(SENT[vi]) > 2 else SENT[vi][0][0]
            g = vi
            ta = [o for o in OCC[g] if o[2] == vi][0][0]
            if ts <= t < ta + 0.6:
                target = centre_of[g]
                if t < ta:
                    s = smoothstep(ts, ta, t)
                    head = H.L - (H.L - target) * (1 - (1 - s) ** 1.6)
                    core, tail = comet(d, head, 220.0, -1, 5.0)
                    fr = over(fr, COL[g], 0.9 * (core + 0.7 * tail * (0.3 + 0.7 * gl(t, 0.8, sharp=1.5))))
                    fr = over(fr, WHITE, 0.7 * core)
                else:
                    a = t - ta
                    zone = np.exp(-((d - target) / (0.5 * len(Z[g][0]) * Z[g][1] + 20)) ** 2)
                    fr = over(fr, COL[g], pop(t, 0.8 * np.exp(-a / 0.2) * zone, sharp=1.5))
        # the trees: every "Tree" sends a soft green ring out from the porch
        for t0 in TREES:
            a = t - t0
            if 0 <= a < 1.4:
                rg = ring(d, H.porch, 260 * a, 18.0) * np.exp(-a / 0.5)
                fr = over(fr, GREEN, 0.6 * rg * (0.5 + 0.5 * gl(t, 0.7, sharp=1)))
        # five gold rings: each ring sends out gold as it is counted, and "Rings" rings out over the whole house
        for t5, tr, vv in RINGS:
            a5 = t - t5
            if -0.1 <= a5 < tr - t5 + 3.0:
                cs = Z[5][0]
                span = 0.45 * (tr - t5)
                for i, c in enumerate(cs):
                    a = t - (t5 + i / 5 * span)
                    if 0 <= a < 0.9:
                        fr = over(fr, GOLD, 0.9 * ring(d, c, 110 * a, 7.0) * np.exp(-a / 0.35))
                ar = t - tr
                if 0 <= ar < 3.0:
                    w = ring(d, H.porch, 750 * ar, 20.0 + 25 * ar) * np.exp(-ar / 1.1)
                    if ar > 0.35:
                        w = w + ring(d, H.porch, 750 * (ar - 0.35), 20.0) * np.exp(-ar / 0.9)
                    for c in cs:
                        w = w + 0.7 * ring(d, c, 420 * ar, 9.0) * np.exp(-ar / 0.6)
                    fr = over(fr, GOLD, 0.95 * np.clip(w, 0, 1))
                    fr = over(fr, GOLD, pop(t, 0.3 * np.exp(-ar / 0.7), sharp=1.5))
                    fr = over(fr, WHITE, 0.8 * np.exp(-ar / 0.15) * np.exp(-(from_porch / 30.0) ** 2))
        for n in GOLDS:                               # "Gold" and Austin's flourish: a ring from the porch a note
            a = t - n[0]
            if 0 <= a < 0.8:
                fr = over(fr, GOLD, 0.8 * ring(d, H.porch, 500 * a, 9.0) * np.exp(-a / 0.3))
        # the last "Tree": every gift blazes and glitters, then they go out from the ends in, leaving the partridge
        if t >= FINAL:
            a = t - FINAL
            fade = smoothstep(END - 1.6, END - 0.2, t)
            reach = (1 - fade) * (H.L + 50) + 30
            keep = (from_porch <= reach * 0.75) | (g_of == 1)
            blaze = smoothstep(0, 0.4, a) * (g_of > 0) * keep
            lit = np.where(g_of == 5, ringshape, np.where(g_of == 1, tree + bird, spot))
            fr += cols * light(np.ones(3), 0.5 * blaze * lit * (0.6 + 0.6 * gl(t, 0.5, sharp=1)))
            fr += light(WHITE, 0.6 * pop(t, 0.12 * smoothstep(0, 0.4, a) * (1 - fade)))
            ph = (a / 1.3) % 1
            fr = over(fr, GOLD, 0.5 * ring(d, H.porch, ph * 1200, 14.0) * (1 - ph) * (1 - fade))
            fr *= (1 - smoothstep(END + 0.3, D, t))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """An oom-pah band that grows verse by verse: plucked basses on the oom from the start, tuba from the fifth verse,
    the pah on plucked violins, then piano, sleigh bells joining for the last four verses. The "On the nth day" lines
    pass round the band (clarinet, oboe, flute, violins, trumpet, ...); every gift keeps its own instrument each time
    it comes round, panned to its place on the house, so the countdown is heard as well as seen. The gold rings are
    trumpets with horns under them, a tubular bell and a triangle on "Rings", and the last verse is the whole band with
    a crash on Austin's flourish. Every short note is played from the recorded staccato or spiccato; only notes held
    longer are sustained, for their full length."""
    H = House(G)
    o = Orchestra(M, level=2.1, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.42, 'keys')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.45, 'bells')
    sleigh = M.hits('Percussion/Sleighbells_Hit*.wav')
    o.bus('kit', 0.5, 'kit')
    Z = zones(H)
    pan_of = {g: H.pan(float(np.mean(Z[g][0]))) for g in Z}
    porch = H.pan_run('Porch Front')

    def blow(section, mm, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, mm, t, 0.1, v, pan, gain)
        else:
            o.play(section, mm, t, dd * 0.95, v, pan, gain)

    # who plays the "On the nth day" lines, verse by verse: (section, octave shift, velocity, gain)
    VOICE = {1: [('clarinets', 0, 0, 0.6)], 2: [('oboes', 0, 0, 0.55)],
             3: [('flutes', 12, -6, 0.45), ('clarinets', 0, -6, 0.35)], 4: [('violins', 0, 0, 0.55)],
             5: [('trumpets', 0, 0, 0.5)], 6: [('clarinets', 0, 0, 0.5), ('oboes', 0, -8, 0.3)],
             7: [('violins', 0, 0, 0.5), ('flutes', 12, -10, 0.3)], 8: [('horns', 0, 4, 0.5), ('oboes', 0, -6, 0.3)],
             9: [('trumpets', 0, 0, 0.5), ('violins', 0, -6, 0.35)], 10: [('violins', 0, 0, 0.5),
                                                                        ('clarinets', 0, -4, 0.35)],
             11: [('flutes', 12, -8, 0.35), ('oboes', 0, -2, 0.4), ('violins', 0, -6, 0.35)],
             12: [('trumpets', 0, 4, 0.5), ('violins', 0, 0, 0.4), ('flutes', 12, -8, 0.3)]}
    # every gift's own instrument
    GIFT = {1: [('violins', 0, 0, 0.5), ('flutes', 12, -10, 0.3)], 2: [('clarinets', 0, 0, 0.6)],
            3: [('oboes', 0, 0, 0.55)], 4: [('flutes', 0, 2, 0.6)], 5: [('trumpets', 0, 6, 0.55)],
            6: [('bassoons', 0, 2, 0.6)], 7: [('cellos', 0, 0, 0.6), ('harp', 0, -6, 0.4)],
            8: [('violas', 0, 2, 0.6)], 9: [('violins', 0, 2, 0.55)], 10: [('trombones', -12, 4, 0.55)],
            11: [('flutes', 0, 0, 0.45), ('piccolo', 0, -10, 0.25)], 12: [('horns', 0, 6, 0.55)]}
    for n in MEL:
        t, dd, mm, vel = n[0], n[1], n[2], n[3]
        v, k, g = where(n)
        if k in ('pickup', 'day', 'sent'):
            players, pan = VOICE[min(v, 12)], 0.0
        else:
            players, pan = GIFT[g], pan_of[g]
            if v == 12 and g != 5:
                players = players + [('trumpets', 0, -6, 0.3)]
        for sec, octv, dv, gain in players:
            blow(sec, mm + octv, t, dd, vel + dv, pan, gain)
        if g == 12 and k == 'gift':
            o.hit('timpani', t, 96 if dd > 0.3 else 84, gain=0.32, pan=pan)
        if any(abs(t - r[1]) < 0.01 for r in RINGS):
            M.add('bells', bells.play(72, 110), t, 0.6, pan)
            M.add('bells', bells.play(60, 96), t, 0.4, -pan)
            o.hit('triangle', t, 100, gain=0.25, pan=porch)
    for n in HAR:
        t, dd, mm, vel = n[0], n[1], n[2], n[3]
        v, k, g = where(n)
        if g == 5 and k == 'gift':
            blow('horns', mm, t, dd, vel, pan_of[5], 0.5)
        elif v >= 9 and k == 'gift':
            blow('violas' if g % 2 else 'clarinets', mm, t, dd, vel - 12, -pan_of.get(g, 0.0) * 0.5, 0.3)
        elif v >= 7 and k in ('day', 'sent'):
            blow('horns', mm, t, dd, vel - 10, -0.3, 0.35)
    for n in BASS:
        t, dd, mm, vel = n[0], n[1], n[2], n[3]
        v = verse_at(t)
        if dd > 1.5:                                  # the last chord
            o.play('basses', mm, t, dd, vel, 0.1, 0.4)
            o.play('tuba', mm, t, dd, vel - 6, 0.0, 0.45)
            o.play('cellos', mm + 12, t, dd, vel - 10, -0.2, 0.35)
            continue
        o.play('basses', mm, t, 0.1, vel - 6, 0.1, 0.4)
        if v >= 5:
            o.play('tuba', mm, t, 0.1, vel - 4, 0.0, 0.45 if v >= 9 else 0.38)
        elif v >= 2:
            o.play('bassoons', mm, t, 0.1, vel - 10, 0.15, 0.3)
    for n in CHD:
        t, dd, mm, vel = n[0], n[1], n[2], n[3]
        v = verse_at(t)
        if dd > 1.5:
            o.play('violins', mm + 12, t, dd, vel - 16, 0.2, 0.3)
            o.play('horns', mm, t, dd, vel - 10, -0.3, 0.35)
            M.add('piano', piano.play(mm, vel - 10, dur=dd, release=0.8), t, 0.45, 0.1)
            continue
        if v <= 2:
            o.play('violins', mm, t, 0.1, vel - 14, -0.2, 0.3)
        else:
            M.add('piano', piano.play(mm, vel - 14, dur=0.22, release=0.12), t, 0.45, 0.12)
            if v >= 6:
                o.play('violins', mm, t, 0.1, vel - 22, -0.2, 0.2)
    pahs = sorted({round(n[0], 3) for n in CHD})
    for t in pahs:
        if verse_at(t) >= 9 and t < FINAL:
            M.add('kit', sleigh.play(80), t, 0.4, 0.25 * np.sin(t))
    five12 = [r for r in RINGS if r[2] == 12][0]
    o.hit('cymbal swell', five12[0] - 0.2, 96, gain=0.25)
    o.hit('crash', five12[1], 108, gain=0.3)
    o.hit('timpani roll', FINAL, 96, gain=0.3)
    o.hit('crash', FINAL, 104, gain=0.3)
    M.add('bells', bells.play(65, 100), FINAL, 0.5, porch)
