"""Sofle Cove case: the olive case with a sculpted outside and a lower hood.

Same insides as ../olive (cavity, battery pocket, pin reliefs, standoffs, counterbores, magnets, USB-C notch, plate),
so the plate files and every part on the BOM stay the same. New:
  - outline with flared corners and a slightly concave inner edge
  - a long thumb scoop in the front edge (a B-spline surface), 1.5 mm round on the top edge, 5 mm round on the bottom edge
  - a hood 4.3 mm lower (controller and OLED soldered low, see params_cove.py) whose outer side sweeps down to the rim

Outputs (out/): STEP and STL per part and side, an assembly STEP per side, a DXF per part with the 2.5D features on
named layers, build_report.json. Run:  python build_cove.py   (cadquery, shapely, numpy, scipy, ezdxf)
"""
import json, math, sys, time
from pathlib import Path
import numpy as np
import cadquery as cq
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
import shapely
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.TColStd import TColStd_Array2OfReal
from OCP.GeomAbs import GeomAbs_C2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Vec

HERE = Path(__file__).resolve().parent
OLIVE = HERE.parent / 'olive'
for p in (HERE, OLIVE, HERE.parent / 'v12' / 'fit-check'):
    sys.path.insert(0, str(p))
import params_cove as PC
import build_olive as B
for k in PC.OVERRIDES:                     # build_olive's helpers read these module globals
    setattr(B, k, getattr(PC, k))
from params_cove import *                  # noqa

OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
REPORT = {}


# ------------------------------------------------------------------------------------------------ 2D outline
def fil(pts):
    out = []; n = len(pts); P = np.array([p[:2] for p in pts], float)
    for i in range(n):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]; r = pts[i][2]
        u = (p0 - p1) / np.linalg.norm(p0 - p1); v = (p2 - p1) / np.linalg.norm(p2 - p1)
        a = np.arccos(np.clip(u @ v, -1, 1)); t = r / np.tan(a / 2); bis = (u + v) / np.linalg.norm(u + v); c = p1 + bis * r / np.sin(a / 2)
        s, e = p1 + u * t - c, p1 + v * t - c; A = np.arctan2(s[1], s[0]); d = (np.arctan2(e[1], e[0]) - A + np.pi) % (2 * np.pi) - np.pi
        for k in np.linspace(0, 1, 40): out.append(c + r * np.array([np.cos(A + d * k), np.sin(A + d * k)]))
    return Polygon(out)


def soft(p, sig, n=1600):
    L = p.exterior.length; q = np.array([p.exterior.interpolate(i / n, normalized=True).coords[0] for i in range(n)])
    k = sig / (L / n)
    return Polygon(np.c_[gaussian_filter1d(q[:, 0], k, mode='wrap'), gaussian_filter1d(q[:, 1], k, mode='wrap')])


def arc(a, b, sag, n=40):
    """points from a to b, bowed to the right of the direction by sag"""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n)[:, None]
    d = (b - a) / np.linalg.norm(b - a); nrm = np.array([d[1], -d[0]])
    return list(a + (b - a) * t + nrm * 4 * t * (1 - t) * sag)


def cove_outline():
    pts = (arc((-4.3, 125.9), (-4.3, 15), -1.7)[:-1] + arc((-4.3, 15), (134, -4.0), 2.4)[:-1] + arc((134, -4.0), (146.5, -4.0), 0)[:-1]
           + [(157.6, 18), (157.6, 24)] + arc((157.6, 24), (153.4, 124.3), -4.4)[1:-1] + arc((153.4, 124.3), (-4.3, 125.9), -.2)[:-1])
    p = Polygon(pts).buffer(0).buffer(-7.5, quad_segs=48).buffer(7.5, quad_segs=48)
    return soft(p, 1.6)


def crest(cav, land, fillet=70, sig=9):
    """smooth guide line just outside the cavity, where the sculpted surfaces start"""
    p = cav.buffer(land, quad_segs=32).buffer(fillet, quad_segs=96).buffer(-fillet, quad_segs=96); q = soft(Polygon(p.exterior), sig)
    pts = np.array(cav.buffer(land - .5).exterior.coords)[::4]
    need = max(0, -min((1 if q.contains(Point(c)) else -1) * q.exterior.distance(Point(c)) for c in pts))
    return q.buffer(need, quad_segs=32)


