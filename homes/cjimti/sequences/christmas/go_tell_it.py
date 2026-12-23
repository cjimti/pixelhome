"""Go Tell It on the Mountain: the spiritual as Hampton printed it in 1909, the porch peak a mountain and the news shouted from it in sunrise amber and gold.

The roofline is a mountain: the middle of Porch Front is its peak and the house falls away from it on both sides, down
the porch runs to the outer ends of the wings. A living sunrise bed twinkles amber on every run, warming to gold toward
the peak, so the news always has something to ride over. Two bars of organ bring the dawn up the slopes to the peak.
Every refrain is news shouted from the peak, with two anchors: the long "Go" is a shout that floods out from the summit
as a bright front with glitter behind it, and "born" is a ring of gold leaving the peak with glitter in its wake. Each
refrain has its own motion between them. In the first, light climbs the porch runs to the peak on every note and bursts
out from it down the slopes. In the second, hills hop outward over the slopes, a hill a note, bar by bar. In the third,
rays sweep in from the wing ends to the peak, with the congregation's handclaps as sparks on the porch runs. The fourth
sends waves of gold out from the summit, brings in Side and launches a firework from the wing ends on every "Go"; the
fifth, a step higher in G, has the waves answered from the wing ends and gold rays chasing out from the peak on the beat.

The three verses each have their own look. The shepherds' watching is night: gold stars come out a few a note over the
wings and porch, six campfires flicker on the slopes, and "way" is a shooting star up to the peak. The heavenly light
pours down from the summit, wider and brighter every line until it reaches the wings, white and gold with glitter falling
through it. The lowly manger is a warm flickering glow at the peak whose light spreads down the slopes, gold glimmers
drifting in to it from the wing ends a note at a time while the dawn rises from the wing ends up the slopes. A bar of D7
climbs the slopes in six steps to the last refrain, and the tag is the sun rising at the peak with rays rolling down the
slopes.

The music is our arrangement of the tune (go_tell_it.notes, from the 1909 print, transcribed to go_tell_it.musicxml
and timed into go_tell_it.score.json): a gospel band of organ, piano comping on the offbeats, a walking bass, handclaps
on two and four and a light kit; the refrains on brass with strings, our harmony on horns and violas, the verses a
solo each (clarinet, trumpet, flute over the organ). render() and score() read the same notes."""
import numpy as np
from pixelhome import balls
from pixelhome.carols import House, bar_finder, bar_times, part, porch_light, sections
from pixelhome.fx import DT, hexc, light, nframes, smoothstep
from pixelhome.sparkle import Firework, Glitter, Twinkle, comet, dissolve, flame, hash01, rank
from pixelhome.ring import Orchestra, excerpt
from pixelhome.carols import organ

CODE = 'CH28'
TITLE = 'Go Tell It on the Mountain'
KIND = 'show'
DESCRIPTION = ("The spiritual as it was printed in 1909, in sunrise amber and gold: the porch is the mountain, and "
               "every refrain shouts the news from its peak in waves down both sides of the house, bigger each time.")

EX = excerpt(__file__)
BAR = bar_times(EX)
bar_of = bar_finder(BAR)
END = EX['seconds']
D = round(END + 1.5, 2)
MEL, HAR, BASS, CHD = (part(EX, p) for p in ('Mel', 'Har', 'Bass', 'Chd'))
STARTS = [('intro', 1), ('r0', 3), ('v0', 11), ('r1', 19), ('v1', 27), ('r2', 35), ('v2', 43), ('r3', 51),
          ('lift', 59), ('r4', 60), ('tag', 68)]
LAST = 70

EMBER = hexc('#ff5a08')
AMBER = hexc('#ff8a14')
GOLD = hexc('#ffb830')
SUN = hexc('#ffd878')
WHITE = hexc('#fff0d0')
STAR = hexc('#ffe6b0')


def where(t):
    """(section name, bar within it from 0, fraction of the bar)."""
    b = bar_of(t)
    name, p = sections(STARTS, b)
    nxt = BAR.get(b + 1, END)
    return name, p, (t - BAR[b]) / max(nxt - BAR[b], 1e-6)


