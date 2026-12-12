<div align="center">

# Sofle Olive

**A wireless split Sofle with MX switches in a solid olive wood case.**

![Olive case, left half](case/olive/renders/olive_left_assembled.png)

<sub>Render of the CAD model. Nothing has been cut yet.</sub>

</div>

> [!NOTE]
> All changes in this fork were made by Claude, an AI model by Anthropic, at the request of the fork's owner. That covers the olive wood case, its CAD scripts and checks, the firmware config, and the docs. Nothing here has been cut, built or tested on real hardware yet. The upstream work is by AdielMag and the Sofle authors.

This is a fork of [AdielMag/sofle-keyboard-build](https://github.com/AdielMag/sofle-keyboard-build) (Sofle Touch, case V21). It keeps the wireless nRF52840 electronics and drops the rest of that build's choices:

| | Upstream Sofle Touch (V21) | This fork |
| --- | --- | --- |
| Switches | Outemu GTMX low-profile | MX (the PCB's MX hot-swap sockets and the 5.0 mm plate height were already MX standard) |
| Pointing | Azoteq TPS65 trackpad in the right half | none |
| Right half | trackpad wing, no OLED, no encoder | mirror of the left: OLED and encoder spots, like the stock Sofle |
| Case | 3D-printed PLA, thin walls, snap fingers, heat-set inserts | olive wood, CNC-cut from one block per half, 6.5 mm walls, brass standoffs, magnetic wooden hood over the controller |
| Plate | printed, part of the case | 1.5 mm aluminium or FR4, from a DXF |
| Firmware | custom ZMK config with the trackpad driver and a custom RGB module ([zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle)) | stock ZMK v0.3 Sofle shield, config in [firmware/](firmware/) |

## Where things are

| Path | What it is |
| --- | --- |
| [case/olive/](case/olive/) | The olive case: STEP files per part and per half, plate DXF, STLs, the CadQuery build, 59 fit and machining checks, renders, and the machining and assembly notes |
| [BOM_olive.md](BOM_olive.md) | Parts list for this build |
| [firmware/](firmware/) | ZMK user config (nice!nano v2, `sofle_left` / `sofle_right`, OLED, encoder, RGB, ZMK Studio on the left half). GitHub Actions builds it when `firmware/` changes. |
| [docs/UPSTREAM_README.md](docs/UPSTREAM_README.md) | The upstream README (printed V21 case, trackpad build) |
| [case/v21/](case/v21/), [case/latest/](case/latest/), older `case/v*` | Upstream printed cases, kept as they were. The olive build reads the PCB geometry from `case/v12/fit-check/`. |

## Build in short

1. **Parts:** [BOM_olive.md](BOM_olive.md).
2. **Cut the case, hood and plate:** [case/olive/README.md](case/olive/README.md#machining). Two setups for each case, one for each hood, the plate from a laser or waterjet service.
3. **Solder the PCBs** as in the [PandaKB Sofle RGB guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/): skip the TRRS jack, D2 and the 5.1K resistor, short the 4 OLED jumpers per half, socket the controllers, battery red to B+ and black to B-.
4. **Flash:** push to GitHub, download the firmware artifact from the Actions run, flash `settings_reset` on both halves first, then `sofle_left` and `sofle_right` (double-tap reset, copy the `.uf2`).
5. **Assemble:** [case/olive/README.md](case/olive/README.md#assembly).

The keymap is ZMK's stock Sofle keymap. Hold LOWER and RAISE for the ADJUST layer: Bluetooth profiles, RGB, and on the right half Studio unlock, reset and bootloader. Edit `firmware/sofle.keymap`, or use [ZMK Studio](https://zmk.studio) over USB on the left half.

## Status

The CAD passes its checks against the PCB's KiCad geometry and the MX envelopes, but no part has been cut and the firmware config has not been built yet. What still needs a real check is listed in [case/olive/README.md](case/olive/README.md#not-verified-yet) and [TODO.md](TODO.md).

## Credits and license

Based on [Sofle Touch](https://github.com/AdielMag/sofle-keyboard-build) by Adiel Magenheim, which builds on the [Sofle keyboard](https://github.com/josefadamcik/SofleKeyboard) by Josef Adamčík and the Sofle RGB PCB. The keymap is ZMK's (MIT).

- Code (build and check scripts, firmware config): MIT, see [LICENSE](LICENSE).
- Case models, print and cut files, renders and documentation: CC BY-SA 4.0, see [LICENSE-hardware](LICENSE-hardware). The olive case is a derivative of the upstream case design and is shared under the same license.
