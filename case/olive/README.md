# Olive wood case (MX, wireless, no trackpad)

A solid-wood case for the Sofle RGB v2.1 PCB, designed to be cut from olive wood on a small CNC router with one 1/8" end mill. It replaces the printed V21 case of the upstream project. Both halves are exact mirrors, both get an OLED and an encoder spot, and there is no trackpad.

| Left half: case + plate + hood | Hood, from below |
| --- | --- |
| ![left](renders/olive_left_assembled.png) | ![hood](renders/olive_left_hood_underside.png) |
| **Right half (mirror)** | **Plan and section, left half** |
| ![right](renders/olive_right_assembled.png) | ![plan](renders/olive_left_plan_section.png) |

## Parts per half

| Part | Material | Made by | File |
| --- | --- | --- | --- |
| Case | olive, one block, 20 mm finished | CNC, 2.5D from the top, plus 5 counterbores from below | `out/sofle_olive_<side>_case.step` |
| Hood (lid over the controller and OLED) | olive, 11.5 mm finished | CNC, everything from the underside | `out/sofle_olive_<side>_hood.step` |
| Switch plate | 1.5 mm aluminium (or 1.6 mm FR4) | laser / waterjet / PCB fab | `out/sofle_olive_<side>_plate.dxf` and `.step` |
| Whole half, for checking | case, hood, plate, PCB, standoffs, battery | - | `out/sofle_olive_<side>_assembly.step` |

STL copies of each part are in `out/` for previews or a test print. Coordinates are the upstream case frame (z = 0 at the desk), so the STEP files line up with the PCB from the KiCad file.

## Why it looks like this (what changed from the printed V21 case)

Wood is not plastic: it can't flex, it can't hold thin walls or heat-set inserts, it moves with the seasons, and a router bit can't cut a sharp inside corner. So:

| V21 (printed) | Olive case | Why |
| --- | --- | --- |
| Walls 1.2 to 2.2 mm, 0.85 mm roofs over stand pockets | Walls 6.5 mm at the thinnest, every pocket floor 3 mm or more | Olive is dense and strong but checks (cracks) along the grain in thin sections |
| Edge snap fingers that click the plate into the wall | Plate screwed to 5 brass M2 standoffs | Wood doesn't spring back; a snap would crack or wear |
| Heat-set inserts in printed bosses | Standoffs held by M2 screws from below, through counterbores | No threads in the wood at all, and the parts come apart again cleanly |
| Plate 0.25 mm from the wall | Plate, PCB and keycaps 1.6 mm from the wall | The wood can swell across the grain without pinching the plate, and 1.6 mm is the radius of a 1/8" bit, so every cavity corner is cut round by the tool itself |
| Low-profile switches and caps, case built around them | MX switches and MX keycaps | The PCB, hot-swap sockets and the 5.0 mm plate height were already MX standard; only the caps and the plate thickness (1.5 mm) change |
| Trackpad wing on the right half, OLED only on the left | No trackpad; both halves are mirrors with an OLED and encoder spot | Your request; the right half now matches the stock Sofle |
| Tenting stand pockets under each half | Flat bottom with rubber feet | Pocket roofs that thin are not possible in wood; tenting can be added later with a separate wedge |
| Printed hood fused to the keyplate | Separate wooden hood, held by 4 x 2 mm magnets | You can lift it off to reach the reset button, the controller and the OLED |

## Stack (z from the desk, mm)

| | z |
| --- | --- |
| battery pocket floor (3.0 mm wood under it) | 3.00 |
| battery 603040 (6.0 thick) | 3.00 .. 9.00 |
| main cavity floor | 8.45 |
| hot-swap sockets | 9.50 .. 11.35 |
| PCB | 11.35 .. 12.95 |
| plate (1.5) | 16.45 .. 17.95 |
| case wall top (2.0 above the plate) | 19.95 |
| hood: bottom on the plate / pocket roof / top | 17.95 / 26.45 / 29.45 |

The standoffs are 8 mm long, from the cavity floor to the plate underside, and pass through the 4.1 mm PCB holes. The PCB hangs from the switches (it is not clamped), as in the stock Sofle.

