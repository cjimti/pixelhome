"""The glitter balls: three more pieces of the roofline.

Every ball plays its own stretch of the house, frame by frame: the left ball Left and Porch Left, the middle one Porch
Front, the right one Porch Right and Right. A cup shows the colour of one pixel of that stretch, laid out as the street
sees it, left to right, so a chase that runs along the eaves runs across the balls, and a colour that comes up on the
house comes up on the ball in the same frame. The balls have no notes, colours or timing of their own, and a sequence
says nothing about them: `part()` makes them from the rendered frames.

What the balls add is weight. A hundred feet of roofline can step from one pattern to the next at the same brightness;
a ball swells on that step (`drive()`) and settles between, so the beat the house shows is the beat the balls hit.
When a ball's own stretch is dark while the rest of the house plays, it takes the whole front of the house instead.

A whole ball stays at half PWM or less (`BODY`). Only a single bright pixel among dim ones, a sparkle on the house, goes
to 90% (`SPARK`). A ball is never flashed more than about three times a second (`oratorio.steady()`).

Pixels are in the ball's wiring order: az round from the street, two inside.
"""
import numpy as np

from .fx import DT, smoothstep
from .oratorio import steady

BODY, SPARK = 0.5, 0.9                    # PWM at level 1
REST = 0.38                               # how much of a ball's light stays between the house's hits


def _around(v, n, how, mode='edge'):
    """how (np.max, np.median, np.mean) of the n values round each one, along the last axis."""
    wide = np.pad(v, [(0, 0)] * (v.ndim - 1) + [(n // 2, n // 2)], mode=mode)
    return how(np.lib.stride_tricks.sliding_window_view(wide, n, axis=-1), axis=-1)


def stretches(home):
    """The roofline each ball plays: [nodes, left to right as the street sees them], in the order of the balls."""
    left_to_right = lambda names: np.concatenate([home.seg[n][np.argsort(home.pos[home.seg[n], 0], kind='stable')] for n in names])
    return [left_to_right(names) for names in (('Left', 'Porch Left'), ('Porch Front',), ('Porch Right', 'Right'))]


def spots(G, n):
    """Which of a stretch's n pixels each cup shows: across the ball is along the stretch. The back mirrors the front,
    and each row of cups looks between the pixels of the row before, so 84 cups see all of it."""
    u = np.where(G.inside, 0.5, 0.5 + 0.5 * np.sin(G.az))
    step = 2.0 / G.rows[0]
    row = np.where(G.inside, 0, G.row + len(G.rows) * G.half)
    u = u + step * ((row * 0.382) % 1 - 0.5)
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


def _cups(near, at):
    """near (F, n, 3) seen through the cups -> (F, G.N, 3): the house's own colours, a whole ball at BODY and sparkles at SPARK."""
    b = near.max(2)
    round_it = _around(b, 9, np.mean)
    lone = smoothstep(2.5, 5.0, b / np.maximum(round_it, 0.02)) * smoothstep(0.25, 0.6, b)
    return near[:, at] * (BODY + (SPARK - BODY) * lone[:, at])[..., None], lone[:, at]


def part(home, frames, kind='show', day=False):
    """The balls for a sequence's rendered frames of the house -> PWM (F, home.ball_pixels, 3)."""
    G, own = home.ball, stretches(home)
    frames = np.clip(np.asarray(frames, float), 0, 1)
    F, show = len(frames), kind == 'show'
    whole = np.concatenate(own)
    out = []
    for nodes in own:
        near = frames[:, nodes]
        x, lone = _cups(near, spots(G, len(nodes)))
        if day:                                  # by day only single bright pixels show
            out.append(x)
            continue
        lit = np.sqrt(near.max(2)).mean(1)
        mode = 'edge' if show else 'wrap'                         # a loop's end runs into its start
        gone = _around(lit, 61, np.max, mode) < 0.06           # dark a while: play the whole front with the others
        gone = np.clip(_around(gone.astype(float), 21, np.mean, mode), 0, 1)
        if gone.any():
            y, ly = _cups(frames[:, whole], spots(G, len(whole)))
            x, lone = x + (y - x) * gone[:, None, None], lone + (ly - lone) * gone[:, None]
        if show:
            hit = drive(near)
            if gone.any():
                hit = np.maximum(hit * (1 - gone), drive(frames[:, whole]) * gone)
            gain = (REST + (1 - REST) * hit)[:, None]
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
