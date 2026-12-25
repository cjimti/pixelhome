"""The glitter balls' part in a sequence: three balls that play as a trio, from the piece's own notes.

A sequence may define `BALLS`, a cue sheet: [(start in seconds, move, move, ...), ...]. A cue's moves play together
until the next cue, and say what the balls are made of there: bells, stripes, fire, snow. How the three share the music
is the trio's business (`conduct()`): phrase by phrase each has its own colour and a role, and they pass the notes
along, answer each other, take a part each, join one by one, or all hit together when the music is at its biggest.
`BALL_GLOW` lists colours the trio may also use. Without a sheet the balls follow the house (`follow()`).

    BALLS = [(BAR[1], balls.toll('S', [WHITE, ICE, BLUE], turn=True), balls.stars([ICE])),
             (BAR[34], balls.spin([RED, WHITE], balls.beats(BAR, 34, 4)), balls.trio('turns'))]

A cue is conducted by itself unless it holds a `trio(mode)`, which chooses the role, or has moves that already share the
balls out (`turn=True`, or `who`), which are left alone. Modes: see `MODES`.

What drives a move (`src`) is a part's name or a tuple of them (its notes), a list of times, or `every(period, start)` /
`beats(BAR, bar, per_bar)`. `who` picks balls by letter, as the street sees them: t left, p middle, r right
(the letters, and the "tree", "porch" and "Right" balls in the sheets' comments, are from where they were first planned).
`turn=True` hands the notes round the balls one each; `lag` makes a hit reach each ball a little after the last, left to
right.

A ball goes dark between its notes, which is what makes them read; one left dark for more than a couple of seconds comes
up to a low glow until its next note. Each gets brighter and dimmer with the roofline behind it, as the street sees it, and
in a show all three land together on the house's biggest hits, with or without a sheet (`accents()`, `strike()`).

Levels (judged on the house at night, homes/cjimti/GLITTER-BALLS.md): a move's level 1 is 50% PWM, which is plenty for a
whole ball. Only sparks, single pixels, go to 90%. A whole ball is never flashed more than about three times a second
(`oratorio.steady()`).

Pixels are in the ball's wiring order: y -1 (bottom pole) to 1 (top), az round from the street, two inside.
"""
import functools
import inspect

import numpy as np

from .fx import DT, hexc, perc, smoothstep
from .oratorio import steady
from .sparkle import hash01

BODY, SPARK = 0.5, 0.9                    # PWM at level 1
WHO = 'tpr'
WARM = hexc('#ffb648')


# ---------------------------------------------------------------------------- what drives a move

class every(tuple):
    """A steady pulse: every `period` seconds from `start`."""
    def __new__(cls, period, start=0.0):
        return super().__new__(cls, (float(period), float(start)))


def beats(bar_times, bar, per_bar):
    """The beat from a bar on, taken from the bar times: per_bar to the bar."""
    return every((bar_times[bar + 1] - bar_times[bar]) / per_bar, bar_times[bar])


class Ctx:
    """One cue on one ball: its frames' times, the ball, the piece's notes."""
    def __init__(self, ball, notes, t, t0, t1, i, seed):
        self.G, self.notes, self.t, self.t0, self.t1, self.i, self.seed = ball, notes, t, t0, t1, i, seed
        self.y = ball.dir[:, 1]
        self.az, self.inside, self.k = ball.az, ball.inside, np.arange(ball.N)
        n = len(ball.rows)
        self.step = np.where(ball.half == 0, n - 1 - ball.row, n + ball.row)     # rings of cups, 0 bottom to 2n-1 top
        self.step = np.where(self.inside, n, self.step)
        self.rings = 2 * n
        self.pole = np.where(self.inside, 0, ball.row / (n - 1.0))              # 0 at the seam (and inside), 1 at a pole

    def src(self, src, turn=False, apart=0.0):
        """(times, pitches 0..1, index in the piece) of what drives a move here, at least `apart` seconds apart."""
        if isinstance(src, every):
            per, start = src
            j = np.arange(np.floor((self.t0 - start) / per) - 1, np.ceil((self.t1 - start) / per) + 1)
            on, pitch = start + j * per, np.full(len(j), 0.5)
        elif isinstance(src, (str, tuple)):
            ps = (src,) if isinstance(src, str) else src
            got = sorted((n[0], -n[2]) for n in self.notes if n[5] in ps)
            assert got, f'no notes for {src}'
            on, m = np.array([g[0] for g in got]), np.array([-g[1] for g in got], float)
            first = np.r_[True, np.diff(on) > 0.02]                     # a chord counts once, at its top note
            on, m = on[first], m[first]
            pitch = (m - m.min()) / max(m.max() - m.min(), 1.0)
        else:
            on = np.array(sorted(src), float)
            pitch = np.full(len(on), 0.5)
        idx = np.arange(len(on))
        if apart:                                                       # drop hits that follow too close on the last
            keep, last = [], -9.0
            for j, x in enumerate(on):
                if x - last >= apart / (3 if turn else 1) - 1e-3:
                    keep.append(j); last = x
            on, pitch, idx = on[keep], pitch[keep], np.arange(len(keep))
        if turn:
            mine = idx % 3 == self.i
            on, pitch, idx = on[mine], pitch[mine], idx[mine]
        w = (on >= self.t0 - 0.03) & (on < self.t1)
        return on[w], pitch[w], idx[w]

    def last(self, on, lag=0.0):
        """For every frame: (how long since the last hit, which hit), age 1e3 before the first."""
        t = self.t - lag * self.i
        j = np.searchsorted(on, t + 1e-6, side='right') - 1
        age = np.where(j >= 0, t - on[np.clip(j, 0, None)], 1e3) if len(on) else np.full(len(t), 1e3)
        return age, np.clip(j, 0, None)


def _pal(cols):
    return np.atleast_2d(np.asarray(cols, float))


def _cyc(cols, x, soft=1.0):
    pal = _pal(cols)
    k = np.floor(x).astype(int)
    w = np.clip((x - k - 0.5) / max(soft, 1e-3) + 0.5, 0, 1)[..., None]
    return pal[k % len(pal)] * (1 - w) + pal[(k + 1) % len(pal)] * w


def _flat(c, lv, col):
    """Levels (F, N) or (F, 1) with one colour a frame or one for all."""
    lv = np.broadcast_to(lv, (len(c.t), c.G.N))
    return lv, np.broadcast_to(col, lv.shape + (3,))