## Machining

**Stock per half:** case about 170 x 138 x 23 mm rough, planed to 20 mm. Hood about 40 x 66 x 14 mm rough, planed to 11.5 mm. Two halves need two case blanks; olive boards that wide are less common, so a glued-up blank (two boards, matched grain) is fine.

**Grain:** run the grain along x, the long side of each half. Quarter-sawn olive moves about half as much as flat-sawn. Avoid the pith and any end checks. Let the wood reach about 8 to 10 % moisture content in your room before cutting.

**Tool:** everything is designed for one 1/8" (3.175 mm) flat end mill; the cavity is 11.5 mm deep, so the bit needs at least 13 mm of flute or a reduced shank. A 2 mm round-over bit gives the top edge shown in the model (it is in the STEP as a fillet, so a ball or round-over toolpath can follow it, or do it by hand).

**Case, setup 1 (top face up):**
1. Face to 19.95 mm.
2. Cavity pocket to z 8.45 (11.5 deep). Rough it with 1 mm left on the walls, let the part rest for a day or two, then finish. Olive releases stress when this much is removed, and the second pass takes out the movement.
3. Battery pocket to z 3.0, pin relief pockets (under the controller sockets and the encoder lugs) to z 6.95.
4. Hood step: lower the wall under the hood footprint to z 17.95. USB-C notch in the back wall down to z 11.43.
5. Magnet pockets: 3 x d4.2, 2.2 deep, in the lowered wall.
6. Drill the 5 standoff holes d2.8 through.
7. Outer profile to full depth with tabs, then the top round-over.

**Case, setup 2 (bottom face up):** counterbores d5.6, 4.95 deep, on the 5 holes (3.5 mm of wood stays under each standoff). Locate on the d2.8 holes with 2.8 mm pins, or skip the setup and use a 5.5 to 6 mm brad-point or Forstner bit on a drill press, centred on the through holes.

**Hood, one setup (underside up):** the hood's top face is the planed face of the board. Pocket to 8.5 deep, the window rebate 1.0 deeper, the OLED window through, the USB-C notch, 3 magnet pockets, then the profile. Round over the top edge (1.5 mm) by hand or with a second, flipped setup.

**Feeds (a starting point, not tested in olive):** olive is about as hard as hard maple or harder, and oily, so it burns if the bit dwells. For a 2-flute 1/8" carbide bit: around 18,000 rpm, 0.025 mm per tooth (about 900 mm/min), 1.0 mm depth per pass, climb finishing passes. Make a test cut in an offcut first.

**Finish:** oil (tung, Danish or a hardwax oil) on every face, inside included, so both sides take up and lose moisture at the same rate. Olive darkens to honey and gold with time.

## Plate

`out/sofle_olive_<side>_plate.dxf`: 1:1, mm. 14.0 mm MX switch holes, the encoder opening, the controller/OLED/reset opening under the hood, and 5 x d2.2 holes. Countersink the 5 holes on the top face, 90 degrees to d4.0 (by hand with a countersink bit is fine), for M2 countersunk screws: at TH3 and TH5 there is only 1.67 mm of room to the MX top housings, so a button head would touch them.

- 1.5 mm aluminium 5052 (laser or waterjet services cut this from the DXF) is the best fit for MX clips.
- 1.6 mm FR4 from a PCB fab also works with most MX switches; upload the DXF as the board outline.
- A 3D-printed plate (from the STL) is fine for a first fit test.
- 1.5 mm PP (polypropylene) or POM gives a softer, deeper sound. Mill it from the CNC plate below.

**CNC plate:** `out/sofle_olive_<side>_plate_cnc.step` and `.dxf` are the same plate with a dogbone in every sharp inside corner, so a 1/8" (3.175 mm) end mill cuts the switch holes square enough for MX. Each dogbone is a 3.175 mm circle through the corner and cuts at most about 0.5 mm past the edge, only near the corners; the middle 8 mm of each switch-hole edge, where the MX clips sit, stays at 14.0 mm. Two switch holes next to the controller opening were 0.07 mm from it, too thin to mill, so in the CNC plate they open into it; the clips are on the other edges, so the switches still hold. Drill the 5 screw holes 2.2 mm and countersink them by hand. Order: screw holes, switch holes, the other openings, the outline last. For PP: a sharp single-flute (O-flute) plastic bit, a fast feed and shallow passes, so it cuts chips instead of melting; test on scrap first. Hold the sheet with double-sided tape on a flat spoilboard.

