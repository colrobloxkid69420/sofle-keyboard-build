"""Checks for the olive wood case: fit against the Sofle RGB v2.1 PCB (from its KiCad file), MX switch and keycap
envelopes, and the rules that make the parts millable from solid wood. Prints PASS / FAIL per check.

Run:  python check_olive.py        (rebuilds the geometry in memory; exports nothing)
"""
import json, math, sys
from pathlib import Path
from shapely.geometry import Point, box as sbox, Polygon
from shapely.ops import unary_union
from shapely.geometry import LineString
from shapely import affinity

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_olive as B
from params_olive import *  # noqa

RES = []


def check(name, ok, value=''):
    RES.append(dict(check=name, ok=bool(ok), value=value))
    print(f'{"PASS" if ok else "FAIL"}  {name}  {value}')


def kbox(kx0, kx1, ky0, ky1):
    a = B.T('left', kx0, ky0); b = B.T('left', kx1, ky1)
    return sbox(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def corner_ok(p, r):
    """True when every convex corner of pocket p has radius >= r (an end mill of radius r reaches the whole outline)."""
    d = p.symmetric_difference(p.buffer(-r, quad_segs=32).buffer(r, quad_segs=32)).area
    return d, d < 0.6


def min_gap(a, b):
    return a.distance(b)


if __name__ == '__main__':
    P = B.build()
    cav, out, pocket, plate2d = P['cav_poly'], P['out_poly'], P['pocket'], P['plate2d']
    pcb = B.pcb(); caps = B.caps()

    # ---- solids
    for k in ('case', 'hood', 'plate'):
        s = P[k]
        check(f'{k}: valid solid, one body', s.isValid() and len(s.Solids()) == 1, f'{len(s.Solids())} body')

    # ---- stack
    check('room under the PCB for trimmed THT pins (>= 2.9)', PCB_BOT - FLOOR_TOP >= PIN_ROOM_MIN - 1e-9, f'{PCB_BOT - FLOOR_TOP:.2f}')
    check('battery top below the hot-swap sockets', FLOOR_MIN + BAT_T <= PCB_BOT - SOCKET_H - 0.29, f'{PCB_BOT - SOCKET_H - FLOOR_MIN - BAT_T:.2f} gap')
    check('standoff length = plate underside - floor', abs(PLATE_BOT - FLOOR_TOP - STANDOFF_L) < 1e-9, f'{STANDOFF_L} mm')
    check('MX plate: top 5.0 above PCB top, 1.5 thick', abs(PLATE_TOP - PCB_TOP - 5.0) < 1e-9 and PLATE_T == 1.5)
    check('controller + OLED under the hood roof', STACK_TOP <= HOOD_POCKET_TOP - 0.5 + 1e-9, f'{HOOD_POCKET_TOP - STACK_TOP:.2f} clear')
    check('hood roof and battery floor >= 3 mm of wood', HOOD_ROOF >= 3.0 and FLOOR_MIN >= 3.0)

    # ---- walls and machining
    samp = [cav.exterior.interpolate(i / 2000, normalized=True) for i in range(2000)]
    w = min(out.exterior.distance(p) for p in samp)
    check(f'outer wall >= WALL ({WALL})', w >= WALL - 0.05, f'{w:.2f}')
    for name, poly in [('cavity', cav), ('hood pocket', pocket),
                       ('battery pocket', sbox(*BATTERY).buffer(-2.5).buffer(2.5, quad_segs=32))]:
        d, ok = corner_ok(poly, TOOL_R)
        check(f'{name}: every corner reachable with a {2 * TOOL_R:.3f} mm end mill', ok, f'{d:.2f} mm2 unreachable')
    check('USB notch wider than the end mill', USB_X[1] - USB_X[0] >= 2 * TOOL_R + 1)
    win_w = min(OLED_WIN[1] - OLED_WIN[0], OLED_WIN[3] - OLED_WIN[2])
    check('OLED window wider than the end mill', win_w >= 2 * TOOL_R + 1, f'{win_w:.1f}')
    check('pocket depth for the cavity <= 4x the 1/8" flute length class (<= 13 mm)', WALL_TOP - FLOOR_TOP <= 13.0, f'{WALL_TOP - FLOOR_TOP:.2f}')

    # ---- fit: PCB, plate, keycaps
    check('PCB inside the cavity with the full gap', pcb.buffer(GAP - 0.05).within(cav), f'gap {GAP}')
    check('plate inside the cavity with the full gap', plate2d.buffer(GAP - 0.05).within(cav))
    g = min(cav.exterior.distance(c) for c in (caps.geoms if hasattr(caps, 'geoms') else [caps]))
    check('MX keycaps (18.2) clear the wall by >= 1.0', caps.buffer(1.0).within(cav), f'{cav.exterior.distance(caps):.2f}')
    hood_fp = sbox(HOOD_X0, HOOD_Y0, 400, 400).intersection(out)
    check('keycaps clear the hood by >= 0.95', caps.distance(hood_fp) >= 0.95, f'{caps.distance(hood_fp):.2f}')

    # ---- controller zone
    mcu = kbox(92.21, 109.99, 38.62, 71.64)           # nice!nano on sockets (left half)
    oled = kbox(94.5, 106.5, 38.6, 77.0)              # 0.91" OLED module
    hdr = kbox(95.43, 105.59, 73.33, 75.87)           # OLED header
    rsw = unary_union([Point(*B.T('left', 90.0, y)).buffer(1.8) for y in (71.0, 77.5)]).convex_hull.buffer(1.0)   # reset switch body
    for n, g_ in [('controller', mcu), ('OLED module', oled), ('OLED header', hdr), ('reset switch', rsw)]:
        check(f'{n} inside the hood pocket (>= 0.5)', g_.buffer(0.5).within(pocket.union(sbox(0, 0, HOOD_X0, 400))))
        check(f'{n} passes through the plate cut-out', g_.intersection(plate2d).area < 0.01, f'{g_.intersection(plate2d).area:.2f} mm2 overlap')
    front = sbox(HOOD_X0, HOOD_Y0, 400, HOOD_POCKET_Y0).intersection(cav)
    bear = front.intersection(plate2d).area / front.area
    check('hood front wall sits on the plate (>= 70 % of its width)', bear >= 0.7, f'{100 * bear:.0f} %')
    wx0, wx1, wy0, wy1 = OLED_WIN
    check('OLED window over the OLED module', sbox(wx0, wy0, wx1, wy1).within(oled.buffer(0.01)))
    for side_rng in [(124.19, 137.60), (182.416 - 58.79, 182.416 - 48.79)]:
        check(f'USB notch covers the V21 tested slot x {side_rng[0]:.2f}..{side_rng[1]:.2f}', USB_X[0] <= side_rng[0] + 1e-6 and USB_X[1] >= side_rng[1] - 1e-6)

    # ---- fasteners
    sw_bot = unary_union([B.rsq(cx, cy, 13.9, a) for _, cx, cy, a in B.keys()])
    sw_top = unary_union([B.rsq(cx, cy, 15.6, a) for _, cx, cy, a in B.keys()])
    bat = sbox(*BATTERY); rel = unary_union([sbox(*r) for r in PIN_RELIEFS])
    for t in STANDOFFS:
        p = Point(*B.th(t))
        check(f'{t}: 3.5 mm standoff clears the switch bottom housings', p.buffer(1.75).distance(sw_bot) >= 0.3, f'{p.buffer(1.75).distance(sw_bot):.2f}')
        check(f'{t}: counterbore keeps >= 2.5 mm wood to the battery / pin pockets', p.buffer(CBORE_D / 2).distance(bat.union(rel)) >= 2.5,
              f'{p.buffer(CBORE_D / 2).distance(bat.union(rel)):.2f}')
        check(f'{t}: counterbore keeps >= 3 mm wood to the outside wall', p.buffer(CBORE_D / 2).distance(out.exterior) >= 3.0,
              f'{p.buffer(CBORE_D / 2).distance(out.exterior):.2f}')
        sw_hole = unary_union([B.rsq(cx, cy, 14.0, a) for _, cx, cy, a in B.keys()])
        web = p.buffer(PLATE_CSK_D / 2).distance(sw_hole)
        check(f'{t}: plate countersink leaves >= 0.4 mm web to the switch holes', web >= 0.4, f'{web:.2f}')
    for x, y in B.REPORT['magnets']:
        c = Point(x, y).buffer(MAGNET_D / 2)
        w_in, w_out = c.distance(cav.exterior), c.distance(out.exterior)
        check(f'magnet ({x:.1f}, {y:.1f}) inside the wall, >= 1.0 wood both sides', c.within(out) and not c.intersects(cav) and min(w_in, w_out) >= 1.0,
              f'{w_in:.2f} / {w_out:.2f}')
        check(f'magnet ({x:.1f}, {y:.1f}) under the hood and clear of the USB notch', c.within(hood_fp) and c.distance(sbox(USB_X[0], 0, USB_X[1], 400)) >= 1.0)

    # ---- CNC plate (dogbone corners)
    pc, c2 = P['plate_cnc'], P['plate2d_cnc']; r = PLATE_CNC_TOOL_D / 2
    check('plate_cnc: valid solid, one body', pc.isValid() and len(pc.Solids()) == 1)
    bb = sbox(*plate2d.bounds).buffer(6)
    void_cnc = bb.difference(c2)
    reach = void_cnc.buffer(-r, quad_segs=32).buffer(r, quad_segs=32)
    left = void_cnc.difference(reach)
    worst = max([g.area for g in getattr(left, 'geoms', [left])] or [0])
    check(f'plate_cnc: every opening millable with a {PLATE_CNC_TOOL_D} mm end mill (largest leftover < 0.2 mm2)', worst < 0.2,
          f'{worst:.2f} mm2')
    sharp_void = bb.difference(plate2d)
    over = plate2d.difference(c2).difference(sharp_void.buffer(0.5)).area
    check('plate_cnc: dogbones cut <= 0.5 mm past the drawn outline', over < 0.2, f'{over:.2f} mm2 beyond')
    hold = True
    for _, cx, cy, a in B.keys():
        for y in (7.0, -7.0):                        # MX clips sit in the middle of the top and bottom edges
            seg = affinity.rotate(LineString([(cx - 4, cy + y), (cx + 4, cy + y)]), a, origin=(cx, cy))
            hold &= seg.within(c2.boundary.buffer(0.01))
    check('plate_cnc: switch-hole edges unchanged along the middle 8 mm, where the MX clips sit (14.0 mm)', hold)
    check('plate_cnc: same screw holes and countersinks as the plate', abs(P['plate'].Volume() - pc.Volume() - (plate2d.area - c2.area) * PLATE_T) < 1.0,
          f'{B.REPORT["plate_cnc_dogbones"]} dogbones')

    # ---- mirror
    check('right half is the mirror of the left (same volumes)',
          all(abs(B.mirror(P[k]).Volume() - P[k].Volume()) < 1e-3 for k in ('case', 'hood', 'plate', 'plate_cnc')))

    # ---- stock
    bx = out.bounds
    stock = dict(case=f'{bx[2] - bx[0] + 10:.0f} x {bx[3] - bx[1] + 10:.0f} x {WALL_TOP + 3:.0f} mm rough, {WALL_TOP:.2f} finished',
                 hood=f'{hood_fp.bounds[2] - hood_fp.bounds[0] + 10:.0f} x {hood_fp.bounds[3] - hood_fp.bounds[1] + 10:.0f} x {HOOD_TOP - HOOD_BOT + 3:.0f} mm rough, {HOOD_TOP - HOOD_BOT:.2f} finished')
    print('stock per half:', stock)
    n_fail = sum(not r['ok'] for r in RES)
    json.dump(dict(fail=n_fail, checks=RES, stock=stock), open(HERE / 'out' / 'check_report.json', 'w'), indent=1)
    print(f'{len(RES)} checks, {n_fail} FAIL')
    sys.exit(1 if n_fail else 0)
