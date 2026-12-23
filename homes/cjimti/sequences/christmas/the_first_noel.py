"""The First Noel: the English carol in four verses, a gold star over the porch on a deep blue night, its light streaming out along the roofline and every "Noel" ringing out from it.

The house is a deep blue night with stars twinkling over every run, more of them as the first verse goes on, and a gold
star hangs over the middle of Porch Front, kindled on the first note. In the first verse every note of the tune sends a
streak of starlight out of the star along the roofline, one way and then the other, a white-gold head with a
glittering tail that runs round the porch and out to the ends of the house, further and brighter for the long notes.
In the second ("they looked up and saw a star") the star shines: rays of light stream out of it along the whole
house in moving dashes, swelling on every note, with sparks riding them in the second half. In the third ("by the
light of that same star, three wise men came") three lanterns, gold, white and pale blue, come in from the free end of
Right a step on every note, along Right and up Porch Right to stand before the star, leaving twinkling footsteps, while
stars fall in along Left towards the porch. The fourth, a step higher, is the radiant one: the house fills with
twinkling gold, every note sends a ring of light out of the star, and shells climb from the two ends of the house and
burst over the porch on the long notes.

In every refrain each of the four "Noels" rings out from the star, each ring wider and brighter than the last, the
fourth reaching the whole house; on "Born is the King of Israel" every note throws a pair of comets out of the star
both ways, and the last "el" blazes: the star flashes and a glittering gold glow dissolves over the house and settles
until the next verse. The tag sings the last line again, slowing, with slow wide rings, and the star is the last thing
to fade.

The music is our arrangement of the traditional tune (the_first_noel.notes, transcribed to the_first_noel.musicxml and
timed into the_first_noel.score.json), with our own harmony: a harp breaking the chords under clarinet in the first
verse, violins over an organ with horns in the second, oboe with harp and soft strings in the third, trumpets and the
full orchestra with timpani in the fourth; a tubular bell on every "Noel", rung from the star, and a harp's rising
spread under each ring. render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, organ, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, rank, ring
from pixelhome.ring import Orchestra, excerpt

CODE = 'CH12'
TITLE = 'The First Noel'
KIND = 'show'
DESCRIPTION = ("The English carol in four verses: a gold star over the porch on a deep blue night, its starlight "
               "streaming out along the roofline, and every \"Noel\" ringing out from it across the house.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 2.0, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
VERSES = [2, 27, 52, 77]                        # each verse's first bar (its upbeat is in the bar before)
TAG = 101
STARTS = [('v0', 1), ('v1', 26), ('v2', 51), ('v3', 76), ('tag', TAG)]

NIGHT = hexc('#0a1c6a')
STARW = hexc('#e6eeff')
GOLD = hexc('#ffb428')
STARGOLD = hexc('#ffd060')
WHITE = hexc('#fff2d8')
ICE = hexc('#a8c8ff')


def where(t):
    """(verse 0..3 or 4 for the tag, bar within the verse; the upbeat bar before a verse is -1)."""
    b = bar_of(t)
    name, p = sections(STARTS, b)
    if name == 'tag':
        return 4, 20 + p
    return int(name[1]), p - 1


def noel_times(v):
    """The four "Noels" of a verse's refrain: the upbeat quaver in bar 16 and the downbeats of bars 17-19."""
    b0 = VERSES[v]
    up = [n[0] for n in MEL if bar_of(n[0]) == b0 + 15][1]
    return [up, BAR[b0 + 16], BAR[b0 + 17], BAR[b0 + 18]]


def israel(v):
    """The last note of a verse's refrain, "el"."""
    return BAR[VERSES[v] + 23]


