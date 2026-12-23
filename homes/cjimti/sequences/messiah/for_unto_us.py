"""For Unto Us a Child Is Born: a birthday party in pink and blue, and five great names that each light up the house.

The house is dressed for a birthday: bunting in pink, blue, yellow and white all along the roofline, every flag
swinging, every other one flashing on each note of the violins. The sopranos sing "For unto us a Child is born" and a
balloon of light goes up from the porch for every note, out along the house to both ends. When the sopranos, altos and
basses run in semiquavers, "upon His shoulder", the bunting runs with them, candy stripes chasing round the house a
step to every note, and the violins' rush upwards fires two streaks of gold from the far ends in to the porch.

Then the five names, each one a blaze on its own run in its own colour, left to right: "Wonderful" ruby on Left,
"Counsellor" orange on Porch Left, "The Mighty God" gold on Porch Front, "The Everlasting Father" green on Porch
Right, "The Prince of Peace" blue on Right. Each bursts in white, sends a ring over the whole house, and stays lit as a
theatre chase of its colour, so by the Prince of Peace every run is spinning its own colour, while the violins'
running semiquavers are confetti over everything. The names come back at the end and the same runs answer them, all
five colours at once, two steps to a beat. In the last bars the colours run together, out from the porch to both ends,
and the whole party goes up in confetti.

The music is Handel's own: Messiah No. 12, the ritornello's last bar and the sopranos' first "For unto us a Child is
born, unto us a Son is given" (bars 6-10), "upon His shoulder" to the first names (29-37), the last names to the
final cadence (83-91) and the strings' last two bars (98-99), transcribed from Prout's full score (Novello, 1902)
into for_unto_us.musicxml and timed by scripts/score_excerpt.py at Prout's Andante allegro. Handel's strings and
the chorus; the chorus sung on strings with oboes and a bassoon doubling, the organ under the names.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter

CODE = 'MS09'
TITLE = 'For Unto Us a Child Is Born'
KIND = 'show'
DESCRIPTION = ("A birthday party in pink and blue bunting, and the five great names, each bursting on its own run in its "
               "own colour, Wonderful on Left round to the Prince of Peace on Right.")
VOICEOVER = 'For unto us a Child is born, unto us a Son is given.'

EX = excerpt(__file__)
BAR = {}
for _m, _t in EX['bars']:
    BAR.setdefault(int(_m), _t)
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
VOICES = ('S', 'A', 'T', 'B')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in VOICES + ('Vn1', 'Vn2', 'Va', 'Bassi')}
BEAT = (BAR[7] - BAR[6]) / 4
SEG = EX['segments']
T_GOV = SEG[1]['start']                     # "upon His shoulder"
T_RUSH = BAR[32] + 2 * BEAT                 # the violins rush up: "and His Name shall be called"
T_GAP = BAR[37] + 3 * BEAT                  # the first names are over
T_GOV2 = SEG[2]['start']
T_CODA = SEG[3]['start']
RUNS = ('Left', 'Porch Left', 'Porch Front', 'Porch Right', 'Right')
# the names: (time of the name's first strong syllable, its run, the beat of its last syllable)
NAMES = [(BAR[33], 0), (BAR[34], 1), (BAR[35] + BEAT, 2), (BAR[36], 3), (BAR[37], 4),
         (BAR[85], 0), (BAR[86], 1), (BAR[87] + BEAT, 2), (BAR[88], 3), (BAR[89], 4),
         (BAR[90], 3), (BAR[91], 4)]

PINK = hexc('#ff1c88')
BLUE = hexc('#0c50ff')
CYAN = hexc('#10c0ff')
YELLOW = hexc('#ffc008')
CREAM = hexc('#fff0d0')
RUBY = hexc('#ff0830')
ORANGE = hexc('#ff6000')
GREEN = hexc('#08d840')
VIOLET = hexc('#8818ff')
SUN = hexc('#ffe6a0')
BUNTING = np.array([PINK, CYAN, YELLOW, BLUE])
NAME_COLOUR = [RUBY, ORANGE, YELLOW, GREEN, BLUE]
CONFETTI = np.array([PINK, CYAN, YELLOW, CREAM, GREEN])
FLAG = 40.0


# Party balloons: a pop of pink, blue or yellow for every note, passed from ball to ball, candy stripes for the runs, and each
# great name lights all three in its colour under confetti.
BALL_GLOW = [PINK, BLUE]
_runs = lambda t0: (balls.spin([PINK, CREAM, BLUE, CREAM], 'S', 8, 0.6), balls.glitter(CONFETTI, 0.05))
BALLS = [(0, balls.bulbs(BUNTING, 0.85, 'Vn1'), balls.glitter(CREAM, 0.04)),
         (PART['S'][0][0], balls.burst('S', [PINK, BLUE, YELLOW, CYAN], 0.6, turn=True), balls.bulbs(BUNTING, 0.6), balls.shower('S', CREAM, 0.2)),
         (T_GOV, *_runs(T_GOV)), (T_RUSH, balls.rise([PINK, YELLOW, CREAM], SUN, 0.95, over=NAMES[0][0] - T_RUSH), balls.glitter(CONFETTI, 0.12)),
         (T_GAP, balls.bulbs(BUNTING, 0.75, 'Vn1'), balls.glitter(CONFETTI, 0.05)), (T_GOV2, *_runs(T_GOV2))]
for _t, _r in NAMES:
    _c = NAME_COLOUR[_r]
    BALLS += [(_t, balls.burst([_t], [SUN], 0.45), balls.spin([_c, _c, CREAM], balls.every(BEAT / 2, _t), 6, 0.5), balls.glitter(CONFETTI, 0.12))]
BALLS += [(T_CODA, balls.spin([PINK, YELLOW, BLUE, GREEN], balls.every(BEAT / 2, T_CODA), 8, 0.8), balls.glitter(CONFETTI, 0.14)),
          (END - 0.8, balls.burst([END - 0.8], [SUN], 0.8), balls.bulbs(BUNTING, 0.9), balls.glitter(CONFETTI, 0.3))]


def render(G, seed=12):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    paper, glit = Glitter(G.N, seed, 8.0), Glitter(G.N, seed + 1, 11.0)
    violins, sop = Onsets(PART['Vn1']), Onsets(PART['S'])
    runs = Onsets([n for p in ('S', 'A', 'B') for n in PART[p]])
    chords = Onsets([n for n in PART['T'] if n[0] >= BAR[32]])
    k0 = np.floor(d / FLAG)
    u0 = d / FLAG - k0
    mask = [H.m[r] for r in RUNS]
    mask[0] = mask[0] + H.m['Side']                                  # Side goes with Left, the wing it joins
    centre = [H.mid(r) for r in RUNS]
    for f in range(F):
        t = f * DT
        # ---- the bunting: flags swinging, every other one flashing on the violins' notes ----
        swing = 0.16 * np.sin(2 * np.pi * t / (2 * BEAT) + 0.9 * k0)
        flag = smoothstep(0.0, 0.14, u0 + swing) * smoothstep(1.0, 0.86, u0 + swing)
        band = t < T_GOV
        singing = T_GOV <= t < BAR[33] or T_GOV2 <= t < BAR[85]
        if singing:
            # candy stripes chasing round the house, a step to every note of the running voices
            q = runs.step(t, 0.08)
            e = runs.hit(t, 0.16)
            c1, c2 = (PINK, CREAM) if t < T_GOV2 else (CYAN, CREAM)
            stripes = cycle([c1, c1, BLUE if t < T_GOV2 else PINK, c2], d / 30.0 - 0.5 * q, 0.2)
            fr = light(stripes, 0.42 + 0.48 * e)
        else:
            q = violins.count(t)
            hit = violins.hit(t, 0.22)
            own = ((k0 + q) % 2 == 0)
            fr = light(BUNTING[(k0.astype(int) + int(t / (2 * BEAT))) % 4], flag * (0.34 + np.where(own, 0.6, 0.1) * hit + 0.1 * np.sin(2 * np.pi * t / BEAT + k0)))
        if band:
            # a balloon of light goes up from the porch for every note of the sopranos
            if t >= BAR[7] - 0.02:
                for i, a in sop.recent(t, 2.6):
                    at = 330.0 * a * (1 + 0.25 * a)
                    c = CONFETTI[i % 5]
                    ball = smoothstep(27.0, 19.0, np.abs(dist - at))
                    fr = over(fr, c, ball * np.exp(-max(0, a - 1.6) / 0.4), 1.0)
                    fr = over(fr, CREAM, np.exp(-((dist - at - 8) / 5.0) ** 2) * (a < 2.0), 1.0)
                fr = over(fr, PINK, H.m['Porch Front'] * sop.hit(t, 0.22) * 0.9, 0.4 + 0.6 * np.sin(np.pi * (dist / 46.0 - 2.4 * t)) ** 2)
        # the violins rush up: two streaks of gold from the far ends in to the porch
        for tr in (T_RUSH, BAR[85] - 2 * BEAT):
            a = t - tr
            if 0 <= a < 2 * BEAT + 0.25:
                head = 1 - a / (2 * BEAT)
                tail = np.where(far > head, np.exp(-(far - head) / 0.22), 0.0)
                fr = over(fr, YELLOW, tail, 1.0)
                fr = over(fr, CREAM, np.exp(-((far - head) / 0.03) ** 2), 1.0)
                fr += light(SUN, 1.0 * glit(t, 0.6 * tail, 1.4))
        # ---- the names ----
        names = [n for n in NAMES if n[0] <= t and ((n[0] < BAR[38] - 1 and t < T_GOV2) or (n[0] >= BAR[85] and t < T_CODA))]
        if names:
            step = t / BEAT * (1 if t < T_GOV2 else 2)
            e = max(chords.hit(t, 0.2), 0.5 * violins.hit(t, 0.1))
            lit_runs = {}
            for tn, r in names:
                lit_runs[r] = tn
            for r, tn in lit_runs.items():
                a = t - tn
                grow = smoothstep(a / 0.35 + 0.02, a / 0.35 - 0.02, np.abs(d - centre[r]) / 420.0)
                spin = ((np.abs(d - centre[r]) / 19.0 - 2 * step) % 4)
                body = cycle([NAME_COLOUR[r], NAME_COLOUR[r], NAME_COLOUR[r] * 0.12, SUN], spin, 0.3)
                fr = over(fr, body, mask[r] * grow, 0.72 + 0.28 * e)
            tn, r = names[-1]
            a = t - tn
            if a < 1.6:
                # the name's burst: white on its run, then a ring of its colour over the whole house
                fr = over(fr, CREAM, mask[r] * np.exp(-a / 0.16), 1.0)
                away = np.abs(d - centre[r])
                fr = over(fr, NAME_COLOUR[r], np.exp(-((away - 1500 * a) / 60.0) ** 2) * np.exp(-a / 1.2), 1.0)
                fr += light(CREAM, 1.0 * glit(t, 0.7 * mask[r] * np.exp(-a / 0.5), 1.4))
            # confetti with the violins' semiquavers
            g = paper(t, 0.10 + 0.22 * violins.hit(t, 0.12), 1.4)
            fr = over(fr, CONFETTI[paper.pick(t, 5)], np.minimum(1, 1.8 * g), 1.0)
        # ---- the coda: the colours run together, out from the porch, and the party goes up ----
        if t >= T_CODA:
            a = t - T_CODA
            e = violins.hit(t, 0.18)
            ph = dist / 85.0 - 1.5 * t
            col = cycle([RUBY, ORANGE, YELLOW, GREEN, BLUE, VIOLET], ph, 0.35)
            cover = smoothstep(a / 0.7 + 0.02, a / 0.7 - 0.02, far)
            fr = over(fr, col, cover, 0.62 + 0.38 * e)
            fr = over(fr, CREAM, np.exp(-((far - a / 0.7) / 0.05) ** 2), 1.0)
            many = 0.15 + 0.2 * e + (0.5 * np.exp(-(t - BAR[99] - 2 * BEAT) / 1.2) if t >= BAR[99] + 2 * BEAT else 0)
            g = paper(t, many, 1.4)
            fr = over(fr, CONFETTI[paper.pick(t, 5)], np.minimum(1, 1.8 * g), 1.0)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Handel's strings as written, first violins left to basses right; the chorus on strings with oboes doubling the
    upper voices and a bassoon the bass; the organ under the names and the close; each name struck with a timpani
    stroke and panned to its run."""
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

    def pan_of(s):
        return float(0.8 * (2 * (x[G.seg[s]].mean() - x0) / (x1 - x0) - 1))
    o = Orchestra(M, level=2.05)

    def last(t, dd):
        return dd + HOLD if abs(t + dd - END) < 0.05 else dd
    span = {'Vn1': -0.45, 'Vn2': -0.2, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            vel = v - 8 - (4 if dd < 0.2 else 0)
            if p == 'Vn1':
                o.play('violins', m, t, max(dd, 0.1), vel, span[p], 0.36)
            elif p == 'Vn2':
                o.play('violins', m, t, max(dd, 0.1), vel - 2, span[p], 0.32)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.1), vel, span[p], 0.36)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.12), vel + 2, span[p], 0.45)
                o.play('basses', m - 12 if m >= 48 else m, t, max(dd, 0.15), vel - 6, span[p], 0.35)
    vpan = {'S': 0.0, 'A': pan_of('Porch Left'), 'T': 0.0, 'B': pan_of('Porch Right')}
    sec = {'S': [('violins', 0, -2, 0.5), ('oboes', 0, -10, 0.3)],
           'A': [('violins', 0, -6, 0.42), ('oboes', 0, -14, 0.2)],
           'T': [('violas', 0, -2, 0.48), ('cellos', 0, -10, 0.22)],
           'B': [('cellos', 0, -2, 0.48), ('bassoons', 0, -8, 0.32), ('basses', -12, -10, 0.28)]}

    def name_pan(t):
        """Under the names, the chorus sounds from the run that is blazing."""
        cur = None
        for tn, r in NAMES:
            if tn - 0.6 <= t:
                cur = r
        if cur is None or not (BAR[33] - 0.1 <= t < T_GAP or BAR[85] - 0.1 <= t < BAR[92]):
            return None
        return pan_of(RUNS[cur]) * 0.7
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            dd = last(t, dd)
            np_ = name_pan(t)
            for s, tr, dv, g in sec[p]:
                o.play(s, m + tr, t, max(dd * 0.97, 0.11), v + dv, vpan[p] if np_ is None else np_, g)
    man = M._voice(Pipes('Keys/Organ/Loud/Rode_Man3Open_*.wav', 35), 'Keys/Organ/Loud manual', 'auto')
    ped = M._voice(Pipes('Keys/Organ/Loud/Rode_Pedal_*.wav', 35), 'Keys/Organ/Loud pedal', 'auto')
    M.bus('organ', gain=0.06, reverb=0.45)
    M.bus('pedal', gain=0.084, reverb=0.35)
    for p in VOICES:
        for t, dd, m, v, h, _ in PART[p]:
            if BAR[33] - 0.05 <= t < T_GAP or t >= BAR[85] - 0.05:
                dd = last(t, dd)
                if p == 'B':
                    M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
                else:
                    M.add('organ', man.play(m, v - 10, dd), t - 0.03, 1.0, 0.0)
    # a production's touch: a timpani stroke with each name, from its run; a cymbal swell into each first name
    for tn, r in NAMES:
        o.hit('timpani', tn, 100, pitch=-5 if r % 2 else 0, gain=0.24, pan=pan_of(RUNS[r]) * 0.6)
    for tw in (BAR[33], BAR[85]):
        o.hit('cymbal swell', tw - 1.3, 76, gain=0.14, pan=0.0)
    o.hit('timpani roll', BAR[99] - 0.1, 70, pitch=0, gain=0.16, pan=0.1)