def events():
    """Every melody note with where it falls: (t, d, midi, section, bar in section, index in bar, notes in bar, index in
    section)."""
    out, bars, count = [], {}, {}
    for n in MEL:
        s, p, _ = where(n[0] + 1e-4)
        bars.setdefault((s, p), []).append(n)
    for n in MEL:
        s, p, _ = where(n[0] + 1e-4)
        row = bars[(s, p)]
        i = row.index(n)
        k = count.get(s, 0)
        count[s] = k + 1
        out.append(dict(t=n[0], d=n[1], m=n[2], s=s, p=p, i=i, n=len(row), k=k))
    return out


EVENTS = events()
STARTS_T = np.array([e['t'] for e in EVENTS])


def beats(sec_names):
    """Beat times (the bar in four) through the given sections: (time, beat 0..3)."""
    out = []
    for b in range(1, LAST):
        s, _, _ = where(BAR[b] + 1e-4)
        if s not in sec_names:
            continue
        w = (BAR.get(b + 1, END) - BAR[b]) / 4
        out += [(BAR[b] + q * w, q) for q in range(4)]
    return out


CLAPS = [t for t, q in beats({'r1', 'v1', 'r2', 'r3', 'lift', 'r4'}) if q in (1, 3)]


# Suns. The dawn climbs the balls, each "Go" and "born" bursts out of the middle of them and the news turns round them; the
# verses are stars and a campfire, then the angels, then the manger's glow.
BALL_GLOW = [AMBER, GOLD]
_sec = dict(STARTS)
_shouts = sorted({n[0] for n in MEL if n[1] > 0.8})
BALLS = [(0, balls.rise([EMBER, AMBER, GOLD], SUN), balls.shower('Mel', GOLD, 0.15))]
for _k in range(5):
    if 'r%d' % _k not in _sec:
        continue
    _r = _sec['r%d' % _k]
    _look = [balls.climb('Mel', [EMBER, GOLD, SUN], fill=0.5), balls.rows('Mel', [EMBER, AMBER, GOLD, SUN]), balls.spin([GOLD, EMBER], 'Mel', 6, 0.5, soft=0.6),
             balls.ripple('Mel', [GOLD, SUN, AMBER]), balls.spin([SUN, EMBER, GOLD, AMBER], 'Mel', 8, 0.8)][_k]
    BALLS += [(BAR[_r], balls.burst(_shouts, [SUN, GOLD], 1.0), _look, balls.shower('Mel', WHITE, 0.2 + 0.07 * _k)),
              (BAR[_r + 4], _look, balls.burst(_shouts, [GOLD, SUN], 0.8), balls.glitter(SUN, 0.04 + 0.02 * _k))]
for _k, _look in enumerate(((balls.fire([EMBER, AMBER, GOLD], 0.7, 0.6, who='p'), balls.stars([STAR, GOLD], 0.4, 0.85), balls.trio('answer')),
                            (balls.toll('Mel', [WHITE, GOLD], 0.7, turn=True), balls.stars([STAR], 0.35, 0.7), balls.shower('Mel', WHITE, 0.2)),
                            (balls.ember([GOLD, AMBER], 1.0, 'Mel', cups=0.6), balls.stars([STAR], 0.2, 0.6)))):
    BALLS += [(BAR[_sec['v%d' % _k]], *_look)]
BALLS += [(BAR[_sec['lift']], balls.rise([EMBER, GOLD, SUN], WHITE), balls.glitter(SUN, 0.12)),
          (BAR[LAST - 1], balls.burst([BAR[LAST - 1]], [SUN], 1.6), balls.glow([GOLD, AMBER], 0.8), balls.glitter(WHITE, 0.12))]