## Hardware per half

| Part | Qty |
| --- | --- |
| M2 female-female standoff, 8 mm, round <= 3.5 mm or hex 3.2 mm | 5 |
| M2 x 6 screw + M2 washer (OD 5), from below into the standoffs | 5 each |
| M2 x 5 countersunk screw (DIN 965), plate into the standoffs | 5 |
| Neodymium disc magnet 4 x 2 mm (one in the case, one in the hood per spot) | 6 |
| Clear acrylic or glass, 1 mm, 11.0 x 28.6 mm (optional OLED window) | 1 |
| Rubber feet, about 8 mm | 4 to 6 |

The full parts list for the build is in [BOM_olive.md](../../BOM_olive.md).

## Assembly

1. Glue the magnets into the case and the hood (CA or epoxy). Check the polarity: each hood magnet must attract the case magnet under it.
2. Screw the 5 standoffs to the cavity floor with M2 x 6 screws and washers from below. The floor holes are 0.4 mm oversize on purpose; leave the screws firm but not cranked, so the wood can move.
3. Stick the battery into its pocket (thin double-sided foam tape) and solder it to B+ / B- (red to B+). Trim THT pins to 2.5 mm or less under the PCB.
4. Switches into the plate, then press the plate and switches onto the PCB's hot-swap sockets.
5. Lower the PCB and plate into the case: the standoffs pass through the PCB holes and the plate rests on them. Fix the plate with the 5 countersunk M2 x 5 screws.
6. Plug the nice!nano and the OLED into their sockets through the opening in the plate (with the switches in place you can't reach them from below).
7. Put the hood on. Lift it off to reach the reset button or to swap the controller.

## Regenerate and check

```bash
pip install cadquery shapely numpy trimesh networkx scipy matplotlib
cd case/olive
python build_olive.py    # writes out/*.step, *.stl, *.dxf and out/build_report.json
python check_olive.py    # 64 checks against the PCB, MX envelopes and machining rules
python render_olive.py   # writes renders/*.png
```

Every dimension is in `params_olive.py`. The PCB outline, holes and key positions are read from the Sofle RGB v2.1 KiCad file in `case/v12/fit-check/ref/`, so keep that folder. Tested with Python 3.13 and CadQuery 2.8.

`check_olive.py` covers: valid single solids; room for trimmed pins and the battery; plate height for MX; wall thickness; every pocket corner reachable with the 1/8" bit; PCB, plate and MX keycaps inside the cavity with their gap; keycaps clear of the hood; controller, OLED, OLED header and reset switch inside the hood pocket and through the plate opening; the hood resting on the plate; standoffs clear of the switch housings; counterbores and magnets with enough wood around them; the USB-C notch covering both tested V21 positions; the CNC plate being millable with the 1/8" bit without moving the MX clip edges; the right half being an exact mirror.

## Not verified yet

Nothing here has been cut or assembled. In particular:

- **Controller + OLED height.** The hood clears a stack 13.0 mm above the PCB top, the height the upstream V20/V21 hood was print-tested with on this kit. If your sockets or OLED header stand taller, raise `STACK_TOP` in `params_olive.py` and rebuild; only the hood gets taller.
- **USB-C plug fit.** The notch (14 x 12.1 mm, open at the top of the case wall) covers both positions upstream tested, but the wall is thicker than V21's, so a plug with a long or wide overmold may not seat. Check with your cable.
- **MX keycap clearance** assumes an 18.2 mm skirt; Cherry and OEM profile caps are within that.
- **Wood movement and the feed numbers** are estimates for olive, not measurements.
- **The right half's controller** sits mirrored on the reversible PCB; its USB-C position comes from the upstream right-half slot, which was tuned without an OLED.
