# TODO and known issues

Check an item only when it is verified on real hardware.

## Olive wood case

- [ ] Measure the controller + OLED stack height above the PCB on your kit (the hood assumes 13.0 mm, `STACK_TOP`)
- [ ] Cut a test pocket in an olive offcut: feeds, burning, finish of a 11.5 mm deep wall with a 1/8" bit
- [ ] Cut or print the plate and fit MX switches (1.5 mm aluminium or 1.6 mm FR4)
- [ ] Full case cut, rest between roughing and finishing, check the plate does not bind in the cavity
- [ ] USB-C plug reach through the 6.5 mm back wall on both halves
- [ ] Hood magnets: polarity and holding force
- [ ] Firmware: first GitHub Actions build of `firmware/` (stock ZMK v0.3 Sofle, OLED + encoder on both halves)

## Upstream V21 printed case

## V21 case

- [ ] Print the coupons ([case/v21/coupons/](case/v21/coupons/)) and check:
  - [ ] A, wrap corner: keycap skirt clears the 1.0 mm lip
  - [ ] B, insert over a stand pocket: the 0.85 mm roof survives pressing the insert
  - [ ] C, snap strip: click-in force, pull-out force, removal with a flat tool
  - [ ] D, cover post corner: M2x5 from below reaches the insert, cover sits flat
- [ ] Full V21 print and assembly
- [ ] Counterbore wall at TH3 / TH5 is 0.45 mm (one line): check it does not break through
- [ ] USB-C plug reach on both halves (same geometry as V20)
- [ ] Touch quality through the 1.5 mm cover skin

## Build notes to keep

- Trim THT pins (MCU sockets, encoder lugs) to 2.5 mm or less under the PCB.
- Use button-head M2 screws (head height 1.4 mm or less). Cheese heads stand 0.8 mm proud.
- Battery polarity: red to B+, black to B-. Check before soldering.
- Measure about 3.3 V on the trackpad header before connecting the TPS65 (max 3.6 V).
