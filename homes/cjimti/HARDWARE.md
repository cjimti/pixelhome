# Hardware (`cjimti`)

The gear behind the roofline, as installed. The shape, segments and channel map are in [README.md](README.md); this
file is the controller, power, wiring and what it measures. Keep it current when the hardware changes.

## Controller: Kulp K8-PB at `fpp2.local`

- **Board**: [Kulp K8-PB](https://kulplights.com/manuals/boards/k8-pb/) rev 2.5 on a PocketBeagle 2, running FPP
  10.6. Web UI and API over plain http (`http://fpp2.local`, no https). On Wi-Fi.
- **Ports**: 8 pixel ports (BBB48String), each behind its own eFuse that trips at about 5.2 A. Kulp rates a port at
  800 pixels of data; power, not data, is the limit here. The board has **no reverse-polarity protection**. On rev 2.5
  port 2's enable is always on. Board input V+ 5-18 V, on one terminal that feeds all 8 ports and that Kulp rates at 32 A.
- **Storage**: FPP boots from the board's built-in storage (`mmcblk0`, about 64 GB, 47 GB free). A 128 GB microSD sits
  in the slot (`mmcblk1`) unused; FPP's storage page calls it "eMMC". FPP 10.4's Flash Copy/Create can't write it
  (its PocketBeagle 2 profile only targets `mmcblk0`).
- **Audio**: no sound card (output "Dummy"). Music reaches the street from the site's Live page and the QR code.
- **Live mode**: pushes to `live.pixelhome.app` from fpp2.
- **Provisioning**: everything on fpp2 comes from this repo (`scripts/fpp_sync.py --apply`); nothing is changed on the
  device by hand. Backups of its settings are kept off-repo. The exception is the pixel ports' virtual strings
  (name, pixel count, start channel, 80%, gamma 1.0 per run, as in the table below and `home.json`, no null
  nodes): `fpp_sync` doesn't write them. `scripts/fpp_strings.py --apply` sets each string's pixel count and start
  channel from `home.json`, and clears any null nodes, when
  a run's count changes, and writes the glitter balls' strings from `glitter-ball.json` (see [Re-stringing a run](#re-stringing-a-run)), after the sync has put FSEQs with the new
  channel count on the player.
- **Settings**: brightness 80% on both ports, gamma 1.0. Sequences are rendered for that.

### Lights running fast (FPP 10.5)

On 2026-12-13 fpp2 played the lights too fast: each show ended seconds before its music, and by evening the program was
about 15 minutes ahead of its published times (#181). The cause is a bug in FPP 10.5,
[FalconChristmas/fpp#3248](https://github.com/FalconChristmas/fpp/issues/3248): a race can start a second channel
output thread, and both push frames until `fppd` restarts. FPP's master has the fix (`1dd7a7991`); no release did yet.

- **Workaround, on since that night**: `alwaysTransmit` = 1 (`PUT /api/settings/alwaysTransmit`, then restart `fppd`).
  The output thread then runs all the time instead of starting again for each sequence. Over the next 15 minutes every
  piece ran at 0.9999-1.0000 of real time. It is a reading of FPP's source, not a proven cure: if the lights run fast
  again, restart `fppd`, which clears it. fpp2 has run 10.6, which has
  the fix, since 2026-12-23 (45 s of playback took 45 s that day); set this back to 0 after a good full night on it.
- **To check**: `GET /api/fppd/status` twice, a minute apart in one sequence; `seconds_played` should move a minute.
  Do it after every FPP update, settings change or restart.
- **To rejoin a night's program**: "Start Playlist At Item" counts the playlist's own blocks from 1, not the songs
  inside them. A playlist started by hand holds the scheduler off until it ends.

## Pixels and ports

759 12 V WS2811 pixels in six runs, all at 2" spacing on the metal rail (see
[The move to 2" spacing](#the-move-to-2-spacing)). The controller sits centrally, at the back-left corner of the porch;
two ports carry the house, ports 3-8 are for the [glitter balls](#glitter-balls), one each,
all set up on fpp2 since 2026-12-22; three balls are built this season, the rest come next season.

| port | runs, in data order                              | pixels | channels | power injection                                |
|-----:|--------------------------------------------------|-------:|----------|------------------------------------------------|
| 1    | Porch Left (121), Left (149), Side (120)         | 390    | 1-1170   | far end (back end of Side), 5 A fuse; on since 2026-12-13 |
| 2    | Porch Front (107), Porch Right (74), Right (188) | 369    | 1171-2277 | far end (free end of Right), 5 A fuse; on since 2026-11-29 |

Each port is fed from both ends: the controller end through the port's eFuse, the far end
through its own 5 A fuse.

Each port starts with a Falcon F-Amp between the controller and its first run, added with the K8-PB. It amplifies
the data for the long lead without taking a pixel's worth of it, so it is not a null pixel: the port's first virtual
string has no null nodes (set as 1 null node on 2026-11-21, which put every pixel one place along; cleared
2026-11-22).

All 8 ports are wired out, one 18 AWG 3-conductor cable each (V+, data, ground). On the board the port terminals
are two rows of four, numbered down each column: port 1 top left, port 2 below it, port 3 top of the second column,
and so on. The port glands in the box's front wall are two rows of four: ports 1-4 on the row nearer the lid, 5-8 on
the row nearer the ground, left to right.

## Power

- **Supplies**: 2x Mean Well LRS-350-12 (12 V, 29 A, 348 W).
  - **PSU1** feeds the K8-PB and both far-end injections.
  - **PSU2** is mounted with AC in, DC outputs not wired yet (reserved for injection).
- **AC**: a 16 AWG 3-conductor cord comes in through its own gland to PSU2 (on the right), and a jumper of the same
  cord carries L, N and ground across to PSU1.
- **Fuses**: a Faststorm 6-way blade fuse block (85 x 88 mm), used without its cover. It has the negative nut at the
  top, two negative bus bars of three screws under it, three rows of two fuse slots, each slot with its own output
  screw on the outer edge, and the positive nut at the bottom. PSU1's 10 AWG V+ lands on the positive nut and V- on
  the negative nut. The two injection lines use 5 A fuses in the left slots of the first two rows and leave from those
  rows' left screws. Their negatives come off the left bus bar. The other four slots are empty.
- **Wire**: 10 AWG for PSU1's V+/V- to the K8-PB, PSU1's V+/V- to the fuse block, and the V- jumper between PSU1
  and PSU2. The AC cord and its jumper are 16 AWG. The port cables and port 2's injection line are 18 AWG, and
  port 1's injection line is 16 AWG (a new direct run, 2026-12-13); see
  [Wire and connectors](#wire-and-connectors).
- **Voltage**: the supply reads 12.1-12.2 V (multimeter and FPP's VIN sensor).

## Wire and connectors

What the runs are made of, so repairs and extensions match.

| use | product |
|---|---|
| port cables (V+, data, ground) and most runs so far | NAOEVO 18 AWG 3-conductor, stranded tinned copper, PVC jacket |
| power runs, including port 2's injection line | CONEPY 18 AWG 2-conductor (18/2), stranded tinned copper, PVC jacket |
| long leads from here on (port 1's injection line; the right-side lights' 25-30 ft lead) | 16 AWG |
| 3-pin plugs (V+, data, ground) | [Nilight 3-pin](https://www.amazon.com/dp/B0B615GJJ4) waterproof pigtails: PA66 housing, rubber seals, pre-crimped 16 AWG tinned copper leads, 10 A, -10 to +80 °C, rain-proof but not for submersion |
| 2-pin plugs (power) | [BFXM 2-pin](https://www.amazon.com/dp/B0DCJS59LF) waterproof pigtails: IP65, H62 brass terminals, 16 AWG leads, -40 to +105 °C |
| splices | haisstronica solder-seal connectors, 18-16 AWG (green) |

The pixel strings come with JST connectors that aren't waterproof, and every run is a custom length, so each end is
cut and spliced onto one of these pigtails. The F-Amps are bare wire. The flat plugs tuck behind the rail
more easily than round pixel plugs, and they're sturdier.

Mixing gauges is fine. The thinnest wire on a port (18 AWG) carries the port's 5.2 A eFuse limit, and voltage drop
adds up per foot of each gauge, so a short 18 AWG tail on a long 16 AWG lead drops about as little as 16 AWG all the
way.

- Colours: red is V+, black is V- (ground), blue is data, on the 3-pin pigtails, and red and black on the 2-pin ones.
  Keep it that way at every splice: the K8-PB has no reverse-polarity protection.
- Other vendors sell connectors that look the same with the colours in a different pin order. They can't mix with
  these without colour exceptions, so reorder from the same listings and check a new batch's pin order against a
  known-good plug before using it.
- Keep plugs off the ground and out of standing water, with a drip loop before each one: they are rated for rain,
  not for sitting in a puddle.

## Enclosure

QILIPSU IP66 PC/ABS box (UL 94 V-0). Everything is on its mounting plate: the K8-PB, the fuse block and both
supplies. The box sits on the ground with the lid on top; every cable enters through glands in one side wall.

From the maker's dimension drawing (mm, ±2):

| | width x height x depth |
|---|---|
| outside, body                      | 415 x 315 x 183 |
| outside, with hinges and latches   | 425 x 340       |
| inside, at the base                | 382 x 282       |
| mounting plate                     | 371 x 271 x 4.5 |

- Inside height is 165 from the floor to the lid, so about 160 above the plate; the base's rim is 101 above the plate.
  Walls 3.5.
- Plate holes (and the matching Φ4.2 bosses inside the box) sit on two patterns: 359 x 259 and 300 x 199.

Keep it closed. The old controller (a Raspberry Pi 4 with a Falcon PiCap V2 at `fpp.local`) died on 2026-11-13
after rain reached it through an open side of its case: USB, Wi-Fi, Ethernet and the PiCap's I2C all failed. It is
retired; its SD card is fine.

## Measured

On fpp2 with brightness 80%, no injection on either port, 2026-11-21 (FPP test mode, RGB fill of the whole house at
each channel level; currents from the K8-PB's port sensors, `GET /api/fppd/ports`):

| channel level | port 1 (261) | port 2 (276) | both   | at the pixels |
|--------------:|-------------:|-------------:|-------:|--------------:|
| 0 (dark)      | 0.03 A       | 0.04 A       | 0.07 A | 1 W           |
| 10%           | 1.13 A       | 1.13 A       | 2.26 A | 27 W          |
| 20%           | 1.73 A       | 1.75 A       | 3.48 A | 42 W          |
| 30%           | 2.18 A       | 2.18 A       | 4.36 A | 53 W          |
| 40%           | 2.55 A       | 2.54 A       | 5.10 A | 62 W          |
| 50%           | 2.85 A       | 2.82 A       | 5.68 A | 69 W          |
| 60%           | 3.11 A       | 3.09 A       | 6.20 A | 75 W          |
| 70%           | 3.34 A       | 3.32 A       | 6.65 A | 80 W          |
| 80%           | 3.55 A       | 3.54 A       | 7.09 A | 86 W          |

VIN stayed at 11.9-12.3 V. Idle is about 0.13 mA a pixel. The whole-house curve flattens (10% already draws a third
of 80%) because the runs starve without injection, not because the pixels do: the first 20 pixels of port 1 alone,
with no drop to speak of, draw in a straight line.

| channel level | 10% | 20% | 40% | 60% | 80% | 100% |
|--------------:|----:|----:|----:|----:|----:|-----:|
| per pixel     | 5.1 mA | 8.9 mA | 18.0 mA | 26.7 mA | 36.6 mA | 45.3 mA |

So a pixel draws about **45 mA at full white** with the 80% brightness (15 mA a channel), linear in the channel value,
plus 0.13 mA idle. Low loads follow that exactly: the night loops measured 0.18 A (Candlelight), 0.22 A (Food Coma)
and 0.57 A (Amber Waves), and Daylight 0.24 A, each within 0.01 A of `0.07 A + 15 mA x the sum of channel values`.
That rule holds for low loads and short runs only. On a whole run the voltage sags and the pixels draw far less: 261
pixels at 80% drew 3.55 A, not the 9.5 A the rule gives. [Full-white estimates](#full-white-estimates) has the figures
to plan around.

### Port 2 fed from both ends

2026-11-29, port 2 at 369 pixels (Porch Front 107, Porch Right 74, Right 188) with its far-end injection connected,
brightness 80%. FPP test mode filled channels 901-2007 (port 2's then) with white at each level over the night's playlist, which kept
playing underneath. The port sensor meters only the controller end; the whole run is the per-pixel figure above times
369.

| channel level | port 2, controller end | whole run at 45 mA/pixel | controller end's share |
|--------------:|-----------------------:|-------------------------:|-----------------------:|
| 0 (dark)      | 0.01 A                 | 0.05 A                   |                        |
| 10%           | 0.91 A                 | 1.9 A                    | ~48%                   |
| 20%           | 1.49 A                 | 3.3 A                    | ~45%                   |
| 40%           | 2.34 A                 | 6.6 A                    | ~35%                   |

The share column assumes the whole run draws its full 45 mA a pixel, which it doesn't, so it understates the controller
end. The injection end's current isn't metered. The estimate below puts it at 1.3-2.4 A at the 40% fill; a DC clamp on
its red wire during the same fills would settle it (#109).

### Port 1 fed from both ends

2026-12-13, port 1 at 390 pixels (Porch Left 121, Left 149, Side 120), the day its far-end injection was connected (on a new 16 AWG line),
brightness 80%, white on the whole port at each level in FPP test mode. With Side alone at 40%, connecting the injection
took the controller end from 0.84 A to 0.46 A and the pixels got visibly brighter.

| channel level          | 0 | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% |
|------------------------|--:|----:|----:|----:|----:|----:|----:|----:|----:|
| port 1, controller end | 0.02 A | 0.97 A | 1.57 A | 2.01 A | 2.40 A | 2.70 A | 2.94 A | 3.17 A | 3.42 A |

No eFuse tripped, and 40% read the same again afterwards, so the injection fuse held too.

### Full-white estimates

A voltage-drop model of a port (a lead, an even resistance per pixel, pixels that draw less as their voltage falls, and
an injection line of its own resistance), fitted to the single-ended and both-ends tables above, matches the readings
to about 0.15 A. The ranges cover every set of resistances that fits. Nothing here has been measured at full white, and the
injection end is inferred from the controller end.

| full white on every pixel of the port | controller end | injection end | total | 45 mA x pixels |
|---------------------------------------|---------------:|--------------:|------:|---------------:|
| port 1 (390), controller end only         | 4.0-4.9 A | -         | 4.0-4.9 A | 17.7 A |
| port 1 (390), both ends (today)           | 3.5-4.1 A | 1.7-4.8 A | 5.4-8.8 A | 17.7 A |
| port 2 (369), both ends (today)           | 3.4-4.4 A | 2.0-4.2 A | 5.6-8.6 A | 16.7 A |

So the house draws about 11-17 A (130-210 W) at full white: within one LRS-350-12, and each end under its 5.2 A eFuse or
5 A fuse. Thicker wire or shorter leads would raise the current.

The heaviest show moments on the first full night (2026-11-14, Das Rheingold's finale): port 1 3.8 A peak and 2.4 A
average over Entry into Valhalla, port 2's controller end 3.0 A peak. No eFuse trips. The catalog does reach full
white on every run (GD03 Dawn holds it for a second).

Temperatures in the closed box: PocketBeagle SoC 57-69 °C, K8-PB board 39-52 °C, CPU under 10%. In direct afternoon
sun on a mild day (2026-11-21, about 21 °C / 70 °F outside, Daytime Loops playing, CPU 3%): SoC 71.5 °C, board
53.6 °C. Nearly all of that is the sun. The PocketBeagle 2 Industrial is rated to a 105 °C junction; shade or vent
the box if the SoC passes about 80 °C.

## Living room trees

Three Christmas trees indoors on their own controller, not yet part of the show (epic #173). Their layout is
[trees.json](trees.json) (`pixelhome/trees.py` reads it).

- **Controller**: Gledopto ESP32 running WLED 16.0.1, `wled-bf3648` at 192.168.86.72 (DHCP), on the same Wi-Fi as
  fpp2. Three WS281x RGB outputs in this order: Large 200 pixels (GPIO 16), Medium 120 (GPIO 4), Small 100 (GPIO 2).
- **Strings**: each starts at the bottom of its tree and spirals up to the tip.
- **WLED settings**: brightness 38/255 for its own effects, current limiter off. Realtime input on (E1.31 universe 1
  and DDP), no gamma on live data, live data not scaled by WLED's brightness, 2.5 s timeout back to its own effects.
- **Driving them from a script**: `uv run python -m pixelhome trees PATTERN` streams a test pattern (`trees`, `sweep`,
  `chase`, `off`) over DDP from this machine; `--level` (a PWM multiplier, default 0.2, at most 0.5) is the only
  brightness, since WLED doesn't scale live data and its limiter is off. `trees model` draws the model to
  `build/trees/model.png`.

## Glitter balls

Six plastic-cup balls with a pixel in every cup, one each on ports 3-8 (epic #191). All six ports' strings are
set on fpp2; three balls this season, the rest next season. Six at full
white need more than PSU1 has left:
[GLITTER-BALLS.md](GLITTER-BALLS.md) has the build, the wiring order and the power budget.

## The move to 2" spacing

The rooflines went from 3" to 2" spacing on a new metal rail, a run at a time, from 2026-11-21 to 2026-12-13: 501 pixels
became 759, about 1.5x.

| run         | at 3" | at 2" | done       |
|-------------|------:|------:|------------|
| Porch Front |    71 |   107 | 2026-11-21 |
| Porch Right |    49 |    74 | 2026-11-22 |
| Porch Left  |    82 |   121 | 2026-11-28 |
| Right       |   120 |   188 | 2026-11-29 |
| Left        |    98 |   149 | 2026-12-12 |
| Side        |    81 |   120 | 2026-12-13 |

It runs on the same two ports and one supply. By the [full-white estimates](#full-white-estimates) that stays under the
fuses. Voltage drop is what keeps it there, at the cost of dimmer, warmer pixels far
from a feed at full white. Earlier versions of this file multiplied 45 mA by every pixel (about 8 A an end) and called
for a cap before injection; check the injection end with a clamp before deciding whether one is needed (#109). If part
of a run looks starved, PSU2 is there for injection; ports 3-8 are going to the glitter balls. Data
is well inside the 800-pixel port rating.

## Re-stringing a run

The layout is to scale: (pixels - 1) x 2 inches of rail is the length of every run in `home.json`, at 1.657 units an
inch. This section is for a new spacing on the same rail. A run that gets longer or shorter needs its ends moved in
`home.json` too (and the runs after it), and `house.obj` with them.

A run re-strung at a new spacing keeps its ends, so lengths and distances don't change and neither do the pieces: they place
things by run name, distance and `G.first/last/mid/corners`, and fill in the new pixels on the next build. A few
soundtracks take timings from pixel counts (a scan that laps `G.N` pixels, or a score that replays render()'s draws
sized by `G.N`), so those MP3s are re-rendered. In order:

1. `python -m pixelhome restring "<run>" <count>`: `home.json`'s count, every start channel after it and the total.
   It prints the new channels, path indices, corners and spacing.
2. `uv run --group audio python -m pixelhome music --stale`: re-renders the soundtracks whose score cues changed
   (`--check` only lists them). `homes/cjimti/audio/cues.json` keeps the cues each MP3 was made from.
3. The counts in [README.md](README.md) (shape, segment table, path indices, corners, free end), this file (pixels,
   port table, the run table, power numbers) and `site/about/hardware/` (`index.html`, `box.js`): use the table `restring`
   printed.
4. `make verify`, then `python3 scripts/fpp_sync.py --apply`: every FSEQ goes onto the player at the new channel
   count.
5. `python3 scripts/fpp_strings.py --apply`: the port strings from `home.json`, with no null nodes (dry run without
   `--apply`), and fppd restarts. If a file was playing during the sync it wasn't replaced: stop the player
   (`/api/playlists/stop`), sync again, then restart fppd. Walk the house with a test pattern: the run's last pixel and the first of the next.
6. Commit, PR, and a patch release, so the site's pages and 3D model show the new count.

## Open

- **The injection ends' current** (#109): both far-end injections work (port 2's since 2026-11-29, port 1's since
  2026-12-13), but only the controller ends are metered. A DC clamp on an injection line's red wire during a bright
  scene gives the rest: under about 4 A, no cap is needed.
- **Connecting an injection line**: in November, connecting either line made the far half of its port go dark, with
  either polarity. Port 1's was the line itself: a new direct 16 AWG run replaced it on 2026-12-13 and works. If it
  happens again, unplug it and check:
  1. Injection unplugged at the run: its far-end plug should read about 12.1 V, red to black.
  2. If not: the fuse's output screw should read 12 V to the negative nut, red should leave from that screw and black
     from the bus bar, and the 5 A fuse should have continuity.
  3. PSU1 off, line unplugged at both ends: the two conductors should be open to each other.
  Connect it with the run lit in steady white (FPP test mode) while watching the port's current (`GET
  /api/fppd/ports`, `ma`): it should drop as the far end takes a share. A jump of amps is a short: unplug at once.
