"""The glitter balls: three more pieces of the roofline, wrapped round spheres.

Every ball plays its own stretch of the house, frame by frame: the left ball Left and Porch Left, the middle one Porch
Front, the right one Porch Right and Right. A cup shows the colour of one pixel of that stretch, in the same frame. The
balls have no notes, colours or timing of their own, and a sequence says nothing about them: `part()` makes them from the
rendered frames.

The house says when, what colour and which way; the sphere says what shape. `LOOKS` are ways to wrap a stretch round a ball:

    orbit    round the equator: a chase along the eaves circles the ball
    spiral   round it with a twist: stripes and bulbs become a barber's pole
    climb    bottom pole to top: a chase climbs in rings
    bloom    the porch end at the seam, the far end at both poles: what spreads out from the porch opens the ball

The look changes only where the house itself changes (`scenes()`), on its hit or blended over a second if there is none, to one
that suits how the house is moving there (`flow()`). Where the house holds a pattern still, each of its hits turns the ball a
notch (`turns()`). While a run of the house is filling or emptying, the ball fills from the bottom with it (`filled()`). When
the stretch gets brighter or steps to a new pattern (`drive()`) the ball swells from the inside out: the middle and the seam
on that frame, the poles a moment later. Between hits it settles.

A ball whose stretch is dark while the rest of the house plays takes the whole front of the house instead. A whole ball stays
at half PWM or less (`BODY`). Only a single bright pixel among dim ones, a sparkle on the house, goes to 90% (`SPARK`). A ball
is never flashed more than about three times a second (`oratorio.steady()`).

Pixels are in the ball's wiring order: az round from the street, two inside.
"""
import numpy as np

from .fx import DT, smoothstep
from .oratorio import steady

BODY, SPARK = 0.5, 0.9                    # PWM at level 1
LOOKS = ('orbit', 'spiral', 'climb', 'bloom')
SUITS = dict(out=('bloom', 'orbit', 'spiral'), along=('orbit', 'spiral', 'climb'), still=('spiral', 'climb', 'orbit', 'bloom'))
RIPPLE = 0.075                            # seconds for a hit to open from the seam to the poles
REST = 0.38                               # how much of a ball's light stays between the house's hits