def _hash_noise(c, rate, salt):
    """Smooth noise 0..1 per pixel in time."""
    x = c.t[:, None] * rate + hash01(c.k, c.seed, salt) * 7
    j = np.floor(x)
    u = x - j
    u = u * u * (3 - 2 * u)
    return hash01(c.k, j, c.seed + salt) * (1 - u) + hash01(c.k, j + 1, c.seed + salt) * u


# A move is f(ctx) -> ('body' or 'spark', level (F, N), colour (F, N, 3)), made by one of these.

def _move(kind, who='tpr'):
    def wrap(f):
        f.kind, f.who = kind, who
        return f
    return wrap


def _effect(make):
    """A move remembers its name and what it was made with, for the trio."""
    sig = inspect.signature(make)

    @functools.wraps(make)
    def made(*a, **k):
        f = make(*a, **k)
        got = sig.bind(*a, **k)
        got.apply_defaults()
        f.name, f.spec = make.__name__, got.arguments
        return f
    return made


@_effect
def glow(cols, lv=0.5, period=6.0, turns=0.6, who=WHO):
    """Soft bands of colour drifting up the ball while it breathes."""
    @_move('body', who)
    def f(c):
        t = c.t[:, None]
        breath = 0.82 + 0.18 * np.sin(2 * np.pi * (t / period - c.i / 3))
        tex = 0.8 + 0.4 * (_hash_noise(c, 0.7, 11) - 0.5)
        return lv * breath * tex, _cyc(cols, c.y * turns - t / period + c.i / 3 + 0.12 * np.sin(c.az))
    return f


@_effect
def ember(cols, lv=0.8, src=None, tau=0.5, cups=0.3, who=WHO):
    """Light from the inside: the two pixels in the middle glow, the cups catch a little. Breathes, or swells on notes."""
    @_move('body', who)
    def f(c):
        if src is None:
            e, col = 0.7 + 0.3 * np.sin(2 * np.pi * (c.t / 3.5 - c.i / 3)), _cyc(cols, c.t / 7)
        else:
            on, _, idx = c.src(src)
            age, j = c.last(on)
            e, col = 0.45 + 0.55 * np.exp(-age / tau), _pal(cols)[(idx[j] if len(idx) else j) % len(_pal(cols))]
        lit = np.where(c.inside, 1.0, cups * (1 - 0.5 * np.abs(c.y)))
        return lv * e[:, None] * lit * (0.9 + 0.2 * _hash_noise(c, 3.0, 12)), np.broadcast_to(col[:, None], (len(c.t), c.G.N, 3))
    return f


@_effect
def candle(cols, lv=0.7, src=None, who=WHO):
    """A flame inside the ball: a flickering heart, warm below and fading up the cups, brighter on notes."""
    @_move('body', who)
    def f(c):
        flick = 0.75 + 0.25 * np.sin(2 * np.pi * (1.9 * c.t + c.i)) * np.sin(2 * np.pi * 0.63 * c.t + 2 * c.i)
        if src is not None:
            age, _ = c.last(c.src(src)[0])
            flick = flick + 0.3 * np.exp(-age / 0.4)
        shape = np.where(c.inside, 1.0, 0.35 + 0.45 * np.exp(-((c.y + 0.25) / 0.45) ** 2))
        lick = 0.75 + 0.5 * _hash_noise(c, 5.0, 13)
        return lv * flick[:, None] * shape * lick, _cyc(cols, np.broadcast_to(0.5 * (c.y + 1) * (len(_pal(cols)) - 1), (len(c.t), c.G.N)))
    return f


@_effect
def fire(cols, lv=1.0, height=1.0, src=None, who=WHO):
    """The ball burns: flames climb it from the bottom pole, licking higher at random, and leap on notes."""
    @_move('body', who)
    def f(c):
        t = c.t[:, None]
        h = height
        if src is not None:
            age, _ = c.last(c.src(src)[0])
            h = height * (0.75 + 0.55 * np.exp(-age / 0.25))[:, None]
        tongue = 0.0
        for o, (w, r) in enumerate(((0.55, 3.0), (0.45, 6.5))):
            a = np.round(c.az / (2 * np.pi) * (7 + 4 * o)).astype(int) % (7 + 4 * o)
            x = t * r + hash01(a, c.seed, 20 + o) * 5
            j = np.floor(x); u = x - j
            tongue = tongue + w * (hash01(a, j, c.seed + o) * (1 - u) + hash01(a, j + 1, c.seed + o) * u)
        x = 0.5 * (c.y + 1)
        heat = np.clip(1.15 - x / np.maximum(h * (0.35 + 0.9 * tongue), 0.05), 0, 1)
        return lv * (0.15 + 0.85 * heat ** 0.7), _cyc(cols, (1 - heat) * (len(_pal(cols)) - 1))
    return f


@_effect
def toll(src, cols, tau=0.7, lv=1.0, turn=False, lag=0.0, apart=0.24, who=WHO):
    """A bell: every note strikes the ball in the next colour, and its light rocks from side to side as it dies away."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src, turn, apart)
        age, j = c.last(on, lag)
        pal = _pal(cols)
        col = pal[(idx[j] if len(idx) else j) % len(pal)]
        way = np.sin(2 * np.pi * 1.1 * age)[:, None] * np.sin(c.az)            # to the right and back, as the street sees it
        shape = np.where(c.inside, 1.0, 0.62 + 0.38 * way * smoothstep(0.05, 0.3, age)[:, None])
        return lv * np.exp(-age / tau)[:, None] * shape, np.broadcast_to(col[:, None], (len(c.t), c.G.N, 3))
    return f


@_effect
def burst(src, cols, tau=0.55, lv=1.0, turn=False, lag=0.0, apart=0.3, who=WHO):
    """The inside flashes, and the light bursts out through the cups, from the seam to both poles."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src, turn, apart)
        age, j = c.last(on, lag)
        pal = _pal(cols)
        col = pal[(idx[j] if len(idx) else j) % len(pal)]
        a = age[:, None] - 0.22 * c.pole
        e = np.where(a >= 0, np.exp(-np.clip(a, 0, None) / tau) * (0.65 + 0.35 * np.exp(-np.clip(a, 0, None) / 0.08)), 0)
        return lv * e, np.broadcast_to(col[:, None], (len(c.t), c.G.N, 3))
    return f


