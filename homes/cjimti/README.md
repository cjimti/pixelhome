# Roofline House (`cjimti`)

759 RGB pixels along the roofline in six straight runs, FPP on a Kulp K8-PB (`fpp2.local`), rendered for
80% brightness and gamma 1.0. The controller, power, wiring and measured current are in [HARDWARE.md](HARDWARE.md).
The glitter balls, three props that play along with the roofline, are in [GLITTER-BALLS.md](GLITTER-BALLS.md).

## Shape

Every pixel sits at the same height (y ≈ 150), so the roofline is a flat outline. Seen from above,
street at the bottom (`+z` is toward the street):

```
 z=-544  ●  (free end, back)    ┌── Porch Front (107) ──┐   z=-550
         │                      │                       │
         │ Side (120)           │ Porch                 │ Porch Right (74)
         │                      │ Left                  │
         │                      │ (121)                 └────── Right (188) ──────●  z=-303
         │                      │
 z=-148  └──── Left (149) ──────┘  (the garage)
        x=-695              x=-200                   x=156                     x=778 (free end)
```

Everything is to scale: each run is on pre-drilled rail with a pixel every 2 inches, so its length is (pixels - 1) x 2
inches, and the layout is 1.657 units to the inch (3.31 units a pixel) on every run.

Two wings come forward toward the street; between them the porch is set back. Left is the garage, and its front stands
about 8 ft (156 units) forward of Right's: **the two wing fronts don't share a z**, so test for them by run name, not by
`z`. From the street the **Left** and **Right** wing fronts and the **Porch Front** read as three horizontal lines (the
farther back, the higher in the view); **Porch Left**, **Porch Right** and **Side** run away from the viewer, so they
look short and steep. The 3D player's default camera is the street view.

| segment     | nodes | runs from → to (path direction)        | length | spacing | channels   |
|-------------|------:|----------------------------------------|-------:|--------:|------------|
| Side        | 120   | (-695, -544) back → (-695, -150) front  | 394    | 3.3     | 811–1170   |
| Left        | 149   | (-693, -148) → (-202, -148)             | 490    | 3.3     | 364–810    |
| Porch Left  | 121   | (-200, -150) front → (-200, -548) back  | 398    | 3.3     | 1–363      |
| Porch Front | 107   | (-198, -550) → (154, -550)              | 351    | 3.3     | 1171–1491  |
| Porch Right |  74   | (156, -548) back → (156, -306) front    | 242    | 3.3     | 1492–1713  |
| Right       | 188   | (158, -303) → (778, -303)               | 620    | 3.3     | 1714–2277  |

- **Path** (`G.path`, `G.pd`, `G.pi`): one continuous line, 2512 units, starting at the free back
  end of Side and ending at the free right end of Right. Path index ranges: Side 0–119, Left 120–268,
  Porch Left 269–389, Porch Front 390–496, Porch Right 497–570, Right 571–758.
- **Corners** (90° turns), by path index: 119|120 Side→Left (front-left corner of the house),
  268|269 Left→Porch Left, 389|390 Porch Left→Porch Front (back-left of the porch), 496|497
  Porch Front→Porch Right (back-right of the porch), 570|571 Porch Right→Right.
- **Path indices move when a run is re-strung** (every run went from 3" to 2" spacing, one at a time,
  from 2026-11-21 to 2026-12-13). Never write a path index as a number: use `G.first(name)`, `G.last(name)`, `G.mid(name)` and
  `G.corners`, or distances. Lengths and distances don't change.
- **Two free ends**: path index 0 (back of Side, level with the back of the porch) and 758 (right
  end of Right). Things can enter or leave the house there.
- **Channel order is not path order**: Porch Left is wired first. Always address pixels through
  `G.seg`, `G.path` or positions, never by raw index arithmetic.
- **Spacing is the same on every run** (3.31 units, 2 inches), so effects move evenly whether they count distance
  (`G.pd`, `G.pos`) or path index. Still use distance: it survives a change of pixel count.
- **Symmetry is loose**: Left ↔ Right and Porch Left ↔ Porch Right pair up in the street view, but Right is longer than
  Left (620 to 490) and Porch Left longer than Porch Right (398 to 242). Mirror by each run's own span (`G.span_u`), not
  by x or distance. The porch's middle is x ≈ -22, the whole house's x ≈ 41. Side has no partner (it is the house's left
  flank).

## Power and comfort

- Full white on all 759 pixels for long stretches is hard on the supply and on the neighbours. Keep
  full-house white to moments.
- Avoid sustained strobing (more than about 3 full-house flashes per second for more than a couple
  of seconds).
- All-night loops play as composed: a soft loop costs a few cents a night (HARDWARE.md › Measured). By day the
  house doesn't need lighting and the sun washes out anything dim, so the daytime loop is a few pixels at a time at
  full level, flashing on and off crisply.