# Three stars. They twinkle on the shepherds' night, send rays round in the second verse, are the three kings' lanterns in the
# third (gold, white and pale blue, a ball each), and every "Noel" rings out of all three, wider each time.
BALL_GLOW = [STARGOLD, NIGHT]
BALLS = [(0, balls.stars([STARW, STARGOLD], 0.3, 0.85), balls.ember([STARGOLD], 0.8, 'Mel')),
         (BAR[VERSES[1]] - 0.55, balls.spin([STARGOLD, NIGHT * 2], 'Mel', 6, 0.7, soft=0.7), balls.shower('Mel', STARW, 0.2)),
         (BAR[VERSES[2]] - 0.55, balls.toll('Mel', [GOLD], 0.7, who='t'), balls.toll('Mel', [WHITE], 0.7, who='p'), balls.toll('Mel', [ICE], 0.7, who='r'),
          balls.stars([STARW], 0.25, 0.6)),
         (BAR[VERSES[3]] - 0.55, balls.ripple('Mel', [GOLD, WHITE]), balls.glow([GOLD, STARGOLD], 0.65), balls.glitter(WHITE, 0.08))]
for _k, _v in enumerate(VERSES):
    BALLS += [(BAR[_v + 16] - 0.55, balls.burst(sorted({n[0] for n in MEL if n[1] > 1.0}), [STARGOLD, WHITE], 1.1),
               balls.stars([STARW, GOLD], 0.35 + 0.08 * _k, 0.8), balls.shower('Mel', WHITE, 0.15 + 0.08 * _k))]
BALLS += [(BAR[TAG], balls.gather([STARGOLD, WHITE], 0.85, 1.0, 0.25), balls.glitter(WHITE, 0.08))]