def render(G, seed=28):
    H = House(G)
    F = nframes(D)
    t_all = np.arange(F) * DT
    out = np.zeros((F, G.N, 3))
    m, d, j = H.m, H.d, H.j
    house = (j >= 0).astype(float)
    side = m['Side']
    jj = np.clip(j, 0, 1)
    sidej = np.clip(-j, 0, None) / max(np.max(-j), 1e-6)    # 0 at Side's front, 1 at its free end
    pi = G.pi
    bed = Twinkle(G.N, seed, rate=0.7)
    stars = Twinkle(G.N, seed + 1, rate=0.35)
    gl = Glitter(G.N, seed + 2, rate=12.0)
    fine = Glitter(G.N, seed + 3, rate=18.0)
    tw = Twinkle(G.N, seed + 4, rate=1.5)
    order = rank(G.N, seed + 5)
    odd = (pi % 2 == 1).astype(float)
    # campfires on the slopes for the shepherds, and a star field that fills a note at a time
    fires = [H.mid('Left') - 90, H.mid('Left') + 110, H.mid('Porch Left'), H.mid('Porch Right'),
             H.mid('Right') - 80, H.mid('Right') + 130]
    fire_x = [np.clip(1 - np.abs(d - c) / 26.0, 0, 1) for c in fires]
    star_slot = (hash01(np.arange(G.N), seed, 9) * 32).astype(int)       # which verse note lights each star
    star_on = (hash01(np.arange(G.N), seed, 10) < 0.38) * house
    shells = []
    for e in EVENTS:
        if e['s'] in ('r3', 'r4') and e['p'] in (0, 4) and e['i'] == 0:      # every "Go" of the last two refrains
            for start in ((H.a['Left'], H.end) if e['s'] == 'r4' else ((H.a['Left'],) if e['p'] == 0 else (H.end,))):
                shells.append(Firework(e['t'] - 0.6, start, H.porch, rise=0.6, reach=700 if e['s'] == 'r4' else 520,
                                       speed=800, life=2.4))
    claps = np.array(CLAPS)
    trail = np.zeros(G.N)
    porchrun = sum(m[n] for n in ('Porch Left', 'Porch Front', 'Porch Right'))
    J0 = float(min(j[G.seg['Porch Left']].min(), j[G.seg['Porch Right']].min()))    # the foot of the porch runs

    def wave(y, w):
        return np.exp(-((jj - y) / w) ** 2) * house

    for f in range(F):
        t = t_all[f]
        s, p, frac = where(t)
        kind = s[0] if s[0] in 'rv' else s
        k = int(s[1]) if kind in ('r', 'v') else 0
        if s == 'tag':
            kind, k = 'r', 5
        fr = np.zeros((G.N, 3))
        gold = np.zeros(G.N)                                # gold light, perceptual
        amber = np.zeros(G.N)
        white = np.zeros(G.N)
        glit = np.zeros(G.N)                                # gold glitter density
        wglit = np.zeros(G.N)                               # white glitter density
        night = s == 'v0'
        # the sunrise bed: amber twinkling on every run, warming to gold toward the peak; quieter under the stars
        lo, hi = (0.05, 0.11) if night else (0.06, 0.13)
        sidelv = 1.0 if (s in ('r3', 'lift', 'r4', 'tag')) else 0.6
        amber += (lo + hi * bed(t, 0.75)) * (house + sidelv * side)
        gold += (0.02 + 0.05 * bed(t + 4.4, 0.4)) * jj ** 2 * house * (0 if night else 1)
        k_ev = int(np.searchsorted(STARTS_T, t + 1e-6, side='right')) - 1
        recent = EVENTS[max(0, k_ev - 14):k_ev + 1] if k_ev >= 0 else []
        # ---- the refrains: news shouted from the peak, each with its own motion, bigger every time ----
        big = min(k, 4) if kind == 'r' else -1
        trail *= np.exp(-DT / (0.25 + 0.18 * max(big, 0)))
        if big >= 0 and s != 'tag':
            main = ('climb', 'hills', 'rays', 'waves', 'waves')[big]
            beat = (frac * 4) % 1
            rise = (0.075 + 0.008 * big) * (0.6 + 0.4 * np.exp(-beat / 0.25))   # the sunrise, pulsing on the beat
            gold += rise * jj ** 1.5 * house * (0.4 + 0.6 * tw(t, 0.6))
            amber += rise * (1 - jj) * house * (0.5 + 0.5 * tw(t + 5.0, 0.6))
            speed = 0.8 + 0.08 * big
            for e in recent:
                age = t - e['t']
                if age < 0 or age > 2.6 or e['s'] != s:
                    continue
                y = 1 - speed * age
                fade = np.exp(-age / 1.5)
                if e['p'] in (0, 4) and e['i'] == 0:        # "Go": the shout, a bright front with a glittering band
                    front = wave(y, 0.025 + 0.01 * big)
                    behind = smoothstep(y - 0.02, y + 0.25, jj) * smoothstep(1.02, y + 0.1, jj) * house
                    white += (0.5 + 0.1 * big) * front * fade
                    gold += (0.35 + 0.06 * big) * front * fade
                    glit += (0.3 + 0.08 * big) * behind * np.exp(-age / 0.9)
                    trail = np.maximum(trail, 0.25 * front * odd)
                elif e['p'] == 7:                           # "born": a ring of gold out from the peak, glitter behind
                    r = 0.55 * age
                    front = wave(1 - r, 0.04 + 0.01 * big)
                    inside = smoothstep(1 - r - 0.03, 1 - r + 0.08, jj) * house
                    gold += (0.55 + 0.08 * big) * front * np.exp(-age / 2.0)
                    gold += (0.08 + 0.04 * big) * inside * tw(t, 0.6) * np.exp(-age / 1.5)
                    glit += (0.2 + 0.05 * big) * inside * np.exp(-age / 1.2)
                elif main == 'climb':                       # light climbing the porch runs to the peak, then bursting
                    up = max(min(e['d'], 0.5), 0.25)
                    if age < up:
                        yy = J0 + (1 - J0) * age / up
                        core, tail = comet(jj, yy, 0.15, 1, 0.015)
                        on = porchrun
                        gold += 0.75 * core * on
                        amber += 0.45 * tail * on * (0.4 + 0.6 * tw(t, 0.8))
                        glit += 0.35 * tail * on
                    else:
                        b_ = age - up
                        rr = wave(1 - 0.9 * b_, 0.03)
                        gold += 0.55 * rr * np.exp(-b_ / 0.8)
                        white += 0.5 * np.exp(-((1 - jj) / 0.05) ** 2) * house * np.exp(-b_ / 0.15)
                        glit += 0.4 * smoothstep(1 - 0.9 * b_, 1 - 0.9 * b_ + 0.15, jj) * house * np.exp(-b_ / 0.5)
                elif main == 'hills':                       # hills hopping outward, a hill a note, bar by bar
                    at = 0.9 - 0.75 * (e['i'] + 1) / (e['n'] + 1)
                    hump = np.exp(-((jj - at) / 0.06) ** 2) * house
                    arc = np.sin(np.pi * min(age / 0.55, 1.0)) if age < 0.55 else 0.0
                    gold += (0.75 * arc + 0.2 * np.exp(-age / 0.8)) * hump * (0.4 + 0.6 * odd)
                    amber += 0.6 * arc * hump * (1 - odd)
                    glit += 0.6 * arc * hump
                    trail = np.maximum(trail, 0.3 * hump * np.exp(-age / 0.3) * odd)
                elif main == 'rays':                        # rays sweeping in from the wing ends toward the peak
                    yy = min(1.0, 1.6 * age)
                    core, tail = comet(jj, yy, 0.3, 1, 0.02)
                    a = 0.7 * np.exp(-age / 1.0)
                    gold += a * core * house
                    amber += 0.4 * a * tail * house * (0.3 + 0.7 * tw(t, 0.8))
                    glit += 0.45 * a * tail * house
                    trail = np.maximum(trail, 0.3 * core * house * (e['i'] % 2 == odd))
                else:                                       # waves of gold out from the summit
                    a = (0.5 + 0.06 * big) * fade
                    core, tail = comet(jj, y, 0.16 + 0.03 * big, -1, 0.025)
                    gold += a * core * house + 0.15 * a * tail * house * (0.3 + 0.7 * tw(t, 0.7))
                    glit += 0.5 * a * tail * house
                    white += 0.2 * a * core * house
                    trail = np.maximum(trail, 0.25 * wave(y, 0.03) * fade)
                    if big >= 4:                            # the last refrain: answered from the wing ends inward
                        core2, tail2 = comet(jj, speed * age, 0.15, 1, 0.02)
                        amber += 0.55 * a * core2 * house
                        glit += 0.25 * a * tail2 * house
            if big >= 2:                                    # handclaps: sparks on the porch runs
                i = int(np.searchsorted(claps, t + 1e-6)) - 1
                if i >= 0 and t - claps[i] < 0.3:
                    age = t - claps[i]
                    runs = m['Porch Left'] + m['Porch Right']
                    wglit += 0.35 * np.exp(-age / 0.1) * runs
                    gold += 0.3 * np.exp(-age / 0.12) * runs * odd
            gold += trail * (0.4 + 0.6 * tw(t + 1.7, 0.7))
            if big >= 4:                                    # the last refrain: rays of gold chasing out from the peak
                rays = ((jj * 14 + 2.0 * t) % 1 < 0.3) * house
                gold += (0.12 + 0.12 * np.exp(-beat / 0.2)) * rays * (0.5 + 0.5 * jj)
        if s == 'intro':                                    # the dawn coming up the slopes
            u = smoothstep(BAR[1], BAR[3], t)
            front = smoothstep(u + 0.08, u - 0.08, 1 - jj)
            gold += 0.4 * front * (0.4 + 0.6 * tw(t, 0.7)) * house
            glit += 0.2 * front * house
            amber += 0.15 * (1 - jj) * u * house
        # ---- the verses ----
        if s == 'v0':                                       # the shepherds' watching, under the stars
            seen = max([e['k'] for e in recent if e['s'] == 'v0'] + [-1])
            lit = star_on * (star_slot <= seen)
            white += 0.5 * stars(t, 0.65) * lit + 0.2 * lit
            gold += 0.15 * stars(t + 9.0, 0.5) * lit
            for e in recent:
                if e['s'] != 'v0':
                    continue
                age = t - e['t']
                if age < 0.6:
                    white += 0.8 * np.exp(-age / 0.18) * star_on * (star_slot == e['k'])
                    wglit += 0.2 * np.exp(-age / 0.2) * star_on * (star_slot == e['k'])
                if e['p'] == 7 and e['i'] == 1 and age < 1.6:  # "way": a shooting star up to the peak
                    y = min(1.0, age / 0.9)
                    core, tail = comet(jj, y, 0.25, 1, 0.015)
                    white += (0.9 * core + 0.4 * tail) * house * np.exp(-max(age - 0.9, 0) / 0.3)
                    glit += 0.4 * tail * house
            for fx_ in fire_x:
                heat = flame(1 - fx_, t, seed, 1.0) * (fx_ > 0)
                amber += 0.8 * heat + 0.15 * fx_ * (0.5 + 0.5 * tw(t, 0.9))
                gold += 0.45 * heat ** 2
        elif s == 'v1':                                     # the heavenly light pouring down from the summit
            u = smoothstep(BAR[27], BAR[35], t)
            width = 0.3 + 0.9 * u
            glory = np.exp(-((1 - jj) / width) ** 2) * house
            white += 0.3 * glory * np.exp(-((1 - jj) / 0.12) ** 2)
            gold += 0.26 * glory * (0.3 + 0.7 * tw(t, 0.7))
            amber += 0.08 * glory * (1 - odd)
            wglit += 0.2 * glory
            glit += 0.15 * glory
            for e in recent:
                if e['s'] != 'v1':
                    continue
                age = t - e['t']
                if age > 1.5:
                    continue
                ray = wave(1 - 0.6 * age, 0.03) * np.exp(-age / 0.7)       # a ray of light leaving the summit
                white += 0.45 * ray
                gold += 0.35 * ray
                glit += 0.3 * smoothstep(1 - 0.6 * age, 1 - 0.6 * age + 0.1, jj) * np.exp(-age / 0.5) * house
                if e['p'] == 7 and e['i'] == 1:              # "way": the light bursts out to the wing ends
                    y = 1 - 1.0 * age
                    white += 0.8 * wave(y, 0.05) * np.exp(-age / 1.0)
                    wglit += 0.5 * smoothstep(y - 0.05, y + 0.05, jj) * np.exp(-age / 0.8) * house
        elif s == 'v2':                                     # the lowly manger, and the dawn rising slowly
            u = smoothstep(BAR[43], BAR[51], t)
            dawn = smoothstep(0.35 + 0.45 * u, 0.0, jj) * house
            amber += 0.25 * dawn * (0.3 + 0.7 * tw(t, 0.6))
            halo = np.exp(-((1 - jj) / (0.25 + 0.35 * u)) ** 2) * house       # the manger's glow down the slopes
            gold += 0.15 * halo * (0.3 + 0.7 * tw(t + 6.0, 0.6))
            fr += light(EMBER, 0.2 * dawn)
            gathered = max([e['k'] for e in recent if e['s'] == 'v2'] + [0])
            crib = np.clip(1 - (1 - jj) / (0.05 + 0.002 * gathered), 0, 1) * house
            heat = flame(1 - crib, t, seed + 7, 1.0) * (crib > 0)
            gold += (0.45 + 0.01 * gathered) * heat + 0.12 * crib * (0.3 + 0.7 * tw(t, 0.9))
            glit += 0.25 * crib
            for e in recent:
                if e['s'] != 'v2':
                    continue
                age = t - e['t']
                if age > 2.5:
                    continue
                y = min(1.0, 0.45 * age + 0.05 * (e['i'] % 2))       # a glimmer drifting in to the manger
                core, tail = comet(jj, y, 0.12, 1, 0.02)
                gold += 0.5 * core * house * smoothstep(1.0, 0.9, y)
                glit += 0.25 * tail * house * smoothstep(1.0, 0.9, y)
        elif s == 'lift':                                   # six steps up the slopes
            q = min(int(frac * 6), 5)
            age = (frac * 6 - q) * (BAR[60] - BAR[59]) / 6
            top = (q + 1) / 6
            stair = smoothstep(top - 1 / 6 - 0.02, top - 1 / 6 + 0.02, jj) * smoothstep(top + 0.02, top - 0.02, jj)
            gold += 0.8 * stair * np.exp(-age / 0.3) * house + 0.12 * (jj <= top) * house * (0.3 + 0.7 * tw(t, 0.8))
            glit += 0.4 * stair * house
            amber += 0.3 * side
        if s == 'tag':                                      # the sun rising at the peak, rays down the slopes
            u = smoothstep(BAR[68], BAR[69] + 1.0, t)
            disc = smoothstep(0.55 * u + 0.05, 0.0, 1 - jj) * house
            rays = ((jj * 12 + 1.2 * t) % 1 < 0.35) * house
            gold += 0.5 * disc * (0.4 + 0.6 * tw(t, 0.8)) + 0.2 * u * rays * (0.4 + 0.6 * jj)
            white += 0.3 * disc * np.exp(-((1 - jj) / 0.1) ** 2)
            amber += 0.12 * u * (1 - jj) * house * (0.4 + 0.6 * tw(t + 2.0, 0.6))
            glit += 0.3 * disc + 0.1 * house
            for e in recent:
                age = t - e['t']
                if e['s'] == 'tag' and 0 <= age < 2.5:      # each note a ring out from the sun
                    gold += 0.5 * wave(1 - 0.5 * age, 0.04) * np.exp(-age / 1.2)
        if s in ('r3', 'lift', 'r4', 'tag'):                # Side joins: the sunrise down the flank, glittering
            gold += 0.15 * side * (0.4 + 0.6 * tw(t + 3.1, 0.7)) * (1 - 0.5 * sidej)
            glit += 0.15 * side
        for sh in shells:
            shell, rg, emb = sh(d, t)
            if shell.any() or rg.any() or emb.any():
                white += 1.0 * shell
                gold += 0.6 * shell + 1.6 * rg
                wglit += 0.6 * rg
                glit += 1.4 * emb
        fr += light(GOLD, np.clip(gold, 0, 1.2)) + light(AMBER, np.clip(amber, 0, 1)) + light(WHITE, np.clip(white, 0, 1))
        g = 0.85 * gl(t, np.clip(glit, 0, 0.5))
        pick = gl.pick(t, 2)
        fr += np.where(pick[:, None] == 0, light(SUN, g), light(GOLD, g))
        fr += light(WHITE, 0.75 * fine(t, np.clip(wglit, 0, 0.4)))
        if t > END:
            fr *= 1 - smoothstep(END, D, t)
        out[f] = fr
    return porch_light(np.clip(out, 0, 1), G)


