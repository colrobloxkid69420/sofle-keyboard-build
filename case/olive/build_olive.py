"""Sofle olive wood case: CNC-friendly solid-wood case per half, plus a wooden controller hood and a 1.5 mm switch plate.

Parts per half (right = exact mirror of left):
  case   one block of olive wood, 2.5D pockets from the top + 5 counterbores from below
  hood   lid over the controller and OLED, milled from below out of a thinner board, held by 4 x 2 mm magnets
  plate  1.5 mm aluminium or FR4 plate (laser / waterjet / PCB fab), screwed to M2 standoffs

Outputs (out/): STEP per part and per assembled half, STL per part, DXF of the plate, build_report.json.
Also a CNC version of the plate (plate_cnc, STEP + DXF) with dogbone corners for a PLATE_CNC_TOOL_D end mill.

Run:  python build_olive.py        (needs cadquery, shapely, numpy, trimesh)
"""
import json, math, sys
from pathlib import Path
import numpy as np
import cadquery as cq
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'v12' / 'fit-check'))
from params_olive import *          # noqa
from pcbgeo import outline as PCB_OUTLINE, Tgeom, T, M

OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
SIDE = 'left'                        # everything is built in the left frame and mirrored for the right half
REPORT = {}


# ------------------------------------------------------------------------------------------------ PCB-derived data
def keys():
    out = []
    for r, m in M.items():
        if not r.startswith('SW') or r == 'SW25': continue
        cx, cy = T(SIDE, m['x'], m['y'])
        out.append((r, cx, cy, -m['rot']))
    return out


def rsq(cx, cy, w, ang):
    return affinity.rotate(sbox(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2), ang, origin=(cx, cy))


def caps(w=CAP):
    return unary_union([rsq(cx, cy, w, a) for _, cx, cy, a in keys()])


def pcb():
    return Tgeom(SIDE, PCB_OUTLINE)


def th(name):
    return T(SIDE, M[name]['x'], M[name]['y'])


# ------------------------------------------------------------------------------------------------ 2D helpers
def to_wire(poly):
    pts = list(poly.exterior.coords)[:-1]
    return cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in pts], close=True)


def biggest(ws):
    return max(ws, key=lambda w: cq.Face.makeFromWires(w).Area())


def wire_to_poly(w, step=0.3):
    n = max(200, int(math.ceil(w.Length() / step)))
    ps = w.positions([i / n for i in range(n)])
    return Polygon([(p.x, p.y) for p in ps]).buffer(0)


def prism_face(face, z0, z1):
    return cq.Solid.extrudeLinear(face.moved(cq.Location(cq.Vector(0, 0, z0))), cq.Vector(0, 0, z1 - z0))


def prism_wire(w, z0, z1):
    return prism_face(cq.Face.makeFromWires(w), z0, z1)


def rbox(x0, y0, x1, y1, z0, z1, r):
    s = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    if r > 0: s = s.edges('|Z').fillet(r)
    return s.val()


def cyl(x, y, d, z0, z1):
    return cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, y, z0))


def poly_prism(poly, z0, z1):
    return prism_wire(to_wire(poly), z0, z1)


# ------------------------------------------------------------------------------------------------ outlines
def outlines():
    """cavity wire (keycaps + PCB + GAP, true arcs) and outer wire (cavity + WALL, concave corners >= OUTER_SMOOTH)."""
    U = unary_union([pcb(), caps()])
    U = U.buffer(0.3, join_style=2).buffer(-0.3, join_style=2).simplify(0.02)       # weld the keycap squares
    U = max([U] if U.geom_type == 'Polygon' else list(U.geoms), key=lambda p: p.area)
    U = Polygon(U.exterior)
    base = to_wire(U)
    cav = biggest(base.offset2D(GAP, 'arc'))
    outer = biggest(biggest(cav.offset2D(WALL + OUTER_SMOOTH, 'arc')).offset2D(-OUTER_SMOOTH, 'arc'))
    return U, cav, outer


def hood_cutter(z0, z1, r=3.0):
    """quadrant x >= HOOD_X0, y >= HOOD_Y0 with its corner rounded (the hood's front key-side corner)."""
    w = cq.Workplane('XY').box(200, 200, z1 - z0, centered=False).translate((HOOD_X0, HOOD_Y0, z0))
    return w.edges('|Z').edges(cq.selectors.NearestToPointSelector((HOOD_X0, HOOD_Y0, (z0 + z1) / 2))).fillet(r).val()


def usb_notch(z0, z1, round_top):
    """notch for the USB-C plug and the power switch through the back wall (open at the bottom of the hood)."""
    w = cq.Workplane('XY').box(USB_X[1] - USB_X[0], 100, z1 - z0, centered=False).translate((USB_X[0], 100, z0))
    if round_top:
        w = w.edges('|Y').edges('>Z').fillet(USB_R)
    return w.val()