def spline_wire(poly, n=320):
    """closed periodic B-spline through n evenly spaced points of the polygon"""
    L = poly.exterior.length
    pts = [poly.exterior.interpolate(i / n, normalized=True).coords[0] for i in range(n)]
    e = cq.Edge.makeSpline([cq.Vector(x, y, 0) for x, y in pts], periodic=True)
    w = cq.Wire.assembleEdges([e])
    dev = max(poly.exterior.distance(Point(p.x, p.y)) for p in (e.positionAt(t) for t in np.linspace(0, 1, 2000, endpoint=False)))
    return w, dev


# ------------------------------------------------------------------------------------------------ height fields
def sd(poly, X, Y):
    """signed distance to a polygon's boundary, + outside"""
    d = shapely.distance(shapely.points(X.ravel(), Y.ravel()), poly.exterior)
    i = shapely.contains_xy(poly, X.ravel(), Y.ravel())
    return np.where(i, -d, d).reshape(X.shape)


def smax(a, b, k):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)


def smin(a, b, k): return -smax(-a, -b, k)


def sstep(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def case_top(X, Y, out, cav):
    """rim height: flat at WALL_TOP, the thumb scoop along the front"""
    do = -sd(out, X, Y)                                         # + inside the outline
    u = np.clip((X - SCOOP_X[0]) / (SCOOP_X[1] - SCOOP_X[0]), 0, 1)
    D = SCOOP_DEPTH * np.sin(np.pi * u ** 1.3) ** 1.3 * sstep((46 - Y) / 12)
    D3 = sd(crest(cav, SCOOP_LAND), X, Y); D3s = smax(D3, 0 * D3, 1.3)
    p = np.clip(D3s / np.maximum(D3s + do, 2.0), 0, 1)
    return WALL_TOP - D * (1 - (1 - p) ** 2)


def hood_top(X, Y, out, cav):
    """hood height: flat roof, outer side sweeping down to the rim, sloped front, chamfered key side"""
    do = -sd(out, X, Y); DC = sd(cav, X, Y); w = np.maximum(DC + do, 5.0)
    ph = np.clip((DC - 1.7) / np.maximum(w - 1.7, 3), 0, 1); side = sstep((X - 138) / 6)
    zh = HOOD_TOP - (HOOD_TOP - HOOD_FLARE_END) * side * (1 - (1 - ph) ** 2)
    zf = HOOD_BOT + HOOD_LIP + (Y - HOOD_Y0) * (HOOD_TOP - HOOD_BOT - HOOD_LIP) / HOOD_RAMP
    zk = HOOD_TOP - HOOD_KEY_CHAMFER + (X - HOOD_X0)
    z = smin(zh, zf, .6); z = smin(z, zk, .4)                  # zh <= HOOD_TOP already
    e = np.clip((HOOD_ROUND - do) / HOOD_ROUND, 0, 0.97)        # round over the outer edge, whatever its height
    return z - HOOD_ROUND * (1 - np.sqrt(1 - e ** 2))


def heightfield_solid(f, x0, x1, y0, y1, h, drop=60.0):
    """solid bounded above by z = f(x, y): a bicubic spline through a grid of f (scipy), handed to OCC as an exact
    B-spline surface with x(u) = u and y(v) = v (poles at the Greville points), extruded `drop` downwards"""
    from scipy.interpolate import RectBivariateSpline
    from OCP.Geom import Geom_BSplineSurface
    from OCP.TColgp import TColgp_Array2OfPnt
    from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
    from OCP.gp import gp_Pnt
    xs = np.arange(x0, x1 + h / 2, h); ys = np.arange(y0, y1 + h / 2, h)
    X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = f(X, Y)
    S = RectBivariateSpline(xs, ys, Z, kx=3, ky=3, s=0)
    tx, ty, c = S.get_knots()[0], S.get_knots()[1], S.get_coeffs()
    assert tx[0] == tx[3] and ty[0] == ty[3] and len(c) == (len(tx) - 4) * (len(ty) - 4)   # full clamped knot vectors
    nu, nv = len(tx) - 4, len(ty) - 4; C = c.reshape(nu, nv)
    gx = (tx[1:nu + 1] + tx[2:nu + 2] + tx[3:nu + 3]) / 3; gy = (ty[1:nv + 1] + ty[2:nv + 2] + ty[3:nv + 3]) / 3
    P = TColgp_Array2OfPnt(1, nu, 1, nv)
    for i in range(nu):
        for j in range(nv):
            P.SetValue(i + 1, j + 1, gp_Pnt(float(gx[i]), float(gy[j]), float(C[i, j])))
    def knots(t):
        u, m = np.unique(np.round(t, 9), return_counts=True)
        K = TColStd_Array1OfReal(1, len(u)); M = TColStd_Array1OfInteger(1, len(u))
        for i, (a, b) in enumerate(zip(u, m)): K.SetValue(i + 1, float(a)); M.SetValue(i + 1, int(b))
        return K, M
    KU, MU = knots(tx); KV, MV = knots(ty)
    srf = Geom_BSplineSurface(P, KU, KV, MU, MV, 3, 3)
    face = BRepBuilderAPI_MakeFace(srf, 1e-6).Face()
    sol = BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, -drop)).Shape()
    # error of the OCC surface against f, at points between the grid nodes
    rng = np.random.default_rng(1); pu = rng.uniform(x0 + h, x1 - h, 3000); pv = rng.uniform(y0 + h, y1 - h, 3000)
    err = max(abs(srf.Value(float(a), float(b)).Z() - float(f(np.array([[a]]), np.array([[b]]))[0, 0])) for a, b in zip(pu[:300], pv[:300]))
    xy = max(abs(srf.Value(float(a), float(b)).X() - a) + abs(srf.Value(float(a), float(b)).Y() - b) for a, b in zip(pu[:50], pv[:50]))
    return cq.Shape.cast(sol), float(max(err, xy)), (nu, nv)


