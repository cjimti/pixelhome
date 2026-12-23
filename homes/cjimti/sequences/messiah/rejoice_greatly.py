"""Rejoice Greatly: a carnival, with the soprano's runs tearing round the house as rainbow comets.

The house is a carnival: slanting stripes of hot pink, orange, turquoise and violet that jump a step on every beat and
flash with the strings, blazing when they play forte and dropping to dark jewel colours when they play piano, so the
echoes are echoes of light too. The violins' semiquavers throw streamers, a handful of coloured sparks for every note.

The soprano is the star turn. Her plain notes, "Rejoice, rejoice", "O daughter of Zion", burst gold from the middle of
Porch Front and ring out over the stripes. And every time the words break into a run she leaves the porch and tears
along the roofline, a white-hot comet with a long rainbow tail, a step for every semiquaver, its head bobbing with the
tune: one run from the left to the right, the next back again, and the longest, four bars of "rejoice", lap after lap.

"And shout, shout, shout, shout": four explosions, on Left, on Right, on the porch and over the whole house, each in its
own colour, the stripes blown away in front of them. "Rejoice greatly": one last run and a gold burst; the closing
ritornello comes in with everything at once, drops to a whisper for the echo, and lands on the last chord in a storm of
streamers.

The music is Handel's own: Messiah No. 18, the 4/4 Allegro, from the ritornello's last bar through the soprano's
first statement to the strings' answer after the first long "rejoice", then from the return's "rejoice" through "and
shout ... rejoice greatly", and the closing ritornello's cadence, transcribed from Prout's full score (Novello, 1902)
into rejoice_greatly.musicxml and timed by scripts/score_excerpt.py at Prout's Allegro. Strings as Handel scored
them, with a harpsichord continuo; the soprano's line on a flute with an oboe.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter

CODE = 'MS13'
TITLE = 'Rejoice Greatly'
KIND = 'show'
DESCRIPTION = ("A carnival in pink, orange and turquoise: the soprano's runs tear round the house as rainbow comets, and "
               "every \"shout\" is an explosion of colour.")
VOICEOVER = 'Rejoice greatly, O daughter of Zion: behold, thy King cometh unto thee.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Soprano', 'Vn1', 'Vn2', 'Va', 'Bassi')}
SOP = PART['Soprano']
SEG = EX['segments']
T_RETURN = SEG[1]['start']
T_CODA = SEG[2]['start']
T_LAST = BAR[108]
BEAT = (BAR[9] - BAR[8]) / 4
SHOUTS = [p[0] for p in EX['singing'] if 'shout' in p[3]]


def runs():
    """The soprano's melismas: unbroken runs of six or more short notes, as lists of notes."""
    out, cur = [], []
    for n in SOP:
        if n[1] <= 0.2 and (not cur or n[0] - (cur[-1][0] + cur[-1][1]) < 0.05):
            cur.append(n)
        else:
            if len(cur) >= 6:
                out.append(cur)
            cur = [n] if n[1] <= 0.2 else []
    if len(cur) >= 6:
        out.append(cur)
    return out


RUNS = runs()
IN_RUN = {tuple(n) for r in RUNS for n in r}
PLAIN = [n for n in SOP if tuple(n) not in IN_RUN]

PINK = hexc('#ff0c80')
ORANGE = hexc('#ff5a00')
TURQ = hexc('#00d0d0')
VIOLET = hexc('#8010ff')
BLUE = hexc('#0c48ff')
GREEN = hexc('#10e048')
GOLD = hexc('#ffb410')
RED = hexc('#ff1020')
SUN = hexc('#ffe6a0')
WHITE = hexc('#fff8ec')
STRIPES = [PINK, ORANGE, TURQ, VIOLET]
TAIL = [WHITE, GOLD, ORANGE, RED, PINK, VIOLET, BLUE, TURQ]
PAPER = np.array([PINK, GOLD, TURQ, GREEN, ORANGE])
BLAST = [PINK, TURQ, GOLD, RED]


def loudness():
    """The strings' dynamic through the excerpt, 0 (piano) .. 1 (forte), from their velocities, smoothed."""
    F = nframes(D)
    v = np.full(F, np.nan)
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, d, m, vel, h, _ in PART[p]:
            a, b = int(t / DT), int(min(t + max(d, 0.25), D) / DT)
            v[a:b] = np.fmax(v[a:b], np.clip((vel - 55) / 41, 0, 1))
    # hold the last level through rests, then smooth over a quarter second
    last = 0.6
    for i in range(F):
        if np.isnan(v[i]):
            v[i] = last
        last = v[i]
    k = np.ones(10) / 10
    return np.convolve(v, k, mode='same')


