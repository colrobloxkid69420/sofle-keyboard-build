> This is the README of the upstream project, [AdielMag/sofle-keyboard-build](https://github.com/AdielMag/sofle-keyboard-build), kept for reference. Its relative links point to the repo root, so open them from there. This fork's build is in the [main README](../README.md).

<div align="center">

# Sofle Touch

**A wireless split Sofle keyboard with a built-in trackpad, a 3D-printed parametric case and its own web configurator.**

![Sofle Touch render](docs/renders/v12-hero-rgb.png)

<sub>Blender render with an earlier case (V12). The current V21 case is in the gallery below.</sub>

![layout](https://img.shields.io/badge/layout-Sofle%20RGB-1f6feb)
![firmware](https://img.shields.io/badge/firmware-ZMK-6f42c1)
![wireless](https://img.shields.io/badge/wireless-nRF52840%20BLE-2da44e)
![trackpad](https://img.shields.io/badge/trackpad-Azoteq%20TPS65-d4a72c)
![case](https://img.shields.io/badge/case-V21%20one--piece-57606a)
![printer](https://img.shields.io/badge/sliced%20for-Bambu%20A1-00ae42)

</div>

58 keys in two wireless halves. The left half has an OLED and a rotary encoder. The right half has a 65 x 49 mm Azoteq TPS65 trackpad under a printed touch skin, next to the keys, so you can point without reaching for a mouse. Per-key RGB, ZMK firmware, and a browser app (**Sofle Studio**) to change the keymap, lighting and trackpad feel without reflashing.

The case is a parametric Python build (shapely + manifold3d). Before every print, 131 checks in code test it against the PCB (from its KiCad file) and nominal envelopes of the switches, keycaps, battery and trackpad. Sliced files for the Bambu Lab A1 are included.

| Repo | What's in it |
| --- | --- |
| **this repo** | Case CAD and print files, BOM, trackpad wiring guide, renders, build history |
| **[AdielMag/zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle)** | ZMK firmware (trackpad, RGB, OLED, split pointing) and the Sofle Studio web app |

## Contents

- [Features](#features)
- [Gallery](#gallery)
- [Build your own](#build-your-own)
- [Print the case](#print-the-case)
- [Firmware and Sofle Studio](#firmware-and-sofle-studio)
- [Repo layout](#repo-layout)
- [Case version history](#case-version-history)
- [Status and known issues](#status-and-known-issues)
- [Credits and license](#credits-and-license)

## Features

- **Trackpad in the right half.** Azoteq TPS65 (I2C) wired to the OLED header and the unused encoder pads. Tap to click, two-finger right click and scroll, hold to drag. Pointer data goes to the left half over the split link.
- **Wireless split.** Two nRF52840 (nice!nano v2 compatible) controllers, an 800 mAh LiPo in each half, BLE to the host.
- **Slim one-piece case (V21).** Keycap tops about 26.25 mm above the desk (trackpad cover 25.25 mm), 6.5 mm lower than V20. The keyplate drops inside the wall and clicks in with edge snap fingers. The trackpad cover is clamped from below by 4 screws, so the top is one clean surface.
- **Per-key RGB** with effects, per-layer colours and per-half colour calibration.
- **OLED + encoder** on the left: layer, battery of both halves, output, caps lock; encoder for volume.
- **Sofle Studio**: a web app (Chrome/Edge, nothing to install) for the keymap (ZMK Studio protocol over USB), lighting and trackpad speed/scroll tuning. No build step; it is served locally with Python.
- **Folding tenting stands** sit in pockets under each half.

## Gallery

| Current case: V21 | Cross-sections (checked in code) |
| --- | --- |
| ![V21 render](case/v21/renders/v21_hero.png) | ![V21 sections](case/v21/renders/v21_sections.png) |
| **V21 vs V20 height** | **Underside: stand pockets and cover screw tunnels** |
| ![V21 vs V20 height](case/v21/renders/v21_vs_v20_height.png) | ![V21 underside](case/v21/renders/v21_underside.png) |

Layer reveal of an earlier case (V11), showing where the electronics sit:

![Layer reveal](docs/v11/sofle-real-showcase.gif)

A 36-second showreel video is in [showreel/out/sofle-showreel.mp4](showreel/out/sofle-showreel.mp4).

## Build your own

1. **Get the parts.** Everything is in **[BOM.md](BOM.md)**: one AliExpress Sofle wireless kit, low-profile switches, keycaps, batteries, M2 inserts and screws, the TPS65 module, two folding stands.
2. **Solder the boards.** Follow the [PandaKB Sofle RGB build guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/). For a wireless build skip the TRRS jack, D2 and the 5.1K resistor, and short the 4 OLED jumpers on each half. Battery: red to **B+**, black to **B-**. Check polarity before soldering.
3. **Wire the trackpad (right half).** No OLED and no encoder on the right. Fit the 4-pin OLED header (it becomes the I2C port) and use the two outer encoder pads for RDY/NRST. Six wires go to the TPS65 connector: RDY, NRST, GND, 3V3, SCL, SDA. Measure about 3.3 V on the header first (module max 3.6 V). Full guide with renders: **[docs/trackpad/TPS65_GUIDE.md](docs/trackpad/TPS65_GUIDE.md)**.
4. **Print the case.** See [Print the case](#print-the-case). Print the coupons first.
5. **Flash the firmware** from [zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle). GitHub Actions builds it. On the first flash, put `settings_reset` on both halves first, then the left and right `.uf2` (double-tap reset to enter the bootloader, copy the file to the drive).
6. **Assemble.** Order and fasteners are in [case/v21/README.md](case/v21/README.md#fasteners-and-assembly):
   heat-set the M2 inserts into the case bosses and the 4 trackpad cover posts, seat the TPS65 in the cover well, battery into its bay, switches into the plate, spacer rings on the PCB holes, press the plate onto the PCB, drop the stack into the case, M2x8 screws from the top, then the trackpad cover and 4x M2x5 screws from below.
7. **Configure** in Sofle Studio.

<details>
<summary>Trackpad soldering and wiring renders</summary>

| Board prep | TPS65 wiring | Stack-up |
| --- | --- | --- |
| ![A](docs/trackpad/A-board-soldering.png) | ![B](docs/trackpad/B-tps65-wiring.png) | ![C](docs/trackpad/C-tps65-assembly.png) |

</details>

## Print the case

Ready-to-print files are in **[case/latest/](case/latest/)** (V21). Settings: Bambu Lab A1, 0.4 mm nozzle, 0.20 mm layers, PLA, 15 % infill, 2 walls, seam at the back.

| Part | Print file | Time / filament |
| --- | --- | --- |
| Left case | `sofle_v21_left_case.stl` | 1 h 38, 56 g, no supports |
| Right case | `sofle_v21_right_case.stl` | 1 h 56, 68 g, no supports |
| Left keyplate + OLED hood + knob cover | `sofle_v21_left_keyplate_PRINT.stl` | 1 h 09, 22 g, supports on build plate |
| Right keyplate (with trackpad frame) | `sofle_v21_right_keyplate_PRINT.stl` | 51 min, 16 g |
| Trackpad cover, touch face down | `sofle_v21_right_trackpad_cover_PRINT_skin_down.stl` | 29 min, 14 g, no supports |
| Plate spacer rings (x12, 10 used) | `sofle_v21_plate_spacers_x12_PRINT.stl` | 10 min, 1 g |

Each part also has a sliced `Sofle_V21_*.gcode.3mf` project for the A1, and `Sofle_V21_ALL_PARTS.gcode.3mf` has all parts except the trackpad cover on 3 plates.

**Print the coupons first** ([case/v21/coupons/](case/v21/coupons/), about 1 h 10 together): wrap corner, insert over a stand pocket, snap strip, and cover post corner. They test the risky details (snap-finger click, thin roofs, insert walls) in an hour instead of six.

To change the design, edit `case/v21/params.py` and run:

```bash
pip install numpy shapely manifold3d trimesh
cd case/v21
python build_v21.py   # writes one-piece/*.stl
python check_v21.py   # 130 checks: mesh health, clearances, part overlaps
python slice_v21.py   # optional: needs Bambu Studio + A1 profiles (set BAMBU_STUDIO / PRINT3D_PROFILES)
```

The build also reads the PCB geometry from `case/v12/fit-check/` (KiCad file) and reference STLs from `case/v20/one-piece/`, so keep those folders. Tested with Python 3.10.

## Firmware and Sofle Studio

Everything is in **[AdielMag/zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle)**:

- ZMK config for both halves, with a fork of [zmk_driver_azoteq](https://github.com/beekeeb/zmk_driver_azoteq) for the TPS65 and split pointing to the left half
- a custom RGB module (effects, per-layer colours, per-half colour calibration over raw HID)
- trackpad tuning (cursor speed, scroll direction and momentum) set live from the app
- **Sofle Studio** (`web/`): open `web/Launch-Sofle.bat` on Windows, or run `python -m http.server 8765` in `web/` and open `http://127.0.0.1:8765` in Chrome or Edge. Tabs: Keymap, Lighting, Trackpad. Add `?demo` to try it without a keyboard.

## Repo layout

| Path | What it is |
| --- | --- |
| [case/latest/](case/latest/) | Current print set (V21): STLs, sliced A1 projects, Blender scene |
| [case/v21/](case/v21/) | V21 source: `params.py`, `build_v21.py`, `check_v21.py`, coupons, renders |
| [case/v20/](case/v20/), [case/v15/](case/v15/) ... [case/v9/](case/v9/) | Earlier versions, kept with their build scripts and notes |
| [case/archive/](case/archive/) | Superseded experiments (V6-V8, V14) |
| [case/tools/](case/tools/) | Mesh helpers (compare, retriangulate, smooth walls) |
| [BOM.md](BOM.md) | Parts list with specs and links |
| [TODO.md](TODO.md) | Open checks and known issues |
| [docs/trackpad/](docs/trackpad/) | TPS65 soldering, wiring and assembly guide |
| [docs/renders/](docs/renders/), [docs/v11/](docs/v11/) | Renders and GIFs |
| [planning/](planning/) | Hardware verification checklist and design notes |
| [showreel/](showreel/) | Showreel video and the Blender/HyperFrames sources |

## Case version history

| Version | What changed |
| --- | --- |
| V6-V8 | First printed-case iterations (shell + bottom + plate), internal fasteners |
| V9 | Thicker bottom webs, stand and strip recesses |
| V11 | Rounded 8-part case, OLED bezel, screw-retained trackpad cover, no magnets |
| V12 | One-piece case per half (shell + bottom fused), stand pockets moved for a stable tilt |
| V13 | Fixes from a fit check against the real PCB, OLED hood |
| V14 | Slim experiment, Fusion export (archived) |
| V15 | Right controller clearance fix |
| V20 | Printed and approved set: hairlines closed, battery bay under the trackpad, wider switch opening |
| **V21** | Full parametric rebuild: 6.5 mm lower, plate inside the wall with snap fingers, insert bosses + spacer rings, cover clamped from below, 1.5 mm trackpad-to-keycap gap |

Each `case/vNN/README.md` has the details and the reasoning behind every change.

## Status and known issues

- V20 was printed and used. V21 is the current design; its coupons are the next print. Things to watch are listed in [case/v21/README.md](case/v21/README.md#not-verified--watch-on-the-coupons): trim THT pins to 2.5 mm or less under the PCB, check that your M2 screws are button head (head height 1.4 mm or less).
- The trackpad cover has a 1.5 mm printed touch skin (`SKIN` in `case/v21/params.py`). Thinner gives a stronger touch signal but lets print lines show through.
- Open items: [TODO.md](TODO.md).

## Credits and license

- Keyboard: [SofleKeyboard](https://github.com/josefadamcik/SofleKeyboard) by Josef Adamcik, and the [PandaKB Sofle RGB](https://pandakb.com/shop/pcb-kit/sofle-rgb-mx-pcb-kit/) PCB.
- The early case geometry (V6-V11) was derived from [Hills8's Sofle RGB MX/choc Case (PandaKB)](https://www.printables.com/model/1460705-sofle-rgb-mxchoc-case-pandakb), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Later versions keep its plan-view footprint. No endorsement by Hills8 or PandaKB is implied.
- Trackpad: [Azoteq TPS65](https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65). Firmware: [ZMK](https://zmk.dev).

**License:** case models, renders and docs are [CC BY-SA 4.0](LICENSE-hardware); scripts and code are [MIT](LICENSE). Third-party reference files (the Sofle KiCad PCB, the TPS65 datasheet, the switch drawing, vendor product photos) keep their own licenses.