def hood_pocket_poly(cav_poly):
    """underside pocket of the hood: the cavity beyond the hood's front wall, open on the key side.
    Convex corners are rounded to >= TOOL_R + 0.4 so the end mill can cut them."""
    p = cav_poly.intersection(sbox(HOOD_X0 - 3.0, HOOD_POCKET_Y0, 400, 400))
    r = TOOL_R + 0.4
    return p.buffer(-r, join_style=1, quad_segs=32).buffer(r, join_style=1, quad_segs=32)


def magnet_points(cav_poly, out_poly):
    """magnet centres on the middle line of the wall, inside the hood footprint."""
    mid = cav_poly.buffer(WALL / 2, quad_segs=32).exterior
    pts = []
    for y in (85.0, 104.0):                                    # outer side wall
        pts.append((round(mid.intersection(sbox(100, y - 0.005, 300, y + 0.005)).bounds[2], 3), y))
    x = USB_X[1] + MAGNET_D / 2 + 1.2                             # back wall, just past the USB notch
    pts.append((x, round(mid.intersection(sbox(x - 0.005, 60, x + 0.005, 300)).bounds[3], 3)))
    return pts


# ------------------------------------------------------------------------------------------------ parts
def build():
    U, cav_w, outer_w = outlines()
    cav_face, outer_face = cq.Face.makeFromWires(cav_w), cq.Face.makeFromWires(outer_w)
    cav_poly, out_poly = wire_to_poly(cav_w), wire_to_poly(outer_w)
    mags = magnet_points(cav_poly, out_poly)
    REPORT['magnets'] = mags
    REPORT['outer_bounds'] = [round(v, 2) for v in out_poly.bounds]
    REPORT['outer_size'] = [round(out_poly.bounds[2] - out_poly.bounds[0], 2), round(out_poly.bounds[3] - out_poly.bounds[1], 2)]

    # ---- case
    body = cq.Workplane('XY').add(prism_face(outer_face, 0, WALL_TOP))
    body = body.edges('>Z').fillet(2.0).val()                  # round-over of the outer top edge (a 2 mm round-over bit)
    cut = [prism_face(cav_face, FLOOR_TOP, WALL_TOP + 1)]
    bx0, by0, bx1, by1 = BATTERY
    cut.append(rbox(bx0, by0, bx1, by1, FLOOR_MIN, FLOOR_TOP + 0.5, 2.5))
    for x0, y0, x1, y1 in PIN_RELIEFS:
        cut.append(rbox(x0, y0, x1, y1, FLOOR_TOP - PIN_RELIEF_D, FLOOR_TOP + 0.5, 2.5))
    cut.append(prism_face(outer_face, HOOD_BOT, WALL_TOP + 5).intersect(hood_cutter(HOOD_BOT, WALL_TOP + 5)))
    ux0, ux1 = USB_X
    cut.append(usb_notch(USB_Z0, WALL_TOP + 5, False))
    for t in STANDOFFS:
        x, y = th(t)
        cut.append(cyl(x, y, FLOOR_HOLE_D, -1, FLOOR_TOP + 1))
        cut.append(cyl(x, y, CBORE_D, -1, FLOOR_TOP - CBORE_WOOD))
    for x, y in mags:
        cut.append(cyl(x, y, MAGNET_D, HOOD_BOT - MAGNET_H, HOOD_BOT + 1))
    case = body
    for c in cut: case = case.cut(c)
    case = case.clean()

    # ---- hood
    hood = prism_face(outer_face, HOOD_BOT, HOOD_TOP).intersect(hood_cutter(HOOD_BOT, HOOD_TOP))
    hood = cq.Workplane('XY').add(hood)
    try:
        hood = hood.faces('>Z').edges().fillet(1.5)
    except Exception as e:                                       # the round-over is cosmetic; keep going without it
        print('hood top round-over skipped:', e)
    hood = hood.val()
    pocket = hood_pocket_poly(cav_poly)
    REPORT['hood_pocket_bounds'] = [round(v, 2) for v in pocket.bounds]
    hc = [poly_prism(pocket, HOOD_BOT - 1, HOOD_POCKET_TOP)]
    wx0, wx1, wy0, wy1 = OLED_WIN
    hc.append(rbox(wx0, wy0, wx1, wy1, HOOD_POCKET_TOP - 1, HOOD_TOP + 1, WIN_R))
    hc.append(rbox(wx0 - WIN_REBATE, wy0 - WIN_REBATE, wx1 + WIN_REBATE, wy1 + WIN_REBATE,
                   HOOD_POCKET_TOP - 1, HOOD_POCKET_TOP + WIN_REBATE_D, WIN_R + WIN_REBATE))
    hc.append(usb_notch(HOOD_BOT - 1, USB_Z1, True))
    for x, y in mags:
        hc.append(cyl(x, y, MAGNET_D, HOOD_BOT - 1, HOOD_BOT + MAGNET_H))
    for c in hc: hood = hood.cut(c)
    hood = hood.clean()

    # ---- plate
    pl = Polygon(pcb().exterior)                   # PCB outline only: the PCB's per-key LED windows don't belong in the plate
    holes = [rsq(cx, cy, 14.0, a) for _, cx, cy, a in keys()]
    ex, ey = T(SIDE, M['SW25']['x'], M['SW25']['y'])
    holes.append(sbox(ex - 7.5, ey - 7.5, ex + 7.5, ey + 7.5))           # EC11 encoder
    holes.append(pocket.intersection(pl))                                 # controller, OLED header and reset switch
    plate2d = pl.difference(unary_union(holes)).buffer(0)
    plate2d = max([plate2d] if plate2d.geom_type == 'Polygon' else list(plate2d.geoms), key=lambda p: p.area)
    plate = plate_solid(plate2d)
    # CNC version of the plate: dogbones in every sharp inside corner for a PLATE_CNC_TOOL_D end mill
    # (true circles cut from the solid, so the STEP keeps real arcs; plate2d_cnc is the same shape as a polygon, for checks)
    plate2d_cnc, db = dogbone(plate2d, PLATE_CNC_TOOL_D / 2)
    plate_cnc = plate
    for x, y in db:
        plate_cnc = plate_cnc.cut(cyl(x, y, PLATE_CNC_TOOL_D, PLATE_BOT - 1, PLATE_TOP + 1))
    plate_cnc = max(plate_cnc.Solids(), key=lambda v: v.Volume()).clean()
    REPORT['plate_cnc_dogbones'] = len(db)

    # ---- reference bodies for the assembly (not for cutting)
    pcbs = cq.Solid.extrudeLinear(cq.Face.makeFromWires(to_wire(pl)), cq.Vector(0, 0, PCB_T)).moved(cq.Location(cq.Vector(0, 0, PCB_BOT)))
    for t in STANDOFFS:
        x, y = th(t); pcbs = pcbs.cut(cyl(x, y, 4.1, PCB_BOT - 1, PCB_TOP + 1))
    standoffs = [cyl(*th(t), 3.5, FLOOR_TOP, PLATE_BOT) for t in STANDOFFS]
    battery = rbox(bx0 + 0.5, by0 + 0.5, bx1 - 0.5, by1 - 0.5, FLOOR_MIN, FLOOR_MIN + 6.0, 0.8)
    return dict(U=U, cav_poly=cav_poly, out_poly=out_poly, pocket=pocket, plate2d=plate2d, plate2d_cnc=plate2d_cnc, plate_cnc=plate_cnc,
                case=case, hood=hood, plate=plate, pcb=pcbs, standoffs=standoffs, battery=battery)


