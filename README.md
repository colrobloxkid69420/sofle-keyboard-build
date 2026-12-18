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
| Firmware | custom ZMK config with the trackpad driver and a custom RGB module ([zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle)) | AdielMag's firmware without the trackpad, so the Sofle Studio web app and per-key RGB still work ([colrobloxkid69420/zmk-config-sofle](https://github.com/colrobloxkid69420/zmk-config-sofle)). A plain stock ZMK config is also in [firmware/](firmware/). |

## Where things are

| Path | What it is |
| --- | --- |
| [case/olive/](case/olive/) | The olive case: STEP files per part and per half, plate DXF, STLs, the CadQuery build, 59 fit and machining checks, renders, and the machining and assembly notes |
| [BOM_olive.md](BOM_olive.md) | Parts list for this build |
| [firmware/](firmware/) | Plain stock ZMK alternative, without the web app: ZMK user config (nice!nano v2, `sofle_left` / `sofle_right`, OLED, encoder, RGB, ZMK Studio on the left half). GitHub Actions builds it when `firmware/` changes. |
| [docs/UPSTREAM_README.md](docs/UPSTREAM_README.md) | The upstream README (printed V21 case, trackpad build) |
| [case/v21/](case/v21/), [case/latest/](case/latest/), older `case/v*` | Upstream printed cases, kept as they were. The olive build reads the PCB geometry from `case/v12/fit-check/`. |

## Build in short

1. **Parts:** [BOM_olive.md](BOM_olive.md).
2. **Cut the case, hood and plate:** the Cove case, [case/cove/README.md](case/cove/README.md#machining): two setups for each case and each hood. The plate files are in [case/olive/out/](case/olive/out/). The original straight-sided olive case is in [case/olive/](case/olive/README.md).
3. **Solder the PCBs** as in the [PandaKB Sofle RGB guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/): skip the TRRS jack, D2 and the 5.1K resistor, short the 4 OLED jumpers per half, battery red to B+ and black to B-. For the Cove case's low screen, solder the controller straight to the PCB and the OLED on top of it: [case/cove/README.md](case/cove/README.md#soldering-for-the-low-screen).
4. **Flash:** download the firmware artifact from the Actions run of [zmk-config-sofle](https://github.com/colrobloxkid69420/zmk-config-sofle) (or of this repo for the plain stock config), flash `settings_reset` on both halves first, then the left and right `.uf2` (double-tap reset, copy the file). The web app is in that repo's `web/` folder.
5. **Assemble:** [case/olive/README.md](case/olive/README.md#assembly), with the changes in [case/cove/README.md](case/cove/README.md#assembly-changes).

With the zmk-config-sofle firmware, edit the keymap and lighting in its Sofle Studio web app. The plain config in `firmware/` uses ZMK's stock Sofle keymap: hold LOWER and RAISE for the ADJUST layer (Bluetooth profiles, RGB, and on the right half Studio unlock, reset and bootloader), and edit it in `firmware/sofle.keymap` or with [ZMK Studio](https://zmk.studio) over USB on the left half.

## Status

The CAD passes its checks against the PCB's KiCad geometry and the MX envelopes, but no part has been cut. Both firmware configs compile for both halves (ZMK v0.3, Zephyr SDK 0.16.8), but neither has been flashed yet. What still needs a real check is listed in [case/olive/README.md](case/olive/README.md#not-verified-yet) and [TODO.md](TODO.md).

## Credits and license

Based on [Sofle Touch](https://github.com/AdielMag/sofle-keyboard-build) by Adiel Magenheim, which builds on the [Sofle keyboard](https://github.com/josefadamcik/SofleKeyboard) by Josef Adamčík and the Sofle RGB PCB. The keymap is ZMK's (MIT).

- Code (build and check scripts, firmware config): MIT, see [LICENSE](LICENSE).
- Case models, print and cut files, renders and documentation: CC BY-SA 4.0, see [LICENSE-hardware](LICENSE-hardware). The olive case is a derivative of the upstream case design and is shared under the same license.
