"""The glitter ball: a model of a ball of plastic cups, read from homes/<id>/glitter-ball.json.

The ball is two halves of zip-tied cups, open ends out, with one pixel through each cup's base and a few
more hanging inside, on the string between the halves. glitter-ball.json has
only what was measured: the cup, the holes made in it, the pixel, and how many cups are in each row of a half, from the
seam to the pole. The rest follows from the cup's taper. Cups packed side by side all point at one centre, so a cup's walls, carried on to a
point, meet at the middle of the ball, and that sets the ball's size. The first row lies on its side on the seam (as a
half does on a table), the last row's cups touch each other round the pole, and the rows between are spaced evenly.
The real ball is zip-tied and flexes: expect it to be out by some millimetres anywhere.

Coordinates: mm from the ball's centre, y up through the poles, +z toward the viewer, the seam level at y = 0. Node
index k is the k-th pixel in wiring order: in at the bottom pole, round each row and out to the seam, through the pixels
inside, on to the cup opposite, then the same way back, mirrored, to the top pole. A pixel inside has row and half -1.
They're modelled as a loop from the seam in toward the middle of the ball and back, each half the way in from the last:
about what 3" of cable reaches.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .fx import DT, nframes, hexc, light
from .sparkle import Glitter

HALVES = ('Bottom', 'Top')                                # in wiring order
DRAIN_INSET = 3                                           # mm from the base's edge to a drain hole's middle, by eye
ROW_COLOURS = ('#ff3b2f', '#ffb02e', '#2fd05a', '#3f7bff')


def unit(lat, az):
    """Direction at lat radians above the seam and az radians round from +z toward +x."""
    return np.stack([np.cos(lat) * np.sin(az), np.sin(lat), np.cos(lat) * np.cos(az)], -1)


class GlitterBall:
    def __init__(self, directory):
        with open(os.path.join(directory, 'glitter-ball.json')) as f:
            self.spec = json.load(f)
        self.name, self.rows = self.spec['name'], self.spec['rows']
        cup = self.spec['cup']
        self.rim, self.base, self.height = cup['rim'] / 2, cup['base'] / 2, cup['height']    # radii, and the depth
        self.half_angle = np.arctan((self.rim - self.base) / self.height)   # a wall's angle to the cup's axis
        self.radius = self.rim / np.sin(self.half_angle)          # centre of the ball to the edge of a rim
        self.rim_at = self.rim / np.tan(self.half_angle)          # ... to the middle of a cup's mouth
        self.base_at = self.rim_at - self.height                  # ... to the middle of its base, where the pixel is

        last = np.arccos(np.sin(self.half_angle) / np.sin(np.pi / self.rows[-1]))
        self.row_lat = np.linspace(self.half_angle, last, len(self.rows))
        lat, az, row, at = [], [], [], 0.0
        for r in reversed(range(len(self.rows))):                 # pole to seam, each row from the cup nearest the last
            n = self.rows[r]
            turn = (np.round(at / (2 * np.pi / n)) + np.arange(n)) * 2 * np.pi / n
            lat.append(np.full(n, self.row_lat[r])); az.append(turn); row.append(np.full(n, r))
            at = turn[-1]
        lat, az, row = (np.concatenate(v) for v in (lat, az, row))
        m = self.spec['inside']
        none, zero = np.full(m, -1), np.zeros(m)
        self.lat = np.concatenate([-lat, zero, lat[::-1]])
        self.az = np.concatenate([az, zero, az[::-1]]) % (2 * np.pi)
        self.row = np.concatenate([row, none, row[::-1]])         # 0 at the seam
        self.half = np.concatenate([0 * row, none, 0 * row + 1])  # index into HALVES
        self.cups, self.N = 2 * len(lat), len(self.lat)           # cups, and pixels
        self.inside = self.row < 0
        self.channels = self.N * 3
        self.dir = unit(self.lat, self.az) * ~self.inside[:, None]        # the way each cup faces
        self.pos = self.dir * self.base_at                        # the pixels
        a, b = self.pos[len(lat) - 1], self.pos[len(lat) + m]     # the cups either side of the seam
        j = np.arange(1, m + 1)[:, None]                          # counted from the first cup, and m + 1 - j from the other
        self.pos[self.inside] = a * np.clip(1 - j / 2, 0, 1) + b * np.clip(1 - (m + 1 - j) / 2, 0, 1)
        self.hops = np.linalg.norm(np.diff(self.pos, axis=0), axis=1)     # straight from each pixel to the next

    def fits(self, r):
        """How many cups would just fill row r, as a number with a fraction: compare it with the row's real count."""
        return np.pi / np.arcsin(min(1.0, np.sin(self.half_angle) / np.cos(self.row_lat[r])))

    @property
    def squeeze(self):
        """How far (mm, at the rims) cups in neighbouring rows overlap where they line up: what the PET has to give."""
        return (2 * self.half_angle - (self.row_lat[1] - self.row_lat[0])) * self.rim_at

    @property
    def pole_hole(self):
        """Diameter (mm) of the straight way through between the last row's cups at a pole, at its narrowest."""
        off = np.pi / 2 - self.row_lat[-1]
        return 2 * (self.base_at * np.sin(off) - self.base * np.cos(off))

    @property
    def half_height(self):
        """Height (mm) of one half standing on its open side."""
        return self.radius * np.sin(min(np.pi / 2, self.row_lat[-1] + self.half_angle))

    @property
    def ties(self):
        """Punched holes round a cup under its lip, as the model draws them: evenly spaced. Real ones are punched by eye, roughly an inch apart."""
        return round(2 * np.pi * self.rim / self.spec['holes']['tie']['spacing'])

    def water(self, r, turn=None, n=2000):
        """Rain (ml) left standing in a top-half cup of row r: with the nearest drain hole `turn` radians round from the
        cup's lowest side, or with no drain holes (None)."""
        tilt, drain = self.row_lat[r], self.spec['holes']['drain']
        level = self.height * np.sin(tilt) - self.rim * np.cos(tilt)     # the mouth's lowest edge, up from the base's middle
        if turn is not None:
            low = (self.base - DRAIN_INSET) * np.cos(turn) + drain['diameter'] / 2
            level = min(level, -low * np.cos(tilt))
        y = (np.arange(n) + 0.5) / n * self.height                       # slices across the cup's axis
        w = self.base + (self.rim - self.base) * y / self.height
        d = np.clip((y * np.sin(tilt) - level) / np.cos(tilt), -w, w)    # the water's edge, from the slice's middle
        return float((w * w * np.arccos(d / w) - d * np.sqrt(w * w - d * d)).mean() * self.height / 1000)

    def circle(self, k, at, r, n=40):
        """n points round a circle of radius r across cup k's axis, `at` mm from the ball's centre."""
        d = self.dir[k]
        a = np.cross(d, [0, 1, 0]); a /= np.linalg.norm(a)
        b = np.cross(d, a)
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]
        return d * at + r * (np.cos(t) * a + np.sin(t) * b)


