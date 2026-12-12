# Bill of materials: olive wood Sofle (MX, wireless, no trackpad)

Electronics come from the same kit as the upstream build ([BOM.md](BOM.md)). The trackpad parts and the printed-case hardware are gone; the wood case adds standoffs, magnets and a plate.

## Electronics

| Part | Spec | Qty | Note |
| --- | --- | --- | --- |
| Sofle RGB wireless PCB kit | "Sofle kit3 wireless": 2x Sofle RGB v2.1 PCBs, 2x nRF52840 (nice!nano v2 compatible), 2x OLEDs, sockets | 1 kit | [AliExpress listing used upstream](https://www.aliexpress.com/item/1005007205001435.html). Socket the controllers: they go in after the plate. |
| OLED | 0.91" 128x32 SSD1306, in the kit | 2 | both halves now; optional on either |
| EC11 rotary encoder | | 1 or 2 | both halves have the footprint and a plate opening |
| SK6812 MINI-E LEDs | spares | a few | |
| LiPo battery | 603040, 3.7 V, 800 mAh, no plug | 2 | 30 x 40 x 6 mm pocket in each case |

Skip the TRRS jack, D2 and the 5.1K resistor for the wireless build, and short the 4 OLED jumpers on each half (see the [PandaKB guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/)).

## Switches and keycaps

| Part | Spec | Qty |
| --- | --- | --- |
| MX switches | any 3- or 5-pin MX-style switch (the PCB has MX hot-swap sockets) | 58 (+2 spare) |
| MX keycaps | MX stem, skirt <= 18.2 mm (Cherry, OEM, XDA, MT3 all fit) | 1 set, 58 x 1u |
| Encoder knob | for a D-shaft EC11, about 13 mm across | 1 or 2 |

## Case

| Part | Spec | Qty |
| --- | --- | --- |
| Olive wood, case | about 170 x 138 x 23 mm rough per half (planed to 20) | 2 |
| Olive wood, hood | about 40 x 66 x 14 mm rough per half (planed to 11.5) | 2 |
| Switch plate | 1.5 mm aluminium 5052 or 1.6 mm FR4, cut from `case/olive/out/*_plate.dxf` | 1 left + 1 right |
| M2 female-female standoffs, 8 mm | brass, round <= 3.5 mm or hex 3.2 mm | 10 |
| M2 x 6 screws + M2 washers | from below, through the floor | 10 + 10 |
| M2 x 5 countersunk screws (DIN 965) | plate into the standoffs | 10 |
| Neodymium magnets 4 x 2 mm | hood retention, 3 pairs per half | 12 |
| Clear acrylic or glass 1 mm, 11.0 x 28.6 mm | OLED windows (optional) | 2 |
| Rubber feet, about 8 mm | | 8 to 12 |
| Finishing oil | tung, Danish or hardwax oil | |

## Tools

CNC router with a 1/8" (3.175 mm) flat end mill with at least 13 mm of flute (or a reduced shank), a 2 mm round-over bit (optional), a 90 degree countersink bit, drill bits 2.8 and 5.5 to 6 mm, soldering iron, flush cutters (trim THT pins to 2.5 mm or less), multimeter, small screwdriver.