# Carnival lanterns: stripes turning a step a beat, streamers for the violins, her plain notes in gold bursts, a comet lapping
# every ball for each of her runs, and a shout for each ball and one for all.
BALL_GLOW = [PINK, TURQ]
_stripes = lambda lv=0.85: balls.spin(STRIPES, balls.every(BEAT, 0), 4, 0.8, soft=0.15, lv=lv)
_plain = [n[0] for n in PLAIN]
BALLS = [(0, _stripes(), balls.shower('Vn1', PAPER, 0.2)),
         (SOP[0][0], balls.burst(_plain, [GOLD, SUN], 0.5), _stripes(0.65), balls.shower('Vn1', PAPER, 0.15)),
         (T_CODA, _stripes(1.0), balls.shower('Vn1', PAPER, 0.35)),
         (T_LAST, balls.burst([T_LAST, END - 0.7], [SUN], 1.0), balls.spin(TAIL, balls.every(BEAT / 2, 0), 8, soft=1.0), balls.glitter(PAPER, 0.25))]
for _k, _r in enumerate(RUNS):
    _z = _r[-1][0] + _r[-1][1]
    BALLS += [(_r[0][0], balls.orbit([WHITE], 0.68, 1, 0.5, 1.0, 0.7, (-1) ** _k), balls.spin(TAIL, 'Soprano', 8, 0.6, soft=1.0, lv=0.8, way=(-1) ** _k), balls.shower('Soprano', WHITE, 0.2)),
              (_z, balls.burst(_plain, [GOLD, SUN], 0.5), _stripes(0.7), balls.shower('Vn1', PAPER, 0.2))]
BALLS = [q for q in BALLS if not SHOUTS[0] - 0.05 <= q[0] <= SHOUTS[3] + 0.8]
for _k, (_t, _w) in enumerate(zip(SHOUTS, ('t', 'r', 'p', 'tpr'))):
    BALLS += [(_t, balls.burst([_t], [BLAST[_k]], 0.9, who=_w), balls.shower([_t], SUN, 0.8, who=_w), _stripes(0.45))]
BALLS += [(SHOUTS[3] + 0.9, balls.burst(_plain, [GOLD, SUN], 0.5), _stripes(0.7), balls.shower('Vn1', PAPER, 0.2))]