@_effect
def shower(src, col, density=0.5, tau=0.5, turn=False, lag=0.0, who=WHO):
    """Sparks thrown off by every note: random cups flash white-hot and die away."""
    @_move('spark', who)
    def f(c):
        on, _, _ = c.src(src, turn)
        age, _ = c.last(on, lag)
        return _sparks(c, density * np.exp(-age / tau)[:, None], 9.0, 41), _spark_col(c, col)
    return f


def _sparks(c, density, rate, salt, sharp=2.0):
    x = c.t[:, None] * rate + hash01(c.k, c.seed, salt)
    j = np.floor(x)
    return (hash01(c.k, j, c.seed + salt + 1) < 0.65 * density) * (1 - (x - j)) ** sharp


def _spark_col(c, col):
    pal = _pal(col)
    if len(pal) == 1:
        return np.broadcast_to(pal[0], (len(c.t), c.G.N, 3))
    return pal[(hash01(c.k, np.floor(c.t * 2)[:, None], c.seed + 9) * len(pal)).astype(int) % len(pal)]


@_effect
def glitter(col, density=0.05, rate=4.0, who=WHO):
    """Single cups flashing at random, like a mirror ball. The density is the share of cups in each slot."""
    @_move('spark', who)
    def f(c):
        return _sparks(c, density, rate, 43), _spark_col(c, col)
    return f


@_effect
def stars(cols, density=0.3, lv=0.75, rate=0.6, who=WHO):
    """Cups swelling and fading slowly on their own, like stars."""
    @_move('body', who)
    def f(c):
        r = rate * (0.7 + 0.6 * hash01(c.k, c.seed, 51))
        x = c.t[:, None] * r + hash01(c.k, c.seed, 52)
        j = np.floor(x)
        on = hash01(c.k, j, c.seed + 53) < density
        return lv * on * np.sin(np.pi * (x - j)) ** 2, _pal(cols)[(hash01(c.k, j, c.seed + 54) * len(_pal(cols))).astype(int) % len(_pal(cols))]
    return f


@_effect
def snow(col, density=0.22, speed=0.55, lv=1.0, who=WHO):
    """Flakes falling down the outside of the ball."""
    @_move('body', who)
    def f(c):
        lane = np.round(c.az / (2 * np.pi) * 13).astype(int) % 13
        sp = speed * (0.7 + 0.6 * hash01(lane, c.seed, 61))
        x = 2.2 * c.y + 2.2 * sp * c.t[:, None] + 9 * hash01(lane, c.seed, 62)
        j = np.floor(x)
        on = hash01(lane, j, c.seed + 63) < 1.6 * density
        return lv * on * np.exp(-((x - j - 0.35) / 0.22) ** 2), _spark_col(c, col)
    return f


@_effect
def spin(cols, src, stripes=None, tilt=0.0, soft=0.25, lv=0.95, step=1.0, accent=0.25, way=1, who=WHO):
    """Stripes running pole to pole that turn round the ball, a stripe to every beat or note. `tilt` leans them into a
    barber's pole; soft 1 with many colours is a turning rainbow."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src)
        age, j = c.last(on)
        q = (idx[j] if len(idx) else j) + 0.0
        gap = np.median(np.diff(on)) if len(on) > 1 else 0.5
        q = q + np.clip(age / max(min(gap, 0.6), 0.1), 0, 1) - 1               # glides to the next stripe over the beat
        n = stripes or len(_pal(cols)) * max(1, round(6 / len(_pal(cols))))
        x = n * c.az / (2 * np.pi) + tilt * n * 0.25 * c.y - way * step * q[:, None]
        e = (1 - accent) + accent * np.exp(-age / 0.2)
        edge = 1.0 if soft >= 1 else 0.75 + 0.25 * np.cos(2 * np.pi * (x - np.floor(x) - 0.5))
        return lv * e[:, None] * edge, _cyc(cols, x, soft)
    return f


@_effect
def orbit(col, period=2.0, n=1, tilt=0.35, lv=1.0, tail=1.6, way=1, src=None, who=WHO):
    """A light circling the ball with a tail behind it, on a leaning orbit: once every `period` seconds, or a lap a note."""
    @_move('body', who)
    def f(c):
        if src is None:
            ph = c.t / period
        else:
            on, _, idx = c.src(src)
            age, j = c.last(on)
            ph = (idx[j] if len(idx) else j) + 1 - np.exp(-age / 0.25)
        head = (2 * np.pi * (ph[:, None] + c.i / 3)) * way
        back = np.mod(way * (head - c.az), 2 * np.pi / n)
        lat = c.y - tilt * np.sin(c.az + 0.6 * c.i)
        e = np.exp(-back / (tail / n)) * np.exp(-(lat / 0.38) ** 2) * ~c.inside
        pal = _pal(col)
        return lv * e, pal[(np.floor(np.mod(head - way * c.az, 2 * np.pi) / (2 * np.pi / n)).astype(int)) % len(pal)]
    return f


@_effect
def climb(src, cols, lv=1.0, width=0.3, fill=0.35, tau=1.2, turn=False, who=WHO):
    """The tune: a band of light at the height of every note, low at the bottom pole, high at the top, the ball dimly
    filled up to it."""
    @_move('body', who)
    def f(c):
        on, pitch, _ = c.src(src, turn)
        if not len(on):
            return np.zeros((len(c.t), c.G.N)), np.zeros((len(c.t), c.G.N, 3))
        age, j = c.last(on)
        p1, p0 = pitch[j], pitch[np.clip(j - 1, 0, None)]
        h = p0 + (p1 - p0) * smoothstep(0, 0.12, age)
        at = (1.7 * h - 0.85)[:, None]
        e = np.exp(-age / tau)[:, None]
        band = np.exp(-((c.y - at) / width) ** 2) * (0.45 + 0.55 * e)
        under = fill * (c.y < at) * (0.6 + 0.4 * e)
        return lv * np.maximum(band, under) * np.where(c.inside, 0.6, 1), np.broadcast_to(_cyc(cols, h * (len(_pal(cols)) - 1))[:, None], (len(c.t), c.G.N, 3))
    return f


@_effect
def ripple(src, cols, up=True, lv=1.0, speed=2.6, tau=0.7, turn=False, lag=0.0, who=WHO):
    """Every note sends a ring over the ball, bottom to top (or down), glowing behind it. Rings follow one another."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src, turn, 0.12)
        pal = _pal(cols)
        t = c.t - lag * c.i
        lit, col = np.zeros((len(t), c.G.N)), np.zeros((len(t), c.G.N, 3))
        y = c.y if up else -c.y
        for b in range(4):                                  # the last four rings
            j = np.searchsorted(on, t + 1e-6, side='right') - 1 - b
            ok = j >= 0
            if not ok.any():
                break
            age = np.where(ok, t - on[np.clip(j, 0, None)], 1e3)[:, None]
            d = y + 1.1 - speed * age
            e = np.where(d > 0, np.exp(-(d / 0.16) ** 2), np.exp(d / 0.55)) * np.exp(-age / tau)
            up_ = e > lit
            lit = np.where(up_, e, lit)
            col = np.where(up_[..., None], pal[idx[np.clip(j, 0, None)] % len(pal)][:, None], col)
        return lv * lit, col
    return f


