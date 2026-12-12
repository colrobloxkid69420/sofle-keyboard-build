"""Renders for the README: a shaded 3D view of each part and a plan + section drawing of the left half.
Run after build_olive.py:  python render_olive.py   -> renders/*.png"""
import sys
from pathlib import Path
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT, R = HERE / 'out', HERE / 'renders'; R.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
from params_olive import *  # noqa

WOOD, WOOD2, METAL = np.array([0.56, 0.47, 0.26]), np.array([0.66, 0.55, 0.32]), np.array([0.72, 0.74, 0.78])


def raster(parts, W=1100, H=760, elev=38, azim=-62, light=(-0.35, -0.55, 1.0)):
    """tiny z-buffer renderer (orthographic, flat shading): no OpenGL needed in CI or a container."""
    e, a = np.radians(elev), np.radians(azim)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e - np.pi / 2), -np.sin(e - np.pi / 2)], [0, np.sin(e - np.pi / 2), np.cos(e - np.pi / 2)]])
    Rm = Rx @ Rz
    L = np.array(light, float); L /= np.linalg.norm(L)
    V = np.vstack([m.vertices for m, _ in parts]); P = V @ Rm.T
    lo, hi = P[:, :2].min(0), P[:, :2].max(0); sc = 0.92 * min(W / (hi - lo)[0], H / (hi - lo)[1])
    off = np.array([W, H]) / 2 - (lo + hi) / 2 * sc
    zb = np.full((H, W), -np.inf); img = np.ones((H, W, 3))
    for m, col in parts:
        p = m.vertices @ Rm.T; xy = p[:, :2] * sc + off; z = p[:, 2]
        k = 0.30 + 0.70 * np.clip(m.face_normals @ L, 0, 1) + 0.12 * np.clip(m.face_normals @ -L, 0, 1)
        for f, kk in zip(m.faces, k):
            t = xy[f]; tz = z[f]
            x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax_, ay), (bx, by), (cx, cy) = t
            d = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-12: continue
            w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d
            w1 = ((cy - ay) * (gx - cx) + (ax_ - cx) * (gy - cy)) / d
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not ins.any(): continue
            zz = w0 * tz[0] + w1 * tz[1] + w2 * tz[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = ins & (zz > sub)
            sub[upd] = zz[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(col * kk, 0, 1)
    return img[::-1]


def view(parts, fn, elev=38, azim=-62, title=''):
    img = raster(parts, elev=elev, azim=azim)
    fig = plt.figure(figsize=(11, 7.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(img); ax.set_axis_off()
    if title: ax.text(20, 40, title, fontsize=14)
    fig.savefig(R / fn, dpi=100); plt.close(fig)


def load(side, part):
    return trimesh.load(OUT / f'sofle_olive_{side}_{part}.stl')


if __name__ == '__main__':
    case, hood, plate = load('left', 'case'), load('left', 'hood'), load('left', 'plate')
    view([(case, WOOD)], 'olive_left_case.png', title='Left case (one block of olive)')
    view([(case, WOOD), (plate, METAL), (hood, WOOD2)], 'olive_left_assembled.png', title='Left half: case + plate + hood')
    view([(hood, WOOD2)], 'olive_left_hood_underside.png', elev=-42, azim=-150, title='Hood, seen from below (all features milled from this side)')
    view([(case, WOOD)], 'olive_left_case_bottom.png', elev=-50, azim=-62, title='Left case from below: counterbores for the standoff screws')
    rc, rh, rp = load('right', 'case'), load('right', 'hood'), load('right', 'plate')
    view([(rc, WOOD), (rp, METAL), (rh, WOOD2)], 'olive_right_assembled.png', azim=-118, title='Right half (mirror)')

    # plan + sections
    fig, axs = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw=dict(width_ratios=[1.3, 1]))
    ax = axs[0]
    for z, col, lab in [(1.0, 'k', 'outside'), (FLOOR_TOP + 0.2, 'tab:brown', 'cavity'), (FLOOR_TOP - 0.3, 'tab:blue', 'battery + pin reliefs'),
                        (2.0, 'tab:red', 'counterbores (from below)')]:
        s = case.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        p2, _ = s.to_2D(to_2D=np.eye(4))
        for i, e in enumerate(p2.discrete):
            ax.plot(e[:, 0], e[:, 1], color=col, lw=1, label=lab if i == 0 else None)
    s = hood.section(plane_origin=[0, 0, HOOD_BOT + 3], plane_normal=[0, 0, 1])
    p2, _ = s.to_2D(to_2D=np.eye(4))
    for i, e in enumerate(p2.discrete):
        ax.plot(e[:, 0], e[:, 1], color='tab:green', lw=1.2, ls='--', label='hood walls' if i == 0 else None)
    ax.set_aspect('equal'); ax.grid(alpha=0.3); ax.legend(loc='lower left', fontsize=8); ax.set_title('Left half, plan (mm, case frame)')
    ax = axs[1]
    for y, col in [(94.67, 'tab:brown'), (90.0, 'tab:green')]:
        for m, mc in [(case, col), (hood, 'tab:green'), (plate, 'grey')]:
            s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
            if s is None: continue
            for e in s.discrete:
                ax.plot(e[:, 0], e[:, 2], color=mc if m is not case else col, lw=0.9)
        break
    ax.axhline(PCB_BOT, color='k', lw=0.4, ls=':'); ax.axhline(PCB_TOP, color='k', lw=0.4, ls=':')
    ax.set_aspect('equal'); ax.grid(alpha=0.3); ax.set_title('Section at y 94.67 (through TH3): case, plate, hood; dotted = PCB')
    fig.tight_layout(); fig.savefig(R / 'olive_left_plan_section.png', dpi=110); plt.close(fig)
    print('renders in', R)
