# Sofle Cove case

The olive case with a new outside and a lower screen. The insides are the olive case's: the same cavity, battery pocket, standoffs, counterbores, magnets and USB-C notch, and the same plate files (`../olive/out/sofle_olive_<side>_plate_cnc.*`, in the zip under `plate/`). Nothing on the parts list changes.

| Both halves | Left half, front edge |
| --- | --- |
| ![Both halves](renders/cove_hero.jpg) | ![Left half](renders/cove_left_front.jpg) |

![Hood before and after](renders/cove_hood_before_after.jpg)

What's new:

- **Thumb scoop:** a long scoop runs along the front edge under the thumbs. It's 12 mm deep at the lowest point, leaving an 8.4 mm lip.
- **Shape:** the corners flare slightly and the inner edge is slightly concave.
- **Edges:** a 1.5 mm round on the top edge and a 5 mm round on the bottom edge.
- **Lower hood:** the top is 4.3 mm lower (z 25.15, the olive hood was 29.45). The hood is now only 5.2 mm above the case rim, and its outer side sweeps down to the rim.
- **Low screen:** the controller is soldered straight to the PCB instead of plugged into the kit's sockets, and the OLED rests on it. See *Soldering for the low screen* below.

## Files (`out/`)

| File | What it's for |
| --- | --- |
| `sofle_cove_<side>_case.step`, `_hood.step` | CAM. Exact solids: the scoop, the hood's top and the rounds are B-spline surfaces, everything else is 2.5D. |
| `sofle_cove_<side>_case.stl`, `_hood.stl` | Test prints, and CAM programs that carve 3D from a mesh (VCarve/Aspire, Carbide Create Pro, Estlcam). |
| `sofle_cove_<side>_case.dxf`, `_hood.dxf` | The 2.5D features as 2D outlines, one layer each. The layer name gives the floor height or depth, e.g. `CAVITY_to_z8.45`. |
| `sofle_cove_<side>_assembly.step` | Checking only: case, hood, plate, PCB, battery, standoffs, controller and OLED at their new heights. Made by `build_cove.py` but not kept in the repo (12 MB each). |
| `build_report.json`, `check_report.json` | Output of `build_cove.py` and `check_cove.py` (42 checks). |

The STEP files keep the PCB's coordinates: z = 0 is the bottom of the case, but x and y are not at a corner of the part, so set the work origin from the part's bounding box in CAM. The right half is an exact mirror of the left.

## Stack (z from the desk, mm)

| | z |
| --- | --- |
| battery pocket floor (3.0 mm of wood under it) | 3.00 |
| main cavity floor | 8.45 |
| PCB | 11.35 .. 12.95 |
| controller, on a 1.5 mm shim | 14.45 .. 16.05, parts to 17.35 |
| plate (1.5) | 16.45 .. 17.95 |
| OLED module, resting on the controller through tape | 17.55 .. 21.65 |
| USB-C receptacle top | 19.35 |
| case rim | 19.95 |
| hood: bottom / pocket roof / top | 17.95 / 22.65 / 25.15 |

The stack heights come from the upstream builder's side photo of this kit (±1 mm), with the sockets taken out. The hood allows 9.2 mm above the PCB, 0.5 mm more than the estimate. **Measure your stack once it's soldered** (step below). If it's taller, raise `CTRL_GAP` or `OLED_H` in `params_cove.py` and rebuild; only the hood changes.

## Soldering for the low screen

1. **Controller:** don't use the kit's controller sockets. Solder the nice!nano's header pins into the main PCB, with the controller held 1.5 mm off it. An offcut of the 1.5 mm PP plate sheet makes a good shim. If the pins have a black plastic spacer, slide it off first. Trim the pins under the PCB to 2.5 mm or less.
2. **OLED:** put one layer of electrical or Kapton tape over the chips on top of the controller. Push the OLED's pins through the PCB's OLED holes until the module rests flat on the tape, then solder from below and trim. If a plastic spacer on the OLED's pins stops it from going down, slide the spacer off. Clip any pin tips above the OLED board flush with their solder.
3. **Measure:** the top of the OLED glass should be 8.7 mm or less above the PCB.

