"""Glory to God: sparks multiply into a whole sky of angels, and the trumpets set off fireworks over the house.

"And suddenly there was with the angel": a royal blue sky streams over the house, and the strings' quick figures
shake it in blocks of light, swapping places on every beat. The soprano's voice is a burst of silver from the porch for
every note. On "a multitude of the heavenly host" the sparks begin to multiply, cyan, pink, gold and white, a few, then
hundreds, until on "praising God, and saying" the whole house is crackling with them.

Then the chorus, and the trumpets, for the first time in the work. Every trumpet note is a firework: a shell climbs from
the street up the porch runs or along the wings and bursts where the note lies, gold, pink, blue or white, over stripes
of scarlet and gold that march a step on every chord. The first violins' runs race along the house as a silver comet.
"And peace on earth", the tenors and basses alone, quiet: the sky turns emerald and aqua, long slow waves that roll in
from both ends of the house to the porch, with golden fireflies rising in them, a ring of warm light for every note.

The second "Glory" has twice the fireworks; the third, fortissimo, fills the house from end to end, all the colours
marching and bursting at once. "Good will towards men": every colour of the rainbow streams out from the porch
together, and the last chord is one great gold burst with the sparks raining down.

The music is Handel's own: Messiah No. 16, the soprano's whole recitative (bars 3-8), and No. 17 bars 1-7, 10-16, 26-28
and 40-42 (here numbered on from No. 16: 9-15, 18-24, 34-36 and 48-50), transcribed from Prout's full score (Novello,
1902) into glory_to_god.musicxml and timed by scripts/score_excerpt.py at Prout's marks (crotchet 72, then 80). Strings,
voices and Handel's two trumpets only; the soprano on flute and oboe, the chorus on strings with oboes and bassoons
doubling and the organ joining for the fortissimo, the trumpets on their own distant, reverberant bus until the last
"Glory" brings them close.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings, shake
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Firework, Glitter, comet

CODE = 'MS12'
TITLE = 'Glory to God'
KIND = 'show'
DESCRIPTION = ("A multitude of the heavenly host: sparks multiply until the whole house crackles, and every trumpet note "
               "sets off a firework over scarlet and gold.")
VOICEOVER = 'And suddenly there was with the angel a multitude of the heavenly host.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 3.0
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p)
        for p in ('Soprano', 'S', 'A', 'T', 'B', 'Tr1', 'Tr2', 'Vn1', 'Vn2', 'Va', 'Bassi')}
T_GLORY = BAR[9]                                   # No. 17
SING = [(p[0], p[1], p[3]) for p in EX['singing'] if p[2] == 'Soprano']
T_MULT = next(a for a, b, w in SING if 'multitude' in w)
T_PRAISE = next(a for a, b, w in SING if 'praising' in w)
T_SUDDEN = PART['Soprano'][0][0]
PEACE = [(next(n[0] for n in PART['T'] if n[0] >= BAR[b] - 0.01), BAR[b + 3]) for b in (13, 22)]
GLORIES = [(BAR[9], PEACE[0][0], 0), (BAR[18], PEACE[1][0], 1), (BAR[34], BAR[48], 2)]
T_GOOD = BAR[48]
T_MEN = PART['S'][-1][0]

ROYAL = hexc('#0830ff')
NAVY = hexc('#0418a0')
VIOLET = hexc('#8010ff')
CYAN = hexc('#08c8ff')
SILVER = hexc('#d0e4ff')                           # the soprano, the angel
SUN = hexc('#ffe6a0')
GOLD = hexc('#ffb010')                             # the trumpets
SCARLET = hexc('#ff0c18')
PINK = hexc('#ff2888')
ORANGE = hexc('#ff6800')
EMERALD = hexc('#00c850')
AQUA = hexc('#00b8a8')
TEAL = hexc('#007878')
SPARKS = np.array([CYAN, PINK, GOLD, SILVER])
SHELLS = [GOLD, PINK, CYAN, SUN, ORANGE]
MARCH = [[SCARLET, GOLD, SCARLET, ORANGE], [ROYAL, GOLD, PINK, GOLD], [SCARLET, GOLD, ROYAL, SUN]]
RAINBOW = [SCARLET, ORANGE, GOLD, EMERALD, ROYAL, VIOLET]


# The heavenly host multiplies in the balls, a cup, then ten, then all. Every trumpet note is a firework in the next ball, and
# "peace on earth" is a slow green tide with fireflies.
BALL_GLOW = [ROYAL, SILVER]
_tr = ('Tr1', 'Tr2')
BALLS = [(0, balls.halves('Vn1', ROYAL, NAVY * 1.4, 0.65), balls.toll('Soprano', [SILVER], 0.5, turn=True), balls.glitter(SILVER, 0.02)),
         (T_MULT, balls.gather(SPARKS, 0.9, 0.0, 0.5), balls.glow([ROYAL, NAVY * 1.4], 0.5), balls.glitter(SPARKS, 0.05)),
         (T_PRAISE, balls.gather(SPARKS, 0.95, 0.5, 1.0), balls.glitter(SPARKS, 0.18))]
for _a, _b, _k in GLORIES:
    BALLS += [(_a, balls.burst(_tr, [GOLD, PINK, CYAN, SUN], 0.6, apart=0.3), balls.spin([SCARLET, GOLD], 'S', 6, 0.5, lv=0.7), balls.shower(_tr, SUN, 0.25 + 0.1 * _k), balls.trio('turns' if _k % 2 == 0 else 'pairs', _tr, [SCARLET, GOLD, CYAN])),
              (_a + 0.5 * (_b - _a), balls.burst(_tr, [GOLD, PINK, CYAN, SUN], 0.6, apart=0.3), balls.rows('S', [SCARLET, GOLD, ORANGE, GOLD], 0.75),
               balls.shower('Vn1', SILVER, 0.15 + 0.06 * _k), balls.trio('together', _tr, [PINK, GOLD, CYAN]))]
for _a, _b in PEACE:
    BALLS += [(_a, balls.ripple(('T', 'B'), [SUN, AQUA], speed=1.2, tau=1.5, lv=0.8), balls.glow([EMERALD, AQUA, TEAL * 1.5], 0.7, 7.0, 1.0), balls.stars([GOLD], 0.15, 0.9))]
BALLS += [(T_GOOD, balls.spin(RAINBOW, 'S', 6, 0.6, soft=1.0), balls.shower(_tr, SUN, 0.5)),
          (T_MEN, balls.burst([T_MEN], [SUN], 1.8), balls.glow([GOLD, ORANGE], 0.8), balls.glitter(SUN, 0.2))]


def render(G, seed=12):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    crackle, sparks, flies = Glitter(G.N, seed, 10.0), Glitter(G.N, seed + 1, 8.0), Glitter(G.N, seed + 2, 1.6)
    beat8 = Onsets([x * (BAR[4] - BAR[3]) / 8 for x in range(int(8 * T_GLORY / (BAR[4] - BAR[3])) + 1)], 0, T_GLORY)
    voice = Onsets(PART['Soprano'])
    chords = Onsets([n for p in ('S', 'A', 'T') for n in PART[p]])
    low = Onsets(PART['T'])
    strings = Onsets(PART['Vn1'])
    violins = PART['Vn1']
    # the fireworks: a shell for every trumpet note, timed to burst on it, higher notes nearer the porch
    shows = []
    tr = sorted({(round(n[0], 3), n[2]) for n in PART['Tr1']})
    for i, (t0, m) in enumerate(tr):
        g = next((k for a, b, k in GLORIES if a - 0.01 <= t0 < b), None)
        if g is None:
            continue
        for j in range(1 + g):
            side = -1 if (i + j) % 2 else 1
            at01 = [0.0, 0.34, 0.68, 0.5, 0.86, 0.2][(i * 2 + 3 * j) % 6]
            span = H.porch if side < 0 else H.L - H.porch
            at = H.porch + side * at01 * span
            start = at - side * (-0.22 if at01 < 0.5 else 0.22) * span
            shows.append((Firework(t0 - 0.28, start, at, 0.28, 150.0 + 40 * g, 420.0, 1.5), SHELLS[(i + 2 * j) % 5]))
    for f in range(F):
        t = f * DT
        if t < T_GLORY:
            # ---- the recitative: a blue sky shaken by the strings, and the sparks multiplying ----
            many = 0.04 + 0.16 * smoothstep(T_SUDDEN, T_MULT, t) + 0.5 * smoothstep(T_MULT, T_GLORY - 1.0, t)
            q = beat8.count(t)
            col = cycle([ROYAL, VIOLET, NAVY, CYAN], dist / 230.0 - 0.45 * t, 1.0)
            fr = light(col, smoothstep(0, 0.4, t) * (0.24 + 0.42 * shake(d, q, 52.0) * (0.5 + 0.5 * beat8.hit(t, 0.2))))
            fr = over(fr, SILVER, rings(dist, t, voice, 600.0, 26.0, 2.0, 1.0, tail=60.0), 1.0)
            fr = over(fr, SILVER, H.m['Porch Front'] * np.exp(-voice.age(t) / 0.3) * shake(d, q, 18.0), 1.0)
            g = crackle(t, many, 1.5)
            fr = over(fr, SPARKS[crackle.pick(t, 4)], np.minimum(1, 2 * g), g ** 0.5)
        else:
            peace = next((p for p in PEACE if p[0] - 0.02 <= t < p[1]), None)
            glory = next((g for g in GLORIES if g[0] - 0.02 <= t < g[1]), None)
            if peace:
                # ---- peace on earth: long green waves rolling in from both ends ----
                a = t - peace[0]
                wave = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 250.0 + 0.36 * t))
                fr = light(cycle([EMERALD, AQUA, TEAL, AQUA], dist / 250.0 + 0.36 * t, 1.0), 0.25 + 0.5 * wave)
                x = np.abs(reach - dist)
                fr = over(fr, ORANGE, rings(x, t, low, 430.0, 34.0, 2.8, 1.8, tail=80.0), 0.95)
                fr += light(GOLD, 0.95 * flies(t, 0.2, 1.5))
                r = a / 0.9                                     # it washes over the scarlet
                if r < 1.1:
                    fr = fr * smoothstep(1 - r - 0.03, 1 - r + 0.03, far)[:, None]
                    fr = over(fr, SUN, np.exp(-((far - (1 - r)) / 0.04) ** 2), 0.9)
            elif glory:
                # ---- glory: the house marches a stripe on every chord, the trumpets burst over it ----
                g = glory[2]
                q = chords.step(t, 0.1) + 0.22 * strings.step(t, 0.1) + 0.3 * t     # and on with the strings under a held chord
                e = max(chords.hit(t, 0.22), 0.55 * strings.hit(t, 0.12))
                width = (64.0, 52.0, 44.0)[g]
                col = cycle(MARCH[g], dist / width - q, 0.12)
                fr = light(col, 0.46 + 0.06 * g + 0.45 * e)
                fr = fr * (0.55 + 0.45 * smoothstep(0.02, 0.14, (dist / width - q) % 1))[:, None]
                for fw, c in shows:
                    if 0 <= t - fw.t0 < 1.8:
                        shell, ring_, ember = fw(d, t)
                        hole = np.clip((np.abs(d - fw.at) < 420 * max(0, t - fw.burst)) * np.exp(-max(0, t - fw.burst) / 0.35)
                                       * (np.abs(d - fw.at) < fw.reach), 0, 1) if t >= fw.burst else 0 * d
                        fr = fr * (1 - 0.75 * hole)[:, None]             # the burst stands out against a dark sky
                        fr = over(fr, SUN, np.clip(shell, 0, 1), 1.0)
                        fr = over(fr, c, np.clip(1.4 * ring_, 0, 1), 1.0)
                        k = sparks(t, np.clip(1.4 * ember, 0, 1), 1.4)
                        fr = over(fr, c, np.minimum(1, 1.5 * k), 1.0)
                # the violins' runs: a silver comet racing along the house, out on one bar and back on the next
                i = int(t / 1.5)
                run = (t / 1.5 - i)
                fast = [n for n in violins if t - 0.3 < n[0] <= t]
                if len(fast) >= 2:
                    way = 1 if i % 2 else -1
                    head = H.L * (run if way > 0 else 1 - run)
                    core, tail = comet(d, head, 80.0, way, 10.0)
                    fr = over(fr, SILVER, np.clip(core + 0.6 * tail, 0, 1), 1.0)
            else:
                # ---- good will towards men: the rainbow streaming out from the porch, and the last great burst ----
                lead = chords.hit(t, 0.3)
                ph = dist / 130.0 - 0.9 * t
                fr = light(cycle(RAINBOW, ph, 0.7), 0.5 + 0.25 * np.sin(2 * np.pi * 2 * ph) + 0.25 * lead)
                fr += light(SUN, 0.95 * crackle(t, 0.06 + 0.15 * lead, 1.6))
                a = t - T_MEN
                if a >= 0:
                    r = a / 0.7
                    inside = smoothstep(r + 0.02, r - 0.02, far)
                    ray = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 80.0 - 1.6 * t))
                    fr = over(fr, cycle([GOLD, ORANGE, GOLD, PINK], dist / 160.0 - 0.8 * t, 0.8), inside, 0.5 + 0.5 * ray)
                    fr = over(fr, SUN, np.exp(-((far - r) / 0.06) ** 2), 1.0)
                    g = crackle(t, inside * (0.12 + 0.5 * np.exp(-a / 1.2)), 1.5)
                    fr = over(fr, SPARKS[crackle.pick(t, 4)], np.minimum(1, 2 * g), g ** 0.5)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Strings as Handel scored them; the soprano on flute and oboe from the porch, a harpsichord under the recitative;
    the chorus on strings with oboes and bassoons doubling, the organ joining for the fortissimo; the trumpets from far
    away, coming close for the last glory; glockenspiel sparks for the multitude, from Handel's own violin notes."""
    import glob
    import os
    import re
    from pixelhome.audio import SR, VSCO, _Voice, _load, _fade_out

    order = np.argsort(G.pd)
    xs, ds = G.pos[order, 0], G.pd[order]
    x0, x1 = xs.min(), xs.max()

    def pan_at(dd):
        return float(0.85 * (2 * (np.interp(dd, ds, xs) - x0) / (x1 - x0) - 1))

    pfd = G.pd[G.seg['Porch Front']]
    porch = pan_at(0.5 * (pfd.min() + pfd.max()))
    left = pan_at(float(np.mean(G.pd[G.seg['Left']])))
    right = pan_at(float(np.mean(G.pd[G.seg['Right']])))

    def last(t, dd):
        return dd + HOLD if abs(t + dd - END) < 0.05 else dd

    LV = 1.45
    o = Orchestra(M, level=LV)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            vel = v + (2 if t < T_GLORY else -4)                  # senza ripieni in the recitative, but carrying outdoors
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.12), vel - 4, pan[p], 0.42)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.12), vel - 6, pan[p], 0.38)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel - 4, pan[p], 0.42)
            else:
                o.play('cellos', m if m < 60 else m - 12, t, max(dd, 0.15), vel - 2, pan[p], 0.5)
                if t >= T_GLORY:
                    o.play('basses', m - 12 if m >= 48 else m, t, max(dd, 0.2), vel - 10, pan[p], 0.32)
    # the angel: the soprano on flute and oboe, from the porch
    for t, dd, m, v, h, _ in PART['Soprano']:
        o.play('flutes', m, t, max(dd, 0.16), v + 16, porch, 0.95)
        o.play('oboes', m, t, max(dd, 0.16), v + 4, porch, 0.5)
    hp = M.synth('Keys/Digi Harpsi')
    beats = sorted({round(n[0], 3) for n in PART['Bassi'] if n[0] < T_GLORY - 0.1
                    and abs(((n[0] - BAR[3]) / (60 / 72)) % 1) < 0.05})
    notes = []
    for tb in beats:
        for p in ('Bassi', 'Va', 'Vn2'):
            ch = [n for n in PART[p] if abs(n[0] - tb) < 0.02]
            if ch:
                notes.append((tb, ch[0][2] - (12 if p == 'Bassi' else 0), 64 if p == 'Bassi' else 54, 0.3))
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.35, 0.0)
    # the chorus: strings with oboes and bassoons doubling; the organ joins in the fortissimo
    parts = {'S': [('violins', 0, -6, 0.45), ('oboes', 0, -10, 0.3)],
             'A': [('violins', 0, -8, 0.35), ('violas', 0, -8, 0.3)],
             'T': [('violas', 0, -6, 0.42), ('bassoons', 0, -12, 0.25)],
             'B': [('cellos', 0, -6, 0.42), ('basses', -12, -8, 0.36), ('bassoons', 0, -10, 0.3)]}
    pan_of = {'S': 0.5 * porch - 0.15, 'A': 0.5 * porch - 0.05, 'T': 0.5 * porch + 0.05, 'B': 0.5 * porch + 0.15}
    for who in ('S', 'A', 'T', 'B'):
        for t, dd, m, v, h, _ in PART[who]:
            dd = last(t, dd)
            pk = pan_of[who]
            if any(p0 - 0.05 <= t < p1 for p0, p1 in PEACE):    # peace on earth: from the fields
                pk = left if who == 'T' else right
                pk *= 0.6
            for section, tr, dv, g in parts[who]:
                o.play(section, m + tr, t, max(dd, 0.14), v + dv, pk, g)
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

    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    M.bus('organ', gain=0.11 * LV / 3.5, reverb=0.45)
    M.bus('pedal', gain=0.15 * LV / 3.5, reverb=0.35)
    for who in ('S', 'A', 'T', 'B'):
        for t, dd, m, v, h, _ in PART[who]:
            if t >= BAR[34] - 0.05 and dd >= 0.3:
                dd = last(t, dd)
                if who == 'B':
                    M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
                else:
                    M.add('organ', man.play(m, v - 6, dd), t - 0.03, 1.0, pan_of[who] * 0.5)
    # the trumpets: far away and reverberant (da lontano e un poco piano), close for the last two glories
    M.bus('far', gain=0.12 * LV * 0.8, reverb=0.7)
    s = o.sus['trumpets']
    for p, g in (('Tr1', 1.0), ('Tr2', 0.8)):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            near = t >= BAR[34] - 0.05
            if near:
                o.play('trumpets', m, t, max(dd * 0.92, 0.14), v - 2, porch + (0.08 if p == 'Tr2' else -0.08), 0.5 * g)
            else:
                vel = int(np.clip(v + (6 if t >= BAR[18] - 0.05 else 10), 1, 127))
                if dd > 1.2:
                    o.hold('far', s, m, t, t + dd, vel, porch, 0.55 * g)
                else:
                    M.add('far', s.play(m, vel, dur=max(dd * 0.92, 0.14), release=0.2), t, 0.55 * g, porch)
    # the multitude: glockenspiel sparks on Handel's violin notes, more and more of them
    rng = np.random.default_rng(12)
    for t, dd, m, v, h, _ in PART['Vn1']:
        if T_MULT - 0.3 <= t < T_GLORY:
            g = np.clip((t - T_MULT) / (T_PRAISE - T_MULT), 0.05, 1.0)
            if rng.uniform() < 0.25 + 0.5 * g:
                o.play('glock', m + 12 if m < 76 else m, t, 0.3, 40 + 30 * g, float(rng.uniform(-0.7, 0.7)), 0.18 + 0.1 * g)
    # a soft cymbal swell as the host appears, and into the fortissimo glory
    o.hit('cymbal swell', T_MULT - 0.6, 60, gain=0.1, pan=porch)
    o.hit('cymbal swell', T_GLORY - 1.5, 70, gain=0.12, pan=porch)
    o.hit('cymbal swell', BAR[34] - 1.4, 84, gain=0.16, pan=porch)
