"""Checks for the Cove case against the PCB, the lowered controller + OLED stack, the MX keycaps, the parts list and the
olive blanks. Reads the exported files in out/ (run build_cove.py first). Prints PASS / FAIL per check.
"""
import json, sys
from pathlib import Path
import numpy as np
import trimesh, shapely
from shapely.geometry import Point, Polygon, LineString, box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / 'olive', HERE.parent / 'v12' / 'fit-check'):
    sys.path.insert(0, str(p))
import params_cove as PC
import build_olive as B
for k in PC.OVERRIDES: setattr(B, k, getattr(PC, k))
from params_cove import *  # noqa
from build_cove import kbox, cove_outline

RES = []
def check(name, ok, value=''):
    RES.append(dict(check=name, ok=bool(ok), value=value)); print(f'{"PASS" if ok else "FAIL"}  {name}  {value}')

rep = json.load(open(HERE / 'out' / 'build_report.json'))
L = {k: trimesh.load(HERE / 'out' / f'sofle_cove_left_{k}.stl') for k in ('case', 'hood')}
R = {k: trimesh.load(HERE / 'out' / f'sofle_cove_right_{k}.stl') for k in ('case', 'hood')}
_, cav_w, _ = B.outlines(); cav = B.wire_to_poly(cav_w, 0.15)
pocket = B.hood_pocket_poly(cav); pcb = Polygon(B.pcb().exterior); plate_open = pocket.intersection(pcb)
mags = rep['magnets']

# ---- solids
for side in ('left', 'right'):
    for k in ('case', 'hood'):
        check(f'{side} {k}: valid solid (STEP) and closed mesh (STL)', rep[f'{side}_{k}_valid'] and (L if side == 'left' else R)[k].is_watertight)