@_effect
def rows(src, cols, lv=0.95, way=1, accent=0.35, dark=0.0, who=WHO):
    """The rings of cups in the palette's colours, moved one ring along on every note."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src, False, 0.12)
        age, j = c.last(on)
        pal = _pal(cols)
        q = (idx[j] if len(idx) else j)[:, None]
        k = (c.step + c.i - way * q)
        e = (1 - accent) + accent * np.exp(-age / 0.18)
        gap = np.where(k % 2 == 0, 1.0, 1.0 - dark)
        return lv * e[:, None] * gap, pal[(k % len(pal)).astype(int)]
    return f


@_effect
def halves(src, c1, c2, lv=0.95, tau=0.8, who=WHO):
    """The ball in two halves that change places on every note."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(src, False, 0.24)
        age, j = c.last(on)
        q = ((idx[j] if len(idx) else j)[:, None] + c.i) % 2
        top = (c.y > 0) | (c.inside & (c.k % 2 == 1))
        e = 0.55 + 0.45 * np.exp(-age / tau)
        return lv * np.broadcast_to(e[:, None], (len(c.t), c.G.N)), np.where((top == (q == 0))[..., None], c1, c2)
    return f


@_effect
def bulbs(cols, lv=0.75, src=None, who=WHO):
    """Every cup a painted bulb of its own colour, each drifting brighter and dimmer; notes brighten their colour."""
    @_move('body', who)
    def f(c):
        pal = _pal(cols)
        k = c.k % len(pal)
        e = 0.62 + 0.38 * _hash_noise(c, 0.9, 71)
        if src is not None:
            on, _, idx = c.src(src)
            age, j = c.last(on)
            mine = k == ((idx[j] if len(idx) else j)[:, None] % len(pal))
            e = 0.7 * e + 0.55 * mine * np.exp(-age / 0.3)[:, None]
        return lv * e, np.broadcast_to(pal[k], (len(c.t), c.G.N, 3))
    return f


@_effect
def rise(cols, edge, lv=0.9, down=False, over=None, who=WHO):
    """The ball fills with light from the bottom to the top behind a bright edge, over the cue (or `over` seconds)."""
    @_move('body', who)
    def f(c):
        u = np.clip((c.t - c.t0) / (over or (c.t1 - c.t0)), 0, 1)[:, None]
        y = -c.y if down else c.y
        d = y - (2.3 * u - 1.15)
        lit = smoothstep(0.08, -0.08, d) * (0.62 + 0.2 * _hash_noise(c, 1.5, 81))
        rim = np.exp(-(d / 0.14) ** 2) * (u < 1)
        col = np.where((rim > lit)[..., None], edge, _cyc(cols, np.broadcast_to(0.5 * (c.y + 1) * (len(_pal(cols)) - 1), d.shape)))
        return lv * np.maximum(lit, rim), col
    return f


@_effect
def gather(cols, lv=0.8, frm=0.0, to=1.0, over=None, who=WHO):
    """Cups come on one at a time at random, from a share `frm` of the ball to `to`, and twinkle."""
    @_move('body', who)
    def f(c):
        u = np.clip((c.t - c.t0) / (over or max(c.t1 - c.t0, 0.1)), 0, 1)[:, None]
        order = hash01(c.k, c.seed, 91)
        on = np.clip(((frm + (to - frm) * u) - order) / 0.03, 0, 1)
        pal = _pal(cols)
        return lv * on * (0.65 + 0.35 * _hash_noise(c, 1.3, 92)), np.broadcast_to(pal[c.k % len(pal)], (len(c.t), c.G.N, 3))
    return f


@_effect
def bolt(times, col, lv=1.0, who=WHO):
    """Lightning: a jagged side of the ball flares at each time, twice, and is gone."""
    @_move('body', who)
    def f(c):
        on, _, idx = c.src(list(times) if not isinstance(times, (str, tuple)) else times, False, 0.3)
        age, j = c.last(on)
        side = np.cos(c.az - 2 * np.pi * hash01(j, c.seed, 95)[:, None] + 1.2 * np.sin(5 * c.y)) > 0.1
        e = np.exp(-age / 0.09) + 0.8 * np.exp(-((age - 0.17) / 0.04) ** 2)
        return lv * np.clip(e, 0, 1)[:, None] * (side | c.inside), np.broadcast_to(np.asarray(col), (len(c.t), c.G.N, 3))
    return f


@_effect
def eyes(cols, period=3.2, who=WHO):
    """Two eyes facing the street, that look left and right and blink; each ball its own colour."""
    @_move('body', who)
    def f(c):
        t = c.t + 0.8 * c.i
        look = 0.35 * np.round(np.sin(2 * np.pi * t / period))[:, None]
        blink = smoothstep(0.0, 0.09, np.abs(np.mod(t, period * 0.83) - 0.2))[:, None]
        e = 0.0
        for s in (-1, 1):
            a = np.angle(np.exp(1j * (c.az - look - s * 0.62)))
            e = np.maximum(e, np.exp(-(a / 0.36) ** 2 - ((c.y - 0.22) / (0.26 * np.maximum(blink, 0.05))) ** 2))
        return 1.0 * e * ~c.inside, np.broadcast_to(_pal(cols)[c.i % len(_pal(cols))], (len(c.t), c.G.N, 3))
    return f