def dogbone(poly, r, min_turn_deg=20.0):
    """Add a dogbone at every sharp inside corner of the material in poly, so an end mill of radius r can reach the whole
    outline. Each dogbone is a circle of radius r through the corner, centred on the corner's bisector in the open side."""
    poly = orient(poly, 1.0)                         # material on the left of every ring
    cuts, centres = [], []
    for ring in [poly.exterior, *poly.interiors]:
        c = np.array(ring.coords[:-1])
        n = len(c)
        for i in range(n):
            p0, p1, p2 = c[i - 1], c[i], c[(i + 1) % n]
            e1, e2 = p1 - p0, p2 - p1
            l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
            if l1 < 1e-6 or l2 < 1e-6: continue
            e1, e2 = e1 / l1, e2 / l2
            cross = e1[0] * e2[1] - e1[1] * e2[0]
            turn = math.degrees(math.atan2(cross, float(e1 @ e2)))
            if turn > -min_turn_deg: continue        # left turn (outside corner of the material) or a gentle bend
            u = -e1 + e2; u /= np.linalg.norm(u)     # bisector, pointing into the open side
            cx, cy = p1 + r * u
            cuts.append(Point(cx, cy).buffer(r, quad_segs=32))
            centres.append((float(cx), float(cy)))
    out = poly.difference(unary_union(cuts)).buffer(0) if cuts else poly
    if out.geom_type != 'Polygon':                   # a dogbone can cut off a sliver too thin to mill anyway: drop it
        parts = sorted(out.geoms, key=lambda g: g.area)
        REPORT['plate_cnc_dropped_slivers_mm2'] = [round(g.area, 2) for g in parts[:-1]]
        out = parts[-1]
    return out, centres