The controller can't be unplugged any more; swapping it means desoldering the OLED and the controller. Flashing is unchanged (USB-C), and the reset button is still under the hood, next to the OLED.

## Machining

**Stock per half:**

- **Case:** 170 x 138 mm, planed to 20.0 mm. The part is 161.4 x 129.7, leaving about 4 mm a side, so cut the blank to full size.
- **Hood:** 40 x 66 mm, planed to 7.5 mm (the olive hood was planed to 11.5). The part is 32.3 x 59.3 x 7.2.

**Grain:** run it along x, the long side of each half.

**Tools:** one 1/8" (3.175 mm) flat end mill with at least 13 mm of flute, as before. A 1/8" ball-nose would make the 3D passes faster and smoother, but it isn't needed. With the flat end mill, use a 0.25 mm stepover on the 3D passes and sand the scallops away. A 5 mm round-over router bit is an option for the bottom edge.

**Feeds:** use the same starting point as the olive case: about 18,000 rpm, 900 mm/min and 1.0 mm per pass for a 2-flute carbide bit. These aren't tested in olive, so cut an offcut first.

### Case, setup 1 (top face up)

1. Face the top to 19.95 mm.
2. Rough the cavity to z 8.45 (11.5 deep), leaving 1 mm on the walls. Let the part rest a day or two, then finish the cavity.
3. Battery pocket to z 3.0. Pin relief pockets to z 6.95.
4. Hood step: lower the hood area to z 17.95. Cut the USB-C notch in the back wall down to z 11.43.
5. Magnet pockets: 3 x d4.2, 2.2 deep, in the hood step.
6. Drill the 5 standoff holes, d2.8, through. They locate setup 2.
7. Scoop: rough the front band with 3D adaptive clearing, then finish it with a parallel pass along y. Only the front band (x 26 to 152, y below about 45) has 3D shape; the rest of the top is flat.
8. Top edge: the 1.5 mm round, as a 3D finishing pass along the outline. You can also do it by hand with a sanding block.
9. Outline: profile down to z 8 (12 mm deep). The rest is cut from below.

### Case, setup 2 (bottom face up)

Turn the part over onto two 2.8 mm pins in the spoilboard (drill-bit shanks work) through two standoff holes. It rests on the flat rim along the sides and back. Tape it down there.

10. Counterbores: 5 x d5.6, 4.95 deep, which leaves 3.5 mm of wood under each standoff.
11. Profile the rest of the outline (z 0 to 8) with tabs.
12. Bottom edge: the 5 mm round, as a 3D pass along the outline. Or free the part and use a 5 mm round-over bit in a router. Go slowly at the deepest part of the scoop, where only about 1.9 mm of straight wall is left for the bearing.

### Hood (two setups)

Square the blank to exactly 40.0 x 66.0 mm first and work from one corner against two stops, so the part keeps its place when you turn it over.

**Setup A, underside up:**

1. Face to 7.2 mm thick.
2. Pocket 4.7 deep, then the window rebate 1.0 deeper.
3. Cut the OLED window through.
4. USB-C notch 3.6 deep.
5. Magnet pockets: 3 x d4.2, 2.2 deep.

**Setup B, top up:** turn the blank end over end against the same stops.

6. 3D finishing over the top: the flat roof, the outer side that sweeps down, the sloped front, the 0.6 mm chamfer on the key side and the 1.2 mm round on the outer edge.
7. Profile with tabs, or leave a 0.3 mm skin and sand it off.

## Assembly changes

The controller and OLED are soldered before assembly. The plate's opening goes down around them when you press the plate and switches onto the PCB. Everything else is as in `../olive/README.md`.

## Rebuild and check

```
python build_cove.py     # about 3.5 minutes
python check_cove.py
```