def top_edges(shape, zmin):
    """edges of the highest-reaching non-planar-at-bottom faces: every edge of faces whose centre is above zmin"""
    es = []
    for f in shape.Faces():
        if f.Center().z > zmin and f.geomType() not in ('PLANE',):
            es += f.Edges()
    return es


def fillet(shape, edges, r, what):
    try:
        s = shape.fillet(r, edges)
        if s.isValid():
            return s, True
        print(f'{what}: fillet gave an invalid solid, skipped')
    except Exception as e:
        print(f'{what}: fillet failed ({e}), skipped')
    return shape, False


# ------------------------------------------------------------------------------------------------ parts
def build():
    t0 = time.time()
    U, cav_w, _old_outer = B.outlines()
    cav_face = cq.Face.makeFromWires(cav_w)
    cav = B.wire_to_poly(cav_w, 0.15)
    out = cove_outline()
    out_w, dev = spline_wire(out)
    out_face = cq.Face.makeFromWires(out_w)
    outp = B.wire_to_poly(out_w, 0.2)
    REPORT['outline_spline_deviation_mm'] = round(dev, 4)
    REPORT['outer_bounds'] = [round(v, 2) for v in outp.bounds]
    REPORT['outer_size'] = [round(outp.bounds[2] - outp.bounds[0], 2), round(outp.bounds[3] - outp.bounds[1], 2)]
    mags = B.magnet_points(cav, outp)
    pocket = B.hood_pocket_poly(cav)
    REPORT['magnets'] = mags

    # ---- case body: outline prism under the rim surface, then the edge rounds
    b = outp.bounds
    top, err, poles = heightfield_solid(lambda X, Y: case_top(X, Y, outp, cav), b[0] - 2, b[2] + 2, b[1] - 2, b[3] + 2, 1.0)
    REPORT['case_surface_fit_error_mm'] = round(err, 4); REPORT['case_surface_poles'] = poles
    body = B.prism_face(out_face, 0, WALL_TOP + 8).intersect(top).clean()
    body = max(body.Solids(), key=lambda s: s.Volume())
    tf = [f for f in body.Faces() if f.geomType() != 'PLANE' and f.Center().z > WALL_TOP - 3 and abs(f.normalAt().z) > 0.5]
    tedges = [e for f in tf for e in f.Edges()]
    body, ok1 = fillet(body, tedges, TOP_ROUND, 'case top edge')
    bedges = [e for e in body.Edges() if abs(e.Center().z) < 1e-3 and e.BoundingBox().zmax < 1e-3]
    body, ok2 = fillet(body, bedges, BOTTOM_ROUND, 'case bottom edge')
    REPORT['case_rounds'] = dict(top=ok1, bottom=ok2)

    cut = [B.prism_face(cav_face, FLOOR_TOP, WALL_TOP + 8)]
    bx0, by0, bx1, by1 = BATTERY
    cut.append(B.rbox(bx0, by0, bx1, by1, FLOOR_MIN, FLOOR_TOP + 0.5, 2.5))
    for x0, y0, x1, y1 in PIN_RELIEFS:
        cut.append(B.rbox(x0, y0, x1, y1, FLOOR_TOP - PIN_RELIEF_D, FLOOR_TOP + 0.5, 2.5))
    hood_q = B.prism_face(out_face, HOOD_BOT, WALL_TOP + 8).intersect(B.hood_cutter(HOOD_BOT, WALL_TOP + 8))
    cut.append(hood_q)
    cut.append(B.usb_notch(USB_Z0, WALL_TOP + 8, False))
    for t in STANDOFFS:
        x, y = B.th(t)
        cut.append(B.cyl(x, y, FLOOR_HOLE_D, -1, FLOOR_TOP + 1))
        cut.append(B.cyl(x, y, CBORE_D, -1, FLOOR_TOP - CBORE_WOOD))
    for x, y in mags:
        cut.append(B.cyl(x, y, MAGNET_D, HOOD_BOT - MAGNET_H, HOOD_BOT + 1))
    case = body
    for c in cut: case = case.cut(c)
    case = max(case.Solids(), key=lambda s: s.Volume()).clean()
    REPORT['case_time_s'] = round(time.time() - t0, 1)

    # ---- hood
    t1 = time.time()
    hb = B.prism_face(out_face, HOOD_BOT, HOOD_TOP + 5).intersect(B.hood_cutter(HOOD_BOT, HOOD_TOP + 5))
    hbb = hb.BoundingBox()
    htop, herr, hpoles = heightfield_solid(lambda X, Y: hood_top(X, Y, outp, cav), hbb.xmin - 2, hbb.xmax + 2, hbb.ymin - 2, hbb.ymax + 2, 0.3)
    REPORT['hood_surface_fit_error_mm'] = round(herr, 4); REPORT['hood_surface_poles'] = hpoles
    hood = hb.intersect(htop).clean()
    hood = max(hood.Solids(), key=lambda s: s.Volume())
    REPORT['hood_round'] = f'{HOOD_ROUND} mm, in the surface'
    hc = [B.poly_prism(pocket, HOOD_BOT - 1, HOOD_POCKET_TOP)]
    wx0, wx1, wy0, wy1 = OLED_WIN
    hc.append(B.rbox(wx0, wy0, wx1, wy1, HOOD_POCKET_TOP - 1, HOOD_TOP + 2, WIN_R))
    hc.append(B.rbox(wx0 - WIN_REBATE, wy0 - WIN_REBATE, wx1 + WIN_REBATE, wy1 + WIN_REBATE,
                     HOOD_POCKET_TOP - 1, HOOD_POCKET_TOP + WIN_REBATE_D, WIN_R + WIN_REBATE))
    hc.append(B.usb_notch(HOOD_BOT - 1, USB_Z1, True))
    for x, y in mags:
        hc.append(B.cyl(x, y, MAGNET_D, HOOD_BOT - 1, HOOD_BOT + MAGNET_H))
    for c in hc: hood = hood.cut(c)
    hood = max(hood.Solids(), key=lambda s: s.Volume()).clean()
    REPORT['hood_time_s'] = round(time.time() - t1, 1)

    # ---- references for the assembly (not for cutting)
    pl = Polygon(B.pcb().exterior)
    pcbs = cq.Solid.extrudeLinear(cq.Face.makeFromWires(B.to_wire(pl)), cq.Vector(0, 0, PCB_T)).moved(cq.Location(cq.Vector(0, 0, PCB_BOT)))
    standoffs = [B.cyl(*B.th(t), 3.5, FLOOR_TOP, PLATE_BOT) for t in STANDOFFS]
    battery = B.rbox(bx0 + 0.5, by0 + 0.5, bx1 - 0.5, by1 - 0.5, FLOOR_MIN, FLOOR_MIN + 6.0, 0.8)
    plate = cq.importers.importStep(str(OLIVE / 'out' / 'sofle_olive_left_plate_cnc.step')).val()
    mcu, oled = stack_boxes()
    return dict(out=outp, cav=cav, pocket=pocket, mags=mags, case=case, hood=hood, pcb=pcbs, standoffs=standoffs,
                battery=battery, plate=plate, mcu=mcu, oled=oled)


