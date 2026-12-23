"""Hallelujah: the finale, the whole house jumping in every colour, trumpets as fireworks, and one great silence.

Every syllable of every "Hallelujah" is a jump: the whole house is in wide blocks of red, gold, green and blue, and they
all move one along and flash on each chord the choir sings, with sparks flying off the strong ones. "For the Lord God
omnipotent reigneth", which Handel sets with everyone in unison, is one great stream of light: the colours melt into a
single river that runs the length of the house, changing colour with the tune, red at the bottom to violet at the top.
Then the trumpets and drums come in on the answering Hallelujahs: every trumpet note is a firework, every
drum stroke a thump of orange at both ends of the house.

"The kingdom of this world" is hushed: midnight blue, stars, a single slow pulse. On "is become" gold bursts out of the
porch and drives the night off both ends. "King of Kings": the sopranos climb on long held notes, and each one
crowns the next run of the house in gold with jewels running round it, ruby, emerald, sapphire, from Left round to
Right, while everybody else's "for ever and ever, Hallelujah" flashes over the rest, until the whole house is crowned.

The last Hallelujahs jump twice as bright. Then Handel's grand pause: black, with the last sparks falling. And the
Adagio: "Hal-le-lu-jah", a ring of fire for each syllable, red, gold, blue, and on the last chord every colour there is
streams out of the porch to both ends of the house, and fireworks go off all along it.

The music is Handel's own: Messiah No. 44, bars 4-7, 12-14 and 16, 33-37, 51-54, 57-60 and 63-69 (the three held steps
of "King of Kings" and the fortissimo "and Lord of Lords") and 90-94, transcribed from Prout's full score (Novello,
1902) into hallelujah.musicxml and timed by scripts/score_excerpt.py at crotchet 84 (Prout marks 72; a little quicker
to fit), the grand pause held 1.5 s longer and the last Hallelujah taken Adagio as Handel's autograph marks it.
Strings, voices, two trumpets and timpani as Handel scored them; the chorus on strings with oboes and bassoons
doubling, and the organ under the chorus throughout.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Firework, Glitter, Twinkle

CODE = 'MS15'
TITLE = 'Hallelujah'
KIND = 'show'
DESCRIPTION = ("The finale: the whole house jumps in every colour on every Hallelujah, the trumpets set off fireworks, the "
               "King of Kings is crowned run by run, and after the grand pause it all goes up at once.")
VOICEOVER = 'Hallelujah.'

EX = excerpt(__file__)
BAR = {}
for m, t in EX['bars']:
    BAR.setdefault(int(m), t)
SEG = EX['segments']
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p)
        for p in ('S', 'A', 'T', 'B', 'Tr1', 'Tr2', 'Timp', 'Vn1', 'Vn2', 'Va', 'Bassi')}
CHORUS = PART['S'] + PART['A'] + PART['T'] + PART['B']


def seg_start(m):
    return next(s['start'] for s in SEG if abs(s['measures'][0] - m) < 0.01)


def seg_end(m):
    return next(s['start'] + s['seconds'] for s in SEG if abs(s['measures'][0] - m) < 0.01)


T_UNISON, T_UNISON_END = BAR[12], BAR[14]
T_KINGDOM, T_KINGDOM_END = seg_start(33.75), seg_end(33.75)
T_BECOME = BAR[36]
# the held steps of King of Kings, each crowning the next run
STEPS = [seg_start(51.5), seg_start(57.5), seg_start(63.5), BAR[67], BAR[68]]
RUNS = ['Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right']
T_KINGS_END = seg_end(63.5)
_rests = [(PART['S'][i][0] + PART['S'][i][1], PART['S'][i + 1][0]) for i in range(len(PART['S']) - 1)]
T_PAUSE, T_PAUSE_END = max(_rests, key=lambda r: r[1] - r[0])        # the grand pause: the longest silence
T_LAST = PART['S'][-1][0]                                             # the final chord

RED = hexc('#ff0818')
ORANGE = hexc('#ff5c00')
GOLD = hexc('#ffb010')
GREEN = hexc('#08d838')
TURQ = hexc('#00d0d0')
BLUE = hexc('#0840ff')
NAVY = hexc('#0414a8')
VIOLET = hexc('#8414ff')
PINK = hexc('#ff1488')
SUN = hexc('#ffe6a0')
WHITE = hexc('#fff8ec')
BLOCKS = [RED, GOLD, GREEN, GOLD, BLUE, GOLD]
RAINBOW = [RED, ORANGE, GOLD, GREEN, TURQ, BLUE, VIOLET, PINK]
SHELLS = [GOLD, PINK, TURQ, SUN, GREEN]
JEWELS = [RED, GREEN, BLUE]


# Every Hallelujah jumps the balls' rings of cups a colour on. The unison turns them as one rainbow; trumpets are fireworks,
# a ball each; the kingdom of this world is stars; the King of Kings is crowned in gold with jewels circling; and after the
# grand pause each syllable bursts out of all three.
BALL_GLOW = [GOLD, BLUE]
_sop = sorted({n[0] for n in PART['S']})
_jump = lambda lv=0.95: balls.rows(('S', 'A', 'T', 'B'), BLOCKS, lv)
BALLS = [(0, _jump(), balls.shower('S', WHITE, 0.3)),
         (T_UNISON, balls.spin(RAINBOW, 'S', 8, 0.8, soft=1.0), balls.glitter(WHITE, 0.08)),
         (T_UNISON_END, _jump(0.85), balls.burst(('Tr1', 'Tr2'), SHELLS, 0.5, turn=True), balls.shower('Tr1', WHITE, 0.4)),
         (T_KINGDOM, balls.stars([WHITE, BLUE], 0.3, 0.85), balls.glow([NAVY, BLUE, VIOLET], 0.55, 7.0)),
         (T_BECOME, balls.burst([T_BECOME], [SUN], 1.0), balls.climb('S', [ORANGE, GOLD, SUN], fill=0.7), balls.glitter(SUN, 0.10))]
for _k, _s in enumerate(STEPS):
    BALLS += [(_s, balls.burst([_s], [SUN], 1.0), balls.orbit(JEWELS, 1.4 - 0.15 * _k, 3, 0.25, 1.0, 1.0), balls.glow([GOLD], 0.6 + 0.05 * _k), balls.shower(('A', 'T', 'B'), WHITE, 0.15 + 0.05 * _k),
               balls.trio('build' if _k % 2 == 0 else 'wave', ('A', 'T', 'B'), [GOLD, *JEWELS]))]
BALLS += [(T_KINGS_END, _jump(1.0), balls.burst(('Tr1', 'Tr2'), SHELLS, 0.5, turn=True), balls.shower('Timp', WHITE, 0.45)),
          (T_PAUSE, balls.gather([GOLD, ORANGE], 0.7, 0.5, 0.0, 2.2), balls.ember([ORANGE], 0.5)),
          (T_PAUSE_END, balls.burst([x for x in _sop if x >= T_PAUSE_END - 0.05], [RED, GOLD, BLUE, SUN], 1.3), balls.glow([GOLD, RED], 0.55), balls.glitter(WHITE, 0.06), balls.trio('together')),
          (T_LAST, balls.burst([T_LAST], [SUN], 1.0), balls.spin(RAINBOW, balls.every(0.35, T_LAST), 8, 0.8, soft=0.6), balls.glitter([WHITE, GOLD, PINK, TURQ], 0.22))]


def render(G, seed=15):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks, stars = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 8.0), Twinkle(G.N, seed + 2, 1.0)
    chords = Onsets(CHORUS)
    drums = Onsets(PART['Timp'])
    sop = PART['S']
    s_on = np.array([n[0] for n in sop])
    s_lo, s_hi = min(n[2] for n in sop), max(n[2] for n in sop)
    mask = {r: H.m[r] + (H.m['Side'] if r == 'Left' else 0) for r in RUNS}
    adagio = Onsets(CHORUS, T_PAUSE_END - 0.05)

    def shell(t0, i, reach_=150.0):
        at01 = [0.0, -0.42, 0.42, -0.75, 0.75, -0.2, 0.2, -0.9, 0.9][i % 9]
        span = H.porch if at01 < 0 else H.L - H.porch
        at = H.porch + at01 * span
        return Firework(t0 - 0.25, at + (0.2 * span if i % 2 else -0.2 * span), at, 0.25, reach_, 430.0, 1.4), SHELLS[i % 5]
    shows = [shell(t0, i) for i, t0 in enumerate(Onsets(PART['Tr1']).t) if t0 < T_PAUSE and not T_KINGDOM <= t0 < T_KINGDOM_END]
    shows += [shell(T_LAST + 0.35 * i, 2 * i + 1, 190.0) for i in range(1, 12)]

    def jump(t, colours, width, base):
        """The house in blocks of colour that move one along and flash on every chord."""
        q, e = chords.step(t, 0.07), chords.hit(t, 0.2)
        x = dist / width - q
        fr = light(cycle(colours, x, 0.10), base + (1 - base) * e)
        fr = fr * (0.25 + 0.75 * smoothstep(0.0, 0.1, x % 1))[:, None]
        return fr + light(WHITE, 1.0 * glit(t, 0.05 + 0.3 * e, 1.6)), e

    for f in range(F):
        t = f * DT
        if T_UNISON - 0.02 <= t < T_UNISON_END - 0.4:
            # ---- the unison: one river of light, its colour climbing and falling with the tune ----
            i = int(np.searchsorted(s_on, t + 1e-6, side='right')) - 1
            a = t - s_on[i]
            p0, p1 = sop[max(0, i - 1)][2], sop[i][2]
            m = p0 + (p1 - p0) * min(1.0, a / 0.15)
            hue = 7.0 * (m - s_lo) / (s_hi - s_lo)
            flow = dist / 150.0 - 1.6 * t
            fr = light(cycle(RAINBOW, hue + 0.8 * np.sin(2 * np.pi * dist / 420.0 - 2.0 * t), 1.0),
                       0.55 + 0.25 * np.sin(2 * np.pi * flow) + 0.2 * np.exp(-a / 0.25))
            r = a / 0.8
            fr = over(fr, WHITE, np.exp(-((far - r) / 0.035) ** 2) * np.exp(-a / 0.9), 1.0)
            fr += light(WHITE, 0.95 * glit(t, 0.08, 1.6))
        elif T_KINGDOM <= t < T_KINGDOM_END:
            # ---- the kingdom of this world: midnight and stars; "is become": gold drives the night away ----
            slow = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 420.0 - 0.28 * t))
            fr = light(cycle([NAVY, BLUE, VIOLET, NAVY], d / 330.0 - 0.16 * t, 1.0), 0.28 + 0.22 * slow + 0.12 * chords.hit(t, 0.4))
            fr = over(fr, WHITE, np.clip(1.4 * stars(t, 0.35), 0, 1), 0.95)
            a = t - T_BECOME
            if a >= 0:
                r = a / (T_KINGDOM_END - T_BECOME - 1.2)
                ph = dist / 110.0 - 1.2 * t
                gold = light(cycle([GOLD, ORANGE, SUN, ORANGE], ph, 0.6), 0.6 + 0.2 * np.sin(2 * np.pi * 2 * ph) + 0.2 * chords.hit(t, 0.2))
                w = smoothstep(r + 0.02, r - 0.02, far)[:, None]
                fr = fr * (1 - w) + gold * w
                fr = over(fr, WHITE, np.exp(-((far - r) / 0.04) ** 2), 1.0)
                fr += light(SUN, 1.0 * sparks(t, 0.2 * w[:, 0], 1.5))
        elif STEPS[0] - 0.02 <= t < T_KINGS_END:
            # ---- King of Kings: each held note crowns the next run in gold and jewels ----
            fr, e = jump(t, [NAVY, BLUE, VIOLET, BLUE], 74.0, 0.34)
            for i, (ts, r) in enumerate(zip(STEPS, RUNS)):
                a = t - ts
                if a < 0:
                    continue
                grow = mask[r] * smoothstep(a / 0.4 + 0.02, a / 0.4 - 0.02, np.abs(d - H.mid(r)) / 420.0)
                x = d / 22.0 - 2.4 * t
                bead = x % 3
                crown = cycle([GOLD, GOLD, JEWELS[(i + int(t / 1.4)) % 3]], x, 0.15)
                fr = over(fr, crown, grow, 0.62 + 0.38 * e)
                fr = over(fr, WHITE, grow * (np.abs(bead - 1) < 0.16), 0.9)
                if a < 1.4:
                    fr = over(fr, WHITE, mask[r] * np.exp(-a / 0.2), 1.0)
                    away = np.abs(d - H.mid(r))
                    fr = over(fr, GOLD, np.exp(-((away - 1400 * a) / 50.0) ** 2), 1.0)
                    fr += light(WHITE, 1.0 * glit(t, 0.7 * mask[r] * np.exp(-a / 0.5), 1.4))
        elif T_PAUSE <= t < T_PAUSE_END - 0.02:
            # ---- the grand pause: black, the last sparks falling ----
            a = t - T_PAUSE
            fr = light(GOLD, 1.0 * sparks(t, 0.22 * np.exp(-a / 0.9) + 0.012, 1.3))
        elif t >= T_PAUSE_END - 0.02:
            # ---- the Adagio: a ring of fire for each syllable, then everything ----
            if t < T_LAST:
                k, a = adagio.count(t), adagio.age(t)
                c = [RED, GOLD, BLUE, GOLD][(k - 1) % 4]
                r = a / 1.0
                fr = light(cycle([c, c * 0.35], dist / 60.0 - 1.1 * t, 0.6), (far < r) * (0.5 + 0.5 * np.exp(-a / 0.8)))
                fr = over(fr, WHITE, np.exp(-((far - r) / 0.05) ** 2), 1.0)
                fr += light(SUN, 1.0 * glit(t, 0.35 * np.exp(-a / 0.8) * (far < r), 1.5))
            else:
                a = t - T_LAST
                r = a / 0.8
                ph = dist / 92.0 - 1.4 * t
                fr = light(cycle(RAINBOW, ph, 0.45), smoothstep(r + 0.02, r - 0.02, far) * (0.68 + 0.32 * np.sin(2 * np.pi * ph)))
                fr = over(fr, WHITE, np.exp(-((far - r) / 0.07) ** 2), 1.0)
                fr = over(fr, WHITE, np.exp(-a / 0.12) * np.ones(G.N), 1.0)
                fr += light(WHITE, 1.0 * glit(t, 0.14 + 0.4 * np.exp(-a / 1.2), 1.5))
        else:
            # ---- the Hallelujahs ----
            last = t >= T_KINGS_END
            fr, e = jump(t, BLOCKS if not last else [RED, GOLD, BLUE, GOLD, GREEN, GOLD, VIOLET, GOLD], 88.0 if not last else 56.0, 0.42)
        # the drums: a thump of orange in from both ends
        if (t < T_PAUSE) and drums.age(t) < 0.6 and not T_KINGDOM <= t < T_KINGDOM_END:
            fr = over(fr, ORANGE, smoothstep(0.55, 1.0, far) * np.exp(-drums.age(t) / 0.16), 1.0)
        # the trumpets: fireworks
        if not T_PAUSE <= t < T_LAST:
            for fw, c in shows:
                if 0 <= t - fw.t0 < 1.7:
                    sh, rg, em = fw(d, t)
                    b = t - fw.burst
                    if b >= 0:
                        hole = (np.abs(d - fw.at) < min(fw.reach, 430 * b)) * np.exp(-b / 0.35)
                        fr = fr * (1 - 0.8 * hole)[:, None]
                    fr = over(fr, WHITE, np.clip(sh, 0, 1), 1.0)
                    fr = over(fr, c, np.clip(1.5 * rg, 0, 1), 1.0)
                    fr = over(fr, c, np.minimum(1, 1.6 * sparks(t, np.clip(1.4 * em, 0, 1), 1.4)), 1.0)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """The chorus on strings with oboes and bassoons doubling and the organ under it; Handel's strings, trumpets and
    timpani; timpani rolls under the last Hallelujah and its chord."""
    import glob
    import os
    import re
    from pixelhome.audio import SR, VSCO, _Voice, _load, _fade_out

    class Pipes(_Voice):
        """The VSCO2 pipe organ: samples are numbered, every third key."""

        def __init__(self, pattern, first):
            self.zones = {}
            for path in sorted(glob.glob(os.path.join(VSCO, pattern))):
                self.zones[first + int(re.search(r'_(\d+)(?:_rr\d+)?\.wav$', path).group(1))] = path
            self.keys = np.array(sorted(self.zones))

        def play(self, n, vel=100, dur=1.0, release=0.3):
            n = self._place(n)
            k = int(self.keys[np.argmin(np.abs(self.keys - n))])
            a = _load(self.zones[k])[:, int(0.04 * SR):]
            idx = np.arange(int((dur + release) * SR)) * 2 ** ((n - k) / 12)
            idx = idx[idx < a.shape[1] - 1]
            res = np.vstack([np.interp(idx, np.arange(a.shape[1]), a[c]) for c in range(2)])
            return _fade_out(res * (vel / 127) ** 1.3, dur, release)

    order = np.argsort(G.pd)
    xs, ds = G.pos[order, 0], G.pd[order]
    x0, x1 = xs.min(), xs.max()

    def pan_at(dd):
        return float(0.85 * (2 * (np.interp(dd, ds, xs) - x0) / (x1 - x0) - 1))

    pfd = G.pd[G.seg['Porch Front']]
    porch = pan_at(0.5 * (pfd.min() + pfd.max()))

    def last(t, dd):
        return dd + HOLD if abs(t + dd - END) < 0.05 else dd

    LV = 1.5
    o = Orchestra(M, level=LV)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.12), v - 4, pan[p], 0.42)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.12), v - 6, pan[p], 0.38)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), v - 4, pan[p], 0.42)
            else:
                o.play('cellos', m if m < 60 else m - 12, t, max(dd, 0.15), v - 2, pan[p], 0.5)
                o.play('basses', m - 12 if m >= 48 else m, t, max(dd, 0.2), v - 8, pan[p], 0.36)
    parts = {'S': [('violins', 0, -6, 0.45), ('oboes', 0, -10, 0.32)],
             'A': [('violins', 0, -8, 0.35), ('violas', 0, -8, 0.3)],
             'T': [('violas', 0, -6, 0.42), ('bassoons', 0, -12, 0.25)],
             'B': [('cellos', 0, -6, 0.42), ('basses', -12, -8, 0.36), ('bassoons', 0, -10, 0.3)]}
    pan_of = {'S': -0.3, 'A': -0.1, 'T': 0.1, 'B': 0.3}
    for who in ('S', 'A', 'T', 'B'):
        for t, dd, m, v, h, _ in PART[who]:
            dd = last(t, dd)
            for section, trn, dv, g in parts[who]:
                o.play(section, m + trn, t, max(dd, 0.14), v + dv, pan_of[who], g)
    # the organ under the chorus: its longer notes on the manual, the basses on the pedal
    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    M.bus('organ', gain=0.11 * LV / 3.5, reverb=0.45)
    M.bus('pedal', gain=0.15 * LV / 3.5, reverb=0.35)
    for who in ('S', 'A', 'T', 'B'):
        for t, dd, m, v, h, _ in PART[who]:
            if dd < 0.3:
                continue
            dd = last(t, dd)
            if who == 'B':
                M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
            else:
                M.add('organ', man.play(m, v - 6, dd), t - 0.03, 1.0, pan_of[who] * 0.5)
    # the trumpets, from the porch
    for p, g in (('Tr1', 0.55), ('Tr2', 0.42)):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            o.play('trumpets', m, t, max(dd * 0.92, 0.14), v - 2, porch + (0.1 if p == 'Tr2' else -0.1), g)
    # the timpani in D and A; rolls on the held notes of the end
    for t, dd, m, v, h, _ in PART['Timp']:
        pitch = 0 if m % 12 == 2 else -5
        if dd > 1.0:
            o.hit('timpani roll', t, min(110, v), pitch=pitch, gain=0.3, pan=0.15)
            o.hit('timpani', t, min(118, v + 8), pitch=pitch, gain=0.3, pan=0.15)
        else:
            o.hit('timpani', t, min(118, v + 4), pitch=pitch, gain=0.32, pan=0.15)
    # the last chord: a timpani roll under the hold, struck at its end
    o.hit('timpani roll', T_LAST + 1.5, 100, pitch=0, gain=0.25, pan=0.15)
    o.hit('timpani', END + HOLD - 0.6, 112, pitch=0, gain=0.3, pan=0.15)