for k in ('case', 'hood'):
    m = R[k].copy(); m.vertices[:, 0] = 2 * MIRROR_X - m.vertices[:, 0]
    d = trimesh.proximity.signed_distance(L[k], m.vertices[::max(1, len(m.vertices) // 3000)])
    check(f'right {k} is the left mirrored', np.abs(d).max() < 0.05, f'max {np.abs(d).max():.3f} mm')

# ---- stack under the hood
mcu = sbox(*kbox(92.21, 109.99, 38.62, 71.64)); oled = sbox(*kbox(94.5, 106.5, 38.6, 77.0)); hdr = sbox(*kbox(95.43, 105.59, 73.33, 75.87))
rsw = unary_union([Point(*B.T('left', 90.0, y)).buffer(1.8) for y in (71.0, 77.5)]).convex_hull.buffer(1.0)
oled_top = STACK_TOP - STACK_MARGIN; oled_bot = oled_top - OLED_H; ctrl = (PCB_TOP + CTRL_GAP, PCB_TOP + CTRL_GAP + CTRL_T + CTRL_PARTS)
check('controller + OLED (+0.5 margin) under the hood roof with 0.5 clear', STACK_TOP <= HOOD_POCKET_TOP - 0.5 + 1e-9,
      f'OLED top z {oled_top:.2f}, pocket roof {HOOD_POCKET_TOP:.2f}, hood top {HOOD_TOP:.2f} (olive hood 29.45)')
for n, g in [('controller', mcu), ('OLED module', oled), ('OLED header', hdr), ('reset switch', rsw)]:
    check(f'{n} inside the hood pocket', g.within(pocket.buffer(-0.3)), f'{pocket.exterior.distance(g.centroid):.1f} from the edge')
check('controller fits through the plate opening (it sits across the plate level)', ctrl[0] < PLATE_TOP and mcu.within(plate_open.buffer(-0.3)),
      f'controller z {ctrl[0]:.2f}..{ctrl[1]:.2f}, plate {PLATE_BOT}..{PLATE_TOP}')
check('OLED module fits through the plate opening', oled.within(plate_open.buffer(-0.3)), f'OLED z {oled_bot:.2f}..{oled_top:.2f}')
check('controller sits on its 1.5 mm shim clear of the PCB', CTRL_GAP >= 1.0)
wx0, wx1, wy0, wy1 = OLED_WIN
check('OLED window over the OLED module', sbox(wx0, wy0, wx1, wy1).within(oled.buffer(0.01)))
# USB-C: the plug's moulding centred on the receptacle
uc = USB_TOP - 1.6
for hgt in (6.5, 7.6):
    check(f'USB-C plug moulding {hgt} mm tall passes the notch', uc - hgt / 2 >= USB_Z0 and uc + hgt / 2 <= USB_Z1 + 1e-9,
          f'notch z {USB_Z0:.2f}..{USB_Z1:.2f}, moulding {uc - hgt / 2:.2f}..{uc + hgt / 2:.2f}')

# ---- clearances above the plate
caps = B.caps()
hood_fp = shapely.concave_hull(shapely.MultiPoint(L['hood'].vertices[:, :2]), ratio=0.05)
check('keycaps clear the hood', caps.distance(hood_fp) >= 0.5, f'{caps.distance(hood_fp):.2f} mm')
ex, ey = B.T('left', B.M['SW25']['x'], B.M['SW25']['y'])
check('13 mm encoder knob clears the hood', Point(ex, ey).buffer(6.5).distance(hood_fp) >= 1.0, f'{Point(ex, ey).buffer(6.5).distance(hood_fp):.1f} mm')

# ---- wood
def ray_top(mesh, x, y):
    loc, _, _ = mesh.ray.intersects_location([[x, y, 60]], [[0, 0, -1]]); return max(loc[:, 2]) if len(loc) else None
pts = [(x, y) for x in np.arange(wx0 - 6, 150, 1.0) for y in np.arange(70.5, 125, 1.0) if pocket.buffer(-0.2).contains(Point(x, y))]
roof = [(ray_top(L['hood'], x, y), x) for x, y in pts]; roof = [(z, x) for z, x in roof if z is not None]
r_in = min(z for z, x in roof if x > HOOD_X0 + 1.5) - HOOD_POCKET_TOP
r_edge = min(ray_top(L['hood'], HOOD_X0 + 0.05, y) for y in np.arange(72, 115, 2.0)) - HOOD_POCKET_TOP
check('hood roof over the pocket >= 2.4 mm', r_in >= 2.4 - 1e-6, f'{r_in:.2f} mm')
check('hood roof at its key-side edge (open pocket below) >= 1.8 mm', r_edge >= 1.8, f'{r_edge:.2f} mm')
rb = sbox(wx0 - WIN_REBATE, wy0 - WIN_REBATE, wx1 + WIN_REBATE, wy1 + WIN_REBATE)
check('wood round the window rebate >= 1.4 mm', HOOD_TOP - (HOOD_POCKET_TOP + WIN_REBATE_D) >= 1.4, f'{HOOD_TOP - HOOD_POCKET_TOP - WIN_REBATE_D:.2f} mm')
for i, (x, y) in enumerate(mags):
    zt = ray_top(L['hood'], x, y); check(f'wood over hood magnet {i + 1}', zt - (HOOD_BOT + MAGNET_H) >= 1.0, f'{zt - HOOD_BOT - MAGNET_H:.2f} mm')
ux = (USB_X[0] + USB_X[1]) / 2; yb = max(y for x, y in L['hood'].vertices[:, :2] if abs(x - ux) < 1) - 2.0
zt = ray_top(L['hood'], ux, yb); check('wood over the USB notch in the hood', zt - USB_Z1 >= 2.0, f'{zt - USB_Z1:.2f} mm')

P, _ = trimesh.sample.sample_surface_even(L['case'], 80000, seed=3)
skip = unary_union([cav.buffer(0.3), sbox(USB_X[0] - .3, 90, USB_X[1] + .3, 200)] + [Point(x, y).buffer(MAGNET_D / 2 + .3) for x, y in mags])
outer = P[~shapely.contains_xy(skip, P[:, 0], P[:, 1]) & (P[:, 2] < PLATE_TOP - 0.05)]
dist = np.min([shapely.distance(shapely.points(outer[:, 0], outer[:, 1]), cav.exterior)], axis=0)
low = outer[:, 2] < FLOOR_TOP
check('thinnest outer wall (outline to cavity) >= 3.0 mm', dist[~low].min() >= 3.0 - 0.05, f'{dist[~low].min():.2f} mm')
check('wood under the battery pocket', FLOOR_MIN >= 3.0, f'{FLOOR_MIN} mm, as in the olive case')
# rim width at the top (cavity edge to the scoop / round)
for z in (WALL_TOP - 0.3, WALL_TOP - 1.0):
    sec = L['case'].section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    from scipy.spatial import cKDTree
    bnd = np.vstack([np.array(LineString(e[:, :2]).segmentize(0.1).coords) for e in sec.discrete])
    keep = (shapely.distance(shapely.points(bnd[:, 0], bnd[:, 1]), cav.exterior) > 0.05) \
        & ~((bnd[:, 0] > HOOD_X0 - 0.5) & (bnd[:, 1] > HOOD_Y0 - 0.5)) & ~((bnd[:, 0] > USB_X[0] - 0.5) & (bnd[:, 0] < USB_X[1] + 0.5) & (bnd[:, 1] > 100))
    cp = np.array([c for c in np.array(cav.segmentize(0.5).exterior.coords) if not (c[0] > HOOD_X0 - 5 and c[1] > HOOD_Y0 - 5) and not (USB_X[0] - 3 < c[0] < USB_X[1] + 3 and c[1] > 100)])
    w = cKDTree(bnd[keep]).query(cp)[0].min()
    check(f'rim width {WALL_TOP - z:.1f} mm below the top >= 2.5 mm', w >= 2.5, f'{w:.2f} mm')
front = L['case'].section(plane_origin=[100, 0, 0], plane_normal=[1, 0, 0])
fp = max([Polygon(e[:, 1:3]) for e in front.discrete], key=lambda p: p.area)
yl = fp.bounds[1]; zl = max(z for y, z in fp.exterior.coords if y < yl + 0.4)
check('front lip height at the deepest part of the scoop (x 100)', zl >= 6.0, f'{zl:.1f} mm')
for i, (x, y) in enumerate(mags):
    m = Point(x, y).buffer(MAGNET_D / 2)
    s = L['case'].section(plane_origin=[0, 0, HOOD_BOT - 1.0], plane_normal=[0, 0, 1])
    op = max([Polygon(e[:, :2]) for e in s.discrete if len(e) > 3], key=lambda p: p.area)
    check(f'wood outside case magnet {i + 1} >= 1.0 mm', op.exterior.distance(m) >= 1.0, f'{op.exterior.distance(m):.2f} mm')

# ---- stock and tools
cs = L['case'].extents; hs = L['hood'].extents
check('case fits a 170 x 138 blank with a 1/8" bit all round', cs[0] + 2 * 3.2 <= 170 and cs[1] + 2 * 3.2 <= 138,
      f'{cs[0]:.1f} x {cs[1]:.1f}, {(170 - cs[0]) / 2:.1f} / {(138 - cs[1]) / 2:.1f} mm a side')
check('case is 20 mm thick (planed blank)', cs[2] <= 20.0, f'{cs[2]:.2f} mm')
check('hood fits a 40 x 66 blank with a 1/8" bit all round', hs[0] + 2 * 3.2 <= 40 and hs[1] + 2 * 3.2 <= 66,
      f'{hs[0]:.1f} x {hs[1]:.1f}, {(40 - hs[0]) / 2:.1f} / {(66 - hs[1]) / 2:.1f} mm a side')
check('hood is 7.2 mm thick (blank planed from 11.5)', hs[2] <= 7.25, f'{hs[2]:.2f} mm')
outp = Polygon(cove_outline().exterior)
conc = outp.buffer(-1.6, quad_segs=32).buffer(1.6, quad_segs=32).symmetric_difference(outp).area
check('outline has no inside corner tighter than the 1/8" bit', conc < 1.0, f'{conc:.2f} mm2 off')
check('fit of the case surface to the design', rep['case_surface_fit_error_mm'] <= 0.05, f"{rep['case_surface_fit_error_mm']} mm")
check('fit of the hood surface to the design', rep['hood_surface_fit_error_mm'] <= 0.15, f"{rep['hood_surface_fit_error_mm']} mm (worst on the 1.2 mm edge round)")
check('case top and bottom rounds made', rep['case_rounds']['top'] and rep['case_rounds']['bottom'])

n = sum(not r['ok'] for r in RES); print(f'\n{len(RES) - n} passed, {n} failed')
json.dump(RES, open(HERE / 'out' / 'check_report.json', 'w'), indent=1)
