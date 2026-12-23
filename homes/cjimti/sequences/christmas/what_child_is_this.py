"""What Child Is This?: Dix's carol on the Greensleeves tune in three verses, a lullaby of twinkling holly in deep green
and red, the refrain rising in swells from the porch.

The house is dressed in holly: deep green leaves twinkling dimly along the roofline, and clusters of red berries among
them, each glowing on its own. In the harp's two bars the holly grows out from the middle of Porch Front to the ends of
the house. The bed stays low; the light is in what moves over it. Red and green never share a pixel: the berries and
bulbs have their own pixels, and where a band of light passes it alone lights the pixel, in one colour.

The first verse is the lullaby: a bright green band sways to and fro along both wings, twice a bar, like a cradle, and
every note of the tune lights a cluster of berries, high notes nearer the porch and low ones out towards the ends;
where a line comes to rest a silver glint twinkles over the middle of Porch Front. The harp's bars between the first
two verses sway the cradle again. The second verse, "Why lies He in such mean estate", is lit by old red and green
bulbs: on every bar a lantern comes in from both ends towards the porch, green with a red trail, and the bulbs it
passes stay lit behind it, fading. The third, a step higher, "So bring Him incense, gold and myrrh", brings the gifts
in: on every long note a band of light closes in from both ends of the whole house, Side included, and arrives at the
porch on the note, green and red in turn, leaving the bulbs it passed glowing.

The refrain, "This, this is Christ the King", rises from the porch in swells: every long note sends a broad band out
from the middle of Porch Front along the house, a crest of silver glitter on the longest, and the short notes pulse at
the porch. In the first refrain the swells are green and red in turn; in the second each line has its colour and the
swells leave the bulbs they pass glowing; in the last Side joins and the house fills from the porch, and the last
chord leaves it glowing red and green with the silver glint over the porch the last thing to fade.

The music is our arrangement of the tune (what_child_is_this.notes, transcribed to what_child_is_this.musicxml and timed
into what_child_is_this.score.json), with our own harmony: a harp rocking in eighths under it all, the tune on flute,
then clarinet with violins, then violins with horns; our counter-voice on clarinet, violas and then horns; cellos and
basses on the roots, a soft timpani roll and a tubular bell at the end. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import hexc, light, nframes, smoothstep, DT
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, comet, hash01, ring

CODE = 'CH17'
TITLE = 'What Child Is This?'
KIND = 'show'
DESCRIPTION = ("Dix's carol on Greensleeves, a lullaby in twinkling holly green and berry red, the refrain rising in "
               "swells from the porch.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.5, 2)
MEL, HAR, BASS, ARP = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Arp'))
V = [3, 21, 38]                                    # first bar of each verse
R = [11, 29, 46]                                   # first bar of each refrain
INTERLUDE, LIFT = 19, 37
STARTS = [('intro', 1), ('v0', V[0]), ('r0', R[0]), ('i0', INTERLUDE), ('v1', V[1]), ('r1', R[1]), ('lift', LIFT),
          ('v2', V[2]), ('r2', R[2])]

GREEN = hexc('#10c832')
DEEP = hexc('#036a1a')
RED = hexc('#ff1008')
SILVER = hexc('#dfe8ff')


def where(t):
    """(kind, verse 0..2, bar within the section): kind is intro, verse, refrain, interlude or lift."""
    name, p = sections(STARTS, bar_of(t))
    if name in ('intro', 'lift'):
        return name, (0 if name == 'intro' else 2), p
    return {'v': 'verse', 'r': 'refrain', 'i': 'interlude'}[name[0]], int(name[1]), p


# Holly balls, green leaves with red berries that light a cluster a note. A lullaby light sways round them in the first verse,
# lanterns pass in the second, and the refrains swell up them.
BALL_GLOW = [GREEN, DEEP]
BALLS = [(0, balls.gather([DEEP * 2, DEEP * 2, GREEN, RED], 0.75, 0.0, 1.0)),
         (BAR[V[0]], balls.bulbs([GREEN, DEEP * 2, RED, DEEP * 2], 0.75, 'Mel'), balls.glitter(SILVER, 0.012, 2.0)),
         (BAR[INTERLUDE], balls.toll(balls.beats(BAR, INTERLUDE, 2), [GREEN], 1.0, 0.8), balls.stars([RED], 0.3, 0.7)),
         (BAR[V[1]], balls.orbit([GREEN, RED], BAR[2] - BAR[1], 2, 0.3, 0.9, 2.0), balls.stars([GREEN, RED], 0.35, 0.65)),
         (BAR[LIFT], balls.rise([DEEP * 2, GREEN], SILVER), balls.stars([RED], 0.4, 0.9)),
         (BAR[V[2]], balls.ripple('Mel', [GREEN, RED], speed=1.8, tau=1.1), balls.bulbs([DEEP * 2, GREEN, RED], 0.6), balls.glitter(SILVER, 0.03))]
for _k, _r in enumerate(R):
    BALLS += [(BAR[_r], balls.climb('Mel', [GREEN, GREEN, SILVER, RED], tau=2.0, fill=0.45), balls.stars([RED], 0.3, 0.7), balls.shower('Mel', SILVER, 0.12 + 0.08 * _k)),
              (BAR[_r + 4], balls.spin([GREEN, RED], balls.beats(BAR, _r + 4, 2), 6, 0.6, soft=0.2, lv=0.8, accent=0.15), balls.shower('Mel', SILVER, 0.12 + 0.08 * _k))]
BALLS += [(BAR[53], balls.bulbs([GREEN, DEEP * 2, RED, DEEP * 2], 0.7), balls.glitter(SILVER, 0.03))]


def render(G, seed=17):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    porch = H.porch
    house = (j >= 0).astype(float)
    side = m['Side']
    from_porch = np.abs(d - porch)
    # the holly: berry clusters every ~26 units (red pixels), leaves between them (green pixels)
    cell = np.round(d / 26.0)
    off = d - 26.0 * cell + 6 * (hash01(cell.astype(int), seed, 1) - 0.5)
    berries = (np.abs(off) < 4.2).astype(float)
    kb, lb = H.bulbs(13.0, 7.0)                               # old bulbs, red and green in turn, dark between
    old = ((kb % 2).astype(float), np.clip(lb * 1.3, 0, 1))
    ks, ls = H.bulbs(9.0, 5.5)                                # smaller bulbs, closer together
    small = ((ks % 2).astype(float), np.clip(ls * 1.3, 0, 1))
    plain = (berries, np.ones(G.N))
    leaf = Twinkle(G.N, seed, rate=0.45)
    berry = Twinkle(G.N, seed + 1, rate=0.7)
    tw = Twinkle(G.N, seed + 2, rate=1.0)
    sg = Glitter(G.N, seed + 4, rate=12.0)                    # silver glitter
    gl = Glitter(G.N, seed + 3, rate=11.0)                    # glitter in a band's wake
    glint = np.exp(-(from_porch / 6.0) ** 2) * m['Porch Front']
    starts = np.array([n[0] for n in MEL])
    GIFTS = [(q, n[0]) for q, n in enumerate(MEL) if n[1] >= 0.6 and where(n[0] + 1e-4)[:2] == ('verse', 2)]
    t_grow = BAR[V[0]] - 0.2
    kept = np.zeros(G.N)                                      # bulbs left lit by what passes them, fading
    keep_fall = np.exp(-DT / 1.3)
    last_t = MEL[-1][0]
    for f in range(F):
        t = t_all[f]
        kind, v, p = where(t)
        fade = 1 - smoothstep(END - 0.5, D, t)
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        recent = [q for q in range(max(0, k - 7), k + 1) if t - MEL[q][0] < 3.5]
        # which pixels are red this section, and which green: never both
        if kind in ('verse', 'refrain') and v == 1:
            rm, shape = old
        elif kind in ('refrain', 'lift') or (kind == 'verse' and v == 2):
            rm, shape = small
        else:
            rm, shape = plain
        gm = 1 - rm
        gI = np.zeros(G.N)
        rI = np.zeros(G.N)
        sI = np.zeros(G.N)                                    # silver glitter density (accents only)
        solid = []                                            # solid bands of one colour: (level, red?)
        # the holly grows out from the porch in the harp's bars, then twinkles through the song
        grow = smoothstep(0.3, t_grow, t)
        grown = smoothstep(grow * 1300 + 25, grow * 1300 - 25, from_porch) * (house + side * smoothstep(BAR[V[0]], BAR[V[0] + 2], t))
        whole = kind in ('lift',) or v == 2 and kind in ('verse', 'refrain')
        reach = house + side * (1.0 if whole else 0.6)
        gI += grown * reach * (0.09 + 0.12 * leaf(t, 0.4))
        rI += grown * reach * (0.09 + 0.14 * berry(t, 0.35))
        if kind == 'intro':
            edge = np.exp(-((from_porch - grow * 1300) / 30.0) ** 2) * (house + side)
            sI += 0.25 * edge * (grow < 0.98)
        # verses
        if kind == 'verse' and v == 0:                        # the cradle rocking, a berry cluster on every note
            beat = (t - BAR[V[0]]) / ((BAR[V[0] + 1] - BAR[V[0]]) / 2)
            c = 0.45 + 0.3 * np.sin(np.pi * beat)
            rock = np.exp(-((j - c) / 0.1) ** 2) * house
            gI += 1.0 * rock
            sI += 0.25 * np.exp(-((j - c) / 0.015) ** 2) * house
            for q in recent:
                a = t - MEL[q][0]
                jn = 0.12 + 0.75 * np.clip((MEL[q][2] - 59) / 15.0, 0, 1)
                at = np.exp(-((j - jn) / 0.05) ** 2) * house
                rI += 0.9 * at * np.exp(-a / 0.7) * berries
                sI += 0.25 * at * np.exp(-a / 0.35)
                if MEL[q][1] >= 0.9:
                    sI += 0.5 * np.exp(-a / 0.8) * np.exp(-(from_porch / 25.0) ** 2) * m['Porch Front']
        elif kind == 'verse' and v == 1:                      # old bulbs, and a lantern in from both ends every bar
            b0 = BAR[V[1] + p]
            a = t - b0
            u = min(a / (BAR[V[1] + p + 1] - b0) * 1.1, 1.05)
            core, tail = comet(j, u, 0.25, 1, 0.04)
            head = np.exp(-((j - u) / 0.05) ** 2) * house
            kept = np.maximum(kept * keep_fall, 0.75 * head)  # the bulbs it passes stay lit, fading behind it
            gI += (1.1 * core + 0.5 * tail) * house
            rI += 0.9 * tail * house
            sI += 0.35 * core * house
            for q in recent:
                a = t - MEL[q][0]
                gI += 0.4 * np.exp(-a / 0.5) * np.exp(-(from_porch / 40.0) ** 2) * m['Porch Front']
        elif kind == 'verse' and v == 2:                      # the whole house: gifts brought in (below)
            kept *= keep_fall
            for q in recent:
                a = t - MEL[q][0]
                if MEL[q][1] < 0.6:                           # a short note: a pulse at the porch
                    pulse = np.exp(-a / 0.35) * np.exp(-(from_porch / 70.0) ** 2) * m['Porch Front']
                    gI += 0.7 * pulse
                    rI += 0.7 * pulse
                    continue
                sI += 0.6 * np.exp(-a / 0.5) * np.exp(-(from_porch / 50.0) ** 2) * m['Porch Front']
                sI += 0.3 * ring(d, porch, 560 * a, 10) * np.exp(-a / 0.8) * (house + side) * (MEL[q][1] >= 0.9)
        if kind in ('lift', 'verse') and (kind == 'lift' or v == 2):
            # the gifts brought in: on every long note a band closes in from both ends of the house, arriving at
            # the porch on the note, green and red in turn, leaving the bulbs it passed glowing
            for q, tn in GIFTS:
                a = tn - t
                if -0.2 < a < 2.4:
                    core, tail = comet(from_porch, max(650 * a, 0.0), 70, -1, 18)
                    band = (1.15 * core + tail * (0.45 + 0.35 * tw(t, 0.9) + 0.6 * gl(t, 0.5, 1.5))) * (house + side)
                    solid.append((band * smoothstep(-0.2, 0.0, a), q % 2 == 1))
                    kept = np.maximum(kept, 0.3 * core * (house + side))
        if kind == 'interlude':                               # the cradle again, slower
            c = 0.45 + 0.2 * np.sin(np.pi * (t - BAR[INTERLUDE]) / (BAR[INTERLUDE + 1] - BAR[INTERLUDE]))
            gI += 0.8 * np.exp(-((j - c) / 0.06) ** 2) * house
        elif kind == 'lift':                                  # a burst of both colours from the porch
            a = t - BAR[LIFT]
            rg = ring(d, porch, 500 * a, 30) * (house + side)
            gI += 0.7 * rg
            rI += 0.7 * rg
            sI += 0.2 * rg
        # the refrain: swells rising from the porch on every note
        if kind == 'refrain':
            spd = (480, 500, 520)[v]                          # about two seconds from the porch to the wing ends
            kept *= keep_fall
            for q in recent:
                a = t - MEL[q][0]
                long_ = MEL[q][1] >= 0.9
                if MEL[q][1] < 0.4:                           # a short note: a pulse at the porch, no swell
                    pulse = np.exp(-a / 0.35) * np.exp(-(from_porch / 60.0) ** 2) * m['Porch Front']
                    if q % 2:
                        rI += 0.8 * pulse
                    else:
                        gI += 0.8 * pulse
                    sI += 0.3 * pulse
                    continue
                reachm = house + (side if v == 2 else 0)
                core, tail = comet(from_porch, 40 + spd * a, 80 if long_ else 60, 1, 18)
                band = (1.15 * core + tail * (0.45 + 0.35 * tw(t, 0.9) + 0.6 * gl(t, 0.5, 1.5))) * reachm
                red = (((p // 2) % 2 == 1) if v == 1 else q % 2 == 1)     # the second refrain: a colour a line
                solid.append(((1.0 if long_ else 0.85) * band, red))
                kept = np.maximum(kept, (0.4 if v == 1 else 0.3) * core * reachm)   # bulbs lit as it passes
                if long_:
                    sI += 0.5 * core * reachm
            if v == 2:                                        # the last: the house filling from the porch
                u = smoothstep(BAR[R[2]], BAR[R[2] + 6], t)
                fill = smoothstep(u * 1300 + 40, u * 1300 - 40, from_porch) * (house + side)
                gI += 0.12 * fill * (0.3 + 0.7 * tw(t, 0.5))
                rI += 0.12 * fill * (0.3 + 0.7 * tw(t, 0.5))
            # the glint over the porch: the Child
            sI += 0.12 * np.exp(-(from_porch / 20.0) ** 2) * m['Porch Front']
        if not (kind == 'refrain' or kind == 'verse' and v in (1, 2)):
            kept *= keep_fall
        gI += kept * (0.6 + 0.4 * tw(t, 0.8))
        rI += kept * (0.6 + 0.4 * tw(t, 0.8))
        a = t - last_t                                        # the last chord: the house glowing, the glint last
        if a >= 0:
            gI += 0.35 * (house + side) * (0.4 + 0.6 * tw(t, 0.5)) * np.exp(-a / 3.0)
            rI += 0.35 * (house + side) * (0.4 + 0.6 * tw(t, 0.5)) * np.exp(-a / 3.0)
            sI += 0.3 * np.exp(-a / 1.2) * (house + side) * 0.3
        free = np.ones(G.N)
        if solid:                                             # where a band passes, it alone lights the pixel
            lv = np.stack([x[0] for x in solid])
            win = np.argmax(lv, axis=0)
            top = lv.max(axis=0)
            is_red = np.array([x[1] for x in solid], float)[win]
            free = (top < 0.04).astype(float)
        fr = light(GREEN, np.clip(gI, 0, 1.1) * gm * shape * free) + light(RED, np.clip(rI, 0, 1.1) * rm * shape * free)
        fr += light(DEEP, 0.06 * grown * gm * reach * shape * free)
        if solid:
            fr += light(RED, np.clip(top, 0, 1.1) * is_red * (1 - free))
            fr += light(GREEN, np.clip(top, 0, 1.1) * (1 - is_red) * (1 - free))
        fr += light(SILVER, 0.8 * sg(t, np.clip(sI, 0, 0.6)))
        s_glint = smoothstep(BAR[V[0]] - 1, BAR[V[0]], t) * (0.35 + 0.15 * np.sin(2.3 * t))
        fr += light(SILVER, s_glint * glint * (0.5 + 0.5 * tw(t, 0.9)))
        out[f] = fr * fade
    return porch_light(np.clip(out, 0, 1), G, hexc('#a8ffb8'))


def score(M, G):
    """A harp rocking in eighths under everything (its low notes an octave up in the refrains), cellos and basses on
    the roots. The tune is on flute in the first verse, clarinet with
    violins in the second, violins with horns in the third; the refrains add violins under the flute, then oboe. Our
    counter-voice is on clarinet, violas and then horns. Short notes use the recorded staccato, long ones are held for
    their length. A soft timpani roll into the third verse, a tubular bell and a cymbal swell at the end."""
    H = House(G)
    o = Orchestra(M, level=2.6, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        """A note as a player would give it: staccato under `short` seconds, else held for its length."""
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    for t, dd, m, v, h, _ in MEL:
        kind, vv, p = where(t + 1e-4)
        if kind in ('intro', 'lift', 'interlude'):              # the upbeats belong to the verse that follows
            kind, vv = 'verse', min(vv + (1 if kind == 'interlude' else 0), 2)
        if kind == 'verse':
            if vv == 0:
                blow('flutes', m, t, dd, v + 6, -0.2, 0.6)
            elif vv == 1:
                blow('clarinets', m, t, dd, v + 4, -0.15, 0.55)
                blow('violins', m, t, dd, v - 6, 0.25, 0.3)
            else:
                blow('violins', m, t, dd, v, 0.25, 0.5)
                blow('horns', m, t, dd, v - 6, -0.3, 0.35)
        else:
            blow('violins', m, t, dd, v + (4 if vv == 2 else 0), 0.25, 0.5)
            blow(('flutes', 'oboes', 'horns')[vv], m, t, dd, v - 6, -0.3, 0.32)
    for t, dd, m, v, h, _ in HAR:
        kind, vv, p = where(t + 1e-4)
        if kind in ('intro', 'lift', 'interlude'):
            continue
        sec = ('clarinets', 'violas', 'horns')[vv]
        blow(sec, m, t, dd, v - 8, -0.25, 0.4)
    for t, dd, m, v, h, _ in BASS:
        kind, vv, p = where(t + 1e-4)
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.95, v - 8, -0.2, 0.38)
        if kind != 'intro':
            o.play('basses', m, t, dd * 0.95, v - 10, 0.2, 0.3)
    for t, dd, m, v, h, _ in ARP:
        kind, vv, p = where(t + 1e-4)
        o.play('harp', m + (12 if kind == 'refrain' and m < 60 else 0), t, 0.4, v - 4, 0.35, 0.4)
    o.hit('timpani roll', BAR[LIFT], 84, pitch=1, gain=0.22)
    o.hit('cymbal swell', BAR[V[2]] - 1.4, 92, gain=0.22)
    t = MEL[-1][0]
    o.hit('cymbal swell', t - 1.8, 86, gain=0.2)
    M.add('bells', bells.play(66, 92), t, 0.4, porch)
    o.hit('timpani roll', t, 80, pitch=-1, gain=0.2)