def plate_solid(plate2d):
    plate = cq.Workplane('XY').add(cq.Solid.extrudeLinear(
        cq.Face.makeFromWires(to_wire(Polygon(plate2d.exterior)),
                              [to_wire(Polygon(i)).moved(cq.Location()) for i in plate2d.interiors]),
        cq.Vector(0, 0, PLATE_T)).moved(cq.Location(cq.Vector(0, 0, PLATE_BOT)))).val()
    for t in STANDOFFS:
        x, y = th(t)
        plate = plate.cut(cyl(x, y, PLATE_HOLE_D, PLATE_BOT - 1, PLATE_TOP + 1))
        csk = cq.Solid.makeCone(0.0, PLATE_CSK_D / 2 + 0.5, PLATE_CSK_D / 2 + 0.5, cq.Vector(x, y, PLATE_TOP - PLATE_CSK_D / 2))
        plate = plate.cut(csk)
    return plate.clean()


def mirror(shape):
    return shape.mirror('YZ', cq.Vector(MIRROR_X, 0, 0))


def export_all(P):
    from cadquery import exporters
    files = {}
    for side in ('left', 'right'):
        f = (lambda s: s) if side == 'left' else mirror
        parts = {k: f(P[k]) for k in ('case', 'hood', 'plate')}
        for k, s in parts.items():
            for ext in ('step', 'stl'):
                fn = OUT / f'sofle_olive_{side}_{k}.{ext}'
                if ext == 'step': cq.exporters.export(cq.Workplane().add(s), str(fn))
                else: cq.exporters.export(cq.Workplane().add(s), str(fn), tolerance=0.02, angularTolerance=0.1)
                files[fn.name] = round(fn.stat().st_size / 1024, 1)
            REPORT[f'{side}_{k}_volume_cm3'] = round(s.Volume() / 1000, 2)
            REPORT[f'{side}_{k}_valid'] = s.isValid()
        asm = cq.Assembly(name=f'sofle_olive_{side}')
        asm.add(parts['case'], name='case', color=cq.Color(0.55, 0.45, 0.25))
        asm.add(parts['hood'], name='hood', color=cq.Color(0.6, 0.5, 0.3))
        asm.add(parts['plate'], name='plate', color=cq.Color(0.75, 0.75, 0.78))
        asm.add(f(P['pcb']), name='pcb_reference', color=cq.Color(0.1, 0.1, 0.1))
        asm.add(f(P['battery']), name='battery_reference', color=cq.Color(0.2, 0.3, 0.7))
        for i, s in enumerate(P['standoffs']):
            asm.add(f(s), name=f'standoff_{i}', color=cq.Color(0.8, 0.65, 0.2))
        fn = OUT / f'sofle_olive_{side}_assembly.step'
        asm.save(str(fn))
        files[fn.name] = round(fn.stat().st_size / 1024, 1)
        # plate DXF (flat, z = 0) for laser / waterjet / PCB fab
        flat = cq.Workplane('XY').add(f(P['plate']).moved(cq.Location(cq.Vector(0, 0, -PLATE_BOT))))
        fn = OUT / f'sofle_olive_{side}_plate.dxf'
        exporters.export(flat.section(0.75), str(fn))
        files[fn.name] = round(fn.stat().st_size / 1024, 1)
        # CNC plate (dogbone corners): STEP and DXF
        cnc = f(P['plate_cnc'])
        fn = OUT / f'sofle_olive_{side}_plate_cnc.step'
        cq.exporters.export(cq.Workplane().add(cnc), str(fn))
        files[fn.name] = round(fn.stat().st_size / 1024, 1)
        REPORT[f'{side}_plate_cnc_volume_cm3'] = round(cnc.Volume() / 1000, 2)
        REPORT[f'{side}_plate_cnc_valid'] = cnc.isValid()
        flat = cq.Workplane('XY').add(cnc.moved(cq.Location(cq.Vector(0, 0, -PLATE_BOT))))
        fn = OUT / f'sofle_olive_{side}_plate_cnc.dxf'
        exporters.export(flat.section(0.75), str(fn))
        files[fn.name] = round(fn.stat().st_size / 1024, 1)
    REPORT['files_kb'] = files


if __name__ == '__main__':
    P = build()
    REPORT['stack'] = dict(floor_min=FLOOR_MIN, floor_top=FLOOR_TOP, pcb=[PCB_BOT, PCB_TOP], plate=[PLATE_BOT, PLATE_TOP],
                           wall_top=WALL_TOP, hood=[HOOD_BOT, HOOD_POCKET_TOP, HOOD_TOP], standoff=STANDOFF_L)
    export_all(P)
    json.dump(REPORT, open(OUT / 'build_report.json', 'w'), indent=1)
    print(json.dumps(REPORT, indent=1))