def places(B, home):
    """Where the balls hang on the house -> [{name, at, eaves, hung}], in layout units, in the order of their channels.
    glitter-ball.json gives each ball that is up a place, by a
    run of the roofline, in feet: from the run's left or right end as seen from the street (or its middle), out toward
    the street, and the ball's middle down from the eaves. `hung` is from the eaves; if not, it hangs from something else."""
    out, foot = [], 12 * home.inch
    for p in (b['place'] for b in B.spec.get('balls', []) if 'place' in b):
        run = home.pos[home.seg[p['run']]]
        left, right = run[run[:, 0].argmin()], run[run[:, 0].argmax()]
        eaves = {'left': left + [p['feet'] * foot, 0, 0], 'right': right - [p['feet'] * foot, 0, 0],
                 'middle': (left + right) / 2 + [p['feet'] * foot, 0, 0]}[p['end']] + [0, 0, p['out'] * foot]
        out.append(dict(name=p['name'], at=np.round(eaves - [0, p['drop'] * foot, 0], 1).tolist(),
                        eaves=np.round(eaves, 1).tolist(), hung=p['hung']))
    return out


def player_data(B, home):
    """What the site's 3D player needs to draw the balls on the house: one ball's shape in layout units, and the places."""
    mm = home.inch / 25.4
    return dict(places=places(B, home), radius=round(B.radius * mm, 2), rim=round(B.rim * mm, 2), rimAt=round(B.rim_at * mm, 2),
                dir=np.round(B.dir[~B.inside], 3).ravel().tolist(), pixels=np.round(B.pos * mm, 2).ravel().tolist())


