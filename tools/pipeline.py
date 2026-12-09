"""Builds every TFFA animal: normalise into Minecraft's model limits, sanity-check, export.

Checks per animal (printed as WARN lines):
  - parts not connected to the rest of the body (floating pieces)
  - necks that lean backwards (top of a neck behind its base)
  - a head that is not touching its neck
"""
import json, math, os, sys
import numpy as np
from core import export_model, bounds, ukey, element
import forest, species, arch

LIMIT_LO, LIMIT_HI = -15.5, 31.5

def rot_corners(b):
    lo, hi = b.lo, b.hi
    cs = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
    if b.rot:
        ax, ang, org = b.rot
        a = math.radians(ang); c, s = math.cos(a), math.sin(a)
        o = np.array(org, float); p = cs - o
        if ax == 'x': R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        elif ax == 'y': R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        else: R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        cs = p @ R.T + o
    return cs

def rbounds(boxes):
    pts = np.concatenate([rot_corners(b) for b in boxes])
    return pts.min(0), pts.max(0)

def transform(boxes, decals, f, shift):
    """scale about (8, 0, 8) by f, then shift (dx, 0, dz)."""
    c = np.array([8.0, 0.0, 8.0]); sh = np.array(shift, float)
    def T(p): return (np.array(p, float) - c) * f + c + sh
    for b in boxes:
        b.lo = T(b.lo); b.hi = T(b.hi)
        if b.rot: b.rot = (b.rot[0], b.rot[1], list(T(b.rot[2])))
    for d in decals:
        if not getattr(d, '_t', False):
            d.c = T(d.c); d.r = d.r * f; d._t = True
    # snap sizes so that texture pixels stay whole
    return boxes

def check(mid, boxes):
    warns = []
    # connectivity on the stand pose (rotated AABBs, 0.35 tolerance)
    bb = [(b, *(lambda pts: (pts.min(0) - 0.35, pts.max(0) + 0.35))(rot_corners(b))) for b in boxes]
    n = len(bb); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            a, b = bb[i], bb[j]
            if np.all(a[1] <= b[2]) and np.all(b[1] <= a[2]):
                par[find(i)] = find(j)
    groups = {}
    for i in range(n): groups.setdefault(find(i), []).append(bb[i][0].name)
    if len(groups) > 1:
        main = max(groups.values(), key=len)
        loose = [g for g in groups.values() if g is not main]
        # strings / rings / halos / planets are meant to float
        loose = [g for g in loose if not all(any(k in nm for k in ('string', 'bar', 'halo', 'ring', 'planet', 'moon', 'wisp', 'chead', 'lantern', 'tent', 'pl')) for nm in g)]
        if loose: warns.append(f'floating parts: {loose}')
    for b in boxes:
        if b.name.startswith('neck') and b.rot and b.rot[0] == 'x':
            pts = rot_corners(b)   # corner order: x-major, then y, then z
            top = pts[[2, 3, 6, 7]].mean(0); bot = pts[[0, 1, 4, 5]].mean(0)
            if top[2] > bot[2] + 0.5:
                warns.append(f'{b.name} leans backwards')
            tag = b.name[4:]
            heads = [h for h in boxes if h.name == 'head' + tag]
            if heads:
                h = heads[0]
                if not (h.lo[2] - 1 <= top[2] <= h.hi[2] + 1 and h.lo[1] - 1 <= top[1] <= h.hi[1] + 1):
                    warns.append(f'{b.name} top not inside head{tag}')
    return warns

def build_one(mid, model, target=None):
    poses = {p: model.pose_boxes(p) for p in ('stand', 'walk', 'sit')}
    allb = [b for bs in poses.values() for b in bs]
    lo, hi = rbounds(allb)
    ext = hi - lo
    f = 1.0
    span = LIMIT_HI - LIMIT_LO
    worst = max(ext[0], ext[1], ext[2]) / span
    if worst > 1: f = 1 / worst * 0.98
    if hi[1] * f > LIMIT_HI: f = LIMIT_HI / hi[1] * 0.99
    # centre x/z on 8 and keep feet at y 0 after scaling
    cx = (lo[0] + hi[0]) / 2; cz = (lo[2] + hi[2]) / 2
    shift = [(8 - cx) * f, 0, (8 - cz) * f]
    if f != 1.0 or abs(shift[0]) > 0.01 or abs(shift[2]) > 0.01:
        seen = set()
        uniq = []
        for b in allb:
            if id(b) not in seen: seen.add(id(b)); uniq.append(b)
        transform(uniq, model.decals, f, shift)
    lo, hi = rbounds(allb)
    ylo = lo[1]
    if ylo < LIMIT_LO or hi[1] > LIMIT_HI:
        dy = 0
        if hi[1] > LIMIT_HI: dy = LIMIT_HI - hi[1]
        for b in set(map(id, allb)):
            pass
    warns = check(mid, poses['stand'])
    return poses, f, warns

def model_size(poses):
    lo, hi = rbounds(poses['stand'])
    ext = (hi - lo) / 16.0
    return float(max(ext[1], ext[2], ext[0])), float(ext[1])

def build_all(outroot, only=None):
    infos = []; report = []
    models = [(fn().id, fn, None) for fn in forest.ANIMALS]
    for mid, (b, spec) in species.S.items():
        models.append((mid, b, spec))
    for mid, fn, spec in models:
        if only and mid not in only: continue
        if spec is None:
            m = fn()
        else:
            m = fn(mid, dict(spec))
            if spec.get('alpha'):
                for bx in m.boxes: bx.mat.alpha = spec['alpha']
        m.id = mid
        poses, f, warns = build_one(mid, m)
        lo, hi = rbounds(poses['stand'])
        for k in range(3):
            if lo[k] < -16 or hi[k] > 32: warns.append(f'out of model range axis {k}: {lo[k]:.1f}..{hi[k]:.1f}')
        info = export_model(m, outroot, poses)
        ext, hgt = model_size(poses)
        info['ext'] = ext; info['hgt'] = hgt; info['warns'] = warns; info['den'] = m.den
        infos.append(info)
        report.append((mid, round(ext, 2), round(hgt, 2), info['atlas'], info['boxes'], warns))
    return infos, report

if __name__ == '__main__':
    only = sys.argv[1:] or None
    infos, report = build_all('/tmp/tffa_test', only)
    for r in report:
        print(r[0], r[1:5], ('WARN ' + str(r[5])) if r[5] else '')