def kbox(kx0, kx1, ky0, ky1):
    a = B.T('left', kx0, ky0); b = B.T('left', kx1, ky1)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def stack_boxes():
    """controller and OLED at their new heights (reference bodies)"""
    m = kbox(92.21, 109.99, 38.62, 71.64); o = kbox(94.5, 106.5, 38.6, 77.0)
    z0 = PCB_TOP + CTRL_GAP
    mcu = cq.Solid.makeBox(m[2] - m[0], m[3] - m[1], CTRL_T + CTRL_PARTS, cq.Vector(m[0], m[1], z0))
    oz = z0 + CTRL_T + CTRL_PARTS + OLED_TAPE
    oled = cq.Solid.makeBox(o[2] - o[0], o[3] - o[1], OLED_H, cq.Vector(o[0], o[1], oz))
    return mcu, oled


# ------------------------------------------------------------------------------------------------ export
def mirror(s): return s.mirror('YZ', cq.Vector(MIRROR_X, 0, 0))


def dxf_part(P, part, side, fn):
    """2.5D features on named layers (left frame mirrored for the right half). Depths in the layer names are z of the floor."""
    import ezdxf
    from shapely import affinity
    f = (lambda g: g) if side == 'left' else (lambda g: affinity.scale(g, -1, 1, origin=(MIRROR_X, 0)))
    doc = ezdxf.new('R2010', setup=True); ms = doc.modelspace()
    def poly(g, layer):
        if layer not in doc.layers: doc.layers.add(layer)
        gs = [g] if g.geom_type == 'Polygon' else list(g.geoms)
        for p in gs:
            for ring in [p.exterior] + list(p.interiors):
                ms.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in ring.coords], close=True, dxfattribs={'layer': layer})
    def circ(x, y, d, layer):
        if layer not in doc.layers: doc.layers.add(layer)
        c = f(Point(x, y)); ms.add_circle((c.x, c.y), d / 2, dxfattribs={'layer': layer})
    hq = Polygon(sbox(HOOD_X0, HOOD_Y0, 400, 400).exterior)
    hq = hq.difference(sbox(HOOD_X0, HOOD_Y0, HOOD_X0 + 3, HOOD_Y0 + 3).difference(Point(HOOD_X0 + 3, HOOD_Y0 + 3).buffer(3, quad_segs=24)))
    if part == 'case':
        poly(f(P['out']), 'OUTLINE_through')
        poly(f(P['cav']), f'CAVITY_to_z{FLOOR_TOP:.2f}')
        bx0, by0, bx1, by1 = BATTERY
        poly(f(sbox(bx0, by0, bx1, by1).buffer(-2.5).buffer(2.5, quad_segs=16)), f'BATTERY_to_z{FLOOR_MIN:.2f}')
        for r in PIN_RELIEFS:
            poly(f(sbox(*r).buffer(-2.5).buffer(2.5, quad_segs=16)), f'PIN_RELIEF_to_z{FLOOR_TOP - PIN_RELIEF_D:.2f}')
        poly(f(P['out'].intersection(hq)), f'HOOD_STEP_to_z{HOOD_BOT:.2f}')
        poly(f(sbox(USB_X[0], 100, USB_X[1], P['out'].bounds[3] + 3).intersection(P['out'].buffer(3))), f'USB_NOTCH_to_z{USB_Z0:.2f}')
        for x, y in P['mags']: circ(x, y, MAGNET_D, f'MAGNETS_to_z{HOOD_BOT - MAGNET_H:.2f}')
        for t in STANDOFFS:
            x, y = B.th(t); circ(x, y, FLOOR_HOLE_D, 'HOLES_through')
            circ(x, y, CBORE_D, f'COUNTERBORE_from_bottom_{FLOOR_TOP - CBORE_WOOD:.2f}_deep')
    else:
        poly(f(P['out'].intersection(hq)), 'OUTLINE_through')
        poly(f(P['pocket']), f'POCKET_from_underside_{HOOD_POCKET_TOP - HOOD_BOT:.2f}_deep')
        wx0, wx1, wy0, wy1 = OLED_WIN; R = WIN_REBATE
        poly(f(sbox(wx0, wy0, wx1, wy1).buffer(-WIN_R).buffer(WIN_R, quad_segs=16)), 'WINDOW_through')
        poly(f(sbox(wx0 - R, wy0 - R, wx1 + R, wy1 + R).buffer(-(WIN_R + R)).buffer(WIN_R + R, quad_segs=16)),
             f'WINDOW_REBATE_from_underside_{HOOD_POCKET_TOP - HOOD_BOT + WIN_REBATE_D:.2f}_deep')
        poly(f(sbox(USB_X[0], 100, USB_X[1], P['out'].bounds[3] + 3).intersection(P['out'].buffer(3))),
             f'USB_NOTCH_from_underside_{USB_Z1 - HOOD_BOT:.2f}_deep')
        for x, y in P['mags']: circ(x, y, MAGNET_D, f'MAGNETS_from_underside_{MAGNET_H:.2f}_deep')
    doc.saveas(str(fn))


