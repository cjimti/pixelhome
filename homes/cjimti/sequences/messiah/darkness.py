"""The People That Walked in Darkness: shadows roll over a violet storm, a torchlit crowd sets out, the light bursts.

"For behold, darkness shall cover the earth." Darkness you can see: the whole house is a violet and blue storm, and
the strings' trembling figures shake it, blocks of light swapping places on every note. Black shadows with burning
violet edges roll over it from both ends towards the porch, and the bass's voice strikes back from the middle of Porch
Front, an amber ring out along the roofline for every note he sings. On "gross darkness" the shadows come twice as fast.

Then the air, "The people that walked in darkness". The people are torches, orange, gold and red, along the whole
house: the strings walk in unison with the singer, and every note is a step towards the porch, the flames leaping and
throwing sparks. More join at each phrase. They walk through a moving blue and violet fog, and each time the voice
sings "darkness" a black wave rolls out from the porch and blows the torches low before they flare up again.

"Have seen a great light": on the first "light" the sun comes up in the middle of Porch Front, rays of gold reaching out
to the wings, and the torches run to it. On the second, forte, it bursts over the whole house: a white-hot ring out to
both ends, and behind it gold, orange and rose rays streaming from the porch under a fall of sparks.

The music is Handel's own: Messiah No. 10, the strings' first two bars and the recitative from "For behold" to "and
gross darkness the people", and No. 11 from its upbeat to the first "have seen a great light", transcribed from
Prout's full score (Novello, 1902) into darkness.musicxml (No. 11 numbered on from No. 10) and timed by
scripts/score_excerpt.py, the recitative a little quicker than Prout's mark. Strings only, as Handel scored them; the
bass's line on cellos and a bassoon, and in the air the strings in unison with it.

render() and score() both read the notes from the excerpt."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.oratorio import Onsets, cycle, finish, from_porch, over, rings, shake
from pixelhome.ring import Orchestra, excerpt
from pixelhome.sparkle import Glitter, Twinkle, hash01

CODE = 'MS08'
TITLE = 'The People That Walked in Darkness'
KIND = 'show'
DESCRIPTION = ("Black shadows roll over a violet storm, a crowd of torches walks the roofline a step to every note, and "
               "on \"a great light\" the sun bursts over the whole house.")
VOICEOVER = 'The people that walked in darkness have seen a great light.'

EX = excerpt(__file__)
BAR = {int(m): t for m, t in EX['bars']}
END = EX['seconds']
HOLD = 3.0
D = round(END + HOLD, 2)
PART = {p: sorted(n for n in EX['notes'] if n[5] == p) for p in ('Bass', 'Vn1', 'Vn2', 'Va', 'Bassi')}
VOICE = PART['Bass']
T_BEHOLD = VOICE[0][0]                      # "For behold"
T_COVER = BAR[6] + 0.5 * (BAR[7] - BAR[6])   # "darkness shall cover the earth"
T_GROSS = BAR[8]                            # "and gross darkness"
T_AIR = BAR[12]                             # No. 11's upbeat
LINE = [n for n in PART['Vn1'] if n[0] >= T_AIR - 0.01]          # the unison tune
T_LIGHT1 = BAR[24] + 0.5 * (BAR[25] - BAR[24])                   # "light," the first
T_LIGHT2 = BAR[25] + (END - BAR[25]) * 2 / 3                       # "light," forte (the air's bar 13, beat 3)
DARK_WORDS = [p[0] for p in EX['singing'] if 'dark' in p[3]]

INDIGO = hexc('#2410d0')
VIOLET = hexc('#8a12ff')
BLUE = hexc('#0648ff')
PLUM = hexc('#c010c0')
AMBER = hexc('#ff8a08')                     # the bass
FLAME = hexc('#ff4404')
GOLD = hexc('#ffb010')
ROSE = hexc('#ff1c50')
SUN = hexc('#ffe6a0')
STORM = [INDIGO, VIOLET, BLUE, PLUM]
TORCH = [AMBER, GOLD, FLAME, ROSE]
DAWN = [GOLD, FLAME, AMBER, ROSE]

CROWD = [(T_AIR, 5), (BAR[16], 7), (BAR[19], 9), (BAR[22], 11)]         # torches on each side of the porch, by phrase


# Violet storm shaken by the strings, the shadows rolling down the balls. The people are torches in them, blown low on every
# "darkness", and the great light bursts out of the middle.
BALL_GLOW = [VIOLET, INDIGO]
BALLS = [(0, balls.halves('Vn1', VIOLET, BLUE, 0.7), balls.glitter(PLUM, 0.05)),
         (T_BEHOLD, balls.ripple('Bass', [AMBER, GOLD]), balls.spin(STORM, 'Vn1', 4, 0.5, soft=0.4, lv=0.6), balls.glitter(PLUM, 0.04)),
         (T_COVER, balls.rise([INDIGO * 0.4, INDIGO], VIOLET, 0.7, down=True, over=4.0), balls.ripple('Bass', [AMBER], lv=0.9)),
         (T_GROSS, balls.spin([INDIGO * 0.3, VIOLET, INDIGO * 0.3, BLUE], 'Vn1', 4, 1.0, soft=0.3, lv=0.75), balls.ripple('Bass', [AMBER], lv=0.9)),
         (T_AIR, balls.fire([FLAME, AMBER, GOLD], 0.7, 0.6, [n[0] for n in LINE]), balls.glow([INDIGO, BLUE], 0.5)),
         (CROWD[1][0], balls.fire([FLAME, AMBER, GOLD], 0.85, 0.8, [n[0] for n in LINE]), balls.glow([INDIGO, BLUE], 0.5), balls.glitter(GOLD, 0.03)),
         (CROWD[2][0], balls.fire([FLAME, AMBER, GOLD], 0.95, 0.95, [n[0] for n in LINE]), balls.glow([INDIGO, BLUE], 0.5), balls.glitter(GOLD, 0.05))]
for _w in DARK_WORDS[3:]:
    BALLS += [(_w, balls.ember([FLAME], 0.7), balls.rise([INDIGO], VIOLET, 0.6, down=True, over=1.2)),
              (_w + 1.4, balls.fire([FLAME, AMBER, GOLD], 0.95, 0.95, [n[0] for n in LINE]), balls.glow([INDIGO, BLUE], 0.5), balls.glitter(GOLD, 0.04))]
BALLS += [(T_LIGHT1, balls.ember([SUN], 1.0, cups=0.9), balls.rise([AMBER, GOLD, SUN], SUN, 0.95, over=1.6), balls.glitter(SUN, 0.06)),
          (T_LIGHT2, balls.burst([T_LIGHT2], [SUN], 1.6), balls.spin([GOLD, ROSE, SUN, AMBER], balls.every(0.6, T_LIGHT2), 8), balls.glitter(SUN, 0.18))]


def render(G, seed=8):
    H = House(G)
    F = nframes(D)
    out = np.zeros((F, G.N, 3))
    d = H.d
    dist, far, reach = from_porch(H)
    glit, sparks, fog = Glitter(G.N, seed, 11.0), Glitter(G.N, seed + 1, 8.0), Twinkle(G.N, seed + 2, 1.3)
    tremble = Onsets([n for p in ('Vn1', 'Vn2') for n in PART[p]], 0, T_AIR)
    voice = Onsets(VOICE, 0, T_AIR)
    sung = Onsets(VOICE, T_AIR)
    steps = Onsets(LINE, T_AIR)
    darks = [t for t in DARK_WORDS if t >= T_AIR] + [BAR[19] + 1.67]
    for f in range(F):
        t = f * DT
        if t < T_AIR:
            # ---- the storm: violet and blue rolling inwards, shaken by every note of the strings ----
            col = cycle(STORM, d / 190.0 - 0.45 * t * np.sign(d - H.porch) * -1, 0.9)
            k = tremble.count(t)
            block = shake(d, k, 46.0)
            lv = 0.3 + 0.5 * block * (0.45 + 0.55 * tremble.hit(t, 0.16))
            lv = lv * smoothstep(0, 0.6, t)
            fr = light(col, lv)
            fr += light(hexc('#b070ff'), 0.75 * glit(t, 0.05 + 0.22 * tremble.hit(t, 0.1), 2.0))
            # the shadows: black, with a burning violet edge, rolling in from both ends to the porch
            if t > T_COVER - 0.5:
                quick = 1.0 if t < T_GROSS else 1.8
                a = (t - (T_COVER - 0.5)) if t < T_GROSS else (t - T_GROSS)
                ph = (far + 0.30 * quick * a + (0 if t < T_GROSS else 0.2)) % 1.0
                come = smoothstep(T_COVER - 0.5, T_COVER + 0.6, t)
                shadow = smoothstep(0.0, 0.03, ph) * smoothstep(0.52, 0.40, ph)
                edge = np.exp(-(ph / 0.022) ** 2) + np.exp(-((1 - ph) / 0.022) ** 2)
                fr = fr * (1 - 0.97 * come * shadow)[:, None]
                fr = over(fr, hexc('#c040ff'), come * np.clip(edge, 0, 1), 1.0)
            # the bass: an amber ring for every note, out from the middle of Porch Front
            if t >= T_BEHOLD:
                r = rings(dist, t, voice, 620.0, 34.0, 2.4, 1.6, tail=60.0)
                fr = over(fr, AMBER, r, 1.0)
                core = H.m['Porch Front'] * np.exp(-voice.age(t) / 0.45)
                fr = over(fr, cycle([FLAME, AMBER, GOLD], d / 40.0 - 4 * t, 1.0), core, 0.95)
            # into the air: everything goes black for a breath
            fr = fr * (1 - smoothstep(T_AIR - 0.35, T_AIR - 0.02, t))
        else:
            # ---- the air: a moving fog, and the crowd with its torches ----
            seen = smoothstep(T_LIGHT1, T_LIGHT1 + 0.5, t)
            come = smoothstep(T_AIR, T_AIR + 1.5, t)
            col = cycle([BLUE, INDIGO, VIOLET, INDIGO], d / 260.0 + 0.5 * np.sin(0.5 * t) + 0.35 * t, 1.0)
            wave = 0.5 + 0.5 * np.sin(2 * np.pi * (far * 2.2 + 0.28 * t))
            fr = light(col, come * (0.16 + 0.34 * wave + 0.3 * fog(t, 0.3)))
            fr = fr * (1 - 0.35 * steps.hit(t, 0.12))                # the fog ducks under each footfall
            # "darkness": a black wave rolls out from the porch and blows the torches low
            blow = np.zeros(G.N)
            for td in darks:
                a = t - td
                if 0 <= a < 2.6:
                    r = a * 0.75
                    blow = np.maximum(blow, smoothstep(r + 0.02, r - 0.02, far) * smoothstep(r - 0.6, r - 0.38, far))
                    fr = over(fr, PLUM, np.exp(-((far - r) / 0.025) ** 2), 1.0)
            fr = fr * (1 - 0.95 * blow)[:, None]
            # the torches: a step to every note, towards the porch
            n = [c for tc, c in CROWD if t >= tc - 0.01][-1]
            gap = 1.0 / n
            s = steps.step(t, 0.2)
            joined = [tc for tc, c in CROWD if t >= tc - 0.01][-1]
            fresh = smoothstep(joined, joined + 0.5, t)
            run = 0.2 * max(0.0, t - T_LIGHT1)
            x = (far + 0.23 * s * gap + run) / gap
            idx = np.round(x)
            off = (x - idx) * gap * reach                          # units from the nearest torch, + is behind it
            leap = 0.55 + 0.45 * steps.hit(t, 0.18)
            wob = 0.75 + 0.5 * hash01(idx.astype(int) + 500, int(t * 11), seed)
            size = 20.0 * leap * wob * (1 - 0.6 * blow)
            body = np.exp(-(off / size) ** 2)
            trail = np.where(off > 0, np.exp(-off / (34.0 * leap)), 0.0)
            tc = np.asarray(TORCH)[idx.astype(int) % 4]
            lit = fresh * (1 - 0.65 * blow)
            fr = over(fr, tc, lit * np.clip(0.55 * trail + body, 0, 1), 0.95)
            fr = over(fr, SUN, lit * np.exp(-(off / (0.35 * size)) ** 2), 0.95)
            fr += light(GOLD, 0.9 * lit * sparks(t, 0.4 * steps.hit(t, 0.22) * trail, 1.6))
            # the singer: rings of flame out over the walkers while he sings
            r = rings(dist, t, sung, 640.0, 22.0, 1.6, 0.7)
            fr = over(fr, FLAME, 0.75 * r * (1 - seen), 0.95)
            # ---- the great light ----
            if t >= T_LIGHT1 - 0.05:
                a = t - T_LIGHT1
                grow = 0.12 + 0.42 * smoothstep(0, 1.8, a)
                ray = 0.5 + 0.5 * np.sin(2 * np.pi * (dist / 120.0 - 1.9 * t))
                sun = smoothstep(grow + 0.06, grow - 0.06, far)
                fr = over(fr, cycle(DAWN, dist / 120.0 - 1.9 * t, 0.8), sun * smoothstep(0, 0.2, a), 0.55 + 0.45 * ray)
                fr = over(fr, SUN, H.m['Porch Front'] * (0.35 + 0.65 * np.exp(-a / 0.5)) * smoothstep(0, 0.1, a), 1.0)
            if t >= T_LIGHT2 - 0.02:
                a = t - T_LIGHT2
                r = a / 0.55
                inside = smoothstep(r + 0.02, r - 0.02, far)
                ph = dist / 150.0 - 2.1 * t
                ray = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
                fr = over(fr, cycle(DAWN, ph, 0.7), inside, 0.5 + 0.5 * ray)
                fr = over(fr, SUN, np.exp(-((far - r) / 0.07) ** 2) + 0.9 * inside * np.exp(-a / 0.22), 1.0)
                fr += light(SUN, 1.0 * glit(t, 0.35 * np.exp(-a / 2.5) + 0.08, 1.8) * inside)
        out[f] = np.clip(fr, 0, 1)
    return finish(out, G)


def score(M, G):
    """Strings as Handel scored them; the bass's line on cellos with a bassoon, from the porch; a harpsichord
    continuo for the recitative."""
    o = Orchestra(M, level=3.8)
    pan = {'Vn1': -0.45, 'Vn2': -0.15, 'Va': 0.15, 'Bassi': 0.4}
    for p in ('Vn1', 'Vn2', 'Va', 'Bassi'):
        for t, dd, m, v, h, _ in PART[p]:
            dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
            vel = v - (8 if t < T_AIR else 2)
            if p in ('Vn1', 'Vn2'):
                o.play('violins', m, t, max(dd, 0.12), vel - 4, pan[p], 0.42)
            elif p == 'Va':
                o.play('violas', m, t, max(dd, 0.12), vel - 4, pan[p], 0.45)
            else:
                o.play('cellos', m if m >= 36 else m + 12, t, max(dd, 0.15), vel, pan[p], 0.5)
                o.play('basses', m + 12 if m < 36 else m, t, max(dd, 0.2), vel - 8, pan[p], 0.36)
    for t, dd, m, v, h, _ in VOICE:
        dd = dd + HOLD if abs(t + dd - END) < 0.02 else dd
        o.play('cellos', m, t, max(dd, 0.16), v + 10, 0.0, 0.6)
        o.play('bassoons', m, t, max(dd, 0.16), v - 2, 0.0, 0.32)
    hp = M.synth('Keys/Digi Harpsi')
    notes = [(t, m + 12 if m < 40 else m, int(min(90, v - 8)), min(dd, 0.4)) for t, dd, m, v, h, _ in PART['Bassi']
             if t < T_AIR]
    M.add('harp', hp.render(notes, D + 2.0), 0.0, 0.4, 0.0)
    # the great light: a soft cymbal swell into it and a held organ-like glow of strings
    o.hit('cymbal swell', T_LIGHT2 - 1.6, 60, gain=0.12, pan=0.0)
