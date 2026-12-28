"""Afterglow: after midnight, fireworks keep going across town. A violet sky drifts along the roof with gold sparks swelling
and fading all over it, and every few seconds, somewhere, a soft ring of colour opens, spreads and is gone. Slow, all night."""
import numpy as np
from pixelhome.carols import House
from pixelhome.fx import DT, hexc, looped, nframes, perc, smoothstep
from pixelhome.oratorio import cycle, over
from pixelhome.sparkle import Twinkle

CODE = 'NY08'
TITLE = 'Afterglow'
KIND = 'ambient'
DESCRIPTION = 'Fireworks far across town: soft rings of colour open slowly over a violet sky full of gold sparks, all night.'


# D flat, slow: a chord every 15 seconds under the whole loop, with a few far bells
CHORDS = [(37, 53, 56, 60, 63), (42, 54, 58, 61, 65), (34, 53, 58, 61, 65), (44, 56, 60, 63, 66), (37, 56, 60, 65, 68),
          (39, 54, 58, 63, 66), (42, 54, 58, 61, 68), (32, 56, 60, 63, 65), (34, 53, 58, 61, 65), (42, 54, 58, 63, 65)]


def score(M, G):
    """Warm strings and a pad breathing under the bursts, a harp note or a distant bell now and then. No beat."""
    from pixelhome.ring import Orchestra
    o = Orchestra(M, level=1.0, produced=True)
    pad = M.synth('Pads/MKS-70 Warm Pad')
    o.bus('pad', 0.20, 'keys')
    o.bus('bell', 0.10, 'bells')
    tb = M.sampler('Percussion/TB_hit*.wav', tune=-12)
    rng = np.random.default_rng(4)
    step, notes = LOOP / len(CHORDS), []
    for i, ch in enumerate(CHORDS):
        t = i * step
        o.play('cellos', ch[0] + 12, t, step + 1.0, 60, gain=0.7)
        for m in ch[1:]:
            notes.append((t, m, 62, step + 0.5))
            o.play('violas' if m < 60 else 'violins', m, t, step + 0.8, 52, gain=0.45)
        for b in range(4):
            o.play('harp', ch[1 + (3 * b + i) % 4] + 12, t + 1.5 + 3.4 * b + rng.uniform(0, 0.8), 2.0, 58, gain=0.7)
        if i % 2:
            M.add('bell', tb.play(ch[2], 58), t + 7 + rng.uniform(0, 2), 0.6, float(rng.uniform(-0.6, 0.6)))
    M.add('pad', pad.render(notes, M.seconds + 6), 0.0)


SKY = [hexc('#3a10ff'), hexc('#1040ff'), hexc('#8010ff'), hexc('#0080ff')]
TINTS = [hexc(c) for c in ('#ff8a10', '#ff2060', '#00c8ff', '#10ff70', '#ff30d0', '#ffc040')]
GOLD = hexc('#ff9a20')
FLOOR = 0.20
LOOP = 150.0


def render(G, seed=28):
    """A violet sky drifting, gold sparks swelling slowly all over it, and every few seconds a soft ring opening somewhere."""
    rng = np.random.default_rng(seed)
    S = House(G)
    tw = Twinkle(G.N, seed, rate=0.28)
    at = rng.permutation(np.linspace(0.18, 0.97, 60)) * S.L

    def draw(D):
        out = np.zeros((nframes(D), G.N, 3), np.float32)
        bursts, t, k = [], 1.0, 0
        while t < D:
            bursts.append((t, at[k % 60], TINTS[k % 6], rng.uniform(0.8, 1.0)))
            t += rng.uniform(3.0, 5.5)
            k += 1
        for f in range(len(out)):
            t = f * DT
            level = 0.27 + 0.05 * np.sin(S.d / 130 - 0.35 * t) + 0.03 * np.sin(S.d / 61 + 0.22 * t)
            fr = cycle(SKY, S.d / 640 + 0.03 * t, 1.0) * perc(level)[:, None]
            fr = over(fr, GOLD, tw(t, 0.30), 0.44)
            for tb, p, tint, size in bursts:
                a = t - tb
                if 0 <= a < 9:
                    r = 300 * size * (1 - np.exp(-a / 3.0))
                    e = smoothstep(0, 1.2, a) * (1 - smoothstep(4.0, 9.0, a))
                    q = np.abs(S.d - p)
                    fr = over(fr, tint, e * np.exp(-((q - r) / (22 + 5 * a)) ** 2), 0.46)
                    fr = over(fr, tint, 0.45 * e * (q < r) * np.exp(-(r - q) / 90), 0.36)
            out[f] = fr
        return out
    return looped(draw, LOOP, floor=(FLOOR, SKY[0]))
