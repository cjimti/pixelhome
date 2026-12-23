"""And the Glory of the Lord: a stained-glass window in jewel colours, dancing in three, blazing gold from the porch.

The house is a stained-glass window: panes of ruby, sapphire, emerald, amethyst and amber all along the roofline, with
dark lead between them, and the sun comes and goes behind it. It is a dance in three: on every beat the colours move
one pane along, and the first beat of each bar shines the brightest. The violins' ritornello lights the window pane by
pane from Porch Front out to the ends.

Each voice of the choir has its own colour. When the altos sing alone, "And the glory, the glory of the Lord", every
note sends a ring of gold out from Porch Front through the panes. When the whole chorus answers, a burst of gold runs
out over the house and every voice takes its own run, altos gold on Porch Front, tenors emerald on Porch Left, basses
sapphire on Porch Right, sopranos ruby on the two wings, each run flashing with its voice's notes while a bright point
rides up and down with the tune. "Shall be revealed" passes from voice to voice, so the flashes chase round the house.

"And the glory", the full chorus: the four colours leave home and march round the whole house, a step to every beat,
under falling sparks. "And all flesh shall see it together": the voices' rings again, gold and then emerald, and the
strings answer with glitter. "For the mouth of the Lord hath spoken it": the tenors and basses sing one long note at a
time, and for each a wall of crimson and gold climbs from both ends of the house to the porch, while the sopranos' and
altos' figure dances over it in white sparks.

The close marches faster, two steps to a beat. Then Handel's silence: the window goes black but for a few embers.
"Hath spoken it", Adagio: every chord is a great ring of gold opening over the house, and the last one lights every
pane at once, gold rays streaming out from the porch through the jewels.

The music is Handel's own: Messiah No. 4, the ritornello's last two bars and the altos' entry to the first round of
"shall be revealed" (bars 9-24), the tutti "and the glory" (33-38), "and all flesh shall see it together" to the first
"hath spoken it" (43-56), and the close from "it, for the mouth of the Lord" to the Adagio (129-138), transcribed from
Prout's full score (Novello, 1902) into and_the_glory.musicxml and timed by scripts/score_excerpt.py, the Allegro a
little quicker than Prout's crotchet 100 so the scene fits. Handel's strings and the chorus; the chorus sung on
strings with oboes and a bassoon doubling, as Handel doubled it, and the organ under the full chorus.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter

CODE = 'MS04'
TITLE = 'And the Glory of the Lord'
KIND = 'show'
DESCRIPTION = ("The house is a stained-glass window dancing in three: every voice of the choir flashes its own jewel "
               "colour, and the glory bursts out gold from the porch.")
VOICEOVER = 'And the glory of the Lord shall be revealed, and all flesh shall see it together.'

EX = excerpt(__file__)
BAR = {}
for _m, _t in EX['bars']:
    BAR.setdefault(int(_m), _t)             # a spliced bar's first time is where it starts
END = EX['seconds']
HOLD = 2.0
D = round(END + HOLD, 2)
VOICES = ('S', 'A', 'T', 'B')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in VOICES + ('Vn1', 'Vn2', 'Va', 'Bassi')}
BEAT = (BAR[10] - BAR[9]) / 3
SEG = EX['segments']
T_TUTTI1 = BAR[14] + BEAT                   # the whole chorus answers the altos
T_TUTTI2 = BAR[33] + BEAT                   # A: "and the glory", forte
T_FLESH = SEG[2]['start']
T_MOUTH = BAR[51]                           # "For the mouth of the Lord", tenors and basses in unison
T_CLOSE = SEG[3]['start']                   # "it, for the mouth of the Lord"
T_PAUSE = BAR[135]                          # the rests before "hath spoken it"
T_HATH = BAR[135] + 2 * (BAR[136] - BAR[135]) / 3
T_ADAGIO = BAR[136]
T_LAST = BAR[138]                           # "it."
RANGE = {p: (min(n[2] for n in PART[p]), max(n[2] for n in PART[p])) for p in VOICES}
HOME = {'A': ('Porch Front',), 'T': ('Porch Left',), 'B': ('Porch Right',), 'S': ('Left', 'Right')}

RUBY = hexc('#ff0838')
SAPPHIRE = hexc('#0838ff')
EMERALD = hexc('#00d048')
AMETHYST = hexc('#9410ff')
AMBER = hexc('#ff8c00')
GOLD = hexc('#ffb414')
CRIMSON = hexc('#e00818')
SUN = hexc('#ffe8a8')
GLASS = [RUBY, SAPPHIRE, AMBER, EMERALD, AMETHYST]
COLOUR = {'S': RUBY, 'A': GOLD, 'T': EMERALD, 'B': SAPPHIRE}
PANE = 78.0                                 # a pane's width along the roofline


def note_at(p, t):
    """(note, seconds since it began) of voice p at t, or (None, 0)."""
    hit = None
    for n in PART[p]:
        if n[0] > t:
            break
        hit = n
    return (hit, t - hit[0]) if hit else (None, 0.0)


# Stained-glass lamps turning a pane a beat in the dance; the altos' notes ring gold through them, and when the voices take their
# own runs each ball sings one: sopranos ruby, altos gold, basses sapphire.
BALL_GLOW = [AMETHYST, AMBER]
_glass = lambda t0, lv=0.8, way=1: balls.spin(GLASS, balls.every(BEAT, t0), 5, 0.4, soft=0.1, lv=lv, way=way)
_choir = lambda: (balls.climb('S', [RUBY, GOLD], fill=0.5, who='t'), balls.climb('A', [GOLD, SUN], fill=0.5, who='p'), balls.climb('B', [SAPPHIRE, AMETHYST], fill=0.5, who='r'))
_adagio = sorted({n[0] for n in EX['notes'] if n[5] == 'S' and n[0] >= T_ADAGIO - 0.05})
BALLS = [(0, _glass(0), balls.glitter(SUN, 0.04)),
         (min(n[0] for n in PART['A']), balls.ripple('A', [GOLD, SUN]), _glass(0, 0.6)),
         (T_TUTTI1, *_choir(), balls.shower('S', SUN, 0.3)),
         (T_TUTTI1 + 9.0, balls.burst(('S', 'A', 'T', 'B'), [RUBY, GOLD, EMERALD, SAPPHIRE], 0.5, turn=True), _glass(0, 0.55), balls.glitter(SUN, 0.05)),
         (T_TUTTI2, balls.rows(balls.every(BEAT, T_TUTTI2), [RUBY, GOLD, EMERALD, SAPPHIRE]), balls.glitter(SUN, 0.10)),
         (T_FLESH, balls.ripple(('A', 'T'), [GOLD, EMERALD]), _glass(0, 0.6), balls.shower('Vn1', SUN, 0.15)),
         (T_MOUTH, balls.ember([GOLD, CRIMSON], 1.0, ('T', 'B'), 0.9, cups=0.8), balls.glitter(SUN, 0.05)),
         (T_CLOSE, _glass(T_CLOSE, 0.95, -1), balls.burst('S', [GOLD, RUBY], 0.4), balls.shower('S', SUN, 0.35)),
         (T_PAUSE, balls.gather([AMBER, GOLD], 0.6, 0.6, 0.15)),
         (T_HATH, balls.burst(_adagio, [SUN, GOLD], 2.0), balls.glow([GOLD, CRIMSON], 0.7), balls.glitter(SUN, 0.08)),
         (T_LAST, balls.burst([T_LAST], [SUN], 1.8), balls.spin(GLASS, balls.every(BEAT, 0), 5, soft=1.0, lv=0.8), balls.glitter(SUN, 0.14))]


def render(G, seed=4):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    pane = np.floor((d - H.porch) / PANE + 0.5).astype(int)
    inpane = (d - H.porch) / PANE + 0.5 - pane                     # 0..1 across a pane
    lead = smoothstep(0.0, 0.10, inpane) * smoothstep(1.0, 0.90, inpane)
    bow = np.sin(np.pi * inpane)                                  # brighter in the middle of the pane
    outer = np.abs(pane) / np.abs(pane).max()
    glit, sparks = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 7.0)
    on = {p: Onsets(PART[p]) for p in PART}
    strings = Onsets(PART['Vn1'])
    mask = {p: sum(H.m[s] for s in HOME[p]) for p in VOICES}
    mask['S'] = mask['S'] + H.m['Side']                            # Side goes with the wings it joins
    waves = [T_TUTTI1, T_TUTTI2, T_FLESH, T_CLOSE]
    long_notes = Onsets([n for n in PART['B'] if T_MOUTH - 0.01 <= n[0] < BAR[55]])
    adagio = Onsets([n for p in VOICES for n in PART[p] if n[0] >= T_HATH - 0.01] + [T_HATH])
    for f in range(F):
        t = f * DT
        beat = t / BEAT
        k = int(beat + 1e-6)
        since = (beat - k) * BEAT
        down = k % 3 == 0
        # ---- the window: jewel panes, one step along on every beat (two in the close) ----
        rate = 2 if T_CLOSE <= t < T_PAUSE else 1
        j = int(beat * rate + 1e-6)
        col = np.asarray(GLASS)[(np.abs(pane) - j) % 5]
        pulse = np.exp(-since / 0.2)
        shine = 0.42 + (0.5 if down else 0.28) * pulse
        third = ((np.abs(pane) + k) % 3 == 0)                        # every third pane catches the sun on the beat
        lv = lead * (0.65 + 0.35 * bow) * (shine + 0.25 * third * pulse)
        # the ritornello lights it pane by pane, outwards from the porch
        lit = smoothstep(outer - 0.05, outer + 0.05, 1.15 * strings.step(t, 0.1) / max(1, len(strings.t[strings.t < BAR[11]]))) \
            if t < BAR[11] else 1.0
        fr = light(col, lv * lit)
        # ---- the voices ----
        if t < T_TUTTI2 or T_FLESH <= t < T_MOUTH:
            solo = 'A' if (t < T_TUTTI1 or T_FLESH <= t < BAR[47]) else ('T' if t >= BAR[47] else None)
            if solo and t >= PART['A'][0][0] - 0.02:
                # one voice alone: a ring of its colour out through the panes for every note
                c = COLOUR[solo]
                r = rings(dist, t, on[solo], 560.0, 30.0, 2.2, 1.3, tail=45.0)
                fr = over(fr * 0.75, c, r, 1.0)
                n, a = note_at(solo, t)
                if n is not None and a < n[1] + 0.3:
                    ripple = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 44.0 - 2.6 * t))      # running outwards under the voice
                    fr = over(fr, c, H.m['Porch Front'] * (0.45 + 0.55 * np.exp(-a / 0.2)),
                              0.35 + 0.65 * np.maximum(ripple, np.exp(-a / 0.12)))
            elif not solo:
                # each voice flashes its own run, a bright point riding its tune
                for p in VOICES:
                    n, a = note_at(p, t)
                    if n is None:
                        continue
                    e = np.exp(-a / 0.22) if a < n[1] + 0.05 else 0.0
                    held = 1.0 if a < n[1] else np.exp(-(a - n[1]) / 0.12)
                    lo, hi = RANGE[p]
                    c = (n[2] - lo) / max(1, hi - lo)
                    u = np.where(d < H.porch, 1 - H.u, H.u) if p != 'A' else np.abs(2 * H.u - 1)
                    check = ((np.floor(d / 26.0) + on[p].count(t)) % 2)        # the run's own chequers, swapping each note
                    fr = over(fr, COLOUR[p], mask[p] * held * (0.35 + 0.65 * check), 0.5 + 0.5 * e)
                    fr = over(fr, SUN, mask[p] * held * np.exp(-((u - c) / 0.09) ** 2), 0.95)
        elif t < T_FLESH or T_CLOSE <= t < T_PAUSE:
            # the full chorus: the four colours march round the house, two panes wide, sparks falling
            march = np.asarray([COLOUR[p] for p in ('S', 'B', 'A', 'T')])[((np.abs(pane) // 2) - j) % 4]
            e = on['S'].hit(t, 0.2) if t < T_FLESH else max(on['T'].hit(t, 0.2), on['Vn1'].hit(t, 0.15))
            fr = light(march, lead * (0.55 + 0.45 * max(e, pulse)))
            head = ((np.abs(pane) - j) % 8 == 0) * lead
            fr = over(fr, GOLD, head * np.exp(-since / 0.35), 1.0)
            fr += light(SUN, 0.95 * glit(t, 0.06 + 0.25 * e, 1.8))
        elif t < T_CLOSE:
            # one long note at a time: a wall of crimson and gold climbing from both ends to the porch
            q, a = long_notes.count(t), long_notes.age(t)
            rise = min(1.0, a / (2.6 * BEAT))
            wall = smoothstep(1 - rise - 0.02, 1 - rise + 0.02, far)
            edge = np.exp(-((far - (1 - rise)) / 0.03) ** 2)
            c = CRIMSON if q % 2 else GOLD
            flow = 0.62 + 0.38 * np.sin(2 * np.pi * (dist / 90.0 + 1.5 * t))
            fr = over(fr, c, wall * 0.95, flow)
            fr = over(fr, SUN, edge, 1.0)
            e = on['S'].hit(t, 0.2) if t >= BAR[53] else on['Vn1'].hit(t, 0.12)
            fr += light(SUN, 1.0 * glit(t, 0.4 * e * (t >= BAR[53] - 0.01), 1.6))
        # the strings' answers between the voices: glitter
        if T_FLESH <= t < T_MOUTH:
            fr += light(SUN, 0.95 * glit(t, 0.28 * on['Vn1'].hit(t, 0.25), 1.6))
        # ---- the bursts: gold out over the whole house, jewels behind it ----
        for tw in waves:
            a = t - tw
            if 0 <= a < 2.2:
                r = a / 0.9
                fr = over(fr, GOLD, smoothstep(r + 0.02, r - 0.02, far) * smoothstep(r - 0.5, r - 0.15, far), 1.0)
                fr = over(fr, SUN, np.exp(-((far - r) / 0.045) ** 2), 1.0)
                fr += light(GOLD, 0.95 * sparks(t, 0.5 * np.exp(-a / 0.8) * (far < r), 1.6))
        # ---- Handel's silence: black, a few embers ----
        if T_PAUSE <= t < T_HATH:
            go = smoothstep(T_PAUSE + 0.35, T_PAUSE + 0.05, t)
            fr = fr * go + light(AMBER, 0.6 * sparks(t, 0.05 * (1 - go), 1.2))
        # ---- "hath spoken it": a great ring for every chord, then every pane at once ----
        if t >= T_HATH:
            a, q = adagio.age(t), adagio.count(t)
            base = smoothstep(T_HATH, T_LAST, t)
            col = np.asarray(GLASS)[(np.abs(pane) - int(t / (2 * BEAT))) % 5]
            fr = light(col, lead * (0.3 + 0.45 * base + 0.25 * np.exp(-a / 0.5)))
            r = a / 0.8
            cover = smoothstep(r + 0.02, r - 0.02, far) * (np.exp(-a / 1.1))
            c = [GOLD, AMBER, RUBY][q % 3] if t < T_LAST else GOLD
            fr = over(fr, c, cover, 1.0)
            fr = over(fr, SUN, np.exp(-((far - r) / 0.05) ** 2) * np.exp(-a / 1.5), 1.0)
            if t >= T_LAST:
                # the last chord: gold rays streaming out through the jewels, under falling sparks
                b = t - T_LAST
                ph = dist / 170.0 - 1.15 * t
                ray = smoothstep(0.1, 0.75, np.sin(2 * np.pi * ph))
                on_ = smoothstep(0.3, 1.0, b)
                fr = over(fr, GOLD, ray * on_, 1.0)
                fr += light(SUN, 1.0 * glit(t, (0.1 + 0.3 * np.exp(-b / 1.5)) * on_, 1.6))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Handel's strings as written, first violins left to basses right; the chorus on strings with oboes doubling the
    upper voices and a bassoon the bass, each voice panned to its runs; the organ under the full chorus; a soft cymbal
    swell into each wave of glory and a timpani roll under the last chord."""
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

    x = G.pos[:, 0]
    x0, x1 = x.min(), x.max()

    def pan_of(segs):
        i = np.concatenate([G.seg[s] for s in segs])
        return float(0.8 * (2 * (x[i].mean() - x0) / (x1 - x0) - 1))
    vpan = {p: pan_of(HOME[p]) for p in VOICES}
    vpan['S'] = 0.0                                      # both wings
    o = Orchestra(M, level=1.85)

    def last(t, dd):
        return dd + HOLD if abs(t + dd - END) < 0.05 else dd
    span = {'Vn1': -0.45, 'Vn2': -0.2, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            vel = v - 8 - (4 if dd < 0.2 else 0)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.12), vel, span[p], 0.38)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.12), vel - 2, span[p], 0.34)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel, span[p], 0.38)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel + 2, span[p], 0.45)
                o.play('basses', m - 12 if m >= 48 else m, t, max(dd, 0.2), vel - 6, span[p], 0.35)
    sec = {'S': [('violins', 0, -2, 0.5), ('oboes', 0, -10, 0.3)],
           'A': [('violins', 0, -6, 0.42), ('oboes', 0, -14, 0.22)],
           'T': [('violas', 0, -2, 0.48), ('cellos', 0, -10, 0.25)],
           'B': [('cellos', 0, -2, 0.48), ('bassoons', 0, -8, 0.32), ('basses', -12, -10, 0.3)]}
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            for s, tr, dv, g in sec[p]:
                o.play(s, m + tr, t, max(dd * 0.97, 0.14), v + dv, vpan[p], g)
    # the organ under the full chorus: the first tutti, A, and the close
    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    M.bus('organ', gain=0.056, reverb=0.45)
    M.bus('pedal', gain=0.078, reverb=0.35)
    full = [(T_TUTTI1 - 0.05, BAR[17] + BEAT), (BAR[33], T_FLESH), (T_MOUTH, T_FLESH + 30), (T_CLOSE, D)]
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            if any(a <= t < b for a, b in full):
                dd = last(t, dd)
                if p == 'B':
                    M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
                else:
                    M.add('organ', man.play(m, v - 10, dd), t - 0.03, 1.0, vpan[p] * 0.5)
    # the waves of glory: a soft cymbal swell into each; the last chord with a timpani roll
    for tw in (T_TUTTI1, T_TUTTI2, T_CLOSE):
        o.hit('cymbal swell', tw - 1.3, 70, gain=0.12, pan=0.0)
    o.hit('cymbal swell', T_LAST - 2.0, 84, gain=0.18, pan=0.0)
    o.hit('timpani roll', T_LAST - 0.1, 86, pitch=-3, gain=0.22, pan=0.1)
    o.hit('timpani', T_LAST, 104, pitch=-3, gain=0.3, pan=0.1)