def render(G, seed=13):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    paper, glit = Glitter(G.N, seed, 8.0), Glitter(G.N, seed + 1, 11.0)
    loud = loudness()
    violins, bass, plain = Onsets(PART['Vn1']), Onsets(PART['Bassi']), Onsets(PLAIN)
    # each run's way along the house: at most a lap in two seconds, turning at the ends, a step to every note
    laps = []
    for i, r in enumerate(RUNS):
        t0, t1 = r[0][0], r[-1][0] + r[-1][1]
        lo, hi = min(n[2] for n in r), max(n[2] for n in r)
        laps.append((t0, t1, Onsets(r), len(r), max(1, round((t1 - t0) / 2.4)), 1 if i % 2 == 0 else -1, r, lo, hi))
    blasts = [(SHOUTS[0], H.mid('Left'), 520.0), (SHOUTS[1], H.mid('Right'), 520.0), (SHOUTS[2], H.porch, 620.0),
              (SHOUTS[3], H.porch, 1700.0)][:len(SHOUTS)]
    for f in range(F):
        t = f * DT
        L = loud[f]
        beat = t / BEAT
        k = int(beat + 1e-6)
        kick = np.exp(-(beat - k) * BEAT / 0.16)
        e = max(0.8 * violins.hit(t, 0.12), bass.hit(t, 0.16))
        # ---- the carnival's stripes: a jump on every beat, forte ablaze, piano in dark jewels ----
        u = min(1.0, (beat - k) * BEAT / 0.1)
        q = k - 1 + u * u * (3 - 2 * u)
        slant = d / 48.0 + 0.5 * q
        col = cycle(STRIPES, slant, 0.18)
        seam = smoothstep(0.0, 0.10, slant % 1)
        fr = light(col, (0.34 + 0.18 * L + (0.26 + 0.24 * L) * max(kick, e)) * (0.45 + 0.55 * seam))
        # streamers: coloured sparks with the violins' semiquavers
        g = paper(t, (0.05 + 0.3 * L) * violins.hit(t, 0.14), 1.4)
        fr = over(fr, PAPER[paper.pick(t, 5)], np.minimum(1, 1.8 * g), 1.0)
        # ---- the soprano's plain notes: gold bursts from the porch, ringing out ----
        fr = over(fr, GOLD, rings(dist, t, plain, 780.0, 30.0, 1.7, 0.8, tail=50.0), 1.0)
        fr = over(fr, GOLD, H.m['Porch Front'] * np.exp(-plain.age(t) / 0.25), 0.4 + 0.6 * np.sin(np.pi * (dist / 46.0 - 2.6 * t)) ** 2)
        # ---- the runs: a white-hot comet with a rainbow tail ----
        for t0, t1, ons, count, n_laps, way0, r, lo, hi in laps:
            if not t0 - 0.02 <= t < t1 + 0.9:
                continue
            s = min(1.0, ons.step(t, 0.08) / max(1, count - 1)) * n_laps
            lap = min(int(s), n_laps - 1)
            x = s - lap
            way = way0 if lap % 2 == 0 else -way0
            fade = 1.0 if t < t1 else np.exp(-(t - t1) / 0.25)
            m = r[min(count - 1, max(0, ons.count(t) - 1))][2]
            head = (x if way > 0 else 1 - x) * H.L + 26.0 * way * ((m - lo) / max(1, hi - lo) - 0.5)
            behind = (head - d) * way
            tail = np.where(behind > 0, smoothstep(760.0, 150.0, behind), 0.0)
            fr = fr * (1 - 0.6 * fade * np.exp(-(behind / 380.0) ** 2))[:, None]       # the stripes dim round it
            fr = over(fr, cycle(TAIL, np.clip(behind, 0, 760) / 100.0, 0.8), fade * tail, 1.0)
            fr = over(fr, WHITE, fade * np.exp(-(behind / 24.0) ** 2), 1.0)
            fr += light(WHITE, 1.0 * glit(t, 0.4 * fade * tail, 1.4))
        # ---- the shouts ----
        for i, (ts, at, size) in enumerate(blasts):
            a = t - ts
            if 0 <= a < 1.5:
                away = np.abs(d - at)
                r = size * (1 - np.exp(-a / 0.22))
                inside = smoothstep(r + 12, r - 12, away) * np.exp(-a / 0.7)
                wave = 0.5 + 0.5 * np.sin(2 * np.pi * (away / 70.0 - 3.0 * a))
                fr = over(fr, BLAST[i], inside, 0.55 + 0.45 * wave)
                fr = over(fr, WHITE, np.exp(-((away - r) / 30.0) ** 2) * np.exp(-a / 0.4), 1.0)
                g = glit(t, 0.7 * inside, 1.3)
                fr = over(fr, WHITE, np.minimum(1, 1.8 * g), 1.0)
        # ---- the last chord: a storm of streamers out to both ends ----
        if t >= T_LAST:
            a = t - T_LAST
            r = a / 0.6
            inside = smoothstep(r + 0.02, r - 0.02, far)
            ph = dist / 75.0 - 1.9 * t
            fr = over(fr, cycle([GOLD, PINK, TURQ, ORANGE], ph, 0.4), inside, 0.6 + 0.4 * max(e, np.exp(-a / 0.5)))
            fr = over(fr, WHITE, np.exp(-((far - r) / 0.06) ** 2), 1.0)
            g = paper(t, inside * (0.15 + 0.5 * np.exp(-a / 1.3)), 1.3)
            fr = over(fr, PAPER[paper.pick(t, 5)], np.minimum(1, 1.8 * g), 1.0)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Strings as Handel scored them, first violins left to the bassi right, with a harpsichord continuo; the
    soprano on a flute with an oboe, from the porch."""
    o = Orchestra(M, level=3.4)
    pan = {'Vn1': -0.45, 'Vn2': -0.2, 'Va': 0.2, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.1), v - (6 if p == 'Vn1' else 9), pan[p], 0.4)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.1), v - 4, pan[p], 0.42)
            else:
                o.play('cellos', m, t, max(dd, 0.12), v - 2, pan[p], 0.48)
                o.play('basses', m if m < 48 else m - 12, t, max(dd, 0.16), v - 10, pan[p], 0.3)
    for t, dd, m, v, h, _ in SOP:                                     # the soprano, from the porch
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('flutes', m, t, max(dd, 0.12), v + 12, 0.0, 0.62)
        o.play('oboes', m, t, max(dd, 0.12), v - 4, 0.0, 0.26)
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(96, v - 6)), min(dd, 0.3)) for t, dd, m, v, h, _ in PART['Bassi']]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.4, 0.0)