def _around(v, n, how, mode='edge'):
    """how (np.max, np.median, np.mean) of the n values round each one, along the last axis."""
    wide = np.pad(v, [(0, 0)] * (v.ndim - 1) + [(n // 2, n // 2)], mode=mode)
    return how(np.lib.stride_tricks.sliding_window_view(wide, n, axis=-1), axis=-1)


def stretches(home):
    """The roofline each ball plays: [nodes, left to right as the street sees them], in the order of the balls."""
    left_to_right = lambda names: np.concatenate([home.seg[n][np.argsort(home.pos[home.seg[n], 0], kind='stable')] for n in names])
    return [left_to_right(names) for names in (('Left', 'Porch Left'), ('Porch Front',), ('Porch Right', 'Right'))]


def spots(G, n, look, side, turn=None):
    """Which of a stretch's n pixels, left to right, each cup shows in a look. `side` is where the porch is from here:
    1 to the right (the left ball), -1 to the left (the right ball), 0 for the porch itself, which opens from its middle.
    `turn` (F,) turns the ball under an orbit or a spiral, in whole turns: then the answer is (F, G.N)."""
    y = np.where(G.inside, 0, G.dir[:, 1])
    round_ = (np.where(G.inside, 0, G.az) / (2 * np.pi) + 0.5) % 1               # 0.5 faces the street, left to right
    weave = (np.arange(G.N) * 0.618) % 1 - 0.5                                   # cups in a ring look at neighbouring pixels
    up = np.clip(0.5 + 0.5 * y + 0.10 * weave, 0, 1)
    if look == 'orbit':
        u = round_
    elif look == 'spiral':
        u = (round_ + 0.45 * y) % 1
    elif look == 'climb':
        u = up
    else:
        far = np.clip(np.abs(y) + 0.10 * weave, 0, 1)                            # 0 at the seam, 1 at a pole
        u = {1: 1 - far, -1: far, 0: 0.5 + 0.5 * far * np.where(weave < 0, -1, 1)}[side]
    if turn is not None and look in ('orbit', 'spiral'):
        u = (u - turn[:, None]) % 1
    return np.clip(np.round(u * (n - 1)), 0, n - 1).astype(int)


def _decay(x, tau):
    """Each jump in x rings on for about tau seconds."""
    k, v, out = np.exp(-DT / tau), 0.0, np.empty(len(x))
    for f, a in enumerate(x):
        v = max(a, v * k)
        out[f] = v
    return out


def drive(near):
    """How hard a stretch of the house is hitting, 0..1 a frame: near (F, n, 3) -> (F,). It jumps on the frame the stretch
    gets brighter or its pattern steps, and falls away after. Steady light and steady shimmer are 0."""
    y = np.sqrt(near.max(2))
    lum = y.mean(1)
    up = np.zeros(len(y))
    up[1:] = np.maximum(np.diff(lum), 0)
    up[2:] = np.maximum(up[2:], np.maximum(lum[2:] - lum[:-2], 0))
    moved = np.zeros(len(y))
    moved[1:] = np.abs(np.diff(np.sqrt(near), axis=0)).max(2).mean(1)            # a step to a new pattern at the same level
    out = np.zeros(len(y))
    for v, least in ((up, 0.03), (moved, 0.06)):
        over = np.maximum(v - 1.5 * _around(v, 41, np.median), 0)     # above the shimmer round it
        over[over < _around(over, 7, np.max)] = 0                               # the peak, once
        big = max(np.percentile(over[over > least], 80), 2.5 * least) if (over > least).any() else 1.0
        out = np.maximum(out, np.where(over > least, np.clip(over / big, 0, 1) ** 0.6, 0))
    return _decay(out, 0.22)


def scenes(front, least=5.0):
    """The frames where the house changes to something else, [0, ...], at least `least` seconds apart: the biggest changes in its
    colours along the front from the second before to the second after."""
    F, n = len(front), 24
    coarse = np.stack([np.sqrt(c.mean(1)) for c in np.array_split(front, n, axis=1)], 1).reshape(F, -1)
    if F < 3 / DT:
        return [0]
    run = np.cumsum(np.concatenate([np.zeros((1, coarse.shape[1])), coarse]), axis=0)
    w, f = int(1 / DT), np.arange(F)
    mean = lambda a, b: (run[b] - run[a]) / np.maximum(b - a, 1)[:, None]
    change = np.abs(mean(f, np.minimum(f + w, F)) - mean(np.maximum(f - w, 0), f)).mean(1)
    change[:w] = change[F - w:] = 0
    got = [0]
    for f in np.argsort(-change, kind='stable'):
        if change[f] < 0.05:
            break
        if all(abs(f - g) >= least / DT for g in got):
            got.append(int(f))
    return sorted(got)


def turns(hit, way):
    """How far a ball has turned, (F,), in whole turns: up to an eighth for each hit of the house, starting on its frame."""
    jump = np.maximum(np.diff(hit, prepend=0), 0)
    jump[jump < 0.15] = 0
    ease = np.diff(smoothstep(-1, 8, np.arange(-1, 10)), prepend=0)
    return way * np.cumsum(np.convolve(jump, ease)[:len(hit)]) / 8


def flow(near, side):
    """How a stretch moves: 'out' from the porch, 'along' the eaves some other way, or 'still'."""
    b = np.sqrt(near.max(2))
    b = b - b.mean(1, keepdims=True)
    lag = 3
    if len(b) < 20:
        return 'still'
    match = {}
    halves = [b] if side else [b[:, b.shape[1] // 2:]]                           # the porch's right half; the left mirrors it
    for h in halves:
        for k in range(-9, 10):
            p, q = (h[:-lag, :h.shape[1] - k], h[lag:, k:]) if k >= 0 else (h[:-lag, -k:], h[lag:, :k])
            match[k] = float((p * q).mean())
    best = max(match, key=match.get)
    if best == 0 or match[best] < 1.05 * match[0]:
        return 'still'
    outward = best > 0 if side == 0 else best * side < 0
    return 'out' if outward else 'along'


def filled(near):
    """(how much of a stretch is lit 0..1, how much to believe it): believed while one run of light grows or shrinks along it."""
    lit = _around(near.max(2), 9, np.max) > 0.03
    edges = np.abs(np.diff(lit.astype(int), axis=1)).sum(1)
    much = lit.mean(1)
    one = ((edges <= 2) & (much > 0.02) & (much < 0.98)).astype(float)
    return much, np.clip(1.5 * _around(_around(one, 21, np.median), 9, np.mean) - 0.25, 0, 1)


def _cups(near, at):
    """near (F, n, 3) seen through the cups -> (F, G.N, 3): the house's own colours, a whole ball at BODY and sparkles at SPARK."""
    b = near.max(2)
    round_it = _around(b, 9, np.mean)
    lone = smoothstep(2.5, 5.0, b / np.maximum(round_it, 0.02)) * smoothstep(0.25, 0.6, b)
    if at.ndim == 2:
        f = np.arange(len(near))[:, None]
        return near[f, at] * (BODY + (SPARK - BODY) * lone[f, at])[..., None], lone[f, at]
    return near[:, at] * (BODY + (SPARK - BODY) * lone[:, at])[..., None], lone[:, at]


def _wrap(G, near, cuts, looks, side, turn=None, hit=None):
    """A stretch round a ball, each scene in its look -> (light (F, G.N, 3), sparkles (F, G.N)). A scene that starts on a hit
    of the house cuts to its look; one that comes in gently blends over a second."""
    F, w = len(near), int(0.5 / DT)
    x, lone = np.zeros((F, G.N, 3)), np.zeros((F, G.N))
    for k, (a, b, look) in enumerate(zip(cuts, cuts[1:], looks)):
        soft = lambda f: hit is None or hit[max(f - 1, 0):f + 2].max() < 0.3
        lo, hi = (w if k and soft(a) else 0), (w if k + 2 < len(cuts) and soft(b) else 0)
        a0, b0 = max(a - lo, 0), min(b + hi, F)
        f = np.arange(a0, b0)
        much = np.ones(len(f))
        if lo:
            much = much * np.clip((f - a + lo) / (2 * lo), 0, 1)
        if hi:
            much = much * np.clip((b + hi - f) / (2 * hi), 0, 1)
        y, ly = _cups(near[a0:b0], spots(G, near.shape[1], look, side, None if turn is None else turn[a0:b0]))
        x[a0:b0] += y * much[:, None, None]
        lone[a0:b0] += ly * much[:, None]
    return x, lone


def _fill(G, x, lone, near):
    """While the house is filling up, the ball fills from the bottom: cups up to the level take the lit pixels, in order."""
    much, sure = filled(near)
    if not sure.any():
        return x, lone
    height = np.where(G.inside, 0.5, 0.5 + 0.5 * G.dir[:, 1])
    order = np.argsort(np.argsort(height + 1e-3 * np.cos(G.az), kind='stable')) / (G.N - 1.0)      # cups, bottom to top
    lit = near.max(2) > 0.03
    count = lit.sum(1)
    x, lone = x.copy(), lone.copy()
    for f in np.where(sure > 0)[0]:
        if not count[f]:
            continue
        on = np.where(lit[f])[0]
        level = smoothstep(much[f] + 0.04, much[f] - 0.04, order)
        at = on[np.round(((order * 7.0) % 1) * (len(on) - 1)).astype(int)]
        x[f] += (near[f, at] * BODY * level[:, None] - x[f]) * sure[f]
        lone[f] *= 1 - sure[f]
    return x, lone


def _level(x, near):
    """The ball as bright as its stretch, frame by frame. 84 cups see only some of the pixels, so a pattern that turns under
    them could flash on its own; this way only the house can."""
    mean = lambda v: np.sqrt(v.max(2)).mean(1)
    want, got = mean(near) * np.sqrt(BODY), mean(x)
    return x * (np.clip(want / np.maximum(got, 1e-3), 0.4, 2.5) ** 2)[:, None, None]


def _open(G, hit):
    """A hit through the ball, (F,) -> (F, G.N): the inside and the seam on its frame, the poles RIPPLE later."""
    pole = np.where(G.inside, 0, np.abs(G.dir[:, 1]))
    late = pole * RIPPLE / DT
    f = np.arange(len(hit))[:, None] - late
    return np.interp(f, np.arange(len(hit)), hit, left=0.0) if len(hit) > 1 else np.zeros((len(hit), G.N))


def part(home, frames, kind='show', day=False):
    """The balls for a sequence's rendered frames of the house -> PWM (F, home.ball_pixels, 3)."""
    G, own = home.ball, stretches(home)
    frames = np.clip(np.asarray(frames, float), 0, 1)
    F, show = len(frames), kind == 'show'
    whole = np.concatenate(own)
    front = frames[:, whole]
    cuts = [0, F]                                                    # a loop keeps one look, so its end runs into its start
    if show:
        beat = drive(front)
        for f in scenes(front)[1:]:                                  # on the house's own hit, if there is one near
            a = max(f - 20, 1)
            jump = np.diff(beat[a - 1:f + 21])
            f = a + int(jump.argmax()) if jump.max() > 0.3 else f
            if min(abs(f - c) for c in cuts) >= 2 / DT:
                cuts = sorted(cuts + [f])
    out = []
    for nodes, side in zip(own, (1, 0, -1)):
        near = frames[:, nodes]
        looks, still = [], np.zeros(F, bool)
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            moves = flow(near[a:b], side)
            suits = SUITS[moves]
            still[a:b] = moves == 'still'
            looks.append(next(q for q in suits[k % len(suits):] + suits if not looks or q != looks[-1]))
        if not show:
            looks = ['orbit']
        hit = drive(near) if show else None
        turn = turns(np.where(still, hit, 0), -1 if side < 0 else 1) if show else None
        x, lone = _wrap(G, near, cuts, looks, side, turn, hit)
        if day:                                                      # by day only single bright pixels show
            out.append(x)
            continue
        if show:
            x, lone = _fill(G, x, lone, near)
        lit = np.sqrt(near.max(2)).mean(1)
        mode = 'edge' if show else 'wrap'                            # a loop's end runs into its start
        gone = _around(lit, 61, np.max, mode) < 0.06                 # dark a while: play the whole front with the others
        gone = np.clip(_around(gone.astype(float), 21, np.mean, mode), 0, 1)
        if gone.any():
            y, ly = _wrap(G, front, cuts, looks, 0, turn, hit)
            x, lone = x + (y - x) * gone[:, None, None], lone + (ly - lone) * gone[:, None]
        if show:
            x = _level(x, near + (front[:, np.linspace(0, len(whole) - 1, len(nodes)).astype(int)] - near) * gone[:, None, None])
            if gone.any():
                hit = np.maximum(hit * (1 - gone), beat * gone)
            gain = REST + (1 - REST) * _open(G, hit)
            top = np.percentile((x.max(2) * gain).mean(1), 99)
            lift = np.clip(0.7 * BODY / max(top, 1e-3), 1.0, 3.0)    # a sparse or dim piece still fills the ball
            x = x * (lift * gain + (1 - lift * gain) * lone)[..., None]
            peak = x.max(2, keepdims=True)
            roof = BODY + (SPARK - BODY) * lone[..., None]
            x = x * np.minimum(1, roof / np.maximum(peak, 1e-6))
            x = np.minimum(steady(x, 3.0, 0.04), np.maximum(x, BODY))
        out.append(x)
    return np.clip(np.stack(out, 1), 0, 1).reshape(F, -1, 3)


def sheet(home, pixels, path, gain=1):
    """A picture of the balls through a piece: time down at 10 rows/s, a column a ball, its cups from bottom to top."""
    from PIL import Image
    G = home.ball
    order = np.lexsort((G.az, G.dir[:, 1]))
    x = pixels.reshape(len(pixels), -1, G.N, 3)[::4][:, :, order]
    img = np.concatenate([np.pad(x[:, i], ((0, 0), (0, 3), (0, 0))) for i in range(x.shape[1])], 1)
    img = (np.clip(img * gain, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 2), Image.NEAREST).save(path)
