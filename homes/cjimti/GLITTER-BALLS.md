# Glitter balls

Balls of clear plastic cups, open ends out, with a pixel through each cup's base. They will be props beside the
roofline, on the K8-PB's unused ports (epic #191).

**State, 2026-12-19:** the first ball exists as two halves of zip-tied cups, with no pixels in it. How many balls, where
they go and how they are held is undecided (#189).

[glitter-ball.json](glitter-ball.json) has the measurements and `pixelhome/glitterball.py` is the model.

```sh
uv run python -m pixelhome glitterball      # the numbers below, build/glitterball/model.png and wiring.png
```

## The cup

PET, the flexible plastic, clear.

| rim, outside | rim's lip | base  | height |
|-------------:|----------:|------:|-------:|
| 90.2 mm      | 5 mm      | 59 mm | 77 mm  |

The model takes the 90.2 mm as the outside of the lip, and doesn't use the lip itself.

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

One 12 V WS2811 pixel a cup, pushed in through the base from inside the ball: 82 pixels, 246 channels. One a cup is the
model's assumption; the test ball (#188) decides whether it's bright enough.

`wiring.png` numbers every cup as seen looking into each half's open side, the side the pixels go in from.

- **Top half, 1-41**: data comes in by the pole, goes round row 4, then rows 3 and 2, and ends in row 1 at the seam.
- **Bottom half, 42-82**: starts in the cup facing pixel 41 across the seam and goes back the same way, mirrored, to the
  pole.
- **At the seam**: a 3-pin plug between 41 and 42, so the ball still opens. The model has the halves' first rows facing
  cup to cup, which also gives 15 places to tie them together.
- **Cable between pixels**: neighbours are 53-60 mm apart in a straight line. Strings with 3" (76 mm) of cable between
  pixels reach with some slack; 2" (51 mm) ones don't.
- **Rain**: cups in the top half open upward and will hold water. Give each a drain hole beside the pixel, and keep
  the seam's plug off the bottom of the ball.

## Power

From the 45 mA a pixel measured on the house ([HARDWARE.md](HARDWARE.md)):

| one ball, full white | current | power |
|---|---:|---:|
| at 80% brightness, as the house runs | 3.0 A | 35 W |
| at 100%                              | 3.7 A | 44 W |

- **One ball a port.** That is under a port's 5.2 A eFuse. Two on one port would be 5.9 A at 80%, over it.
- **The supply**: PSU1 is rated 29 A and the house is estimated at 11-17 A at full white, so three balls (9 A) fit
  beside it. For more, measure first or bring in PSU2.

## To check on the real ball

1. One half, open side down on a table: its width across the rims and its height.
2. The gap between the four cups at the pole: whether the cable, or a pole, goes through.
3. Whether the two halves' first rows can face each other cup to cup.

Put the results in the table above. If the size is out by more than about 10 mm, correct the model.