def page_data(B):
    """What the site's 3D model draws (site/about/glitter-balls/ball.js): sizes in mm, and per pixel in wiring order its
    direction from the centre, half and row."""
    holes = dict(B.spec['holes'], ties=B.ties, drainAt=B.base - DRAIN_INSET)
    return dict(cup=B.spec['cup'], pixel=B.spec['pixel'], holes=holes, halves=HALVES, inside=np.round(B.pos[B.inside], 1).tolist(), balls=len(B.spec['ports']), rows=B.rows, radius=round(B.radius, 1), baseAt=round(B.base_at, 1),
                poleHole=round(B.pole_hole, 1), halfHeight=round(B.half_height, 1), squeeze=round(B.squeeze, 1),
                hops=np.round(B.hops, 1).tolist(), dir=np.round(B.dir, 4).ravel().tolist(), half=B.half.tolist(),
                row=B.row.tolist())


# ---------------------------------------------------------------------------
# Pictures. A view is (right, up): the directions that go across and up the picture; the viewer is at right x up.

FRONT = np.array([[1., 0, 0], [0, 1, 0]])
ABOVE = np.array([[1., 0, 0], [0, 0, -1]])               # the viewer's side at the bottom
INTO = (np.array([[1., 0, 0], [0, 0, -1]]),              # into the bottom half from its open side
        np.array([[1., 0, 0], [0, 0, 1]]))               # ... and the top half

SS = 2                                                   # drawn at twice the size and scaled down
BG, INK, DIM = (12, 12, 16), (205, 200, 190), (120, 116, 110)


def _font(size):
    return ImageFont.load_default(size * SS)


def _srgb(c):
    return tuple(int(v) for v in np.clip(c, 0, 1) ** (1 / 2.2) * 255)


def row_frame(B):
    """Each row in its own colour, and the pixels inside white."""
    return np.array([light(hexc('#ffffff' if r < 0 else ROW_COLOURS[r % len(ROW_COLOURS)]), 1.0) for r in B.row])


def draw_ball(B, img, centre, scale, view, frame):
    """The ball from outside: every cup facing the viewer, farthest first, lit by its pixel."""
    right, up = view
    toward = np.cross(right, up)
    d = ImageDraw.Draw(img)

    def flat(p):
        return [(centre[0] + x, centre[1] - y) for x, y in zip(p @ right * scale, p @ up * scale)]
    face = B.dir @ toward
    for k in np.argsort(face):
        if face[k] < 0.02:
            continue
        rim = flat(B.circle(k, B.rim_at, B.rim))
        inside = img.copy()                              # what shows through the cup's mouth, and only there
        i = ImageDraw.Draw(inside)
        i.polygon(rim, fill=_srgb(frame[k] * 0.10))
        i.polygon(flat(B.circle(k, B.base_at, B.base)), fill=_srgb(frame[k] * 0.35))
        x, y = flat(B.pos[k][None])[0]
        r = 7 * scale
        i.ellipse([x - r, y - r, x + r, y + r], fill=_srgb(0.5 + frame[k] * 0.5))
        mouth = Image.new('L', img.size)
        ImageDraw.Draw(mouth).polygon(rim, fill=255)
        img.paste(inside, (0, 0), mouth)
        d.line(rim + rim[:1], fill=_srgb(0.12 + frame[k] * 0.5), width=2 * SS)