# ---------------------------------------------------------------------------- playing them

MODES = {
    'turns': 'the notes go from ball to ball, one each',
    'bounce': 'the same, there and back',
    'wave': 'every beat sweeps across all three, one after another',
    'pairs': 'the outer two against the middle one, note about',
    'hands': 'each ball plays a part of its own: high, middle, low',
    'answer': 'one ball sings a bar while the others wait, then the next',
    'swell': 'slow and soft: the light passes from one to the next, overlapping',
    'build': 'one ball, then two, then three',
    'together': 'all three hit at once, in three colours that change places on every hit',
    'free': 'not conducted: every ball plays the whole cue',
}
LOUD = ('together', 'turns', 'wave', 'bounce', 'together', 'pairs')
MIDDLE = ('turns', 'answer', 'pairs', 'hands', 'bounce', 'wave')
SLOW = ('swell', 'hands', 'answer', 'turns')
OWN_LOOK = {'fire', 'candle', 'rise', 'gather', 'snow', 'bolt', 'eyes'}        # keep their own colours
BUSY = {'spin', 'rows', 'halves', 'bulbs', 'climb', 'gather', 'fire'}          # too much going on to lie behind notes going round
PLAIN = 0.42                                                                  # how much of a lit ball shows between its patterns


def trio(mode, src=None, cols=None):
    """In a cue: how the three share it (`MODES`), the notes they share, and a colour for each."""
    assert mode in MODES, mode
    return {'mode': mode, 'src': src, 'cols': cols}


def _three(cols):
    """Three colours as unlike each other as these allow, strong ones before white."""
    pal = [np.asarray(c, float) for c in cols if np.max(c) > 0.04]
    pal = [c / c.max() * max(c.max(), 0.55) for c in pal] or [WARM]
    rich = [0.35 + 0.65 * (1 - c.min() / c.max()) for c in pal]           # white is the last choice, not the first
    got = [pal[int(np.argmax(rich))]]
    while len(got) < 3:
        far = [min(np.abs(c - g).sum() for g in got) * w for c, w in zip(pal, rich)]
        got.append(pal[int(np.argmax(far))] if max(far) > 0.12 else got[len(got) - 2] * (0.55 if len(got) == 1 else 1))
    return np.array(got)


def _thin(on, apart):
    keep, last = [], -9.0
    for x in on:
        if x - last >= apart - 1e-3:
            keep.append(x); last = x
    return np.array(keep)


def _hits(t, on, tau):
    """1 on each time, dying away; and which one it was."""
    if not len(on):
        return np.zeros(len(t)), np.zeros(len(t), int)
    j = np.searchsorted(on, t + 1e-6, side='right') - 1
    age = np.where(j >= 0, t - on[np.clip(j, 0, None)], 1e3)
    return np.exp(-age / tau), np.clip(j, 0, None)


def _notes_of(notes, src, t0, t1):
    """The times a driver hits between t0 and t1."""
    if isinstance(src, every):
        per, start = src
        on = start + per * np.arange(np.ceil((t0 - start) / per - 1e-3), np.ceil((t1 - start) / per - 1e-3))
    elif isinstance(src, (str, tuple)):
        ps = (src,) if isinstance(src, str) else src
        on = np.array(sorted({n[0] for n in notes if n[5] in ps}))
    else:
        on = np.array(sorted(src), float)
    on = on[(on >= t0 - 0.02) & (on < t1 - 0.02)] if len(on) else on
    return on[np.r_[True, np.diff(on) > 0.03]] if len(on) else on


def _voices(notes, t0, t1):
    """The parts playing between t0 and t1, highest first: [(name, times)]."""
    got = {}
    for n in notes:
        if t0 - 0.02 <= n[0] < t1 - 0.02:
            got.setdefault(n[5], []).append((n[0], n[2]))
    got = [(np.mean([x[1] for x in v]), p, np.array(sorted({x[0] for x in v}))) for p, v in got.items() if len(v) >= 2]
    return [(p, on) for _, p, on in sorted(got, key=lambda g: -g[0])]


def _phrases(bars, t0, t1, long):
    """A cue cut at the bars into phrases of about `long` seconds."""
    cuts = [t0]
    for b in bars:
        if b - cuts[-1] >= long - 0.1 and t1 - b >= 0.6 * long:
            cuts.append(b)
    return list(zip(cuts, cuts[1:] + [t1]))


