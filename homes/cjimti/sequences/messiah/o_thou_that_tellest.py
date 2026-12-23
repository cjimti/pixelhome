"""O Thou That Tellest: good tidings run over the hills, and on every "arise" the sunrise climbs another step.

"Behold, a virgin shall conceive": night, deep blue and violet hills rolling slowly along the whole house, and the
alto's voice at the porch: every note she sings sends a ring of rose out over them. A star burns in the middle of Porch
Front, its rays longer with every phrase. "Emmanuel" sets it flaring, and on "God with us" its gold dissolves outwards
over the house, spark by spark, to the ends of the wings.

Then the air, a dance in six-eight. The sky before sunrise streams outwards from the porch in wide bands of violet and
magenta, swaying with the lilt, two to the bar, and the messenger runs over it: a gold light with a glittering tail that
leaps forward on every note the alto sings, and back along the house when the violins answer. "Arise, shine, for thy
light is come": each "arise" sends a wall of gold from the porch out to both ends, and behind it the sky has turned,
magenta to coral, coral to orange, orange to gold. "Shine" glitters over the whole house, and the violins' little runs
climb the wings as sparks.

The chorus joins as a round, each voice a colour that chases along its own run and steps on every note: the sopranos
rose on the porch, the basses orange on Left, the tenors gold on Right. Their two "arise"s together are two
sunbursts over the whole house. "The glory of the Lord is risen upon thee": the sun is up, gold and orange rays wheeling
out from the porch, every chord a flash, and the last chord a blaze of sparks.

The music is Handel's own: Messiah No. 8 whole, and from No. 9 the voice's first "O thou that tellest good tidings to
Zion" with the strings' answer, "Arise, shine, for thy light is come" with its three "arise"s, the chorus's entry and
its "arise, arise," and its "glory of the Lord is risen upon thee.", transcribed from Prout's full score (Novello,
1902) into o_thou_that_tellest.musicxml (No. 9 numbered on from No. 8: its bar n is bar 10 + n) and timed by
scripts/score_excerpt.py at Prout's tempo. Handel's strings and voices: the alto's line on violas and a clarinet, the
chorus on strings with oboes and a bassoon doubling and an organ under it, a harpsichord continuo for the recitative
and the air.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, rank

CODE = 'MS07'
TITLE = 'O Thou That Tellest'
KIND = 'show'
DESCRIPTION = ("A messenger of gold light runs over the hills, and on every \"arise, shine\" the sunrise climbs another "
               "step, from violet to magenta to blazing gold.")
VOICEOVER = 'Arise, shine, for thy light is come.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 3.0
D = round(END + HOLD, 2)
CHOIR = ('S', 'A', 'T', 'B')
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Alto', 'Vn1', 'Vn2', 'Va', 'Bassi') + CHOIR}
ALTO = PART['Alto']
SEG = EX['segments']
T_AIR = SEG[1]['start']                     # No. 9
T_ARISE = SEG[2]['start']                   # "arise, shine"
T_CHORUS = SEG[3]['start']                  # the chorus's upbeat
T_TUTTI = SEG[4]['start']                   # "arise, arise"
T_GLORY = SEG[5]['start']                   # "glory of the Lord is risen upon thee"
T_EMMANUEL = BAR[4] + 0.875 * (BAR[5] - BAR[4])
T_GODWITH = BAR[6]
ARISES = [BAR[86], BAR[90], BAR[91], BAR[92]]                     # "-rise" in the air
TUTTI = [BAR[125], BAR[126]]                                      # the chorus's two
SHINE = [BAR[86] + 0.5 * (BAR[87] - BAR[86]), BAR[92] + 0.5 * (BAR[93] - BAR[92])]
DOTTED = (BAR[23] - BAR[22]) / 2                                   # a dotted crotchet, the lilt's beat
ENTRY = {'S': T_CHORUS, 'B': BAR[117] + (BAR[118] - BAR[117]) * 5 / 6, 'T': BAR[118] + (BAR[119] - BAR[118]) * 5 / 6}

NAVY = hexc('#0820b8')
INDIGO = hexc('#3010d8')
VIOLET = hexc('#8410f0')
MAGENTA = hexc('#f010a0')
ROSE = hexc('#ff2070')                      # the alto, then the sopranos
CORAL = hexc('#ff3818')
ORANGE = hexc('#ff6c00')
GOLD = hexc('#ffb010')
SUN = hexc('#ffe6a0')
# the sky, a step further into the sunrise after every "arise"
SKY = [[INDIGO, VIOLET, MAGENTA, VIOLET], [VIOLET, MAGENTA, ROSE, MAGENTA], [MAGENTA, CORAL, VIOLET, CORAL],
       [CORAL, ORANGE, MAGENTA, ORANGE], [ORANGE, GOLD, CORAL, GOLD]]


# Night, with her voice in rose; "Emmanuel" lights the balls from inside. Then each "Arise" lifts a sunrise up them, a step
# further from violet to gold, and at "the glory" they are three suns turning.
BALL_GLOW = [VIOLET, ROSE]
_dance = lambda cols, lv=0.7: balls.spin(cols, balls.every(DOTTED, T_AIR), 4, 0.6, soft=1.0, lv=lv, accent=0.2)
_run = lambda: balls.orbit([SUN], src='Alto', tilt=0.4)
BALLS = [(0, balls.ripple('Alto', [ROSE, MAGENTA], speed=1.6, tau=1.1), balls.glow([NAVY, INDIGO, VIOLET], 0.65, 7.0)),
         (T_EMMANUEL, balls.ember([GOLD], 1.0, 'Alto', cups=0.6), balls.glow([INDIGO], 0.55)),
         (T_GODWITH, balls.gather([GOLD, SUN], 0.9, 0.05, 1.0), balls.glow([INDIGO], 0.5)),
         (T_AIR, _run(), _dance([VIOLET, MAGENTA, INDIGO, MAGENTA]), balls.shower('Vn1', SUN, 0.12))]
_sky = [[MAGENTA, CORAL], [CORAL, ORANGE], [ORANGE, GOLD], [GOLD, SUN]]
for _k, _a in enumerate(ARISES):
    BALLS += [(_a, balls.rise(_sky[_k], SUN, 0.95, over=1.6), balls.shower('Alto', SUN, 0.3)),
              (_a + 2.0, _run(), _dance(_sky[_k] * 2, 0.75), balls.shower('Vn1', SUN, 0.15))]
BALLS += [(T_CHORUS, balls.climb('S', [ROSE, SUN], fill=0.55, who='p'), _dance([ORANGE, GOLD, CORAL, GOLD], 0.7), balls.shower('S', SUN, 0.2)),
          (ENTRY['B'], balls.climb('S', [ROSE, SUN], fill=0.55, who='p'), balls.climb('B', [ORANGE, GOLD], fill=0.55, who='t'), balls.climb('T', [GOLD, SUN], fill=0.55, who='r'),
           balls.glitter(SUN, 0.06)),
          (T_TUTTI, balls.burst(list(TUTTI), [SUN, GOLD], 1.4), _dance([ORANGE, GOLD, CORAL, GOLD], 0.8), balls.glitter(SUN, 0.10)),
          (T_GLORY, balls.spin([GOLD, ORANGE, SUN, ORANGE], balls.every(DOTTED / 2, T_AIR), 8, 0.0), balls.shower('S', SUN, 0.4))]


def render(G, seed=7):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks, stars = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 7.0), Twinkle(G.N, seed + 2, 1.2)
    order = rank(G.N, seed + 3)
    night = Onsets(ALTO, 0, T_AIR)
    alto = Onsets(ALTO, T_AIR, T_CHORUS)
    v1 = Onsets(PART['Vn1'], T_AIR, T_CHORUS)
    sky_notes = PART['Vn1']
    on = {p: Onsets(PART[p]) for p in CHOIR}
    final = Onsets([n for p in CHOIR for n in PART[p] if n[0] >= T_GLORY - 0.01])
    home = {'S': H.m['Porch Left'] + H.m['Porch Front'] + H.m['Porch Right'], 'B': H.m['Left'] + H.m['Side'],
            'T': H.m['Right']}
    tint = {'S': (ROSE, VIOLET), 'B': (ORANGE, CORAL), 'T': (GOLD, MAGENTA)}
    # where the messenger is: a run along the house from the far end of Side to the end of Right and back, forward on
    # every note of the alto, and of the violins when she rests
    run = Onsets([n for n in ALTO if n[0] >= T_AIR - 0.01] +
                 [n for n in sky_notes if T_AIR <= n[0] < T_CHORUS and (n[0] < BAR[22] + 2.0 or BAR[25] <= n[0] < BAR[86]
                                                                     or BAR[88] - 0.7 <= n[0] < BAR[89] + 1.9)])
    for f in range(F):
        t = f * DT
        if t < T_AIR:
            # ---- night: hills of blue and violet rolling along the house, a rose ring for every note ----
            hill = 0.5 + 0.5 * np.sin(2 * np.pi * (d / 330.0 - 0.16 * t)) * np.sin(2 * np.pi * (d / 210.0 + 0.11 * t))
            fr = light(cycle([NAVY, INDIGO, VIOLET, INDIGO], d / 240.0 - 0.22 * t, 1.0),
                       smoothstep(0, 0.5, t) * (0.22 + 0.42 * hill))
            fr += light(hexc('#a0b4ff'), 0.9 * stars(t, 0.16))
            fr = over(fr, ROSE, rings(dist, t, night, 520.0, 34.0, 2.6, 1.3, tail=70.0), 1.0)
            # the star on the porch, its rays longer with every phrase
            grow = 0.06 + 0.16 * smoothstep(0.5, T_EMMANUEL, t) + 0.2 * smoothstep(T_EMMANUEL, T_EMMANUEL + 0.5, t)
            beam = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 60.0 - 1.6 * t))
            fr = over(fr, GOLD, smoothstep(grow + 0.04, grow - 0.04, far) * (0.35 + 0.65 * beam), 1.0)
            fr = over(fr, SUN, np.exp(-(dist / (16 + 14 * night.hit(t, 0.3))) ** 2), 1.0)
            a = t - T_EMMANUEL
            if 0 <= a < 2.5:
                fr = over(fr, GOLD, np.exp(-((far - a / 1.4) / 0.06) ** 2) * np.exp(-a / 1.6), 1.0)
            # "God with us": gold dissolving outwards, spark by spark
            if t >= T_GODWITH:
                u = (t - T_GODWITH) / (T_AIR - T_GODWITH)
                gone = np.clip((1.5 * u - 0.75 * far - 0.4 * order) / 0.12, 0, 1)
                fr = over(fr, cycle([GOLD, ORANGE, GOLD, ROSE], dist / 90.0 - 1.4 * t, 0.8), gone, 0.95)
                fr += light(SUN, 0.95 * glit(t, 0.25 * gone, 1.8))
        elif t < T_CHORUS:
            # ---- the air: the sky streaming out from the porch with the lilt ----
            u = (t - T_AIR) / DOTTED
            lilt = u + 0.16 * np.sin(2 * np.pi * u)                  # it leans into every beat
            k = sum(t >= ta for ta in ARISES)
            swell = np.exp(-(u % 1.0) * DOTTED / 0.3)
            ph = dist / 170.0 - 0.5 * lilt
            band = 0.5 + 0.5 * np.cos(2 * np.pi * (dist / 170.0 - 0.5 * lilt) * 2)

            def sky(i):
                return light(cycle(SKY[i], ph, 0.8), 0.28 + 0.36 * band + 0.22 * swell + 0.05 * i)
            fr = sky(k)
            if k:                                                      # the sky turns behind the wall of gold
                a = t - (ARISES[k - 1] - 0.05)
                new = smoothstep(a / 0.75 + 0.02, a / 0.75 - 0.02, far)[:, None]
                fr = sky(k - 1) * (1 - new) + fr * new
            # the violins' little runs: sparks climbing the wings
            fr += light(SUN, 0.95 * glit(t, 0.22 * v1.hit(t, 0.1), 1.8))
            # the singer: rose at the porch, a ring a note
            e = alto.hit(t, 0.25)
            ripple = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 50.0 - 2.2 * t))
            fr = over(fr, hexc('#ff50c0') if k < 3 else SUN, H.m['Porch Front'] * (0.15 + 0.75 * e), 0.4 + 0.6 * ripple)
            # the messenger: gold, leaping on every note, a glittering tail behind
            s = run.step(t, 0.14) / 3.0
            x = (s * 0.31) % 2.0
            way = 1 if x < 1 else -1
            head = H.L * (x if x < 1 else 2 - x)
            behind = (head - d) * way
            tail = np.where(behind > 0, np.exp(-behind / 130.0), 0.0)
            fr = over(fr, GOLD, 0.9 * tail, 0.95)
            fr += light(SUN, 1.0 * sparks(t, 0.7 * tail, 1.3))
            fr = over(fr, SUN, np.exp(-(behind / (20 + 12 * run.hit(t, 0.15))) ** 2), 1.0)
            for ts in SHINE:
                if 0 <= t - ts < 1.8:
                    fr += light(SUN, 1.0 * glit(t, 0.55 * np.exp(-(t - ts) / 0.8), 1.6))
        elif t < T_TUTTI:
            # ---- the chorus: a round, each voice chasing along its own run, a step to every note ----
            u = (t - T_AIR) / DOTTED
            swell = np.exp(-(u % 1.0) * DOTTED / 0.3)
            fr = light(cycle([VIOLET, MAGENTA, INDIGO, MAGENTA], dist / 170.0 - 0.5 * u, 0.8), 0.3 + 0.3 * swell)
            for p in ('S', 'B', 'T'):
                if t < ENTRY[p] - 0.02:
                    continue
                e, q = on[p].hit(t, 0.2), on[p].step(t, 0.12)
                c1, c2 = tint[p]
                chase = cycle([c1, c1, c2], dist / 34.0 - q, 0.25)
                fresh = smoothstep(ENTRY[p] - 0.02, ENTRY[p] + 0.1, t)
                fr = over(fr, chase, home[p] * fresh, 0.55 + 0.45 * e)
                fr = over(fr, SUN, home[p] * fresh * (((dist / 34.0 - q) % 3) < 0.5) * e, 1.0)
                a = t - ENTRY[p]
                if a < 1.2:
                    fr += light(SUN, 1.0 * glit(t, 0.6 * home[p] * np.exp(-a / 0.4), 1.6))
        else:
            # ---- sunburst, and the sun is up: rays wheeling out from the porch ----
            risen = t >= T_GLORY - 0.02
            spin = 1.35 if risen else 0.9
            ph = dist / 150.0 - spin * t
            e = final.hit(t, 0.25) if risen else max(on['S'].hit(t, 0.2), on['B'].hit(t, 0.2))
            col = cycle([GOLD, ORANGE, CORAL, ORANGE] if risen else [ORANGE, MAGENTA, GOLD, CORAL], ph, 0.6)
            ray = 0.5 + 0.5 * np.sin(2 * np.pi * ph * 2)
            fr = light(col, 0.42 + 0.33 * ray + 0.25 * e)
            fr += light(SUN, 0.95 * glit(t, 0.05 + 0.2 * e, 1.8))
            if t >= BAR[148]:
                b = t - BAR[148]
                fr = over(fr, SUN, np.exp(-((far - b / 0.7) / 0.07) ** 2), 1.0)
                fr += light(SUN, 1.0 * glit(t, 0.6 * np.exp(-b / 1.4), 1.6))
        # every "arise": a wall of gold from the porch out to both ends
        for ta in ARISES + TUTTI + [T_GLORY]:
            a = t - (ta - 0.05)
            if 0 <= a < 2.0:
                r = a / 0.75
                fr = over(fr, GOLD, smoothstep(r + 0.02, r - 0.02, far) * smoothstep(r - 0.62, r - 0.2, far), 1.0)
                fr = over(fr, SUN, np.exp(-((far - r) / 0.05) ** 2), 1.0)
                fr += light(SUN, 1.0 * sparks(t, 0.5 * (far < r) * np.exp(-a / 0.6), 1.5))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Strings as Handel scored them, first violins left to basses right; the alto on violas and a clarinet from the
    porch; the chorus on strings with oboes and a bassoon doubling and an organ under it, sopranos and altos from the
    porch, basses from Left and tenors from Right as on the house; a harpsichord continuo for the recitative and the
    air; a soft cymbal swell into each "arise"."""
    o = Orchestra(M, level=2.7)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (4 if dd < 0.2 else 0)
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.12), vel - (4 if p == 'Vn1' else 6), pan[p], 0.42)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel - 4, pan[p], 0.42)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel - 2, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 10, pan[p], 0.32)
    for t, dd, m, v, h, _ in ALTO:                                      # the alto, from the porch
        o.play('violas', m, t, max(dd, 0.14), v + 10, 0.05, 0.6)
        o.play('clarinets', m, t, max(dd, 0.14), v - 4, 0.05, 0.3)
    choir = {'S': ([('violins', 0, 0, 0.32), ('oboes', 0, -8, 0.2)], -0.05),
             'A': ([('violins', 0, -4, 0.24), ('violas', 0, -2, 0.25)], 0.05),
             'T': ([('violas', 0, 0, 0.3), ('bassoons', 0, -8, 0.17)], 0.55),
             'B': ([('cellos', 0, 0, 0.34), ('bassoons', 0, -6, 0.22)], -0.55)}
    for p in CHOIR:
        secs, pp = choir[p]
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            for sec, tr, dv, g in secs:
                o.play(sec, m + tr, t, max(dd * 0.95, 0.12), v + 4 + dv, pp, g)
    # the organ under the chorus (the VSCO2 pipe organ, as in Elijah's "Your Light Break Forth")
    import glob
    import os
    import re
    from pixelhome.audio import SR, VSCO, _Voice, _fade_out, _load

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
    M.bus('organ', gain=0.06, reverb=0.45)
    M.bus('pedal', gain=0.09, reverb=0.35)
    for p in CHOIR:
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            if p == 'B':
                M.add('pedal', ped.play(m, v, dd), t - 0.03, 1.0, 0.0)
            else:
                M.add('organ', man.play(m, v, dd), t - 0.03, 1.0, choir[p][1] * 0.5)
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(90, v - 8)), min(dd, 0.4)) for t, dd, m, v, h, _ in PART['Bassi']
             if t < T_CHORUS]
    # the recitative's chords over the held bass: D, D, A7 over the pedal, then E7, A, and D, E, A
    chords = [(0.0, (62, 66, 69)), (BAR[2], (62, 66, 69)), (BAR[3], (61, 64, 67)), (BAR[4], (62, 66, 69)),
              (BAR[4] + 1.5, (62, 64, 68)), (BAR[5], (61, 64, 69)), (BAR[6], (62, 66, 69)), (BAR[6] + 1.5, (64, 68, 71)),
              (BAR[6] + 2.25, (61, 64, 69))]
    for tc, ms in chords:
        notes += [(tc + 0.02 * q, m, 60, 1.4) for q, m in enumerate(ms)]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.36, 0.0)
    for ta in ARISES + TUTTI:
        o.hit('cymbal swell', ta - 1.4, 56, gain=0.09, pan=0.0)
