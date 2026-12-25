# Glitter balls

Balls of clear plastic cups, open ends out, with a pixel through each cup's base. They are props beside the
roofline, on the K8-PB's unused ports (epic #191).

**State, 2026-12-22:** three balls are built and lit from the K8-PB. There will be six, one on each of its unused ports: three
this season, the rest next season. Since 2026-12-24 the three stand on stakes in the front garden, forward of the porch (#189), and every
Christmas and Messiah piece plays on them (#190).

[glitter-ball.json](glitter-ball.json) has the measurements and `pixelhome/glitterball.py` is the model. The site's page,
[pixelhome.app/about/glitter-balls](https://pixelhome.app/about/glitter-balls/) (`site/about/glitter-balls/`), has the
model in 3D, the test plan and the build log. This file is the reference; keep the two in step.

```sh
uv run python -m pixelhome glitterball      # the numbers below, build/glitterball/model.png and wiring.png
```

## The cup

PET, the flexible plastic, clear.

| rim, outside | rim's lip | base  | height |
|-------------:|----------:|------:|-------:|
| 90.2 mm      | 5 mm      | 59 mm | 77 mm  |

The model takes the 90.2 mm as the outside of the lip, and doesn't use the lip itself.

### Its holes

Made before the cup goes in the ball:

| hole     | size    | how many | where | with |
|----------|--------:|---------:|-------|------|
| pixel    | 12.1 mm | 1        | middle of the base | a 1/8"-1/2" step bit, to its second-to-last step |
| drain    | 3.2 mm  | 4        | edge of the base, equally spaced; **top half's cups only** | the same bit's first step, 1/8" |
| zip ties | 2 mm    | roughly 11 | through the wall just below the lip, roughly every inch, by eye | a hole punch |

- **Pixel**: the bit's last step, about 12.7 mm, still works but leaves the pixel a bit loose. The pixels have two small
  lips with a channel between them, about 13.5 mm back from the tip (it seems to be standard on 12 mm WS2811 bullets).
  The first lip snaps through the hole and the base sits in the channel.
- **Drains**: not perfect, but enough. With none, the top half would hold 3.3 l of rain. Four leave at most 41 ml across
  its 41 cups, always below the pixel, and almost nothing in a cup turned so that one hole is at its lowest side. They are the
  bit's first step, 1/8" (3.2 mm), about 3 mm in from the edge. Row 1's lower walls lie level in the
  model, so those cups hold next to nothing either way.
- **Zip ties**: the spacing isn't measured or calculated. It's for ease and speed of assembly: punching more than needed is
  faster than working out where they go. They go below the lip because the lip is too hard to punch. The model spaces them
  evenly, 3 mm below it.

A ball comes to 82 pixel holes, 164 drains and something like 900 punched holes.

## The ball

Each half has four rows, 41 cups. Two halves make 82 cups.

| row         | cups in a half | room for | angle above the seam |
|-------------|---------------:|---------:|---------------------:|
| 1, the seam | 15             | 15.4     | 11°                  |
| 2           | 13             | 13.3     | 32°                  |
| 3           | 9              | 9.4      | 53°                  |
| 4, the pole | 4              | 4.0      | 74°                  |

The cup decides all of this. Its wall leans 11.5° from its axis, so cups packed side by side point at one centre, 227 mm
behind their rims. The model lays row 1 on its side on the seam, puts row 4 where its four cups touch, and spaces rows 2
and 3 evenly between. "Room for" is how many cups would just fill a row at that angle: every row is full.

The cup and the cup counts are measured. Everything below is worked out from them, for perfect cups, and the real ball is zip-tied
and flexes:

| | model | measured |
|---|---:|---:|
| across the ball, rim to rim                       | 454 mm (17.9 in) | |
| height of one half standing on its open side       | 226 mm (8.9 in)  | |
| hollow inside, between facing bases                | 291 mm (11.5 in) | |
| straight way in between the four cups at a pole    | 25 mm (1 in)     | |

Neighbouring rows overlap by up to 8 mm at the rims where two cups line up, which the PET has to give. If the real ball
took that up by growing instead, it will measure larger than the model.

## Pixels and wiring

One 12 V WS2811 pixel a cup, pushed in through the base from inside the ball, and two more hanging inside
it: 84 pixels, 252 channels. Six balls are 504 pixels, 1512 channels.

`wiring.png` numbers every cup as seen looking into each half's open side, the side the pixels go in from.

- **Bottom half, 1-41**: data comes in by the pole, goes round row 4, then rows 3 and 2, and ends in row 1 at the seam.
- **Inside, 42 and 43**: hang in the hollow on the string between the halves, for an effect of their own behind the cups.
- **Top half, 44-84**: starts in the cup facing pixel 41 across the seam and goes back the same way, mirrored, to the
  pole.
- **At the seam**: a 3-pin plug between 42 and 43, so the ball still opens and each half keeps 42 pixels. The model has the halves' first rows facing
  cup to cup, which also gives 15 places to tie them together.
- **Cable between pixels**: neighbours are 53-60 mm apart in a straight line. Strings with 3" (76 mm) of cable between
  pixels reach with some slack; 2" (51 mm) ones don't. The seam is 146 mm from the middle of the ball, so on 3" strings
  the two hang about halfway in. Tie them there so they don't swing or rest on a cup.
- **Rain**: the top half's cups drain into the hollow, and the water leaves through the bottom half. Keep the seam's plug
  up at the seam, out of the bottom of the ball.

## On the K8-PB

`balls` in [glitter-ball.json](glitter-ball.json) lists the balls, built or planned, each with its name and port.
`scripts/fpp_strings.py --apply` gives each one a string on its port, at the house's 80% and gamma 1.0, on the channels
straight after the house's in the order listed. FPP makes an overlay model of each, by the same name.

| ball           | port | channels  | place, from the street                                    |
|----------------|-----:|-----------|-----------------------------------------------------------|
| Glitter Ball 1 | 5    | 2278-2529 | Left, by the bush: 3.8 ft in from Porch Front's left end, 15.5 ft out, 2.8 ft down |
| Glitter Ball 2 | 7    | 2530-2781 | Middle, on the gravel: 7.9 ft in from the left end, 23 ft out, 4.1 ft down |
| Glitter Ball 3 | 4    | 2782-3033 | Right, by the front door: 3.1 ft in from the right end, 15 ft out, 3.4 ft down |
| Glitter Ball 4 | 3    | 3034-3285 | next season                                               |
| Glitter Ball 5 | 6    | 3286-3537 | next season                                               |
| Glitter Ball 6 | 8    | 3538-3789 | next season                                               |

The places were worked out from two photos, the lit porch corners and the balls' size giving the scale: good to about a foot,
and 2 ft for how far out the middle one is. "Down" is to the ball's middle from the eaves.

The channels belong to the place, not the port: the light data always has the left ball first, then the middle, then
the right, as seen from the street. When a ball is plugged in somewhere else, change its `port` and run the script. `place` puts it in the site's 3D model:
`feet` along the eaves from an end of a run, `out` toward the street and `drop` below the eaves,
`on` a `stake` or the `eaves`.

The channels move if a run of the house is re-strung: run the script again. Two ways to light one over a playing show, both tried 2026-12-22:

- **FPP's test mode**: `POST /api/testmode`, `RGBFill`, on the ball's channels. One colour, and it hides the models below.
- **The ball's overlay model**: a fill (`PUT /api/overlays/model/<name>/state` 1, then `/fill`), or one of FPP's effects
  (the `Overlay Model Effect` command; `WLED - Solid Glitter` is a base colour with single pixels flashing).

FSEQ effects (`FSEQ Effect Start`) didn't reach the balls while a playlist was playing.

**Levels**, judged outside at night: a whole ball at 50% (channel value 128) is plenty. 80-90% is for single pixels flashing.

## What they play

`pixelhome/balls.py` lights them, after the house's pixels in every sequence and intro:

- **A cue sheet**: a sequence's `BALLS`, a list of `(seconds, move, move, ...)`. The moves use the ball's shape (its poles, the seam,
  the rings of cups, the two pixels inside) and take their timing from the piece's own notes, by part: `toll` and `burst` ring,
  `climb` follows a tune up and down, `spin` turns stripes a step a beat, `fire`, `candle`, `snow`, `gather`, `orbit`... Every
  Christmas and Messiah piece has one.
- **As a trio**: the three play together, not alike. Phrase by phrase each has its own colour and a role (`MODES`): the notes go
  from ball to ball, a beat sweeps across them, one answers another, each takes a part, they join one by one, and at the big
  moments all three hit at once and swap colours. `conduct()` picks the role from how busy and how loud the phrase is;
  `balls.trio('together')` in a cue chooses it. They also brighten and dim with the roofline behind each one, as
  seen from across the street: the left ball goes with Porch Left and that corner, the middle one with Porch Front, the right
  one with Porch Right.
- **With the house's big hits**: in every show the biggest jumps in the roofline's brightness are found from its own frames, and all
  three balls land on them together: a short breath in, a burst from the seam to the poles, sparks on the biggest. A gentle
  piece's hits stay gentle.
- **Without a sheet** they follow the roofline behind each one: its colours and its level, with sparkles, and the same hits.
- **Dark is allowed, briefly**: a pulse needs dark after it. A ball with nothing to play for about two seconds comes up to a low glow.

It keeps to the levels above, and evens out a ball that would flash more than about three times a second.
`python -m pixelhome preview` writes a picture of the balls beside the timeline.

### Measured

Three balls, plugged into ports 4, 5 and 7 on 2026-12-22, each lit alone in FPP test mode at the ports' 80%, by the port's own
sensor (`GET /api/fppd/ports`). Expected is 45.3 mA a pixel:

| level | port 4 | port 5 | port 7 | expected |
|---|---:|---:|---:|---:|
| red        | 1.23 A | 1.20 A | 1.22 A | 1.27 A |
| green      | 1.20 A | 1.24 A | 1.26 A | 1.27 A |
| blue       | 1.25 A | 1.22 A | 1.26 A | 1.27 A |
| white 50%  | 1.81 A | 1.83 A | 1.80 A | 1.91 A |
| white 100% | 3.21 A | 3.16 A | 3.15 A | 3.81 A |

All three at full white together drew 9.5 A and no fuse tripped. Full white is about 17% under, probably voltage drop along the
lead and the string. The current doesn't show the order of the pixels: the patterns haven't been run on these ports.

## Power

A pixel draws 45 mA at full white at the 80% brightness the house runs at ([HARDWARE.md](HARDWARE.md) › Measured), so a
ball draws **3.8 A (46 W)** at full white, less whatever the lead's voltage drop takes off.

- **One ball a port**, on ports 3-8: under each port's 5.2 A eFuse.
- **Six balls**: 23 A at full white. The house is estimated at 11-17 A, so everything at full white at once is 34-40 A,
  over PSU1's 29 A. The K8-PB's one power terminal feeds all eight ports and is rated 32 A; the balls and the house's controller ends
  (7-8.5 A) would put 30-31 A through it.
- **Three balls**, this season: 9.5 A measured at full white, so everything at once is about 21-27 A, inside PSU1's 29 A.
- **In use** it's far less: the `glitter` and `sweep` patterns draw about 0.5 A a ball (3 A for six), `rows` 2 A (12 A).

Two ways to cover full white, to settle once the first ball's current is measured (#188):

1. **Dim the balls**: their ports at 35% brightness instead of 80%. Six balls then draw 10 A, and everything 21-27 A, inside
   PSU1. No rewiring, and they look about 70% as bright.
2. **Feed them from PSU2**, whose DC side isn't wired yet: each ball's 12 V from its own fuse, with the port giving only data and
   ground. 23 A of PSU2's 29 A, and the K8-PB's terminal carries only the house.

## On the bench

Tests start on a desk WLED, not the K8-PB: a Gledopto ESP32 on WLED 16.0.1, `wled-e1a984` at 192.168.86.35 (DHCP). The
ball's string goes on its first output, GPIO 16, set to 200 pixels in RGB order. Its settings, read 2026-12-19: realtime
input on, no gamma on live data, 2.5 s timeout back to its own effects.

```sh
uv run python -m pixelhome glitterball 17          # the string as far as pixel 17, which blinks: check each as it's fitted
uv run python -m pixelhome glitterball all --level 1 --loop      # the check for a finished ball: every pattern in turn
uv run python -m pixelhome glitterball burst --level 1 --loop    # any one of them, over and over
```

The [README](../../README.md#glitter-balls) lists the patterns. What to look for in `all`, in order:

1. **test**: red, green, blue, white, in that order. White the same at both poles; yellow or pink at the top means the
   voltage is sagging along the string.
2. **rows**: from each pole, 4 blue, 9 green, 13 amber, 15 red, and the two inside white. A cup in the wrong colour is wired out
   of order.
3. **wire**: pixel 1 red at the bottom pole, and a comet that goes round each ring, through the inside and on to the top pole without
   skipping.
4. **sweep**: a band that stays level all the way round as it climbs.
5. **inside, ember, burst**: the two inside, and how far they show through the cups.
6. **rainbow, glitter**: how it looks in use.

Then feel the first connector and the first few inches of wire: warm is fine, hot is not.

`--level` (default 0.2) multiplies every pattern, and `--loop` repeats until Ctrl-C. The house runs at 0.8. Each run
prints the most it should draw.

- **The ball needs its own 12 V supply** on the bench, with its ground joined to the ESP32's.
- **WLED's current limiter is on, at 6 A** (raised from 850 mA on 2026-12-19; the bench supply is 10 A). It dims anything it
  reckons draws more, and counts all 290 LEDs it's set up for. A whole ball at level 1 wants 4.8 A: WLED put `all` at 5.1 A at
  most, so nothing was dimmed.
- **WLED's own brightness multiplies `--level`.** It's 128 of 255 after a power cycle; 255 gives the level as asked.

## To check on the real ball

1. One half, open side down on a table: its width across the rims and its height.
2. The gap between the four cups at the pole: whether the cable, or a pole, goes through.
3. Whether the two halves' first rows can face each other cup to cup.

Put the results in the table above. If the size is out by more than about 10 mm, correct the model.