def model_picture(B, path):
    """The ball from the front and from above, each row in its colour."""
    w, h, scale = 620 * SS, 680 * SS, 1.15 * SS
    img = Image.new('RGB', (2 * w, h), BG)
    d = ImageDraw.Draw(img)
    for i, (view, label) in enumerate(((FRONT, 'front (the seam runs level across the middle)'), (ABOVE, 'from above'))):
        c = (i * w + w // 2, h // 2)
        draw_ball(B, img, c, scale, view, row_frame(B))
        d.text((i * w + 16 * SS, 12 * SS), label, fill=INK, font=_font(15))
    r, y = B.radius * scale, h - 42 * SS
    x = w // 2
    d.line([(x - r, y), (x + r, y)], fill=DIM, width=SS)
    for e in (-r, r):
        d.line([(x + e, y - 6 * SS), (x + e, y + 6 * SS)], fill=DIM, width=SS)
    d.text((x, y + 18 * SS), f'{2 * B.radius:.0f} mm ({2 * B.radius / 25.4:.1f} in)', fill=INK, font=_font(15), anchor='mm')
    img.resize((2 * w // SS, h // SS), Image.LANCZOS).save(path)


def wiring_picture(B, path):
    """Each half from its open side, flattened with the pole in the middle: the pixels' numbers, from 1, and the
    string's way round. This is the side the pixels go in from."""
    w, h = 760 * SS, 830 * SS
    per = 345 * SS / (np.pi / 2)                          # pixels a radian from the pole
    img = Image.new('RGB', (2 * w, h), BG)
    d = ImageDraw.Draw(img)
    for i, half in enumerate(HALVES):
        ks = np.flatnonzero(B.half == i)
        right, up = INTO[i]
        cx, cy = i * w + w // 2, h // 2 + 24 * SS
        flat = np.stack([B.dir[ks] @ right, B.dir[ks] @ up], 1)
        flat /= np.linalg.norm(flat, axis=1)[:, None]
        off = np.pi / 2 - np.abs(B.lat[ks])
        xy = [(cx + x, cy - y) for x, y in flat * off[:, None] * per]
        r = 23 * SS
        for a, b in zip(xy, xy[1:]):
            d.line([a, b], fill=INK, width=3 * SS)
        for k, (x, y) in zip(ks, xy):
            c = _srgb(row_frame(B)[k] * 0.35)
            end = k in (ks[0], ks[-1])
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=(255, 255, 255) if end else DIM, width=(4 if end else 1) * SS)
            d.text((x, y), str(k + 1), fill=(255, 255, 255), font=_font(17), anchor='mm')
        d.text((i * w + 16 * SS, 12 * SS), f'{half} half, looking into its open side: pixels {ks[0] + 1} to {ks[-1] + 1}',
               fill=INK, font=_font(17))
        core = np.flatnonzero(B.inside) + 1
        note = (f'data in at 1 by the pole, out at the seam to {core[0]}-{core[-1]}, which hang inside the ball' if i == 0
                else f'data in at the seam from {core[-1]}, ends by the pole')
        d.text((i * w + 16 * SS, 36 * SS), note, fill=DIM, font=_font(15))
    img.resize((2 * w // SS, h // SS), Image.LANCZOS).save(path)


def report(B):
    """The numbers the model works out, as lines of text."""
    inch = 25.4
    out = [f'{B.cups} cups, {B.N} pixels ({B.inside.sum()} inside the ball), {B.channels} channels; a cup tapers {np.degrees(B.half_angle):.1f} degrees a side',
           f'ball {2 * B.radius:.0f} mm ({2 * B.radius / inch:.1f} in) across the rims; a half on its open side stands '
           f'{B.half_height:.0f} mm ({B.half_height / inch:.1f} in)',
           f'hollow {2 * B.base_at:.0f} mm across between facing bases; straight way in at a pole {B.pole_hole:.0f} mm']
    for r, n in enumerate(B.rows):
        out.append(f'row {r + 1}: {n:2} cups, room for {B.fits(r):.1f}, {np.degrees(B.row_lat[r]):.0f} degrees from the seam')
    out.append(f'neighbouring rows overlap up to {B.squeeze:.0f} mm at the rims where cups line up')
    top, drains = sum(B.rows), B.spec['holes']['drain']['count']
    dry = [sum(n * B.water(r, t) for r, n in enumerate(B.rows)) for t in (None, np.pi / drains, 0)]
    out.append(f'holes a ball: {B.cups} for pixels, {top * drains} drains (top half), roughly {round(B.cups * B.ties, -2)} for ties ({B.ties} a cup, by eye)')
    out.append(f'rain standing in the top half: {dry[0] / 1000:.1f} l with no drain holes, at most {dry[1]:.0f} ml with {drains} a '
               f'cup, {dry[2]:.1f} ml with one at each cup\'s lowest side')
    balls, full = len(B.spec['ports']), B.N * PIXEL_MA * 0.8 / 1000
    out.append(f'{balls} balls, one a port: {balls * B.N} pixels, {balls * B.channels} channels, {full:.1f} A each and '
               f'{balls * full:.1f} A in all at full white and the house\'s 80% brightness')
    out.append(f'pixel to pixel {B.hops.min():.0f}-{B.hops.max():.0f} mm in a straight line')
    return out


# ---------------------------------------------------------------------------
# Test patterns for a real ball on the bench, (F, N, 3) PWM like a sequence's render(). The page's 3D model has the same.

def pattern_rows(B, seconds=20):
    """Each row in its colour, both halves alike: a pixel in the wrong row stands out."""
    return np.repeat(row_frame(B)[None], nframes(seconds), 0)


def pattern_wire(B, seconds=24):
    """A comet along the string, its first pixel red: it should go round each row in turn and cross the seam once."""
    out = []
    for f in range(nframes(seconds)):
        back = (f * DT * 18) % (B.N + 22) - np.arange(B.N)
        frame = light(hexc('#fff4e0'), 0.08 + 0.92 * np.where(back >= 0, np.clip(1 - back / 14, 0, 1) ** 1.6, 0))
        frame[0] = light(hexc('#ff2a1a'), 1.0)
        out.append(frame)
    return np.array(out)


def pattern_sweep(B, seconds=21):
    """A level band climbing the ball by height: if the model is right it stays level all the way round."""
    out = []
    for f in range(nframes(seconds)):
        n, u = divmod(f * DT / 2.6, 1)
        band = np.exp(-((B.dir[:, 1] - (u * 2.8 - 1.4)) / 0.24) ** 2)
        out.append(light(hexc(ROW_COLOURS[int(n) % 4]), 0.14 + 0.86 * band))
    return np.array(out)


def pattern_glitter(B, seconds=24):
    """Warm gold with cups flashing white."""
    sparks = Glitter(B.N, 1)
    return np.array([np.maximum(light(hexc('#ffa826'), np.full(B.N, 0.4)), light(hexc('#fff6e8'), sparks(f * DT, 0.12)))
                     for f in range(nframes(seconds))])


def pattern_rainbow(B, seconds=20):
    """Colours turning round the poles, a little behind as they climb."""
    h = B.az / (2 * np.pi) + B.lat * 0.25 - np.arange(nframes(seconds))[:, None] * DT * 0.2
    return np.clip(np.abs((h[..., None] * 6 + np.array([0, 4, 2])) % 6 - 3) - 1, 0, 1) ** 2.2


def pattern_inside(B, seconds=10):
    """Only the pixels inside, in warm white, the cups dark: how far they light the ball by themselves."""
    up = np.minimum(1, np.arange(nframes(seconds)) * DT / 2)
    return light(hexc('#ffe0b0'), up[:, None] * B.inside)


def pattern_ember(B, seconds=24):
    """The inside breathing red-orange behind dim blue cups."""
    breath = 0.55 + 0.45 * np.sin(np.arange(nframes(seconds)) * DT * 2 * np.pi / 3)
    return np.where(B.inside[:, None], light(hexc('#ff4a12'), breath[:, None] * np.ones(B.N)), light(hexc('#2f5bff'), np.full(B.N, 0.28)))


def pattern_burst(B, seconds=24):
    """The inside swells and flashes, and the flash runs through the cups from the poles to the seam. 4 s each."""
    out, sparks = [], Glitter(B.N, 3)
    for f in range(nframes(seconds)):
        u = f * DT % 4
        heart = light(hexc('#ff7a1e'), (u / 1.6) ** 2) if u < 1.6 else light(hexc('#ffffff'), np.exp(-(u - 1.6) * 2.5))
        age = u - 1.6 - (len(B.rows) - 1 - B.row) * 0.12                # since the flash reached each row
        glow = np.where(age > 0, np.exp(-np.clip(age, 0, None) * 1.8), 0)
        cups = np.maximum(light(hexc('#ffb040'), glow), light(hexc('#fff6e8'), sparks(f * DT, 0.15) * np.where(age > 0.2, glow, 0)))
        out.append(np.where(B.inside[:, None], heart, cups))
    return np.array(out)


def pattern_test(B, seconds=12):
    """Red, green, blue, white, 1.5 s each on every pixel: the colour order, and a dead channel."""
    cols = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]], float)
    return np.array([np.repeat(cols[int(f * DT / 1.5) % 4][None], B.N, 0) for f in range(nframes(seconds))])


def pattern_white(B, seconds=20):
    """Every pixel at full white, for measuring the current."""
    return np.ones((nframes(seconds), B.N, 3))


def pattern_off(B, seconds=1):
    """Black, then WLED goes back to its own effects 2.5 s later."""
    return np.zeros((nframes(seconds), B.N, 3))


def pattern_to(B, n, seconds=20):
    """The string as far as pixel n (from 1): those before it dim, pixel n blinking, for checking each as it's fitted."""
    out = np.zeros((nframes(seconds), B.N, 3))
    out[:, :n - 1] = light(hexc('#ffe9c8'), 0.45)
    out[:, n - 1] = light(hexc('#ffffff'), 0.6 + 0.4 * np.sin(np.arange(len(out)) * DT * 6))
    return out


PATTERNS = {'glitter': pattern_glitter, 'sweep': pattern_sweep, 'wire': pattern_wire, 'rows': pattern_rows,
            'rainbow': pattern_rainbow, 'inside': pattern_inside, 'ember': pattern_ember, 'burst': pattern_burst,
            'test': pattern_test, 'white': pattern_white, 'off': pattern_off}
CHECK = (('test', 6), ('rows', 8), ('wire', 12), ('sweep', 10.4), ('inside', 5), ('ember', 9), ('burst', 12),
         ('rainbow', 10), ('glitter', 14))       # what a new ball is checked with, in order, and for how many seconds


def pattern_all(B, seconds=None):
    """Every pattern in CHECK, one after another; `seconds` gives each the same length."""
    return np.concatenate([PATTERNS[name](B, seconds or s) for name, s in CHECK])


PATTERNS['all'] = pattern_all
PIXEL_MA = 45.3 / 0.8            # a pixel at full white and a level of 1 (HARDWARE.md measured 45.3 mA at 80%)


def amps(frames, level):
    """The most a pattern draws at a level, from the pixels measured on the house: (F, N, 3) PWM -> A."""
    return float(frames.sum(axis=(1, 2)).max() / 3 * level * PIXEL_MA / 1000)
