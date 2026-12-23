"""O Come, All Ye Faithful: Adeste Fideles in three verses, a procession coming in to the porch from both ends of the house.

The house waits in royal blue under twinkling stars. "O come, all ye faithful, joyful and triumphant" brings a
procession in from the two outer ends of the house, the end of Left and the free end of Right, along both wings
towards the porch: a bright white head that throws glitter on every note, and behind it the procession itself, a
little further with every note. "O come ye, O come ye to Bethlehem" carries it on up Porch Left and Porch Right to the
back of the porch. Each verse's procession is its own: flickering candles marching a pace in on every note, then a
wake of twinkling stars, then torches throwing sparks. "Come and behold Him, born the King of angels": the procession
stands along the house, flickering, and the star on Porch Front sends a ring of light out across the house on every
note.

The refrain calls the house in to the door: on every note of the first "O come, let us adore Him" a gold comet climbs
both porch runs from the street to the door, the second adds white comets in along both wings, and the third adds a
ring out from the star through the whole house, with Side joining in. On "Christ the Lord" two shells climb from the
ends of the house and burst over the porch, the house fills with gold in a glittering dissolve and glows until the
next verse. The third verse is a step higher, everything brighter, with glitter falling over the whole house.

The music is our arrangement of the tune (o_come_all_ye_faithful.notes, transcribed to o_come_all_ye_faithful.musicxml
and timed into o_come_all_ye_faithful.score.json), with our own harmony: an organ under it all, the tune on horns, then
violins with flute, then trumpets and the whole orchestra, with timpani and a tubular bell on "Christ the Lord".
render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, organ, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH09'
TITLE = 'O Come, All Ye Faithful'
KIND = 'show'
DESCRIPTION = ("Adeste Fideles in royal blue, white and gold: a procession comes in from both ends of the house to the "
               "porch, and each line of the refrain calls more of the house in until \"Christ the Lord\" bursts over it.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [2, 22, 43]
LIFT = 42
STARTS = [('intro', 1), ('v0', 2), ('v1', 22), ('lift', LIFT), ('v2', 43)]

ROYAL = hexc('#1030a0')
WHITE = hexc('#fff4e0')
GOLD = hexc('#ffb830')
CANDLE = hexc('#ffc870')
STAR = hexc('#f0f6ff')


def where(t):
    name, p = sections(STARTS, bar_of(t))
    if name == 'intro':                             # the opening upbeat belongs to the first line
        return 0, 0
    if name == 'lift':
        return 1, 20
    return int(name[1]), p


# Candles, then stars, then torches in the balls as the procession passes, and the call to adore Him climbs them higher each
# time until "Christ the Lord" bursts.
BALL_GLOW = [GOLD, CANDLE]
BALLS = []
for _k, _v in enumerate(VERSES):
    _walk = [balls.candle([GOLD, CANDLE], 0.8, 'Mel'), balls.stars([STAR, GOLD], 0.45, 0.95, 0.9),
             balls.fire([hexc('#ff3a08'), GOLD, CANDLE], 0.95, 0.9, 'Mel')][_k]
    BALLS += [(BAR[_v] - (0.5 if _k else 0.57), _walk, balls.shower('Mel', WHITE, 0.2)),
              (BAR[_v + 8], balls.ripple('Mel', [STAR, GOLD], turn=_k == 0), balls.glow([ROYAL, hexc('#4070ff')], 0.65)),
              (BAR[_v + 12], balls.climb('Mel', [GOLD, WHITE], who='p'), balls.glow([ROYAL], 0.55, who='tr'), balls.shower('Mel', GOLD, 0.15)),
              (BAR[_v + 14], balls.climb('Mel', [GOLD, WHITE]), balls.shower('Mel', GOLD, 0.25)),
              (BAR[_v + 16], balls.burst('Mel', [GOLD, WHITE], 0.7), balls.gather([GOLD, CANDLE], 0.8, 0.2), balls.glitter(WHITE, 0.10))]
BALLS += [(BAR[LIFT], balls.rise([ROYAL, GOLD, WHITE], WHITE), balls.glitter(WHITE, 0.10))]


def render(G, seed=9):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    a0, L = H.a['Left'], H.L
    house = (j >= 0).astype(float)
    from_porch = np.abs(d - H.porch)
    star = np.exp(-(from_porch / 10.0) ** 2)
    star_glit = np.exp(-(from_porch / 35.0) ** 2) * m['Porch Front']
    pf = m['Porch Front']
    walk = np.where(d <= H.porch, d - a0, L - d)            # distance in from the nearer outer end
    stars = Twinkle(G.N, seed, rate=0.4)
    flick = Twinkle(G.N, seed + 1, rate=2.6)
    tw = Twinkle(G.N, seed + 2, rate=1.2)
    gl = Glitter(G.N, seed + 3, rate=11.0)
    order = rank(G.N, seed + 4)
    groups = {}
    for n in MEL:
        groups.setdefault(where(n[0]), []).append(n)
    info = {}
    for (v, p), notes in groups.items():
        for i, n in enumerate(notes):
            info[n[0]] = (v, p, i, len(notes))
    # how far in the procession has come (j), moving through each note of the first two lines and up the porch runs
    ts, fs = [], []
    for n in MEL:
        v, p, i, cnt = info[n[0]]
        if p >= 8:
            continue
        target = (0.45 * (p * cnt + i + 1) / (4 * cnt) if p < 4
                  else 0.45 + 0.42 * ((p - 4) * cnt + i + 1) / (4 * cnt))
        if p == 0 and i == 0:
            ts.append(n[0] - 1e-3)
            fs.append(0.0)
        ts.append(n[0] + 0.85 * n[1])
        fs.append(target)
    ts, fs = np.array(ts), np.array(fs)
    starts = np.array([n[0] for n in MEL])
    # Christ the Lord: shells climb from both ends of the house and burst over the porch on "Lord"
    shells = []
    for (v, p), notes in groups.items():
        if p == 19:
            lord = notes[0][0]
            for at, start in ((H.porch, a0), (H.porch, L)):
                shells.append(Firework(lord - 0.9, start, at, rise=0.9, reach=H.L, speed=520 + 120 * v, life=2.2))
    for f in range(F):
        t = t_all[f]
        v, p = where(t)
        bright = 1.2 if v == 2 else 1.0
        fr = light(ROYAL, 0.13 * np.ones(G.N)) + light(STAR, 0.25 * stars(t, 0.12) * (np.arange(G.N) % 2 == 0))
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        n = MEL[k] if k >= 0 else None
        burst = np.zeros(G.N)
        if n is not None:
            nv, np_, i, cnt = info[n[0]]
            age = t - n[0]
            strike = np.exp(-age / 0.35)
            if np_ < 8:                                   # the procession comes in, then up the porch runs
                front = float(np.interp(t, ts, fs))
                behind = (j >= 0) & (j <= front)
                head = np.exp(-((j - front) / 0.02) ** 2) * (j >= 0)
                if nv == 0:                               # candles, a pace in with every note
                    pace = ((walk - 4.0 * (k % 64)) % 16.0)
                    cand = np.exp(-(np.minimum(pace, 16 - pace) / 1.8) ** 2)
                    fr += light(CANDLE, (0.35 + 0.35 * flick(t, 1.0)) * cand * behind)
                elif nv == 1:                             # stars, twinkling in the procession's wake
                    fr += light(STAR, 0.05 * behind + 0.8 * tw(t, 0.35) * behind)
                else:                                     # torches: candles with sparks flying from them
                    pace = ((walk - 4.0 * (k % 64)) % 12.0)
                    cand = np.exp(-(np.minimum(pace, 12 - pace) / 1.8) ** 2)
                    fr += light(GOLD, (0.45 + 0.4 * flick(t, 1.0)) * cand * behind)
                    burst += 0.12 * behind
                fr += light(WHITE, 0.9 * head) + light(GOLD, 0.6 * strike * head)
                burst += 0.9 * strike * np.exp(-((j - front) / 0.06) ** 2) * (j >= 0)
            else:
                # the procession has arrived: its lights stand along the house, flickering
                pace = walk % 16.0
                stand = np.exp(-(np.minimum(pace, 16 - pace) / 1.8) ** 2)
                scol = (CANDLE, STAR, GOLD)[nv]
                reach = house + (m['Side'] if np_ >= 16 else 0)
                fr += light(scol, (0.25 + 0.3 * flick(t, 1.0)) * bright * stand * reach)
                fr += light(STAR, (0.65 + 0.35 * strike) * star)
                burst += (0.2 + 0.5 * strike) * star_glit
            if 8 <= np_ < 12:                             # come and behold Him: a ring out from the star each note
                col = (GOLD, STAR, GOLD)[nv]
                fr += light(WHITE, 0.15 * pf * (0.5 + 0.5 * tw(t, 0.6)))
                fr += light(col, 0.95 * ring(d, H.porch, 220 * age, 8) * np.exp(-age / 1.0) * house)
                burst += 0.5 * strike * np.exp(-((from_porch - 220 * age) / 20.0) ** 2) * house
            elif 12 <= np_ < 18:                          # the refrain: each line calls more of the house in to the door
                line = (np_ - 12) // 2
                porch_runs = m['Porch Left'] + m['Porch Right']
                u = min(age / 0.45, 1.0)                  # up the porch runs from the street to the door
                core, tail = comet(H.back, u, 0.35, 1, 0.04)
                fr += light(GOLD, (core + 0.6 * tail * (0.4 + 0.6 * gl(t, 0.7, 1.2))) * porch_runs * np.exp(-age / 0.8))
                burst += 0.8 * strike * porch_runs * np.exp(-((H.back - u) / 0.08) ** 2)
                if line >= 1:                             # and in along both wings, all the way to the door
                    w = min(age / 0.7, 1.0)
                    core, tail = comet(j, w, 0.3, 1, 0.02)
                    fr += light(WHITE, (core + 0.5 * tail * (0.4 + 0.6 * gl(t, 0.7, 1.2))) * house * np.exp(-age / 1.0))
                    burst += 0.6 * strike * house * np.exp(-((j - w) / 0.05) ** 2)
                if line >= 2:                             # and a ring out from the star through the whole house
                    fr += light(GOLD, 0.8 * ring(d, H.porch, 380 * age, 12) * np.exp(-age / 0.8))
                    burst += 0.06 * (house + m['Side'])
        # Christ the Lord: the shells, then the burst over the whole house and a glow that settles
        for sh in shells:
            shell, rg, embers = sh(d, t)
            fr += light(WHITE, shell) + light(GOLD, 1.3 * rg * bright)
            burst += embers * 1.6
            a = t - sh.burst
            if 0 <= a:
                nxt = min([BAR[b] for b in VERSES if BAR[b] > sh.burst] + [END])
                u = smoothstep(0, 0.4, a) * (1 - smoothstep(nxt - sh.burst - 1.2, nxt - sh.burst, a))
                fr += light(GOLD, 0.4 * bright * dissolve(order, u, 0.15) * (0.5 + 0.5 * tw(t, 0.8)) * (house + m['Side']))
        if v == 2:
            burst += 0.03 * (house + m['Side'])
        fr += light(WHITE, 0.9 * gl(t, np.clip(burst, 0, 0.8)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """An organ under everything (pedal on the bass), cellos and basses doubling the bass. The tune is on horns in the
    first verse, violins with flute in the second, trumpets with violins in the third; our harmony on violas, then
    trombones. Timpani and a tubular bell on every "Christ the Lord"."""
    H = House(G)
    o = Orchestra(M, level=2.15, produced=True)
    man, ped = organ(M, level=2.0 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.3, 'bells')
    porch = H.pan_run('Porch Front')
    for t, dd, m, v, h, _ in MEL:
        vv, p = where(t)
        if vv == 0:
            o.play('horns', m, t, dd * 0.95, v + 2, -0.2, 0.6)
        elif vv == 1:
            o.play('violins', m, t, dd * 0.95, v, 0.2, 0.5)
            o.play('flutes', m + 12, t, dd * 0.9, v - 16, -0.3, 0.22)
        else:
            o.play('trumpets', m, t, dd * 0.9, v + 4, porch, 0.5)
            o.play('violins', m, t, dd * 0.95, v - 2, 0.2, 0.42)
    for t, dd, m, v, h, _ in HAR:
        o.play('violas' if where(t)[0] < 2 else 'trombones', m, t, dd * 0.95, v - 8, -0.15, 0.4)
    for t, dd, m, v, h, _ in BASS:
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.95, v - 10, -0.2, 0.35)
        o.play('basses', m, t, dd * 0.95, v - 10, 0.2, 0.3)
        M.add('pedal', ped.play(m, v - 8, dd), t - 0.02, 1.0, 0.0)
    for t, dd, m, v, h, _ in CHD:
        M.add('organ', man.play(m, v - 14, dd), t - 0.02, 1.0, 0.0)
    for b0 in VERSES:
        t = BAR[b0 + 18]
        o.hit('timpani roll', t, 96, pitch=5, gain=0.3)
        M.add('bells', bells.play(67 if b0 < VERSES[2] else 69, 98), t, 0.5, porch)
    o.hit('cymbal swell', BAR[LIFT] - 0.5, 100, gain=0.3)
    o.hit('crash', BAR[VERSES[2]], 100, gain=0.28)
