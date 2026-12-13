# Roofline House (`cjimti`)

759 RGB pixels along the roofline in six straight runs, FPP on a Kulp K8-PB (`fpp2.local`), rendered for
80% brightness and gamma 1.0. The controller, power, wiring and measured current are in [HARDWARE.md](HARDWARE.md).

## Shape

Every pixel sits at the same height (y ≈ 150), so the roofline is a flat outline. Seen from above,
street at the bottom (`+z` is toward the street):

```
 z=-637  ●  (free end, back of the house)
         │
         │ Side (120)           ┌──── Porch Front (107) ───┐   z=-569
         │                      │                          │
         │                      │ Porch                    │ Porch
         │                      │ Left                     │ Right
         │                      │ (121)                    │ (74)
         │                      │                          │
 z=-147  └──── Left (149) ──────┘                          └──── Right (188) ────●  z=-191
        x=-596              x=-196                     x=152                 x=629 (free end)
```

Two wings come forward toward the street; between them the porch is set back about 420 units.
From the street the **Left** and **Right** wing fronts and the **Porch Front** read as three
horizontal lines (the porch one farther away and higher in the view); **Porch Left**, **Porch
Right** and **Side** run away from the viewer, so they look short and steep. The 3D player's default
camera is the street view.

| segment     | nodes | runs from → to (path direction)        | length | spacing | channels   |
|-------------|------:|----------------------------------------|-------:|--------:|------------|
| Side        | 120   | (-596, -637) back → (-596, -146) front  | 490    | 4.1     | 811–1170   |
| Left        | 149   | (-595, -148) → (-195, -148)             | 400    | 2.7     | 364–810    |
| Porch Left  | 121   | (-196, -151) front → (-196, -565) back  | 414    | 3.4     | 1–363      |
| Porch Front | 107   | (-194, -569) → (150, -569)              | 344    | 3.2     | 1171–1491  |
| Porch Right |  74   | (152, -565) back → (152, -196) front    | 368    | 5.0     | 1492–1713  |
| Right       | 188   | (153, -191) → (629, -191)               | 476    | 2.5     | 1714–2277  |

- **Path** (`G.path`, `G.pd`, `G.pi`): one continuous line, 2512 units, starting at the free back
  end of Side and ending at the free right end of Right. Path index ranges: Side 0–119, Left 120–268,
  Porch Left 269–389, Porch Front 390–496, Porch Right 497–570, Right 571–758.
- **Corners** (90° turns), by path index: 119|120 Side→Left (front-left corner of the house),
  268|269 Left→Porch Left, 389|390 Porch Left→Porch Front (back-left of the porch), 496|497
  Porch Front→Porch Right (back-right of the porch), 570|571 Porch Right→Right.
- **Path indices move when a run is re-strung** (every run went from 3" to 2" spacing, one at a time,
  from 2026-11-21 to 2026-12-13). Never write a path index as a number: use `G.first(name)`, `G.last(name)`, `G.mid(name)` and
  `G.corners`, or distances. Lengths and distances don't change.
- **Two free ends**: path index 0 (back of Side, the farthest pixel from the street) and 758 (right
  end of Right). Things can enter or leave the house there.
- **Channel order is not path order**: Porch Left is wired first. Always address pixels through
  `G.seg`, `G.path` or positions, never by raw index arithmetic.
- **Spacing differs by run** (2.5 to 5.0 layout units, though every run is at 2" on the house). Effects defined
  in distance (`G.pd`, `G.pos`) look even across runs; effects defined per pixel index squash or stretch from run
  to run.
- **Symmetry**: the facade is roughly mirror-symmetric about x ≈ 16: Left ↔ Right, Porch Left ↔
  Porch Right. Side has no partner (it is the house's left flank).

## Power and comfort

- Full white on all 759 pixels for long stretches is hard on the supply and on the neighbours. Keep
  full-house white to moments.
- Avoid sustained strobing (more than about 3 full-house flashes per second for more than a couple
  of seconds).
- All-night loops play as composed: a soft loop costs a few cents a night (HARDWARE.md › Measured). By day the
  house doesn't need lighting and the sun washes out anything dim, so the daytime loop is a few pixels at a time at
  full level, flashing on and off crisply.