def clap(rng, SR):
    """A handclap: three quick bursts of band-passed noise and a short tail."""
    n = int(0.18 * SR)
    noise = rng.standard_normal(n)
    sp = np.fft.rfft(noise)
    fq = np.fft.rfftfreq(n, 1 / SR)
    sp *= np.exp(-((fq - 1500) / 900) ** 2) + 0.3 * np.exp(-((fq - 3200) / 1200) ** 2)
    x = np.fft.irfft(sp, n)
    tt = np.arange(n) / SR
    env = np.zeros(n)
    for k, at in enumerate((0.0, 0.009, 0.019)):
        env += np.where(tt >= at, np.exp(-(tt - at) / 0.004), 0) * (0.8 + 0.1 * k)
    env += np.where(tt >= 0.028, np.exp(-(tt - 0.028) / 0.045), 0) * 0.9
    sig = x * env
    sig /= np.max(np.abs(sig)) + 1e-9
    return np.vstack([sig, sig])


def score(M, G):
    """A gospel band. The organ holds every chord (its pedal on the roots in the refrains), the piano comps on the
    offbeats, the bass walks on plucked basses with the cellos, handclaps on two and four (a little scattered, like a
    congregation, from the second refrain), a light kit (brushed snare on the backbeat, bass drum on one, a ride of
    tambourine in the last refrain). The first refrain is the tune on trumpets over violins; then the verses take a solo
    each: clarinet for the shepherds, trumpet for the heavenly light, flute for the manger. The later refrains add our
    harmony on horns and violas, then trombones, then the full brass with cymbals; the tag slows on a held chord with a
    timpani roll and a crash. Short notes use the recorded staccato; held notes the sustained samples, for their length."""
    from pixelhome.audio import SR
    H = House(G)
    o = Orchestra(M, level=1.65, produced=True)
    man, ped = organ(M, level=1.25 / 3.5, produced=True)
    piano = M.sampler('Keys/Upright Nr1/*_mf_*.wav')
    o.bus('piano', 0.34, 'keys')
    o.bus('claps', 0.32, 'kit')
    o.bus('kit', 0.34, 'kit')
    snare = M.hits('Percussion/Snare2-taps_v[34]*.wav')
    kick = M.hits('Percussion/BDrumNewhit_v[23]*.wav')
    tamb = M.hits('Percussion/Tamb1-Hit_v1*.wav')
    rng = np.random.default_rng(28)
    claps_s = [clap(rng, SR) for _ in range(6)]
    porch = H.pan_run('Porch Front')
    left, right = H.pan_run('Left'), H.pan_run('Right')

    def blow(section, m, t, dd, v, pan, gain, short=0.45):
        if dd < short:
            o.play(section, m, t, 0.1, v, pan, gain)
        else:
            o.play(section, m, t, dd * 0.95, v, pan, gain)

    def sec(t):
        return where(t + 1e-4)[0]

    for t, dd, m, v, h, _ in MEL:
        s = sec(t)
        if s == 'intro':
            M.add('organ', man.play(m, v, dd * 0.95), t, 0.9, porch)
        elif s == 'v0':
            blow('clarinets', m, t, dd, v + 8, -0.2, 0.75)
        elif s == 'v1':
            blow('trumpets', m, t, dd, v + 2, porch, 0.55)
        elif s == 'v2':
            blow('flutes', m, t, dd, v + 14, -0.3, 1.0)
            M.add('piano', piano.play(m, v - 10, dur=max(dd, 0.3), release=0.3), t, 0.45, 0.2)
        else:
            full = s in ('r3', 'r4', 'tag')
            blow('trumpets', m, t, dd, v + (6 if full else 0), porch, 0.55)
            o.play('violins', m, t, max(dd * 0.97, 0.26), v - 6, 0.25, 0.3 if s == 'r0' else 0.35)
            if s in ('r2', 'r3', 'r4', 'tag'):
                blow('trombones', m - 12, t, dd, v - 8, 0.1, 0.32)
            if full:
                blow('clarinets', m, t, dd, v - 6, -0.2, 0.3)
    for t, dd, m, v, h, _ in HAR:
        s = sec(t)
        blow('horns', m, t, dd, v - 2, -0.3, 0.45 if s in ('r1', 'r2') else 0.5)
        o.play('violas', m, t, max(dd * 0.97, 0.26), v - 12, -0.15, 0.3)
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        if s == 'intro':
            continue
        o.play('basses', m, t, 0.1, v - 2, 0.05, 0.55)
        o.play('cellos', m + 12 if m < 43 else m, t, 0.1, v - 14, -0.15, 0.3)
        if s in ('r3', 'r4', 'tag', 'lift'):
            o.play('tuba', m, t, 0.1, v - 12, 0.0, 0.3)
    # the piano's comping, and the organ holding each chord until the next
    chords = {}
    for t, dd, m, v, h, _ in CHD:
        chords.setdefault(round(t, 3), []).append((m, v, dd))
    times = sorted(chords)
    held = None
    for i, t in enumerate(times):
        notes = chords[t]
        s = sec(t)
        for m, v, dd in notes:
            M.add('piano', piano.play(m, v - 6, dur=min(dd, 0.22), release=0.12), t, 0.55, 0.15)
        key = tuple(sorted(n[0] for n in notes))
        if key != held:
            nxt = next((u for u in times[i + 1:] if tuple(sorted(n[0] for n in chords[u])) != key), END)
            lvl = 0.55 if s in ('v2', 'v0') else 0.75
            for m, v, dd in notes:
                M.add('organ', man.play(m, 82, max(nxt - t, 0.2)), t, lvl, -0.1)
            held = key
    for t, dd, m, v, h, _ in BASS:
        s = sec(t)
        if s in ('r1', 'r2', 'r3', 'r4', 'tag') and dd >= 0.2:
            M.add('pedal', ped.play(m, 80, dd), t, 0.6, 0.0)
    # handclaps on two and four, a little loose, like a congregation
    for i, t in enumerate(CLAPS):
        for c in range(3):
            jit = (hash01(i, c, 5) - 0.5) * 0.024
            M.add('claps', claps_s[(i * 3 + c) % 6], t + jit, 0.2, (c - 1) * 0.4)
    # the kit: brushed snare on the backbeat, bass drum on one, tambourine in the last refrain
    for t, q in beats({'r2', 'v2', 'r3', 'lift', 'r4', 'tag'}):
        s = sec(t)
        if q in (1, 3) and s != 'v2':
            M.add('kit', snare.play(92), t, 0.75, 0.1)
        if q == 0:
            M.add('kit', kick.play(96 if s != 'v2' else 70), t, 0.6, 0.0)
        if s in ('r4', 'tag'):
            M.add('kit', tamb.play(70 if q % 2 == 0 else 90), t, 0.35, 0.35)
            M.add('kit', tamb.play(60), t + (BAR.get(bar_of(t) + 1, END) - BAR[bar_of(t)]) / 8, 0.25, 0.35)
    # the shouts: a cymbal on every "Go" of the last two refrains, a swell into the last, the end
    for e in EVENTS:
        if e['s'] in ('r3', 'r4') and e['p'] in (0, 4) and e['i'] == 0:
            o.hit('crash', e['t'], 100, gain=0.3)
            o.hit('timpani', e['t'], 108, pitch=0, gain=0.3)
    o.hit('cymbal swell', BAR[59] - 0.4, 100, gain=0.3)
    o.hit('timpani roll', BAR[69], 100, pitch=2, gain=0.35)
    o.hit('crash', BAR[69], 104, gain=0.35)