def export_all(P):
    files = {}
    for side in ('left', 'right'):
        f = (lambda s: s) if side == 'left' else mirror
        for k in ('case', 'hood'):
            s = f(P[k])
            for ext in ('step', 'stl'):
                fn = OUT / f'sofle_cove_{side}_{k}.{ext}'
                if ext == 'step': cq.exporters.export(cq.Workplane().add(s), str(fn))
                else: cq.exporters.export(cq.Workplane().add(s), str(fn), tolerance=0.02, angularTolerance=0.15)
                files[fn.name] = round(fn.stat().st_size / 1024, 1)
            fn = OUT / f'sofle_cove_{side}_{k}.dxf'; dxf_part(P, k, side, fn); files[fn.name] = round(fn.stat().st_size / 1024, 1)
            REPORT[f'{side}_{k}_volume_cm3'] = round(s.Volume() / 1000, 2)
            REPORT[f'{side}_{k}_valid'] = s.isValid()
            bb = s.BoundingBox(); REPORT[f'{side}_{k}_size'] = [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)]
        asm = cq.Assembly(name=f'sofle_cove_{side}')
        asm.add(f(P['case']), name='case', color=cq.Color(0.72, 0.55, 0.33))
        asm.add(f(P['hood']), name='hood', color=cq.Color(0.8, 0.64, 0.42))
        asm.add(f(P['plate']), name='plate_reference', color=cq.Color(0.9, 0.9, 0.88))
        asm.add(f(P['pcb']), name='pcb_reference', color=cq.Color(0.1, 0.3, 0.2))
        asm.add(f(P['battery']), name='battery_reference', color=cq.Color(0.2, 0.3, 0.7))
        asm.add(f(P['mcu']), name='controller_reference', color=cq.Color(0.1, 0.1, 0.1))
        asm.add(f(P['oled']), name='oled_reference', color=cq.Color(0.05, 0.05, 0.08))
        for i, s in enumerate(P['standoffs']):
            asm.add(f(s), name=f'standoff_{i}', color=cq.Color(0.8, 0.65, 0.2))
        fn = OUT / f'sofle_cove_{side}_assembly.step'; asm.save(str(fn)); files[fn.name] = round(fn.stat().st_size / 1024, 1)
    REPORT['files_kb'] = files


if __name__ == '__main__':
    P = build()
    REPORT['stack'] = dict(pcb_top=PCB_TOP, controller=[round(PCB_TOP + CTRL_GAP, 2), round(PCB_TOP + CTRL_GAP + CTRL_T, 2)],
                           oled=[round(STACK_TOP - STACK_MARGIN - OLED_H, 2), round(STACK_TOP - STACK_MARGIN, 2)], usb_top=round(USB_TOP, 2),
                           plate=[PLATE_BOT, PLATE_TOP], wall_top=WALL_TOP, hood=[HOOD_BOT, round(HOOD_POCKET_TOP, 2), round(HOOD_TOP, 2)])
    export_all(P)
    json.dump(REPORT, open(OUT / 'build_report.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in REPORT.items() if k != 'files_kb'}, indent=1))