def conduct(cues, starts, notes, bars, t, near, seed, glows=()):
    """Who plays when: (gate (F, 3) 0..1, colour (F, 3, 3), and the cues that are conducted)."""
    gate, hue = np.ones((len(t), 3)), np.ones((len(t), 3, 3))
    led, turn_no, was = set(), seed, None
    loud = near.mean(1)
    full = max(np.percentile(loud, 95), 1e-3)
    for k, cue in enumerate(cues):
        t0, t1 = starts[k], starts[k + 1]
        moves = [m for m in cue[1:] if not isinstance(m, dict)]
        said = next((m for m in cue[1:] if isinstance(m, dict)), None)
        body = [m for m in moves if m.kind == 'body']
        shared = (any(m.who != WHO or m.name == 'eyes' for m in body)
                  or any(m.spec.get('turn') for m in body) and not any(m.name in BUSY for m in body))
        if t1 <= t0 or (said['mode'] == 'free' if said else shared):
            continue
        led.add(k)
        srcs = [m.spec.get('src', m.spec.get('times')) for m in moves if m.kind == 'body'] + [m.spec.get('src') for m in moves]
        src = said and said['src'] or next((x for x in srcs if x is not None), None)
        cols = said and said['cols']
        if cols is None:
            cols = [c for m in moves for key in ('cols', 'col', 'c1', 'c2', 'edge') if key in m.spec for c in _pal(m.spec[key])]
            cols = cols + list(glows)
        pal = _three(cols)
        spans = _phrases(bars, t0, t1, 4.4)
        for q, (a, b) in enumerate(spans):
            f = (t >= a - 1e-6) & (t < b - 1e-6)
            if not f.any():
                continue
            tt = t[f]
            voices = _voices(notes, a, b)
            on = _notes_of(notes, src, a, b) if src is not None else (voices[0][1] if voices else np.array([]))
            if len(on) < 2:                                            # nothing of its own here: the busiest part, or a slow pulse
                on = max((v[1] for v in voices), key=len, default=on)
            if len(on) < 2:
                on = np.arange(a, b, 1.2)
            rate, e = len(on) / (b - a), loud[f].mean() / full
            if said:
                mode = said['mode']
            elif any(m.name == 'rise' for m in moves) and b - a > 1.2:
                mode = 'build'
            elif k == len(cues) - 1 and q == len(spans) - 1:
                mode = 'together'
            else:
                pick = SLOW if rate < 1.1 else LOUD if e > 0.8 else MIDDLE
                if q == 0 and e > 0.8 and rate >= 1.1 and was != 'together':
                    mode = 'together'
                else:
                    turn_no += 1
                    mode = pick[turn_no % len(pick)]
                    if mode == was or (mode == 'hands' and len(voices) < 3):
                        turn_no += 1
                        mode = pick[turn_no % len(pick)]
                    if mode == 'hands' and len(voices) < 3:
                        mode = 'turns'
            was = mode
            gap = float(np.median(np.diff(on))) if len(on) > 1 else 0.6
            g, order = np.zeros((len(tt), 3)), np.roll(np.arange(3), -(q % 3))
            colour = np.broadcast_to(pal[(np.arange(3) + q + k) % 3], (len(tt), 3, 3)).copy()
            if mode in ('turns', 'bounce'):
                on = _thin(on, 0.15)
                walk = [0, 1, 2] if mode == 'turns' else [0, 1, 2, 1]
                walk = walk if (q + k) % 2 == 0 or mode == 'bounce' else walk[::-1]
                tau = np.clip(1.1 * gap, 0.22, 0.9)
                for i in range(3):
                    g[:, i] = _hits(tt, on[[walk[j % len(walk)] == i for j in range(len(on))]], tau)[0]
            elif mode == 'wave':
                on = _thin(on, 0.62)
                for i in range(3):
                    late = 0.13 * (i if (q + k) % 2 == 0 else 2 - i)
                    g[:, i] = _hits(tt, on + late, 0.3)[0]
            elif mode == 'pairs':
                on = _thin(on, 0.2)
                for i in range(3):
                    g[:, i] = _hits(tt, on[(i == 1)::2], np.clip(1.2 * gap, 0.25, 0.7))[0]
                colour[:, 2] = colour[:, 0]
            elif mode == 'hands':
                pick = [voices[0], voices[len(voices) // 2], voices[-1]] if len(voices) > 2 else [voices[j % len(voices)] for j in range(3)] if voices else [('', on)] * 3
                for i in range(3):
                    mine = _thin(pick[i][1], 0.3)
                    g[:, i] = _hits(tt, mine, np.clip(0.9 * float(np.median(np.diff(mine))) if len(mine) > 1 else 0.8, 0.3, 1.1))[0]
            elif mode in ('answer', 'swell'):
                cuts = [x for x, _ in _phrases(bars, a, b, 1.4 if mode == 'answer' else 2.0)]
                if len(cuts) < 2:
                    cuts = list(np.linspace(a, b, 4)[:3])
                j = np.searchsorted(cuts, tt + 1e-6, side='right') - 1
                beat = _hits(tt, _thin(on, 0.3), np.clip(0.8 * gap, 0.25, 0.8))[0]
                for i in range(3):
                    mine = np.array([order[int(x) % 3] == i for x in range(len(cuts))])[j].astype(float)
                    if mode == 'swell':
                        w = np.hanning(61)
                        mine = np.convolve(np.pad(mine, 30, mode='edge'), w / w.sum(), 'valid')
                        g[:, i] = mine ** 0.7 * (0.8 + 0.2 * beat)
                    else:
                        g[:, i] = mine * (0.35 + 0.65 * beat)
            elif mode == 'build':
                beat = _hits(tt, _thin(on, 0.3), np.clip(gap, 0.25, 0.8))[0]
                for i in range(3):
                    x = tt - (a + (b - a) * i / 3)
                    g[:, order[i]] = (x >= 0) * np.clip(0.55 + 0.3 * beat + np.exp(-np.maximum(x, 0) / 0.25), 0, 1)
            else:                                                       # together
                on = _thin(on, 0.36)
                hit, j = _hits(tt, on, np.clip(1.1 * gap, 0.28, 0.8))
                g[:] = hit[:, None]
                colour = pal[(np.arange(3)[None] + j[:, None] + q) % 3]
            gate[f], hue[f] = g, colour
    return gate, hue, led


def _mix(c, moves, gate=None, hue=None):
    """A cue's moves on one ball -> PWM (F, N, 3). `gate` (F,) is how much of it this ball plays, in its colour `hue`."""
    lv, col = np.zeros((len(c.t), c.G.N)), np.zeros((len(c.t), c.G.N, 3))
    sl, sc = np.zeros_like(lv), np.zeros_like(col)
    turns = any(m.kind == 'body' and m.spec.get('turn') for m in moves)
    own = any(m.name in OWN_LOOK for m in moves if m.kind == 'body')
    for m in moves:
        if WHO[c.i] not in m.who:
            continue
        a, b = m(c)
        a = np.broadcast_to(a, lv.shape)
        if m.kind == 'spark':
            up = a > sl
            sl, sc = np.where(up, a, sl), np.where(up[..., None], b, sc)
        else:
            if gate is None and turns and not m.spec.get('turn') and m.who == WHO:
                a = a * 0.4                                             # what lies behind notes that go round stays behind
            if gate is not None and m.name not in OWN_LOOK:             # in this ball's colour, a little of the pattern's own left
                b = 0.8 * hue[:, None] + 0.2 * b
            up = a > lv
            lv, col = np.where(up, a, lv), np.where(up[..., None], b, col)
    if gate is not None:
        if not own:
            up = lv < PLAIN
            lv, col = np.maximum(lv, PLAIN), np.where(up[..., None], hue[:, None], col)
            lv = lv / max(np.percentile(lv, 90), 0.75)                  # whoever has the note plays it out
        lv, sl = lv * gate[:, None], sl * np.sqrt(gate)[:, None]
    body = perc(np.clip(lv, 0, 1))[..., None] * col * BODY
    w = np.clip(sl, 0, 1)[..., None]
    return np.maximum(body * (1 - w), w ** 1.6 * sc * SPARK)


def _wake(x, c, cols, wait=1.6, over=0.8):
    """A ball left dark for more than about two seconds comes up to a low glow until something plays on it."""
    lum = np.sqrt(x.max(2).mean(1))
    dark = lum < 0.12
    age, n = np.zeros(len(x)), 0
    for f, d in enumerate(dark):
        n = n + 1 if d else 0
        age[f] = n * DT
    up = smoothstep(wait, wait + over, age)
    left = np.zeros(len(x))                                             # and doesn't snap off when it does
    v = 0.0
    for f in range(len(x)):
        v = max(up[f], v - DT / 0.4)
        left[f] = v
    if not left.any():
        return x
    return np.maximum(x, _mix(c, [glow(cols, 0.42, 4.0), glitter(_pal(cols)[0] * 0.5 + 0.5, 0.015, 2.0)]) * left[:, None, None])


def _behind(home, place):
    """How much each pixel of the roofline belongs to a ball, 0..1: what is behind and round the ball for someone
    standing across the street, not what is nearest to it (the balls stand well forward of the eaves)."""
    eye = np.array([np.mean([p['at'][0] for p in home.ball_places]), 0, home.pos[:, 2].max() + 45 * 12 * home.inch])
    seen = lambda q: (q[..., 0] - eye[0]) / (eye[2] - q[..., 2])              # left to right in the street's view
    d = np.abs(seen(home.pos) - seen(np.asarray(place, float)))
    return np.exp(-(d / 0.12) ** 2)


def _house_colours(home, frames, place):
    """The colour and level of the roofline behind a ball, frame by frame, smoothed."""
    own = _behind(home, place)
    use = own > 0.02
    near, own = frames[:, use], own[use]
    b = near.max(2)
    w = (b ** 2 + 1e-9) * own
    col = (near * w[..., None]).sum(1) / w.sum(1)[:, None]
    level = np.sqrt((b ** 2 * own).sum(1) / own.sum())
    k = np.hanning(17); k /= k.sum()
    smooth = lambda v: np.convolve(np.pad(v, 8, mode='wrap'), k, 'valid')
    col = np.stack([smooth(col[:, i]) for i in range(3)], 1)
    top = col.max(1, keepdims=True)
    return np.where(top > 0.004, col / np.maximum(top, 1e-6), WARM), smooth(level)


def follow(G, home, frames, places, kind, seed=5, day=False, room=1.0):
    """The balls for a piece without a cue sheet: the colours of the roofline round each one, its level, and sparkles.
    Seamless for a loop. `room` below 1 holds the glow down so that hits stand out of it."""
    F = len(frames)
    fade = min(160, F // 3) if kind == 'ambient' else 0
    out = np.zeros((F, 3, G.N, 3))
    calm = kind != 'show'
    for i, at in enumerate(places):
        col, level = _house_colours(home, frames, np.asarray(at))
        wrap = np.arange(F + fade) % F
        c = Ctx(G, [], np.arange(F + fade) * DT, 0, (F + fade) * DT, i, seed + 17 * i)
        lift = np.clip(level / max(np.percentile(level, 95), 1e-4), 0, 1) ** 0.5
        lv = room * (0.30 + (0.18 if calm else 0.5) * lift[wrap])[:, None]
        tex = 0.7 + 0.5 * _hash_noise(c, 0.35 if calm else 1.2, 31) + 0.1 * np.sin(2 * np.pi * c.t / 6 - i)[:, None]
        body = perc(np.clip(lv * tex, 0, 0.8 if not calm else 0.5))[..., None] * col[wrap][:, None] * BODY
        if day:                                      # by day only single bright pixels show
            s = _sparks(c, 0.03, 1.6, 33, 3.0)[..., None]
        else:
            s = _sparks(c, 0.010 if calm else 0.03, 0.5 if calm else 3.0, 33, 1.5)[..., None] * (0.55 if calm else 1)
        if calm and not day:                         # nothing sudden at night: swell in as well as out
            x = c.t[:, None] * 0.5 + hash01(c.k, c.seed, 35)
            j = np.floor(x)
            s = ((hash01(c.k, j, c.seed + 36) < 0.05) * np.sin(np.pi * (x - j)) ** 2)[..., None] * 0.7
        f = np.maximum(body, perc(s) * (0.5 + 0.5 * col[wrap][:, None]) * SPARK)
        if fade:
            w = np.linspace(0, 1, fade, endpoint=False)[:, None, None]
            f[:fade] = f[:fade] * w + f[F:F + fade] * (1 - w)
        out[:, i] = f[:F]
    return out


def accents(frames, apart=0.4):
    """The house's biggest hits, from its own frames: [(frame it starts, how big 0..1)]. A hit is a jump in the brightness of
    the whole roofline; the balls land on it together (`strike()`)."""
    y = np.sqrt(np.clip(frames, 0, 1).max(2)).mean(1)
    d = np.zeros(len(y))
    d[2:] = np.maximum(y[2:] - y[:-2], 0)
    least = max(0.04, np.percentile(d, 97))
    got = []
    for f in np.argsort(-d, kind='stable'):
        if d[f] < least:
            break
        if all(abs(f - g) >= apart / DT for g in got):
            got.append(int(f))
    big = max(np.percentile(d[got], 80), 0.15) if got else 1.0            # a gentle piece's hits stay gentle
    return [(max(f - 1, 0), float(min(d[f] / big, 1.0))) for f in sorted(got)]


def strike(G, x, hits, colours, seed=3):
    """All three balls hit with the house: they draw a breath just before each accent, burst from the seam to the poles on
    it, and the biggest throw sparks. x (F, 3, G.N, 3), colours (F, 3, 3)."""
    F = len(x)
    pole = np.where(G.inside, 0, G.row / (len(G.rows) - 1.0))
    out = x.copy()
    ahead, tail = int(round(0.12 / DT)), int(round(0.9 / DT))
    t = np.arange(F) * DT
    on = np.array([f * DT for f, _ in hits])
    j = np.searchsorted(on, t + 1e-6, side='right') - 1
    struck = np.where(j >= 0, smoothstep(0.3, 0.1, t - on[np.clip(j, 0, None)]), 0.0) if len(on) else np.zeros(F)
    for n, (f0, big) in enumerate(hits):
        a = max(0, f0 - ahead)
        if n and a <= hits[n - 1][0] + 4:
            a = min(f0, hits[n - 1][0] + 5)
        out[a:f0] *= 1 - 0.65 * big * np.linspace(0.4, 1, max(f0 - a, 1))[:f0 - a, None, None, None]
        b = min(F, f0 + tail, hits[n + 1][0] - ahead if n + 1 < len(hits) else F)
        if b <= f0:
            b = min(F, f0 + 1)
        age = np.arange(b - f0)[:, None] * DT
        e = np.exp(-np.maximum(age - 0.09 * pole, 0) / 0.28) * (age >= 0.09 * pole - 1e-6)
        lv = (0.6 + 0.4 * big) * e
        for i in range(3):
            col = colours[min(f0 + 2, F - 1), i]
            col = col / max(col.max(), 1e-6)
            hit = perc(np.clip(lv, 0, 1))[..., None] * col * BODY
            rest = out[f0:b, i] * (1 - 0.6 * big * np.exp(-age / 0.25))[..., None]          # the notes under it step back
            lum = lambda v: v.max(2).mean(1)
            over = np.minimum(1, lum(hit) / np.maximum(lum(rest), 1e-4))                   # and don't flash again on its heels
            hold = smoothstep(0.5, 0.35, age[:, 0])
            rest = rest * (over * hold + 1 - hold)[:, None, None]
            y = np.maximum(rest, hit)
            if big > 0.6:
                on = hash01(np.arange(G.N), n, seed + 17 * i) < 0.22 * big
                w = (on * np.exp(-age / 0.12))[..., None]
                y = np.maximum(y, w * (0.5 + 0.5 * col) * SPARK)
            out[f0:b, i] = y
    for i in range(3):                                                  # what still flashes too fast is evened out
        even = np.minimum(steady(out[:, i], 3.0, 0.04), np.maximum(out[:, i], BODY))
        out[:, i] += (even - out[:, i]) * (1 - 0.4 * struck)[:, None, None]             # but the hits themselves stay sharp
    return out


def render(G, cues, notes, F, floor=(WARM,), seed=3, bars=(), near=None, hits=(), house=None):
    """A cue sheet -> PWM (F, 3, G.N, 3), the balls in the order t, p, r. Cues run into each other over a quarter second.
    `bars`: when the piece's bars begin. `near`: the roofline's level behind each ball (F, 3), and `house`
    its colour (F, 3, 3). `hits`: the house's accents, which all three land on."""
    t = np.arange(F) * DT
    out = np.zeros((F, 3, G.N, 3))
    cues = sorted(cues, key=lambda q: q[0])
    starts = [0.0] + [float(q[0]) for q in cues[1:]] + [F * DT]
    near = np.ones((F, 3)) if near is None else near
    gate, hue, led = conduct(cues, starts, notes, bars, t, near, seed, floor)
    top = np.maximum(np.percentile(near, 92, axis=0), 1e-3)
    with_house = 0.6 + 0.4 * np.clip(near / top, 0, 1)                   # brighter and dimmer with the roofline beside it
    X = 0.25
    for k, cue in enumerate(cues):
        t0, t1 = starts[k], starts[k + 1]
        if t1 <= t0:
            continue
        a, b = max(0, int(round(t0 / DT))), min(F, int(round((t1 + X) / DT)))
        w = np.clip((t[a:b] - t0) / X, 0, 1) if k else np.ones(b - a)
        if k + 1 < len(cues):
            w = w * np.clip((t1 + X - t[a:b]) / X, 0, 1)
        moves = [m for m in cue[1:] if not isinstance(m, dict)]
        for i in range(3):
            c = Ctx(G, notes, t[a:b], t0, t1, i, seed + 17 * i)
            g = (gate[a:b, i], hue[a:b, i]) if k in led else ()
            out[a:b, i] += _mix(c, moves, *g) * w[:, None, None]
    for i in range(3):
        was = np.clip(out[:, i] * perc(with_house[:, i])[:, None, None], 0, SPARK)
        out[:, i] = np.minimum(steady(was, 3.0, 0.04), np.maximum(was, BODY))     # evened out, but no cup above its ceiling
    if len(hits):
        ours = np.zeros(F, bool)
        for k in led:
            ours |= (t >= starts[k] - 1e-6) & (t < starts[k + 1])
        out = strike(G, out, hits, np.where(ours[:, None, None], hue, hue if house is None else house), seed)
    for i in range(3):
        out[:, i] = _wake(out[:, i], Ctx(G, notes, t, 0, F * DT, i, seed + 17 * i), floor)
    return out


def part(module, s, home, frames):
    """A sequence's balls -> PWM (F, home.ball_pixels, 3): from its cue sheet, or following the house."""
    G, places = home.ball, [p['at'] for p in home.ball_places]
    cues = getattr(module, 'BALLS', None)
    if cues:
        ex = getattr(module, 'EX', None) or {'notes': [], 'bars': []}
        house = [_house_colours(home, frames, np.asarray(at)) for at in places]
        near = np.stack([h[1] for h in house], 1)
        hits = accents(frames) if s.kind == 'show' else ()
        seed = sum(ord(ch) for ch in s.code)                            # every piece starts the trio somewhere else
        got = render(G, cues, ex['notes'], len(frames), getattr(module, 'BALL_GLOW', [WARM]), seed, [b[1] for b in ex['bars']], near, hits,
                     np.stack([h[0] for h in house], 1))
    else:
        hits = accents(frames) if s.kind == 'show' else ()
        got = follow(G, home, frames, places, s.kind, day=s.playlist == 'daytime', room=0.7 if len(hits) > 2 else 1.0)
        if len(hits):
            house = np.stack([_house_colours(home, frames, np.asarray(at))[0] for at in places], 1)
            got = strike(G, got, hits, house)
    return np.clip(got, 0, 1).reshape(len(frames), -1, 3)


def sheet(home, pixels, path, gain=1):
    """A picture of the balls through a piece: time down at 10 rows/s, a column a ball, its cups from bottom to top."""
    from PIL import Image
    G = home.ball
    order = np.lexsort((G.az, G.dir[:, 1]))
    x = pixels.reshape(len(pixels), -1, G.N, 3)[::4][:, :, order]
    img = np.concatenate([np.pad(x[:, i], ((0, 0), (0, 3), (0, 0))) for i in range(x.shape[1])], 1)
    img = (np.clip(img * gain, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 2), Image.NEAREST).save(path)
