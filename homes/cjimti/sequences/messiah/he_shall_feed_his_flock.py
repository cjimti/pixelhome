"""He Shall Feed His Flock: eyes open along the roofline, a stag leaps the house, and the lambs come home at sunset.

"Then shall the eyes of the blind be opened": the house is dark violet, and on "opened" pairs of eyes open all along the
roofline, blue, green and gold, and look left and right, and blink. "And the ears of the deaf unstopped" rings them
with two waves of turquoise. "Then shall the lame man leap as an hart": a stag of gold light springs the length of the
house in three great bounds, dust flying where it lands. "And the tongue of the dumb shall sing": the strings' two
forte chords blow the whole house open in pink and gold.

Then the siciliano, and the sunset. Wide bands of rose, coral, amber and violet roll in from both ends towards the porch,
two to a bar, rocking with the lilt. The lambs are out at the ends of the house, white and woolly, and on every long note
of the alto's tune, "He shall feed His flock like a shepherd, and He shall gather the lambs with His arm", they
trot a few steps nearer, bouncing, until they are all gathered on the porch, and her voice rings out over them in rose.

The soprano takes the tune up a fourth, "Come unto Him", and night comes: the bands turn blue, turquoise and silver,
stars come out, and each high note opens a fan of gold light from the porch out to the ends. "And He will give you
rest": the lambs settle, and the whole house rocks in slow gold and rose under the stars to the last chord.

The music is Handel's own: Messiah No. 19, the alto recitative complete, and from No. 20 the alto's first statement
from its upbeat to "with His arm" and the soprano's "Come unto Him" from its upbeat to "He will give you rest" and the
next downbeat, transcribed from Prout's full score (Novello, 1902) into he_shall_feed_his_flock.musicxml (No. 20
numbered on from No. 19) and timed by scripts/score_excerpt.py, the Larghetto at Prout's quaver 112 and the
recitative at crotchet 88. Strings as Handel scored them, with the string chords Prout gives for the recitative and a
harpsichord continuo; the alto's line on violas with a clarinet, the soprano's on a flute with an oboe.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, hash01

CODE = 'MS14'
TITLE = 'He Shall Feed His Flock'
KIND = 'show'
DESCRIPTION = ("Eyes open along the roofline, a stag leaps the length of the house, and woolly lambs trot home to the porch "
               "through a rolling sunset that turns to starlight.")
VOICEOVER = 'He shall feed His flock like a shepherd, and He will give you rest.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 2.5
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Alto', 'Soprano', 'Vn1', 'Vn2', 'Va', 'Bassi')}
ALTO, SOP = PART['Alto'], PART['Soprano']
SEG = EX['segments']
T_AIR = SEG[1]['start']                     # No. 20, the alto's upbeat
T_COME = SEG[2]['start']                    # the soprano's upbeat
BEAT = (BAR[15] - BAR[14]) / 4              # a dotted crotchet
SING = EX['singing']


def first(word, after=0.0):
    return next(p[0] for p in SING if word in p[3] and p[0] >= after)


T_OPENED = [n[0] for n in ALTO if n[0] < T_AIR][14]            # "o-pened"
T_UNSTOP = [n[0] for n in ALTO if BAR[4] + 1.0 < n[0] < BAR[5]][1]      # "un-stop-ped"
T_LEAP = [n[0] for n in ALTO if BAR[5] <= n[0] < BAR[6]][4:7]   # "leap as an"
T_SING = [BAR[8], BAR[8] + (BAR[8] - BAR[7]) / 4]             # the forte chords
ALTO_LONG = [n[0] for n in ALTO if n[0] >= T_AIR - 0.01 and n[1] >= BEAT * 0.6]   # the tune's long notes: the lambs step
COMES = [n[0] for n in SOP if n[2] >= 77 and n[1] >= BEAT * 0.6] or [T_COME]
T_REST = first('give you rest', T_COME)

ROSE = hexc('#ff2078')                      # the alto
CORAL = hexc('#ff3c10')
AMBER = hexc('#ff8c00')
GOLD = hexc('#ffb010')
VIOLET = hexc('#7a10f0')
PLUM = hexc('#5008a0')
BLUE = hexc('#0838ff')
TURQ = hexc('#00c8d0')
NAVY = hexc('#0418a0')
SILVER = hexc('#c8e0ff')                    # the soprano
WOOL = hexc('#fff4e0')
GREEN = hexc('#10e050')
SUN = hexc('#ffe6a0')
SUNSET = [ROSE, CORAL, AMBER, VIOLET]
NIGHT = [BLUE, TURQ, NAVY, VIOLET]
IRIS = np.array([TURQ, GREEN, GOLD, hexc('#30a0ff')])
EYES = 112.0                                # the pairs of eyes' spacing


# "The eyes of the blind be opened": every ball opens two eyes, looks about and blinks. The stag leaps from ball to ball; the
# tongue of the dumb sings; then they rock like the flock at sunset, and the stars come out.
BALL_GLOW = [VIOLET, PLUM]
_rock = lambda t0, cols, lv=0.75: balls.toll(balls.every(BEAT, t0), cols, 1.5, lv)
BALLS = [(0, balls.glow([PLUM, VIOLET], 0.55, 7.0), balls.ember([VIOLET], 0.7, 'Alto')),
         (T_OPENED, balls.eyes([BLUE, GREEN, GOLD]), balls.glow([PLUM], 0.3)),
         (T_UNSTOP, balls.eyes([BLUE, GREEN, GOLD]), balls.ripple([T_UNSTOP, T_UNSTOP + 0.8], [TURQ], speed=1.6, tau=1.2), balls.glow([PLUM], 0.3)),
         (T_LEAP[0], balls.burst([T_LEAP[0], T_LEAP[1], T_LEAP[2]], [GOLD], 0.7, lag=0.25, apart=0.1), balls.shower([T_LEAP[0]], SUN, 0.6, 0.7, lag=0.25), balls.glow([VIOLET], 0.45)),
         (T_LEAP[2] + 1.6, balls.climb('Alto', [VIOLET, ROSE, GOLD], tau=1.5), balls.glow([VIOLET], 0.45)),
         (T_SING[0], balls.burst(list(T_SING), [ROSE, GOLD], 0.6), balls.glow([ROSE], 0.55), balls.glitter(SUN, 0.14)),
         (T_AIR, _rock(T_AIR, [ROSE, AMBER]), balls.glow(SUNSET, 0.65, BEAT * 5, 0.9), balls.shower('Alto', WOOL, 0.10)),
         (ALTO_LONG[7], balls.ripple(ALTO_LONG, [WOOL, ROSE], speed=1.3, tau=1.3), balls.glow(SUNSET, 0.7, BEAT * 5, 0.9)),
         (T_COME, balls.stars([SILVER, SUN], 0.35, 0.85), balls.glow(NIGHT, 0.6, BEAT * 5, 0.9), balls.ember([GOLD], 0.9, 'Soprano'))]
for _t in COMES:
    BALLS += [(_t, balls.rise([GOLD, SUN], SUN, 0.85, over=2.2), balls.glow(NIGHT, 0.6), balls.stars([SILVER], 0.3, 0.8)),
              (_t + 3.0, balls.climb('Soprano', [BLUE, TURQ, GOLD, SUN], tau=2.0), balls.stars([SILVER], 0.35, 0.8), balls.glow(NIGHT, 0.55))]
BALLS += [(T_REST, _rock(T_REST, [GOLD, ROSE], 0.7), balls.stars([SILVER, SUN], 0.3, 0.8), balls.glow([GOLD, ROSE], 0.5, 7.0))]


def render(G, seed=14):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, stars = Glitter(G.N, seed, 10.0), Twinkle(G.N, seed + 2, 1.1)
    speech = Onsets(ALTO, 0, T_AIR)
    alto, sop = Onsets(ALTO, T_AIR, T_COME), Onsets(SOP)
    trot = Onsets(ALTO_LONG)
    pair = np.floor(d / EYES).astype(int)
    inpair = (d / EYES - pair - 0.5) * EYES                        # units from the middle of the pair
    who = hash01(pair, seed)
    land = [H.a['Left'], H.b['Porch Left'], H.a['Porch Right'], H.L * 0.97]         # where the stag's bounds touch down
    for f in range(F):
        t = f * DT
        if t < T_AIR:
            # ---- the recitative: dark violet, and the eyes ----
            fr = light(cycle([PLUM, NAVY, VIOLET, NAVY], d / 230.0 - 0.16 * t, 1.0),
                       smoothstep(0, 0.6, t) * (0.34 + 0.12 * np.sin(2 * np.pi * (d / 170.0 + 0.25 * t)) + 0.2 * speech.hit(t, 0.3)))
            fr = over(fr, ROSE, rings(dist, t, speech, 560.0, 26.0, 1.8, 0.8, tail=45.0) * (1 if t < T_OPENED else 0.35), 1.0)
            gone = smoothstep(T_SING[0] - 0.1, T_SING[0] + 0.1, t)
            if t >= T_OPENED - 0.05 and gone < 1:
                op = np.clip((t - T_OPENED - 0.5 * who) / 0.35, 0, 1)
                wink = (t * 0.42 + 3.7 * who) % 1.0
                op = op * (1 - np.exp(-((wink - 0.5) / 0.035) ** 2)) * (1 - gone)
                look = 5.5 * np.sin(2 * np.pi * (0.35 * t)) + 3.0 * np.sin(1.7 * t)
                for side in (-1, 1):
                    o = inpair - side * 22.0
                    white = smoothstep(17.0 * op + 1.5, 17.0 * op - 1.5, np.abs(o)) * (op > 0.05)
                    fr = over(fr, WOOL, white, 0.95)
                    iris = np.exp(-((o - look) / 6.5) ** 2) * white
                    fr = over(fr, IRIS[pair % 4], np.clip(1.3 * iris, 0, 1), 1.0)
            for tu in (T_UNSTOP, T_UNSTOP + 0.35):
                a = t - tu
                if 0 <= a < 1.4:
                    fr = over(fr, TURQ, np.exp(-((far - a / 0.9) / 0.05) ** 2), 1.0)
            # the stag: three great bounds from Left round the porch to the end of Right
            t_end = T_LEAP[2] + 1.2
            ts = [T_LEAP[0], T_LEAP[1], T_LEAP[2], t_end]
            if ts[0] <= t < t_end + 0.6:
                i = min(2, sum(t >= x for x in ts[1:3]))
                u = min(1.0, (t - ts[i]) / (ts[i + 1] - ts[i]))
                head = land[i] + (land[i + 1] - land[i]) * u
                big = 26.0 + 34.0 * np.sin(np.pi * u)               # larger at the top of the bound
                fade = 1.0 if t < t_end else np.exp(-(t - t_end) / 0.2)
                fr = fr * (1 - 0.75 * fade * np.exp(-((d - head) / 260.0) ** 2))[:, None]
                behind = head - d
                fr = over(fr, AMBER, fade * np.where(behind > 0, np.exp(-behind / 170.0), 0.0), 1.0)
                fr = over(fr, SUN, fade * np.exp(-((d - head) / big) ** 4), 1.0)
                for j in range(i + 1):
                    z = t - ts[j]
                    fr += light(GOLD, 1.0 * glit(t, 0.8 * np.exp(-((d - land[j]) / (40 + 160 * z)) ** 2) * np.exp(-z / 0.4), 1.4))
            # "shall sing": two chords blow the house open
            for i, tc in enumerate(T_SING):
                a = t - tc
                if a >= 0:
                    r = a / 0.5
                    inside = smoothstep(r + 0.02, r - 0.02, far)
                    fr = over(fr, cycle([ROSE, GOLD] if i == 0 else [GOLD, CORAL], dist / 70.0 - 2.0 * t, 0.5), inside,
                              0.55 + 0.45 * np.exp(-a / 0.5))
                    fr = over(fr, SUN, np.exp(-((far - r) / 0.06) ** 2), 1.0)
                    fr += light(SUN, 1.0 * glit(t, 0.5 * inside * np.exp(-a / 0.5), 1.4))
        else:
            # ---- the sunset, rolling in to the porch with the lilt; then starlight ----
            b = (t - T_AIR) / BEAT
            sway = b + 0.17 * np.sin(2 * np.pi * b)
            night = smoothstep(T_COME - 0.2, T_COME + 0.2, t)
            rest = smoothstep(T_REST, T_REST + 2.5, t)
            ph = dist / 190.0 + 0.5 * sway
            crest = 0.5 + 0.5 * np.cos(2 * np.pi * (dist / 190.0 + 0.5 * sway))
            lilt = np.exp(-(b % 1) * BEAT / 0.5)
            pal = cycle(SUNSET, ph, 0.9)
            if t >= T_COME:
                turn = smoothstep((t - T_COME) / 1.6 + 0.04, (t - T_COME) / 1.6 - 0.04, far)[:, None]
                pal = pal * (1 - turn) + cycle(NIGHT, ph, 0.9) * turn
            if rest > 0:
                turn = smoothstep((t - T_REST) / 2.0 + 0.04, (t - T_REST) / 2.0 - 0.04, far)[:, None]
                pal = pal * (1 - turn) + cycle([GOLD, ROSE, AMBER, VIOLET], ph, 0.9) * turn
            fr = light(pal, 0.28 + 0.42 * crest + 0.16 * lilt)
            fr += light(SILVER, 0.95 * max(night, rest) * stars(t, 0.28))
            if t < T_COME:
                fr = over(fr, hexc('#ff60b0'), 0.9 * rings(dist, t, alto, 430.0, 22.0, 2.0, 1.0), 1.0)
            else:
                fr = over(fr, SILVER, 0.9 * rings(dist, t, sop, 430.0, 20.0, 2.0, 1.0) * (1 - 0.5 * rest), 1.0)
                for tc in COMES:                                     # each high note: a fan of gold out to the ends
                    a = t - tc
                    if 0 <= a < 2.6:
                        r = a / 1.3
                        fan = smoothstep(r + 0.03, r - 0.03, far) * smoothstep(r - 0.75, r - 0.2, far)
                        ray = smoothstep(-0.2, 0.6, np.sin(2 * np.pi * (dist / 52.0 - 1.2 * t)))
                        fr = over(fr, GOLD, fan * ray, 1.0)
            # the lambs: nearer on every long note, bouncing; gathered on the porch at the end
            s = min(1.0, trot.step(t, BEAT * 0.8) / max(1, len(trot.t) - 1))
            moving = float(trot.age(t) < BEAT * 0.8 and s < 1.0)
            bounce = abs(np.sin(2 * np.pi * t / BEAT * 2)) if moving else 0.35 + 0.35 * np.sin(2 * np.pi * b)
            for side in (-1, 1):
                way = (d - H.porch) * side                           # units out from the porch on this side
                span = H.porch if side < 0 else H.L - H.porch
                for i in range(6):
                    out_ = span * (0.46 + 0.092 * i)
                    home = 26.0 + 47.0 * i
                    at = out_ + (home - out_) * min(1.0, s * (1.0 + 0.1 * (5 - i)))
                    at += 8.0 * s * np.sin(2 * np.pi * (0.5 * b + 0.22 * i))      # gathered, they still rock with the lilt
                    size = 14.0 + 6.0 * (bounce if moving else 0.5 + 0.5 * np.sin(2 * np.pi * (b + 0.5 * (i % 2))))
                    o = way - at
                    body = smoothstep(size + 3, size - 3, np.abs(o))
                    curl = 0.8 + 0.2 * np.sin(d / 3.2 + i)
                    fr = over(fr, WOOL, body, curl)
                    fr = fr * (1 - 0.97 * np.exp(-((o + size + 4) / 5.5) ** 2))[:, None]
            if t >= END - 0.3:
                fr += light(SUN, 0.95 * glit(t, 0.12 * smoothstep(END - 0.3, END + 0.5, t), 1.6))
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G, 1.2)


def score(M, G):
    """Strings as Handel scored them, first violins left to the bassi right, with a harpsichord continuo in the
    recitative; the alto on violas with a clarinet, the soprano on a flute with an oboe, from the porch."""
    o = Orchestra(M, level=3.8)
    pan = {'Vn1': -0.45, 'Vn2': -0.2, 'Va': 0.2, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (14 if t < T_AIR - 0.1 and dd > 1.0 else 2)
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.14), vel - 4, pan[p], 0.42)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.14), vel - 2, pan[p], 0.42)
            else:
                o.play('cellos', m, t, max(dd, 0.16), vel, pan[p], 0.5)
                o.play('basses', m if m < 48 else m - 12, t, max(dd, 0.2), vel - 10, pan[p], 0.3)
    for t, dd, m, v, h, _ in ALTO:                                    # the alto, from the porch
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('violas', m, t, max(dd, 0.18), v + 14, 0.0, 0.55)
        o.play('clarinets', m, t, max(dd, 0.18), v - 2, 0.0, 0.3)
    for t, dd, m, v, h, _ in SOP:                                     # the soprano, from the porch
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('flutes', m, t, max(dd, 0.18), v + 14, 0.0, 0.6)
        o.play('oboes', m, t, max(dd, 0.18), v - 2, 0.0, 0.24)
    hp = M.synth('Keys/Digi Harpsi')
    notes = []
    for t, dd, m, v, h, _ in PART['Bassi']:
        if t < T_AIR - 0.1:                                           # the recitative: bass and the strings' chord
            notes.append((t, m + 12 if m < 40 else m, 84, min(dd, 0.6)))
            for p in ('Vn1', 'Vn2', 'Va'):
                for nn in PART[p]:
                    if nn[0] <= t + 0.01 < nn[0] + nn[1]:
                        notes.append((t + 0.03, nn[2], 70, 0.5))
        else:
            notes.append((t, m + 12 if m < 40 else m, 66, min(dd, 0.5)))
    for p in ('Vn1', 'Vn2', 'Va'):
        for nn in PART[p]:
            if nn[0] < T_AIR - 0.1 and not any(abs(nn[0] - b[0]) < 0.02 for b in PART['Bassi']):
                notes.append((nn[0] + 0.03, nn[2], 66, 0.5))
    M.add('harp', hp.render(sorted(notes), D + 2.0), 0.0, 0.38, 0.0)