def render(G, seed=12):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    whole = sum(m[r] for r in m)
    house = (j >= 0).astype(float)
    porch, L = H.porch, H.L
    s = d - porch                                    # signed distance from the star along the path
    fp = np.abs(s)
    star = np.exp(-(fp / 9.0) ** 2)
    halo = np.exp(-(fp / 40.0) ** 2) * m['Porch Front']
    stars = Twinkle(G.N, seed, rate=0.45)
    tw = Twinkle(G.N, seed + 1, rate=1.4)
    gl = Glitter(G.N, seed + 2, rate=10.0)
    dust = Glitter(G.N, seed + 3, rate=5.0)
    order = rank(G.N, seed + 4)
    odd = (np.arange(G.N) % 2 == 0)
    starts = np.array([n[0] for n in MEL])
    info = []
    for i, n in enumerate(MEL):
        v, p = where(n[0])
        info.append((v, p))
    kindle = MEL[0][0]
    noels = {v: noel_times(v) for v in range(4)}
    els = {v: israel(v) for v in range(4)}
    nxt_verse = {v: (BAR[VERSES[v + 1]] if v < 3 else BAR[TAG]) for v in range(4)}
    # verse 1: every note a streak of starlight out of the star, alternating ways
    streaks = [(n[0], 1 if i % 2 else -1, min(1.0, 0.45 + 0.5 * n[1]), n[2]) for i, n in enumerate(MEL)
               if info[i][0] == 0 and info[i][1] < 16 - 1e-9 and n[0] < noels[0][0] - 1e-3]
    st_t = np.array([x[0] for x in streaks])
    far = max(porch - H.a['Side'], L - porch)
    reach_t = [kindle] + [x[0] + 0.4 for x in streaks]
    reach_f = [0.0] + [far * (i + 1) / len(streaks) for i in range(len(streaks))]
    # verse 2: the long notes and every note swell the rays
    v2_notes = [n for i, n in enumerate(MEL) if info[i][0] == 1 and n[0] < noels[1][0] - 1e-3]
    v2_t = np.array([n[0] for n in v2_notes])
    # verse 3: three lanterns come in from the free end of Right, a step on every note, to stand before the star
    v3_notes = [n for i, n in enumerate(MEL) if info[i][0] == 2 and n[0] < noels[2][0] - 1e-3]
    v3_t = np.array([n[0] for n in v3_notes])
    v3_t0, v3_t1 = v3_notes[0][0], v3_notes[-1][0] + v3_notes[-1][1]
    stand = porch + 0.55 * H.porch_half              # where the first lantern stops, on Porch Front by the star
    walk_len = L - stand
    # verse 4: a ring on every note, shells on the long notes from the two ends of the house
    v4_notes = [n for i, n in enumerate(MEL) if info[i][0] == 3 and n[0] < noels[3][0] - 1e-3]
    v4_t = np.array([n[0] for n in v4_notes])
    shells = []
    k = 0
    for n in v4_notes:
        if n[1] >= 1.0:
            start = H.a['Left'] if k % 2 == 0 else L
            shells.append(Firework(n[0] - 1.4, start, porch, rise=1.4, reach=900.0, speed=420.0, life=2.6))
            k += 1
    # "Born is the King of Israel": a pair of comets out of the star on every note
    born = [n for i, n in enumerate(MEL) if 20 <= info[i][1] <= 23 and info[i][0] < 4]
    born_t = np.array([n[0] for n in born])
    tag_notes = [n for i, n in enumerate(MEL) if info[i][0] == 4]
    tag_t = np.array([n[0] for n in tag_notes])
    t_last = MEL[-1][0]

    def recent(times, t, life):
        lo = np.searchsorted(times, t - life)
        hi = np.searchsorted(times, t + 1e-6, side='right')
        return range(lo, hi)

    for f in range(F):
        t = t_all[f]
        v, p = where(t)
        fade = 1 - smoothstep(END + 0.3, D, t)
        build = [0.0, 0.25, 0.5, 1.0, 0.8][v]
        # the night: deep blue, stars twinkling (more of them through the first verse), a little brighter each verse
        dens = 0.05 + 0.1 * smoothstep(0, BAR[VERSES[0] + 16], t)
        fr = light(NIGHT, (0.13 + 0.03 * build) * whole * fade)
        fr += light(STARW, (0.3 + 0.1 * build) * stars(t, dens) * odd * whole * fade)
        burst = 0.0 * d
        # the star, kindled on the first note, pulsing a little with every note
        k = int(np.searchsorted(starts, t + 1e-6, side='right')) - 1
        age = t - MEL[k][0] if k >= 0 else 9.0
        pulse = np.exp(-age / 0.4)
        s_on = smoothstep(kindle, kindle + 1.2, t)
        s_lvl = s_on * (0.7 + 0.15 * build + 0.15 * pulse)
        if t > t_last:
            s_lvl *= 1 - 0.5 * smoothstep(t_last + 1.0, D, t)
        fr += light(STARGOLD, s_lvl * star) + light(GOLD, 0.25 * s_lvl * halo)
        burst += 0.4 * s_on * halo * (0.4 + 0.6 * pulse)

        if v == 0 and t < noels[0][0] + 3.0:
            # the starlight spreads out of the star along the roofline, a little further on every note: behind its
            # bright edge the house stays lit with twinkling starlight, and every note sends a streak out to the edge
            reach = float(np.interp(t, reach_t, reach_f))
            w = 1 - smoothstep(noels[0][0], noels[0][0] + 3.0, t)
            inside = (fp <= reach) * w
            edge = np.exp(-((fp - reach) / 12.0) ** 2) * w
            fr += light(STARGOLD, (0.05 + 0.4 * tw(t, 0.28)) * inside)
            fr += light(WHITE, 0.85 * edge)
            burst += 0.6 * edge + 0.05 * inside
            for i in recent(st_t, t, 3.0):
                t0, way, strength, mp = streaks[i]
                a = t - t0
                head = porch + way * (240 + 12 * (mp - 62)) * a
                core, tail = comet(d, head, 160 + 120 * strength, way, 5.0)
                life = np.exp(-a / 2.0) * (way * s >= 0) * (fp <= reach + 10)
                fr += light(WHITE, 0.95 * strength * core * life)
                fr += light(GOLD, 0.7 * strength * tail * life * (0.3 + 0.7 * tw(t, 0.6)))
                burst += 0.6 * strength * tail * life
        elif v == 1 and t < noels[1][0] + 1.5:
            # rays streaming out along the whole house, swelling on every note; sparks ride them in the second half
            sw = 0.0
            for i in recent(v2_t, t, 2.0):
                sw += np.exp(-(t - v2_t[i]) / 0.5) * (0.5 + 0.5 * min(v2_notes[i][1], 1.0))
            ph = fp / (110.0 if p < 8 else 75.0) - (0.45 if p < 8 else 0.7) * t
            dash = np.clip(np.cos(2 * np.pi * ph), 0, 1) ** 2
            reach = 0.6 + 0.4 * np.exp(-fp / 700.0)
            w = smoothstep(BAR[VERSES[1] - 1], BAR[VERSES[1]], t) * (1 - smoothstep(noels[1][0], noels[1][0] + 1.5, t))
            lvl = w * (0.3 + 0.55 * min(sw, 1.2)) * dash * reach
            fr += light(GOLD, lvl * (0.55 + 0.45 * tw(t, 0.7)))
            fr += light(WHITE, (0.6 if p < 8 else 0.9) * lvl * (dash > (0.8 if p < 8 else 0.6)))
            if p >= 8:
                burst += 0.5 * w * dash * reach
        elif v == 2 and t < els[2] + 1.5:
            # three lanterns come in from the free end of Right, a step on every note; stars fall in along Left
            i = int(np.searchsorted(v3_t, t + 1e-6, side='right')) - 1
            if i >= 0:
                a = min((t - v3_t[i]) / 0.35, 1.0)
                stepf = (i + a * a * (3 - 2 * a)) / len(v3_notes)
            else:
                stepf = 0.0
            stepf = min(stepf, 1.0)
            arrive = smoothstep(v3_t0 - 1.5, v3_t0, t) * (1 - smoothstep(els[2], els[2] + 1.5, t))
            for q, col in enumerate((GOLD, WHITE, ICE)):
                pos = L - walk_len * stepf + 45 * q
                lamp = np.exp(-((d - pos) / 6.0) ** 2)
                glow = np.exp(-((d - pos) / 22.0) ** 2)
                fr += light(col, arrive * (0.95 * lamp + 0.3 * glow * (0.5 + 0.5 * tw(t, 0.8))))
                burst += 0.35 * arrive * glow
                trail = (d > pos) * np.exp(-(d - pos) / 160.0) * arrive
                fr += light(col, 0.5 * trail * tw(t, 0.25))
            # falling stars along Left and down Side, towards the porch
            for i2 in recent(v3_t, t, 5.5):
                a = t - v3_t[i2]
                head = H.a['Left'] + 210 * a
                core, tail = comet(d, head, 150, 1, 4.0)
                lim = (d <= porch - 12) * (d >= H.a['Side'])
                fr += light(STARW, (0.9 * core + 0.6 * tail * (0.3 + 0.7 * dust(t, 0.7))) * np.exp(-a / 2.2) * lim)
            # the star guides them: glitter round it on every note
            burst += 0.6 * pulse * halo
        elif v == 3:
            # the radiant verse: the house fills with twinkling gold, a ring out of the star on every note
            fill = smoothstep(BAR[VERSES[3] - 1], BAR[VERSES[3]] + 1.0, t) * (1 - smoothstep(els[3], BAR[TAG], t))
            fr += light(GOLD, fill * (0.08 + 0.42 * tw(t, 0.3)) * dissolve(order, fill, 0.2) * whole)
            burst += 0.05 * fill * whole
            for i in recent(v4_t, t, 3.5):
                a = t - v4_t[i]
                r = 280 * a
                rg = ring(d, porch, r, 12 + 16 * a) * np.exp(-a / 1.8)
                fr += light(WHITE, 1.0 * rg)
                burst += 0.6 * rg
        # verse 4's shells, bursting over the porch
        for sh in shells:
            shell, rg, embers = sh(d, t)
            if shell.any() or rg.any():
                fr += light(WHITE, 1.6 * np.clip(shell, 0, 1)) + light(STARGOLD, 1.3 * rg)
                burst += embers * 1.4

        # the refrain: each "Noel" rings out from the star, wider and brighter
        for vv in range(4):
            for q, t0 in enumerate(noels[vv]):
                a = t - t0
                if 0 <= a < 3.5:
                    speed = 170 + 60 * q + 30 * vv
                    r = speed * a
                    rg = ring(d, porch, r, 14 + 22 * a) * np.exp(-a / (0.9 + 0.35 * q))
                    lv = 0.85 + 0.08 * q + 0.04 * vv
                    col = (GOLD, WHITE, STARGOLD, WHITE)[(q + vv) % 4]
                    fr += light(col, lv * rg)
                    inner = (fp < r) * np.exp(-(r - fp) / 160.0) * np.exp(-a / 1.0)
                    fr += light(col, 0.3 * inner * tw(t, 0.5))
                    burst += 0.8 * rg + 0.4 * inner
                    fr += light(STARGOLD, 0.6 * np.exp(-a / 0.25) * star)
            # "Israel": the star blazes, gold dissolves over the house and settles until the next verse
            a = t - els[vv]
            nv = nxt_verse[vv] - els[vv]
            if 0 <= a < nv:
                u = smoothstep(0, 0.6, a) * (1 - smoothstep(nv - 1.0, nv, a))
                fr += light(STARGOLD, (0.15 + 0.4 * tw(t, 0.5)) * dissolve(order, u, 0.15) * whole * (0.6 + 0.1 * vv))
                fr += light(WHITE, 1.0 * np.exp(-a / 0.3) * np.exp(-(fp / 60.0) ** 2))
                burst += 0.25 * u * whole * np.exp(-a / 1.5)
        # "Born is the King of Israel": a pair of comets out of the star on every note
        for i in recent(born_t, t, 2.5):
            a = t - born_t[i]
            for way in (-1, 1):
                head = porch + way * 320 * a
                core, tail = comet(d, head, 170, way, 5.0)
                beyond = (way * s >= 0)
                fr += light(WHITE, 0.9 * core * np.exp(-a / 1.0) * beyond)
                fr += light(STARGOLD, 0.5 * tail * np.exp(-a / 1.0) * beyond * (0.4 + 0.6 * tw(t, 0.6)))
                burst += 0.6 * tail * np.exp(-a / 1.0) * beyond
        # the tag: slow wide rings, the house in a gold shimmer that fades to the star
        if t >= els[3]:
            for i in recent(tag_t, t, 3.5):
                a = t - tag_t[i]
                rg = ring(d, porch, 200 * a, 20 + 20 * a) * np.exp(-a / 1.4)
                fr += light(STARGOLD, 0.7 * rg * fade)
                burst += 0.5 * rg
            g = smoothstep(els[3] + 0.3, BAR[TAG] + 0.5, t) * (1 - smoothstep(t_last + 0.5, END + 1.0, t))
            fr += light(GOLD, g * (0.06 + 0.35 * tw(t, 0.35)) * whole)
        fr += light(WHITE, 0.9 * gl(t, np.clip(burst * fade, 0, 0.8)))
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def score(M, G):
    """A harp breaking the chords under a clarinet in the first verse, cellos and a soft bass on the roots. The second
    verse is violins over the organ, horns on our harmony; the third oboe doubled softly by flute over the harp
    and soft violas, clarinets on the harmony; the fourth trumpets with violins, trombones on the
    harmony, the organ full, timpani on the downbeats of the refrain. A tubular bell rings each "Noel" from the star
    with a harp spreading up under it, a timpani roll under every "Israel", and the tag ends on a bell. Notes under
    0.45 s are played from the recorded staccato and spiccato; longer ones are held for their full length."""
    H = House(G)
    o = Orchestra(M, level=2.6, produced=True)
    man, ped = organ(M, level=1.6 / 3.5, produced=True)
    bells = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    o.bus('bells', 0.28, 'bells')
    porch = H.pan_run('Porch Front')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.96, v, pan, gain)

    for t, dd, m, v, h, _ in MEL:
        vv, p = where(t)
        if vv == 0:
            blow('clarinets', m, t, dd, v + 6, -0.1, 0.6)
        elif vv == 1:
            blow('violins', m, t, dd, v + 2, 0.2, 0.55)
        elif vv == 2:
            blow('oboes', m, t, dd, v + 8, 0.25, 0.5)
            blow('flutes', m, t, dd, v - 8, -0.3, 0.25)
        else:
            blow('trumpets', m, t, dd, v - 8, porch, 0.4)
            blow('violins', m, t, dd, v - 8, 0.2, 0.35)
    for t, dd, m, v, h, _ in HAR:
        vv, p = where(t)
        sec = {1: 'horns', 2: 'clarinets'}.get(vv, 'trombones')
        blow(sec, m, t, dd, v - (6 if vv == 1 else 14), -0.25, 0.4)
    for t, dd, m, v, h, _ in BASS:
        vv, p = where(t)
        o.play('cellos', m + 12 if m < 43 else m, t, dd * 0.96, v - 12, -0.2, 0.35)
        o.play('basses', m, t, dd * 0.96, v - 14, 0.2, 0.3)
        if vv in (1, 3, 4):
            M.add('pedal', ped.play(m, v - 10, dd), t - 0.02, 1.0, 0.0)
    # chords: the organ in the second and fourth verses and the tag; the harp breaks them in quavers in the first and
    # third; soft violas hold them in the third
    chords = {}
    for n in CHD:
        chords.setdefault(n[0], []).append(n)
    q = 60 / 108 / 2
    for t0, ns in sorted(chords.items()):
        vv, p = where(t0)
        dd = ns[0][1]
        tones = sorted(n[2] for n in ns)
        vel = ns[0][3]
        if vv in (1, 3, 4):
            for mm in tones:
                M.add('organ', man.play(mm, vel - (14 if vv == 1 else 12), dd), t0 - 0.02, 1.0, 0.0)
        if vv in (0, 2):
            pat = tones + [tones[-1] + 12 - 12 * (tones[-1] + 12 > 79)] + tones[1:][::-1]
            k, t = 0, t0
            while t < t0 + dd - 1e-3:
                o.play('harp', pat[k % len(pat)], t, 0.1, vel - 6, 0.35, 0.5)
                k += 1
                t += q
        if vv == 2:
            for mm in tones[1:]:
                o.play('violas', mm, t0, dd, vel - 26, -0.1, 0.25)
    # a bell for every "Noel" from the star, a harp spreading up under it; a roll under every "Israel"
    for v in range(4):
        up = 2 if v == 3 else 0
        for qn, t0 in enumerate(noel_times(v)):
            M.add('bells', bells.play((62, 66, 69, 74)[qn] + up, 88 + 4 * qn), t0, 0.45, porch)
            for i, mm in enumerate((62, 66, 69, 74, 78)):
                o.play('harp', mm + up, t0 + 0.035 * i, 0.1, 70 + 3 * i, porch, 0.35)
        o.hit('timpani roll', israel(v) - 0.6, 88 + 4 * v, pitch=0 + up, gain=0.22)
    for b in (VERSES[3] + 16, VERSES[3] + 17, VERSES[3] + 18, VERSES[3] + 20):
        o.hit('timpani', BAR[b], 104, pitch=2, gain=0.3)
    o.hit('cymbal swell', BAR[VERSES[3] - 1] - 0.6, 98, gain=0.28)
    o.hit('crash', BAR[VERSES[3]] - 0.56, 96, gain=0.25)
    M.add('bells', bells.play(64, 100), MEL[-1][0], 0.55, porch)
    o.hit('timpani roll', MEL[-1][0], 84, pitch=2, gain=0.22)
