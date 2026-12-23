"""Deck the Halls: the Welsh tune in full, the house decked line by line in big old-fashioned C9 bulbs.

The roofline is strung with big painted-glass bulbs, red, green, blue, orange and yellow in turn, one every 16 units,
with an incandescent lag: they glow up and die away rather than snap. In the first verse the house is decked as the words are sung: "Deck the halls with boughs of holly"
lights Left bulb by bulb from its outer end to the porch, a few bulbs a note, and the fa-la-las answer by chasing those
bulbs the way old three-circuit chasers did, one circuit a syllable. "'Tis the season" decks Right from its free end
inwards and its fa-la-la chases there; "Don we now our gay apparel" decks Porch Left and Porch Right from the street to
the back, and the rising fa-la-la climbs them; "Troll the ancient Yuletide carol" decks Porch Front from both corners to
the middle, the last fa-la-la chases the whole house, and Side lights up in twinkling warm white like a lit hall.

In the second verse the house is fully decked, the old bulbs drifting brighter and dimmer each on its own, a tinsel
garland glittering between them, and every note of the tune brightens the bulbs of its own colour; the fa-la-las make
the tinsel flash and pass round the house, the wings, then the far porch, then up the porch runs, then everything. A two-bar lift
flashes the colours one after another, and the third verse, a step higher, flashes the bulbs in two alternating
circuits on the words, with fast chases and twinkling bulbs on the fa-la-las. The tag slows the last fa-la-la to a
chase a syllable, and the final chord holds every bulb at full in a burst of glittering tinsel.

The music is our arrangement of Nos Galan (deck_the_halls.notes, transcribed to deck_the_halls.musicxml and timed into
deck_the_halls.score.json): a small band with walking pizzicato bass and piano, the tune on clarinet, then strings,
then trumpets, the fa-la-las answered by xylophone and glockenspiel. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import Filament, House, bar_times, decay, part, porch_light
from pixelhome.fx import DT, Flicker, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Glitter, Twinkle
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH03'
TITLE = 'Deck the Halls'
KIND = 'show'
DESCRIPTION = ("The Welsh tune in full in vintage C9 bulbs: the house is decked run by run as the words are sung, and "
               "every fa-la-la chases the bulbs like an old three-circuit chaser.")

EX = excerpt(__file__)
BAR = bar_times(EX)
END = EX['seconds']
D = round(END + 1.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
INTRO, V1, V2, LIFT, V3, TAG, FINAL = 1, 1, 17, 33, 35, 51, 53

C9 = [hexc('#ff1a08'), hexc('#08c828'), hexc('#1838ff'), hexc('#ff6400'), hexc('#ffbc10')]
WARM = hexc('#ffcc90')
PITCH_COLOUR = {5: 0, 7: 1, 9: 2, 10: 3, 0: 4, 2: 1, 4: 2, 11: 3, 6: 0}    # F red, G green, A blue, B flat orange, C gold


def bar_of(t):
    ks = sorted(BAR)
    i = int(np.searchsorted([BAR[k] for k in ks], t + 1e-6, side='right')) - 1
    return ks[max(i, 0)]


def lines():
    """Each melody note with (verse, line 0..7 within the verse, index within the line)."""
    out = []
    by = {}
    for n in MEL:
        b = bar_of(n[0])
        for name, start in (('v1', V1), ('v2', V2), ('v3', V3)):
            if start <= b < start + 16:
                key = (name, (b - start) // 2)
                break
        else:
            key = ('intro', 0) if b < V1 else ('lift', 0) if LIFT <= b < V3 else ('tag', 0)
        by.setdefault(key, []).append(n)
    for key, notes in by.items():
        for i, n in enumerate(notes):
            out.append((n, key[0], key[1], i, len(notes)))
    return sorted(out, key=lambda x: x[0][0])


NOTES = lines()


# The balls are clusters of the same painted C9 bulbs, a cup each. They come on as the hall is decked, a colour brightens
# on every note, and the fa-la-las chase round them.
BALL_GLOW = [C9[0], WARM]
BALLS = [(0, balls.gather(C9, 0.8, 0.05, 1.0, BAR[V1 + 14] - BAR[V1]), balls.shower('Mel', WARM, 0.15)),
         (BAR[V1 + 14], balls.spin(C9, 'Mel', 5), balls.glitter(WARM, 0.08))]
for _v in (V2, V3):
    for _l, _way in ((0, 1), (4, -1), (12, 1)):
        BALLS += [(BAR[_v + _l], balls.bulbs(C9, 0.9, 'Mel'), balls.glitter(WARM, 0.04)),
                  (BAR[_v + _l + 2], balls.spin(C9, 'Mel', 5, 0.5, way=_way), balls.shower('Mel', WARM, 0.2))]
    BALLS += [(BAR[_v + 8], balls.climb('Mel', [C9[2], C9[1], C9[4], C9[0]]), balls.glitter(WARM, 0.05))]
BALLS += [(BAR[LIFT], balls.halves(balls.beats(BAR, LIFT, 4), C9[0], C9[1]), balls.glitter(WARM, 0.08)),
          (BAR[TAG], balls.rows(balls.beats(BAR, TAG, 4), C9), balls.glitter(WARM, 0.12)),
          (BAR[FINAL], balls.burst([BAR[FINAL]], [WARM], 1.0), balls.bulbs(C9, 1.0), balls.glitter(WARM, 0.15))]


def render(G, seed=3):
    rng = np.random.default_rng(seed)
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    d, m, u = H.d, H.m, H.u
    k, glow = H.bulbs(16.0, 7.0, offset=8.0)
    k = k - k.min()
    colour = np.stack([C9[i % 5] for i in k])                    # each pixel takes its bulb's glass colour
    circuit = k % 3                                                # three chase circuits
    pair = k % 2                                                   # two flasher circuits
    back = H.back
    from_porch = np.abs(d - H.porch) / H.porch_half
    side = m['Side']
    bulb_rand = rng.random(k.max() + 1)[k]                        # one random number a bulb
    twinkle = Flicker(rng, k.max() + 1, 0.8, 2.2)
    fil = Filament(G.N, rise=0.05, fall=0.14)
    fil_side = Filament(G.N, rise=0.3, fall=0.4)
    old = Twinkle(k.max() + 1, seed, rate=0.7)                    # old bulbs drifting brighter and dimmer
    tinsel = Glitter(G.N, seed + 1, rate=12.0)                    # a tinsel garland draped between the bulbs
    gap = (glow < 0.3) & (side == 0)
    hall = Twinkle(G.N, seed + 2, rate=0.9)
    GOLDT = hexc('#ffd060')

    # where each line of the first verse decks: a run and how far along it a note reaches (0..1)
    def deck_pos(line):
        if line == 0:
            return m['Left'], u                                    # from Left's outer end to the porch
        if line == 2:
            return m['Right'], 1 - u                               # from Right's free end inwards
        if line == 4:
            return m['Porch Left'] + m['Porch Right'], back        # from the street to the back
        return m['Porch Front'], 1 - from_porch                    # from both corners to the middle

    deck_at = np.full(G.N, np.inf)                                 # when each pixel's bulb was decked in verse 1
    for n, verse, line, i, cnt in NOTES:
        if verse == 'v1' and line in (0, 2, 4, 6):
            mask, pos = deck_pos(line)
            sel = (mask > 0) & (pos >= i / cnt - 1e-6) & (pos < (i + 1) / cnt + 1e-6)
            deck_at = np.where(sel & (deck_at > n[0]), n[0], deck_at)
    per = np.full(k.max() + 1, np.inf)                             # a bulb lights all at once
    np.minimum.at(per, k, deck_at)
    deck_at = per[k]
    t_side = BAR[V1 + 15]                                          # Side lights up with the last chord of verse 1
    chase_runs = {1: m['Left'], 3: m['Right'], 5: m['Porch Left'] + m['Porch Right'],
                  7: np.ones(G.N)}
    v2_runs = {1: m['Left'] + m['Right'], 3: m['Porch Front'], 5: m['Porch Left'] + m['Porch Right'],
               7: np.ones(G.N)}
    starts = np.array([x[0][0] for x in NOTES])

    for f in range(F):
        t = t_all[f]
        b = bar_of(t)
        j = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        cur = NOTES[j] if j >= 0 else None
        lvl = np.zeros(G.N)
        warm = 0.0
        shine = 0.0                                                # how much the tinsel glitters
        if cur is not None:
            n, verse, line, i, cnt = cur
            age = t - n[0]
            strike = np.exp(-age / 0.3)
        if b < V1:
            # (no intro now: the first verse starts the song)
            if cur is not None:
                pick = (bulb_rand * 7 + i) % 1.0 < 0.22
                lvl = 0.85 * strike * pick
            warm = 0.25 * smoothstep(0, BAR[V1], t)
        elif b < V2:
            decked = (t >= deck_at).astype(float)
            lvl = 0.62 * decked
            if cur is not None and verse == 'v1':
                if line % 2 == 1:                                  # a fa-la-la: chase the run just decked
                    runm = chase_runs[line]
                    on = circuit == (i % 3)
                    lvl = np.where(runm > 0, decked * (0.95 * on + 0.18 * ~on), lvl)
                else:                                              # the newest bulbs flare as they light
                    new = (deck_at <= t) & (deck_at > t - 0.4)
                    lvl = np.where(new, 1.0, lvl)
            warm = 0.25 + 0.5 * smoothstep(t_side, t_side + 0.8, t)
        elif b < LIFT or (b >= V3 and b < TAG):
            third = b >= V3
            base = 0.7 if third else 0.58
            lvl = base * (0.65 + 0.35 * old(t, 0.6)[k])
            shine = 0.06 if not third else 0.12
            warm = 0.75 if not third else 0.85 + 0.1 * np.sin(2 * np.pi * t * 0.5)
            if cur is not None and verse in ('v2', 'v3'):
                if line % 2 == 0:
                    if not third:                                  # the bulbs of the note's colour brighten
                        c = PITCH_COLOUR.get(n[2] % 12, 0)
                        lvl = np.where(k % 5 == c, base + (1 - base) * (0.5 + 0.5 * strike), base * 0.5)
                    else:                                          # two circuits flashing in turn
                        on = pair == (i % 2)
                        lvl = np.where(on, 0.6 + 0.4 * strike, 0.35)
                else:
                    runm = v2_runs[line]
                    if third:                                      # fast four-way chase, every eighth
                        on = (k % 4) == (i % 4)
                        lvl = np.where(runm > 0, 0.25 + 0.75 * on, lvl)
                        lvl = lvl + 0.3 * np.clip(twinkle(t)[k], 0, 1) * (bulb_rand > 0.8)
                    else:
                        on = circuit == (i % 3)
                        lvl = np.where(runm > 0, 0.2 + 0.8 * on, lvl)
                    shine = shine + 0.45 * strike * (1.3 if third else 1.0)
        elif b < V3:
            # the lift: the colours flash one after another
            lvl = np.full(G.N, 0.3)
            if cur is not None:
                lvl = np.where(k % 5 == i % 5, 0.4 + 0.6 * strike, 0.3)
            warm = 0.6
            shine = 0.1 + 0.4 * smoothstep(BAR[LIFT], BAR[V3], t)
        else:
            # the tag and the final chord
            lvl = np.full(G.N, 0.55)
            warm = 0.85
            if b < FINAL and cur is not None:
                on = circuit == (i % 3)
                lvl = 0.3 + 0.7 * on
            elif b >= FINAL:
                tf = BAR[FINAL]
                lvl = np.full(G.N, 0.6 + 0.4 * smoothstep(tf, tf + 0.6, t))
                warm = 0.95
                fade = 1 - smoothstep(END - 0.3, D, t)
                shine = 0.6 * np.exp(-(t - tf) / 1.2) * fade
                lvl, warm = lvl * fade, warm * fade
        lvl = np.where(side > 0, 0.0, lvl)
        y = fil(np.clip(lvl, 0, 1.2))
        ws = fil_side(np.full(G.N, warm) * side)
        fr = light(colour, y * (0.25 + 0.75 * glow)) * (1 - side)[:, None]
        fr += light(WARM, ws * (0.45 + 0.55 * hall(t, 0.6)))
        if shine:
            fr += light(GOLDT, 0.8 * tinsel(t, np.clip(shine, 0, 0.7) * gap))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A small band: walking bass on pizzicato basses with bassoon, piano on the chords. The tune is on clarinet with a
    flute above it in the first verse, on violins with oboe in the second, on trumpets and violins in the third; the
    fa-la-las are answered by xylophone and glockenspiel (with sleigh bells in the third), the harmony by flutes, then
    horns. The lift is brass with a snare roll; the final chord rings with timpani
    and a tubular bell."""
    H = House(G)
    o = Orchestra(M, level=1.9, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.34, 'keys')
    xylo = M.sampler('Percussion/Xylo/*.wav', tune=-12)
    o.bus('xylo', 0.36, 'perc')
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    sleigh = M.hits('Percussion/Sleighbells_Hit*.wav')
    snare = M.hits('Percussion/Snare2-rollNS*.wav')
    o.bus('kit', 0.4, 'kit')
    left, right, porch = H.pan_run('Left'), H.pan_run('Right'), H.pan_run('Porch Front')
    info = {x[0][0]: x for x in NOTES}
    for t, dd, m, v, h, _ in MEL:
        _, verse, line, i, cnt = info[t]
        fala = line % 2 == 1
        if verse == 'intro':
            o.play('glock', m, t, dd, v - 6, porch, 0.4)
            o.play('harp', m - 12, t, dd, v - 10, porch, 0.35)
        elif verse == 'v1':
            if fala:
                M.add('xylo', xylo.play(m, v), t, 0.5, right * 0.6)
                o.play('glock', m, t, dd, v - 16, porch, 0.22)
            else:
                o.play('clarinets', m, t, dd * 0.9, v - 4, left * 0.5, 0.55)
                o.play('flutes', m + 12, t, dd * 0.9, v - 20, -0.2, 0.2)
        elif verse == 'v2':
            if fala:
                o.play('violins', m, t, 0.12, v - 4, 0.2, 0.45)
                o.play('glock', m, t, dd, v - 12, porch, 0.28)
            else:
                o.play('violins', m, t, dd * 0.95, v - 2, 0.2, 0.5)
                o.play('oboes', m, t, dd * 0.9, v - 12, -0.2, 0.3)
        elif verse in ('v3', 'tag'):
            o.play('trumpets', m, t, dd * 0.88, v + 2, porch, 0.5)
            o.play('violins', m, t, dd * 0.95, v - 4, 0.25, 0.42)
            if fala or verse == 'tag':
                M.add('xylo', xylo.play(m, v), t, 0.45, right * 0.6)
                o.play('glock', m, t, dd, v - 12, porch, 0.25)
        else:                                       # the lift
            o.play('trumpets', m, t, dd * 0.9, v + 4, porch, 0.5)
            o.play('horns', m - 12, t, dd * 0.9, v - 4, -0.3, 0.45)
    for t, dd, m, v, h, _ in HAR:
        verse = 'v3' if bar_of(t) >= LIFT else 'v1'
        if verse == 'v1':
            o.play('flutes', m, t, dd * 0.9, v - 10, -0.35, 0.3)
        else:
            o.play('horns', m, t, dd * 0.9, v - 6, -0.3, 0.45)
    for t, dd, m, v, h, _ in BASS:
        o.play('basses', m, t, 0.25 if dd < 1 else dd, v - 6, 0.1, 0.5)
        o.play('bassoons', m, t, min(dd * 0.8, 0.35) if dd < 1 else dd, v - 12, 0.2, 0.3)
        if bar_of(t) >= V3:
            o.play('tuba', m, t, min(dd, 0.35) if dd < 1 else dd, v - 10, 0.0, 0.3)
    for t, dd, m, v, h, _ in CHD:
        b = bar_of(t)
        M.add('piano', piano.play(m, v - 16, dur=min(dd, 0.5), release=0.2), t, 0.5, 0.15)
        M.add('piano', piano.play(m, v - 24, dur=0.2, release=0.15), t + dd / 2, 0.4, 0.15)
        if V2 <= b < LIFT:
            o.play('violas', m, t, dd, v - 20, -0.15, 0.25)
        if b >= V3:
            o.play('horns', m, t, dd, v - 22, -0.3, 0.2)
    # sleigh bells on the beat through the third verse and the tag
    t = BAR[V3]
    crotchet = (BAR[V3 + 1] - BAR[V3]) / 4
    while t < BAR[TAG]:
        M.add('kit', sleigh.play(90), t, 0.5, 0.2)
        t += crotchet
    M.add('kit', snare.play(100), BAR[LIFT], 0.5, 0.0)
    o.hit('cymbal swell', BAR[LIFT] + 0.6, 100, gain=0.3)
    o.hit('crash', BAR[V3], 106, gain=0.35)
    o.hit('timpani roll', BAR[FINAL], 104, pitch=5, gain=0.35)
    o.hit('timpani', BAR[FINAL], 116, pitch=5, gain=0.35)
    M.add('bells', bells.play(67, 104), BAR[FINAL], 0.5, porch)
