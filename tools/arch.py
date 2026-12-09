"""Archetype builders for TFFA animals.

Every builder returns a core.Model. Coordinates in model units (16 = 1 block),
animal on y=0, centred on x=8 / z=8, head toward -z. Rotations around x use the
sign convention: NEGATIVE angle tilts a vertical part's top FORWARD (toward -z).

Shared spec keys (dict `s`):
  c1, c2, c3      main / secondary (belly, mane...) / accent colours (hex)
  pat             None | 'stripes' | 'spots' | 'rosettes' | 'patches' | 'galaxy' | 'lava' |
                  'glow' | 'scales' | 'feathers' | 'ghost' | 'metal' | 'shell' | 'stone' | 'plaid'
  pc              pattern colour; eye: eye colour; glow: True for glowing eyes
"""
import math
import numpy as np
from core import Model, Mat, Box, hexc, fbm, vnoise, mix

# ------------------------------------------------------------------ materials
def _pattern(kind, pc, seed):
    pcol = hexc(pc) if pc else None
    def f(p, n, face, box, c):
        c = c.copy()
        if kind == 'stripes':
            s = np.sin(p[:, 2] * 1.25 + 1.6 * fbm(p, 3.0, seed, 2) * 3 + p[:, 1] * 0.25)
            m = s > 0.45
            c[m] = pcol * (0.85 + 0.3 * vnoise(p[m], 0.5, seed))[:, None]
        elif kind == 'spots':
            m = vnoise(p * np.array([1, 1.2, 1]), 1.6, seed) > 0.72
            c[m] = pcol
        elif kind == 'rosettes':
            v = vnoise(p, 1.9, seed)
            ring = (v > 0.66) & (v < 0.76); c[ring] = pcol
            core = v >= 0.76; c[core] = c[core] * 0.82
        elif kind == 'patches':
            m = fbm(p, 6.0, seed, 3) > 0.56; c[m] = pcol * (0.9 + 0.2 * vnoise(p[m], 0.6, seed))[:, None]
        elif kind == 'galaxy':
            neb = fbm(p, 5.0, seed, 3)
            c = mix(c, pcol, np.clip((neb - 0.45) * 2.5, 0, 1))
            st = vnoise(p, 0.35, seed + 3) > 0.93; c[st] = np.array([255, 255, 240])
            st2 = vnoise(p, 0.6, seed + 4) > 0.95; c[st2] = np.array([200, 230, 255])
        elif kind == 'lava':
            v = fbm(p, 2.2, seed, 3)
            crack = np.abs(v - 0.5) < 0.04
            c[crack] = pcol
            glow = np.abs(v - 0.5) < 0.08
            c[glow & ~crack] = mix(c[glow & ~crack], pcol, 0.45)
        elif kind == 'glow':
            m = vnoise(p, 0.9, seed) > 0.8; c[m] = pcol
        elif kind == 'scales':
            u = (np.floor(p[:, 2] * 1.0) + np.floor(p[:, 0] * 1.0) + np.floor(p[:, 1] * 1.0)) % 2
            c = c * (0.86 + 0.14 * u)[:, None]
            m = vnoise(p, 2.4, seed) > 0.75
            if pcol is not None: c[m] = mix(c[m], pcol, 0.5)
        elif kind == 'feathers':
            b = (np.sin(p[:, 1] * 3.2 + np.sin(p[:, 0] * 1.4) * 1.2) > 0.6)
            c[b] = c[b] * 0.75
            if pcol is not None:
                m = vnoise(p, 0.6, seed) > 0.85; c[m] = pcol
        elif kind == 'metal':
            rv = (np.abs(np.sin(p[:, 1] * 1.6)) < 0.12) | (np.abs(np.sin(p[:, 2] * 1.6)) < 0.08)
            c[rv] = c[rv] * 0.7
            if pcol is not None:
                m = vnoise(p, 0.7, seed) > 0.86; c[m] = pcol
        elif kind == 'stone':
            v = fbm(p, 1.6, seed, 3); c = c * (0.75 + 0.5 * v)[:, None]
            crack = np.abs(fbm(p, 3.0, seed + 2, 2) - 0.5) < 0.025; c[crack] = c[crack] * 0.5
        elif kind == 'plaid':
            a = (np.floor(p[:, 0] / 2) + np.floor(p[:, 1] / 2)) % 2
            c = c * (0.85 + 0.15 * a)[:, None]
            if pcol is not None:
                m = (np.abs(np.sin(p[:, 1] * 1.6)) < 0.15); c[m] = pcol
        elif kind == 'shell':
            hexs = (np.abs(np.sin(p[:, 0] * 0.9)) < 0.14) | (np.abs(np.sin(p[:, 2] * 0.9)) < 0.14)
            c[hexs] = (pcol if pcol is not None else c[hexs] * 0.6)
        return c
    return f

def chainf(*fs):
    fs = [f for f in fs if f]
    def g(p, n, face, box, c):
        for f in fs: c = f(p, n, face, box, c)
        return c
    return g if fs else None

_SEED = [100]
def M(col, pat=None, pc=None, belly=None, grain=0.11, streak=0.0, alpha=None, light=None, dark=None, fn=None, gs=0.45):
    _SEED[0] += 7
    f = _pattern(pat, pc, _SEED[0]) if pat else None
    mt = Mat(col, dark, light, grain=grain, grain_scale=gs, streak=streak, belly=belly, seed=_SEED[0], fn=chainf(f, fn))
    mt.alpha = alpha
    return mt

def solid(col, grain=0.05):
    return M(col, grain=grain)

EYE = '#120d0b'

def eyes(m, x_off, y, z, r=0.6, col=EYE, glow=False, groups=('head',), ring=None, ring_color=None, front=False):
    """eyes on both sides of the head at x = 8 +- x_off."""
    hl = None if glow else ([0, 0.22, -0.2])
    for sx in (-1, 1):
        m.decal([8 + sx * x_off, y, z], [r * (0.6 if front else 1), r, r * (1 if front else 0.8)], col, groups=list(groups),
                hl=hl, ring=ring, ring_color=ring_color)

# ------------------------------------------------------------------ shared parts
def add_legs(m, legs, mat, hoof=None, hoofh=1.0):
    """legs: list of (group, x, z, w, d, h, phase)."""
    for g, x, z, w, d, h, ph in legs:
        m.box(g, [x, 0, z], [x + w, h, z + d], mat, group=g, uvkey=f'leg{w}{d}{h}')
        if hoof:
            m.box(g + 'h', [x - 0.02, 0, z - 0.02], [x + w + 0.02, hoofh, z + d + 0.02], hoof, group=g, uvkey=f'hoof{w}{d}')
        m.leg(g, [x + w / 2, h, z + d / 2], ph)

def quad_legs(m, W, zf, zb, legh, lw, mat, hoof=None, hoofh=1.0, inset=0.4, ld=None):
    ld = ld or lw
    xl = 8 - W / 2 + inset; xr = 8 + W / 2 - inset - lw
    add_legs(m, [('legFL', xl, zf, lw, ld, legh, 1), ('legFR', xr, zf, lw, ld, legh, -1),
                 ('legBL', xl, zb, lw, ld, legh, -1), ('legBR', xr, zb, lw, ld, legh, 1)], mat, hoof, hoofh)

def ears(m, kind, x_off, y, z, mat, inner='#d9a39a', size=1.0):
    if not kind: return
    s = size
    if kind == 'pointy':
        m.mbox('ear', [8 - x_off - 1.2 * s, y, z], [8 - x_off + 0.4 * s, y + 2.6 * s, z + 1.0], mat, group='head', rot=('z', 12.0, [8 - x_off - 0.4 * s, y, z + 0.5]))
    elif kind == 'round':
        m.mbox('ear', [8 - x_off - 1.0 * s, y - 0.3, z], [8 - x_off + 1.0 * s, y + 1.8 * s, z + 0.9], mat, group='head')
    elif kind == 'long':
        m.mbox('ear', [8 - x_off - 0.7 * s, y, z], [8 - x_off + 0.7 * s, y + 5.0 * s, z + 1.0], mat, group='head', rot=('z', 10.0, [8 - x_off, y, z + 0.5]))
        m.decal([8 - x_off, y + 2.6 * s, z - 0.05], [0.45 * s, 2.0 * s, 0.25], inner, groups=['earL', 'earR'])
        m.decal([8 + x_off, y + 2.6 * s, z - 0.05], [0.45 * s, 2.0 * s, 0.25], inner, groups=['earL', 'earR'])
    elif kind == 'droopy':
        m.mbox('ear', [8 - x_off - 1.8 * s, y - 2.5 * s, z], [8 - x_off - 0.3, y + 0.5, z + 1.6 * s], mat, group='head', rot=('z', -22.5, [8 - x_off, y, z + 0.8]))
    elif kind == 'side':    # cow / horse-like ears sticking sideways
        m.mbox('ear', [8 - x_off - 2.2 * s, y, z], [8 - x_off + 0.2, y + 1.2 * s, z + 1.2 * s], mat, group='head')
    elif kind == 'big':     # elephant
        m.mbox('ear', [8 - x_off - 0.8, y - 4 * s, z], [8 - x_off + 0.2, y + 1.5 * s, z + 4.5 * s], mat, group='head', rot=('y', -22.5, [8 - x_off, y, z]))

def horns(m, kind, x_off, y, z, mat, s=1.0):
    if not kind: return
    if kind == 'small':
        m.mbox('horn', [8 - x_off - 1.5 * s, y, z], [8 - x_off, y + 1.4 * s, z + 1.4 * s], mat, group='head')
    elif kind == 'bull':
        m.mbox('horn', [8 - x_off - 3.5 * s, y, z], [8 - x_off + 0.2, y + 1.4 * s, z + 1.4 * s], mat, group='head', rot=('z', -22.5, [8 - x_off, y, z]))
        m.mbox('horntip', [8 - x_off - 4.6 * s, y + 1.0 * s, z + 0.2], [8 - x_off - 3.4 * s, y + 3.0 * s, z + 1.2 * s], mat, group='head')
    elif kind == 'goat':   # swept back
        m.mbox('horn', [8 - x_off - 1.2 * s, y, z], [8 - x_off + 0.2, y + 4.5 * s, z + 1.3 * s], mat, group='head', rot=('x', 35.0, [8 - x_off, y, z + 0.6]))
    elif kind == 'ibex':
        m.mbox('horn', [8 - x_off - 1.2 * s, y, z], [8 - x_off + 0.2, y + 7.0 * s, z + 1.4 * s], mat, group='head', rot=('x', 40.0, [8 - x_off, y, z + 0.6]))
    elif kind == 'ram':
        m.mbox('horn', [8 - x_off - 1.6 * s, y - 1.0 * s, z - 0.5], [8 - x_off + 0.4, y + 2.0 * s, z + 3.0 * s], mat, group='head')
        m.mbox('horncurl', [8 - x_off - 2.2 * s, y - 3.2 * s, z - 1.5 * s], [8 - x_off - 0.2, y - 0.6 * s, z + 1.2], mat, group='head')
    elif kind == 'antlers':
        m.mbox('ant', [8 - x_off - 0.7, y, z], [8 - x_off + 0.5, y + 5.0 * s, z + 1.2], mat, group='head', rot=('z', 22.5, [8 - x_off, y, z + 0.6]))
        m.mbox('antb', [8 - x_off - 4.2 * s, y + 3.4 * s, z], [8 - x_off - 1.2, y + 4.4 * s, z + 1.2], mat, group='head')
        m.mbox('antc', [8 - x_off - 3.8 * s, y + 4.0 * s, z], [8 - x_off - 2.8 * s, y + 6.8 * s, z + 1.0], mat, group='head')
        m.mbox('antd', [8 - x_off - 2.0 * s, y + 4.0 * s, z - 1.2], [8 - x_off - 1.0 * s, y + 7.2 * s, z], mat, group='head')
    elif kind == 'unicorn':
        m.box('uhorn', [7.3, y, z], [8.7, y + 6.0 * s, z + 1.4], mat, group='head', rot=('x', -30.0, [8, y, z + 0.7]))
    elif kind == 'rhino':
        m.box('rhorn', [7.0, y, z], [9.0, y + 3.5 * s, z + 2.0], mat, group='head', rot=('x', 22.5, [8, y, z + 1]))
    elif kind == 'devil':
        m.mbox('horn', [8 - x_off - 1.0 * s, y, z], [8 - x_off + 0.3, y + 3.0 * s, z + 1.2 * s], mat, group='head', rot=('z', -22.5, [8 - x_off, y, z]))

def tail(m, kind, x, y, z, mat, s=1.0, tip=None):
    """tail attached at (x, y, z) = back of the body, pointing +z."""
    if not kind: return
    if kind == 'thin':
        m.box('tail', [x - 0.5, y - 6 * s, z - 0.2], [x + 0.5, y, z + 0.8], mat, rot=('x', -22.5, [x, y, z]))
        if tip: m.box('tailtip', [x - 0.9, y - 7.5 * s, z - 0.6], [x + 0.9, y - 5.5 * s, z + 1.2], tip, rot=('x', -22.5, [x, y, z]))
    elif kind == 'bushy':
        m.box('tail', [x - 1.5 * s, y - 2.0 * s, z - 0.5], [x + 1.5 * s, y + 1.0 * s, z + 6.0 * s], mat, rot=('x', 30.0, [x, y, z]))
        if tip: m.box('tailtip', [x - 1.4 * s, y - 2.0 * s + 0.1, z + 4.5 * s], [x + 1.4 * s, y + 0.9 * s, z + 6.3 * s], tip, rot=('x', 30.0, [x, y, z]))
    elif kind == 'horse':
        m.box('tail', [x - 1.5 * s, y - 9 * s, z - 0.5], [x + 1.5 * s, y + 0.5, z + 2.5 * s], mat, rot=('x', -22.5, [x, y, z]))
    elif kind == 'long':   # lizards, cats: straight out and slightly down
        m.box('tail', [x - 1.0 * s, y - 2.0 * s, z - 0.5], [x + 1.0 * s, y, z + 10 * s], mat, rot=('x', 12.0, [x, y, z]))
    elif kind == 'thick':  # crocodile, dinos
        m.box('tail', [x - 2.0 * s, y - 3.5 * s, z - 0.5], [x + 2.0 * s, y, z + 7 * s], mat, rot=('x', 12.0, [x, y, z]))
        m.box('tail2', [x - 1.2 * s, y - 2.8 * s, z + 6 * s], [x + 1.2 * s, y - 0.6 * s, z + 13 * s], mat, rot=('x', 12.0, [x, y, z]))
    elif kind == 'stub':
        m.box('tail', [x - 1.0 * s, y - 1.5 * s, z - 0.3], [x + 1.0 * s, y + 0.5, z + 1.5 * s], mat)
    elif kind == 'curly':
        m.box('tail', [x - 0.5, y - 0.5, z - 0.2], [x + 0.5, y + 2.0, z + 1.0], mat, rot=('x', 22.5, [x, y, z]))
    elif kind == 'up':     # cat / cheetah tail curving up
        m.box('tail', [x - 0.7 * s, y - 0.5, z - 0.3], [x + 0.7 * s, y + 7 * s, z + 1.1 * s], mat, rot=('x', 40.0, [x, y, z]))
        if tip: m.box('tailtip', [x - 0.8 * s, y + 5 * s, z - 0.4], [x + 0.8 * s, y + 7.2 * s, z + 1.2 * s], tip, rot=('x', 40.0, [x, y, z]))
    elif kind == 'scorpion':
        m.box('tail', [x - 1, y - 1, z - 0.5], [x + 1, y + 7 * s, z + 2], mat, rot=('x', 30.0, [x, y, z]))
        m.box('tail2', [x - 0.9, y + 6 * s, z + 3.0 * s], [x + 0.9, y + 8 * s, z + 7 * s], mat)
        m.box('sting', [x - 0.6, y + 4.5 * s, z + 6.0 * s], [x + 0.6, y + 6.5 * s, z + 7.2 * s], tip or mat)
    elif kind == 'multi':  # kitsune: fanned tails
        n = int(s) if s >= 2 else 3
        for i in range(n):
            a = -40 + 80 * i / max(1, n - 1)
            mm = Box(f'tail{i}', [x - 1.2, y - 0.5, z - 0.5], [x + 1.2, y + 7, z + 2.2], mat, rot=('z', a * 0.55, [x, y, z]), uvkey='mtail')
            m.boxes.append(mm)
            if tip:
                m.boxes.append(Box(f'tailtip{i}', [x - 1.25, y + 5.5, z - 0.55], [x + 1.25, y + 7.1, z + 2.25], tip, rot=('z', a * 0.55, [x, y, z]), uvkey='mtailtip'))
    elif kind == 'fan':    # birds
        m.box('tail', [x - 2.0 * s, y - 1.0, z - 0.5], [x + 2.0 * s, y + 0.5, z + 5.0 * s], mat, rot=('x', 10.0, [x, y, z]))
    elif kind == 'longbird':
        m.box('tail', [x - 1.2 * s, y - 0.8, z - 0.5], [x + 1.2 * s, y + 0.4, z + 9.0 * s], mat, rot=('x', 15.0, [x, y, z]))

def wings_folded(m, W, y0, y1, z0, z1, mat):
    m.mbox('wing', [8 - W / 2 - 0.8, y0, z0], [8 - W / 2 + 0.2, y1, z1], mat, group='wing')

def wings_spread(m, W, y, z0, z1, span, mat, up=10.0, name='wing'):
    """big wings out to the sides (pegasus, griffin, dragon). group wingL/wingR."""
    m.box(name + 'L', [8 - W / 2 - span, y, z0], [8 - W / 2 + 0.5, y + 1.0, z1], mat, group='wingL', rot=('z', -up, [8 - W / 2, y, (z0 + z1) / 2]), uvkey=name)
    m.box(name + 'R', [8 + W / 2 - 0.5, y, z0], [8 + W / 2 + span, y + 1.0, z1], mat, group='wingR', rot=('z', up, [8 + W / 2, y, (z0 + z1) / 2]), uvkey=name)
    m.wing_info = (W, y, span, up)

# ------------------------------------------------------------------ walk / sit variants
def walk_legs(mm, extra=None):
    """legs swing; wings (if spread) flap; optional extra(b) -> list of boxes."""
    out = []
    for b in mm.boxes:
        if b.group in mm.legs:
            piv, ph = mm.legs[b.group]
            ax = getattr(mm, 'swing_axis', 'x')
            for ang, fr in ((mm.swing * ph, (0,)), (0, (1, 3)), (-mm.swing * ph, (2,))):
                c = b.copy(frames=fr)
                if ang:
                    c.rot = (ax, float(ang), list(piv))
                out.append(c)
        elif b.group in ('wingL', 'wingR') and getattr(mm, 'flap', False):
            for ang, fr in ((25.0, (0, 1)), (-18.0, (2, 3))):
                c = b.copy(frames=fr)
                ax, a0, org = b.rot
                sgn = 1 if b.group == 'wingL' else -1
                c.rot = ('z', float(np.clip(a0 - sgn * ang, -45, 45)), org)
                out.append(c)
        else:
            out.append(b.copy())
    return out

def sit_quad(mm):
    out = []; d = mm.sit_drop
    for b in mm.boxes:
        if b.group in mm.legs:
            if b.name != b.group: continue
            lo, hi = b.lo, b.hi
            h = min(2.0, hi[1] - lo[1]); length = min(hi[1] - lo[1], 6.0) * 0.6
            out.append(b.copy(lo=np.array([lo[0], 0, lo[2] - length * 0.6]), hi=np.array([hi[0], h, hi[2] + length * 0.2]), rot=None, uvkey=b.uvkey + '_f'))
        else:
            nb = b.moved([0, -d, 0])
            if nb.rot: nb.rot = (nb.rot[0], nb.rot[1], [nb.rot[2][0], nb.rot[2][1] - d, nb.rot[2][2]])
            out.append(nb)
    return out

def drop(b, d):
    nb = b.moved([0, -d, 0])
    if nb.rot: nb.rot = (nb.rot[0], nb.rot[1], [nb.rot[2][0], nb.rot[2][1] - d, nb.rot[2][2]])
    return nb

def bob_walk(mm, amp=0.6, legs=True):
    """whole body bobs between two frames (birds, bipeds, ghosts)."""
    out = []
    for b in mm.boxes:
        if legs and b.group in mm.legs:
            piv, ph = mm.legs[b.group]
            for ang, fr in ((mm.swing * ph, (0,)), (0, (1, 3)), (-mm.swing * ph, (2,))):
                c = b.copy(frames=fr)
                if ang: c.rot = ('x', float(ang), list(piv))
                out.append(c)
        elif b.group in ('wingL', 'wingR') and getattr(mm, 'flap', False):
            for ang, fr, dy in ((25.0, (0,), 0), (8.0, (1, 3), amp), (-18.0, (2,), 0)):
                c = drop(b.copy(frames=fr), -dy)
                ax, a0, org = c.rot
                sgn = 1 if b.group == 'wingL' else -1
                c.rot = ('z', float(np.clip(a0 - sgn * ang, -45, 45)), org)
                out.append(c)
        else:
            out.append(b.copy(frames=(0, 2)))
            out.append(drop(b.copy(frames=(1, 3)), -amp))
    return out

def hop_walk2(mm):
    out = []; H = mm.hop_height
    for b in mm.boxes:
        out.append(b.copy(frames=(0, 1)))
        if b.group.startswith('legB'):
            ext = b.copy(frames=(2,), rot=('x', -40.0, [float((b.lo[0] + b.hi[0]) / 2), float(b.hi[1]), float(b.lo[2])]))
            out.append(drop(ext, -H * 0.7))
            out.append(drop(b.copy(frames=(3,)), -H * 0.25))
        else:
            out.append(drop(b.copy(frames=(2,)), -H))
            out.append(drop(b.copy(frames=(3,)), -H * 0.35))
    return out

def wag_walk(mm, axis='y', amp=18.0):
    """fish / serpents: tail parts (group 'tail*' or name tail*) wag, body sways."""
    out = []
    for b in mm.boxes:
        if b.group == 'tailw':
            ox = list(getattr(b, 'wag_origin', [8, float(b.lo[1]), float(b.lo[2])]))
            for ang, fr in ((amp, (0,)), (0, (1, 3)), (-amp, (2,))):
                c = b.copy(frames=fr)
                c.rot = (axis, float(ang), ox)
                out.append(c)
        elif b.group == 'sway':
            for dx, fr in ((0.7, (0,)), (0, (1, 3)), (-0.7, (2,))):
                out.append(b.copy(frames=fr).moved([dx, 0, 0]))
        elif b.group in ('wingL', 'wingR') and getattr(mm, 'flap', False):
            for ang, fr in ((22.0, (0, 1)), (-15.0, (2, 3))):
                c = b.copy(frames=fr)
                ax, a0, org = c.rot
                sgn = 1 if b.group == 'wingL' else -1
                c.rot = ('z', float(np.clip(a0 - sgn * ang, -45, 45)), org)
                out.append(c)
        else:
            out.append(b.copy())
    return out

# ------------------------------------------------------------------ QUADRUPED
def quad(mid, s):
    """Generic four-legged animal. Keys (units):
      L W H body, legh lw, head (hw hh hl), snout (sl sh), neck (nl nw na=forward lean deg),
      ears, horns, tail, mane, hump, sail, frill, tusks, trunk, wings, heads(=n), tails(=n)."""
    m = Model(mid, den=s.get('den', 2))
    L, W, H = s['L'], s['W'], s['H']; legh = s['legh']; lw = s.get('lw', 2.0)
    c1 = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('belly'), streak=s.get('streak', 0.0), grain=s.get('grain', 0.11))
    head_mat = M(s['c1'], s.get('hpat', s.get('pat')), s.get('pc'), grain=s.get('grain', 0.11)) if s.get('hc') is None else M(s['hc'], s.get('hpat'), s.get('pc'))
    legmat = M(s.get('legc', s['c1']), s.get('pat') if s.get('legpat', True) else None, s.get('pc'), grain=0.1)
    acc = M(s.get('c2', '#3a2a20'), s.get('c2pat'), s.get('pc'))
    hornm = M(s.get('hornc', '#e6dcc4'), grain=0.04)
    z0 = 8 - L / 2; z1 = 8 + L / 2
    y0 = legh; y1 = legh + H
    m.box('body', [8 - W / 2, y0, z0], [8 + W / 2, y1, z1], c1)
    if s.get('chest'):
        m.box('chest', [8 - W / 2 - 0.5, y0 + 0.5, z0 - 0.5], [8 + W / 2 + 0.5, y1 + 0.5, z0 + L * 0.35], c1)
    hoof = M(s['hoof'], grain=0.05) if s.get('hoof') else None
    quad_legs(m, W, z0 + s.get('lf', 0.8), z1 - lw - s.get('lb', 0.8), legh + 1, lw, legmat, hoof, s.get('hoofh', 1.0), inset=s.get('inset', 0.4))
    hw, hh, hl = s.get('hw', W * 0.75), s.get('hh', H * 0.8), s.get('hl', H * 0.8)
    nl = s.get('nl', 0); nw = s.get('nw', min(W * 0.55, hw))
    heads = s.get('heads', 1)
    for hi in range(heads):
        hx = 0.0 if heads == 1 else (-1 + 2 * hi / (heads - 1)) * (W * 0.42)
        side = 0.0 if heads == 1 else (-1 + 2 * hi / (heads - 1))
        tag = '' if heads == 1 else str(hi)
        if nl > 0:
            na = s.get('na', 25.0)
            bx, by, bz = 8 + hx, y1 - 2.0, z0 + nw / 2 + 0.3
            nb = m.box('neck' + tag, [bx - nw / 2, by, bz - nw / 2], [bx + nw / 2, by + nl, bz + nw / 2], c1, group='head',
                       rot=('x', -na, [bx, by, bz]), uvkey='neck')
            if side: nb.rot = ('x', -na, [bx, by, bz])
            ty = by + nl * math.cos(math.radians(na)); tz = bz - nl * math.sin(math.radians(na))
            hz1 = tz + hl * 0.45; hz0 = hz1 - hl
            hy0 = ty - hh * 0.55
            if s.get('mane') == 'horse':
                m.box('mane' + tag, [bx - 0.9, by + 1.0, bz + nw / 2 - 0.4], [bx + 0.9, by + nl + 1.0, bz + nw / 2 + 1.2], acc, group='head',
                      rot=('x', -na, [bx, by, bz]), uvkey='mane')
        else:
            hz1 = z0 + 1.5; hz0 = hz1 - hl
            hy0 = y1 - hh * s.get('hdrop', 0.55)
            bx = 8 + hx
        hx0 = bx - hw / 2
        m.box('head' + tag, [hx0, hy0, hz0], [hx0 + hw, hy0 + hh, hz1], head_mat, group='head', uvkey='head')
        sl, sh = s.get('sl', 0), s.get('sh', hh * 0.55)
        sw = s.get('sw', hw * 0.6)
        smat = M(s['snc'], grain=0.06) if s.get('snc') else head_mat
        if sl > 0:
            m.box('snout' + tag, [bx - sw / 2, hy0, hz0 - sl], [bx + sw / 2, hy0 + sh, hz0 + 0.2], smat, group='head', uvkey='snout')
            m.decal([bx, hy0 + sh * 0.72, hz0 - sl], [sw * 0.28, sh * 0.18, 0.4], s.get('nose', '#1c1412'), groups=['snout' + tag])
        ey = hy0 + hh * s.get('ey', 0.68)
        ez = hz0 + hl * s.get('ez', 0.3)
        eye_front = s.get('eyefront', False)
        if eye_front:
            for sx in (-1, 1):
                m.decal([bx + sx * hw * 0.25, ey, hz0], [s.get('er', 0.6)] * 3, s.get('eye', EYE), groups=['head' + tag], hl=None if s.get('glow') else [0, 0.2, -0.2],
                        ring=s.get('ering'), ring_color=s.get('eringc'))
        else:
            for sx in (-1, 1):
                m.decal([bx + sx * hw / 2, ey, ez], [0.5, s.get('er', 0.6), s.get('er', 0.6)], s.get('eye', EYE), groups=['head' + tag],
                        hl=None if s.get('glow') else [0, 0.2, -0.2], ring=s.get('ering'), ring_color=s.get('eringc'))
        if s.get('face'):
            m.decal([bx, hy0 + hh * 0.5, hz0], [hw * 0.18, hh * 0.45, 0.4], s['face'], groups=['head' + tag])
        if heads == 1 or hi == 0 or True:
            ears_m = M(s.get('earc', s['c1']))
            if s.get('ears') and heads == 1:
                ears(m, s['ears'], hw / 2 - 0.6, hy0 + hh - 0.3, hz0 + hl * 0.55, ears_m, size=s.get('earsize', 1.0))
            elif s.get('ears'):
                for sx in (-1, 1):
                    m.box(f'ear{tag}{sx}', [bx + sx * (hw / 2 - 0.8) - 0.6, hy0 + hh - 0.3, hz0 + hl * 0.55], [bx + sx * (hw / 2 - 0.8) + 0.6, hy0 + hh + 1.8, hz0 + hl * 0.55 + 0.9], ears_m, group='head', uvkey='ear')
        if s.get('horns') and heads == 1:
            hz = hz0 + hl * 0.45
            if s['horns'] == 'unicorn': horns(m, 'unicorn', 0, hy0 + hh - 0.2, hz0 + hl * 0.25, hornm, s.get('hornsize', 1.0))
            elif s['horns'] == 'rhino': horns(m, 'rhino', 0, hy0 + sh, hz0 - sl + 0.6, hornm, s.get('hornsize', 1.0))
            else: horns(m, s['horns'], hw / 2 - 1.2, hy0 + hh - 0.2, hz, hornm, s.get('hornsize', 1.0))
        if s.get('mane') == 'lion':
            mz = hz1 - 1.0
            m.box('mane' + tag, [bx - hw / 2 - 1.5, hy0 - 1.5, mz - 2.5], [bx + hw / 2 + 1.5, hy0 + hh + 1.5, mz + 1.5], acc, group='head', uvkey='mane')
        if s.get('tusks'):
            for sx in (-1, 1):
                m.box(f'tusk{tag}{sx}', [bx + sx * sw * 0.45 - 0.5, hy0 - 1.5, hz0 - sl - 1.5], [bx + sx * sw * 0.45 + 0.5, hy0 + 0.5, hz0 - sl + 1.0],
                      hornm, group='head', rot=('x', 22.5, [bx, hy0, hz0 - sl]), uvkey='tusk')
        if s.get('trunk'):
            tl = s['trunk']
            m.box('trunk' + tag, [bx - 1.2, hy0 - tl + 1.0, hz0 - 2.4], [bx + 1.2, hy0 + 1.0, hz0 + 0.2], head_mat, group='head', rot=('x', 12.0, [bx, hy0 + 1, hz0 - 1]))
        if s.get('frill'):
            m.box('frill' + tag, [bx - hw / 2 - 2.0, hy0 + hh * 0.3, hz1 - 1.0], [bx + hw / 2 + 2.0, hy0 + hh + 3.5, hz1], M(s.get('frillc', s.get('c2', s['c1']))), group='head',
                  rot=('x', 22.5, [bx, hy0 + hh * 0.5, hz1]))
        if s.get('beak'):
            m.box('beak' + tag, [bx - 1.0, hy0 + hh * 0.2, hz0 - 2.5], [bx + 1.0, hy0 + hh * 0.65, hz0 + 0.2], M(s.get('beakc', '#d8a52a')), group='head', uvkey='beak')
    # back features
    if s.get('mane') == 'back':
        m.box('mane', [8 - 1.0, y1 - 0.2, z0 + 0.5], [8 + 1.0, y1 + 1.5, z0 + L * 0.5], acc)
    if s.get('hump'):
        hs = s['hump']
        m.box('hump', [8 - W * 0.35, y1 - 0.5, 8 - hs], [8 + W * 0.35, y1 + hs * 0.8, 8 + hs * 0.6], c1)
    if s.get('sail'):
        sh_ = s['sail']
        sm = M(s.get('sailc', s.get('c2', '#a0502a')), 'stripes' if s.get('sailstripe', True) else None, s.get('pc', '#5a2a18'))
        m.box('sail', [7.6, y1 - 0.5, z0 + 1.0], [8.4, y1 + sh_, z1 - 1.5], sm)
    if s.get('plates'):
        pm = M(s.get('platec', s.get('c2', '#a0502a')))
        for i, zz in enumerate(np.linspace(z0 + 1.5, z1 - 2.5, s['plates'])):
            hgt = 2.2 + 1.6 * math.sin(math.pi * (i + 0.5) / s['plates'])
            m.box(f'plate{i}', [7.2, y1 - 0.5, zz], [8.8, y1 + hgt, zz + 1.6], pm, uvkey='plate', rot=('z', 0.0, [8, y1, zz]) if False else None)
    if s.get('spikes'):
        pm = M(s.get('spikec', '#d8d0c0'))
        for i, zz in enumerate(np.linspace(z0 + 1.0, z1 - 1.5, s['spikes'])):
            m.box(f'spike{i}', [7.4, y1 - 0.3, zz], [8.6, y1 + 1.6, zz + 1.2], pm, uvkey='spike')
    if s.get('wings') == 'folded':
        wings_folded(m, W, y0 + H * 0.35, y1 - 0.2, z0 + 1, z1 - L * 0.25, M(s.get('wingc', s.get('c2', s['c1'])), s.get('wingpat', 'feathers'), s.get('wingpc')))
    elif s.get('wings') == 'spread':
        wings_spread(m, W, y1 - 1.5, z0 + 1, z0 + L * 0.65, s.get('span', W * 1.4), M(s.get('wingc', s.get('c2', s['c1'])), s.get('wingpat', 'feathers'), s.get('wingpc')), up=s.get('wingup', 18.0))
        m.flap = True; m.fold = True
    tc = M(s.get('tailc', s['c1']), s.get('tailpat'), s.get('pc'))
    tip = M(s['tipc']) if s.get('tipc') else None
    if s.get('tail'):
        if s['tail'] == 'multi':
            tail(m, 'multi', 8, y1 - 1, z1 - 0.5, tc, s=s.get('tails', 3), tip=tip)
        else:
            tail(m, s['tail'], 8, y1 - (0.5 if s['tail'] not in ('thick', 'long') else H * 0.3), z1 - 0.3, tc, s=s.get('tails_s', 1.0), tip=tip)
    if s.get('extra'): s['extra'](m, s, dict(z0=z0, z1=z1, y0=y0, y1=y1, W=W, L=L, H=H))
    m.sit_drop = s.get('sit_drop', legh * 0.85)
    m.swing = s.get('swing', 26)
    m.custom_walk = walk_legs
    m.custom_sit = sit_quad
    return m

# ------------------------------------------------------------------ HOPPER (rabbits, kangaroo, jerboa)
def hopper(mid, s):
    m = Model(mid, den=2)
    sc = s.get('sc', 1.0)
    def S(v): return [8 + (v[0] - 8) * sc, v[1] * sc, 8 + (v[2] - 8) * sc]
    fur = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('belly', '#e9e0d2'), grain=0.13, streak=0.05)
    def B(n, lo, hi, mat=fur, g='body', rot=None, uv=None):
        r = None
        if rot: r = (rot[0], rot[1], S(rot[2]))
        return m.box(n, S(lo), S(hi), mat, group=g, rot=r, uvkey=uv)
    if s.get('upright'):   # kangaroo: tall body, big feet, thick tail
        B('body', [5.0, 4.0, 6.0], [11.0, 13.0, 12.0])
        B('head', [5.8, 12.5, 3.0], [10.2, 16.5, 7.5], g='head')
        B('snout', [6.6, 12.5, 1.0], [9.4, 14.8, 3.2], g='head')
        B('earL', [6.0, 16.0, 5.5], [7.2, 19.0, 6.5], g='head', uv='ear'); B('earR', [8.8, 16.0, 5.5], [10.0, 19.0, 6.5], g='head', uv='ear')
        B('armL', [5.6, 7.5, 5.0], [6.8, 11.0, 6.2], g='legF', uv='arm'); B('armR', [9.2, 7.5, 5.0], [10.4, 11.0, 6.2], g='legF', uv='arm')
        B('thighL', [4.2, 1.0, 8.5], [6.2, 6.5, 13.0], g='legBL', uv='thigh'); B('thighR', [9.8, 1.0, 8.5], [11.8, 6.5, 13.0], g='legBR', uv='thigh')
        B('footL', [4.4, 0.0, 4.5], [6.0, 1.2, 12.5], g='legBL', uv='foot'); B('footR', [10.0, 0.0, 4.5], [11.6, 1.2, 12.5], g='legBR', uv='foot')
        B('tail', [7.0, 0.5, 12.0], [9.0, 4.0, 19.0], rot=('x', 22.5, [8, 4, 12]))
        eyes(m, 2.2, 15.2, 4.5, 0.55)
        m.decal(S([8, 14.2, 1.0]), [0.7, 0.4, 0.3], '#2a1a14', groups=['snout'])
    else:
        B('body', [5.0, 2.0, 6.5], [11.0, 8.0, 13.5])
        B('chest', [5.5, 2.5, 5.0], [10.5, 7.0, 7.0])
        B('head', [5.5, 5.5, 1.5], [10.5, 10.0, 6.0], g='head')
        B('nose', [6.75, 5.75, 0.75], [9.25, 7.75, 1.5], g='head')
        el = s.get('earlen', 5.5)
        B('earL', [6.0, 9.5, 3.75], [7.25, 9.5 + el, 4.75], g='head', rot=('z', 10.0, [6.6, 9.5, 4.25]), uv='ear')
        B('earR', [8.75, 9.5, 3.75], [10.0, 9.5 + el, 4.75], g='head', rot=('z', -10.0, [9.4, 9.5, 4.25]), uv='ear')
        if s.get('antlers'):
            am = M('#9a7a52')
            B('antL', [5.8, 9.5, 4.0], [6.6, 14.0, 4.8], am, g='head', rot=('z', 22.5, [6.2, 9.5, 4.4]), uv='ant')
            B('antR', [9.4, 9.5, 4.0], [10.2, 14.0, 4.8], am, g='head', rot=('z', -22.5, [9.8, 9.5, 4.4]), uv='ant')
            B('antbL', [3.0, 12.0, 4.0], [5.0, 12.8, 4.8], am, g='head', uv='antb'); B('antbR', [11.0, 12.0, 4.0], [13.0, 12.8, 4.8], am, g='head', uv='antb')
        tl = s.get('taillen', 1.5)
        if s.get('tufttail'):
            B('tail', [7.6, 4.5, 13.5], [8.4, 5.3, 13.5 + tl * 5], rot=('x', -12.0, [8, 5, 13.5]))
            B('tuft', [7.0, 3.8, 13.5 + tl * 5 - 1.5], [9.0, 6.0, 13.5 + tl * 5 + 0.5], M(s.get('tuftc', '#f4efe6')), rot=('x', -12.0, [8, 5, 13.5]))
        else:
            B('tail', [7.0, 5.0, 13.5], [9.0, 7.5, 15.0], M(s.get('tailc', '#f4efe6')))
        eyes(m, 2.5, 8.4, 2.9, 0.65, col=s.get('eye', EYE), glow=s.get('glow', False))
        m.decal(S([8, 7.2, 0.75]), [0.6, 0.35, 0.2], '#b0706c', groups=['nose'])
        B('haunchL', [4.3, 0.5, 9.0], [6.0, 4.5, 13.0], g='legBL', uv='haunch'); B('haunchR', [10.0, 0.5, 9.0], [11.7, 4.5, 13.0], g='legBR', uv='haunch')
        B('hfootL', [4.3, 0.0, 7.5], [6.0, 1.0, 12.5], g='legBL', uv='hfoot'); B('hfootR', [10.0, 0.0, 7.5], [11.7, 1.0, 12.5], g='legBR', uv='hfoot')
        B('armL', [6.0, 0.0, 5.0], [7.0, 3.0, 6.0], g='legF', uv='arm'); B('armR', [9.0, 0.0, 5.0], [10.0, 3.0, 6.0], g='legF', uv='arm')
    # scale the decals
    for d in m.decals:
        if sc != 1.0 and not getattr(d, '_s', False):
            d.c = np.array(S(d.c)); d.r = d.r * sc; d._s = True
    if s.get('extra'): s['extra'](m, s)
    m.hop_height = 3.0 * sc
    m.custom_walk = hop_walk2
    m.custom_sit = lambda mm: [b.copy() for b in mm.boxes]
    return m

# ------------------------------------------------------------------ BIRD (walking / standing)
def bird(mid, s):
    """keys: sc, body (w,h,l), neck nl, legh, beak kind/len, crest, tail kind, c1 c2 (belly) c3 (wing)."""
    m = Model(mid, den=2)
    bw, bh, bl = s.get('bw', 6.0), s.get('bh', 7.0), s.get('bl', 7.0)
    legh = s.get('legh', 2.5); nl = s.get('nl', 0)
    body = M(s['c1'], s.get('pat', 'feathers'), s.get('pc'), belly=s.get('c2'), grain=0.1)
    wing = M(s.get('c3', s['c1']), s.get('wpat', 'feathers'), s.get('wpc'), grain=0.1)
    headm = M(s.get('hc', s['c1']), s.get('hpat'), s.get('pc'))
    legm = M(s.get('legc', '#c9a04a'), grain=0.05)
    z0 = 8 - bl / 2; z1 = 8 + bl / 2
    y0 = legh; y1 = legh + bh
    m.box('body', [8 - bw / 2, y0, z0], [8 + bw / 2, y1, z1], body)
    hs = s.get('hs', bw * 0.8)
    if nl > 0:
        nw = s.get('nw', 1.6)
        m.box('neck', [8 - nw / 2, y1 - 1.5, z0 + 0.3], [8 + nw / 2, y1 - 1.5 + nl, z0 + 0.3 + nw], M(s.get('nc', s.get('hc', s['c1']))), group='head',
              rot=('x', -s.get('na', 10.0), [8, y1 - 1.5, z0 + 0.3 + nw / 2]))
        na = math.radians(s.get('na', 10.0))
        hy0 = y1 - 1.5 + nl * math.cos(na) - hs * 0.45
        hz1 = z0 + 0.3 + nw / 2 - nl * math.sin(na) + hs * 0.55
    else:
        hy0 = y1 - hs * 0.35; hz1 = z0 + hs * 0.55
    hz0 = hz1 - hs
    m.box('head', [8 - hs / 2, hy0, hz0], [8 + hs / 2, hy0 + hs, hz1], headm, group='head')
    bk = s.get('beak', 'short'); blen = s.get('blen', 2.0)
    beakm = M(s.get('beakc', '#d9a33a'), grain=0.04)
    by = hy0 + hs * 0.35
    if bk == 'short':
        m.box('beak', [7.2, by, hz0 - blen], [8.8, by + 1.4, hz0 + 0.2], beakm, group='head')
    elif bk == 'hook':
        m.box('beak', [7.2, by, hz0 - blen], [8.8, by + 1.6, hz0 + 0.2], beakm, group='head')
        m.box('beaktip', [7.4, by - 1.0, hz0 - blen], [8.6, by + 0.2, hz0 - blen + 0.9], beakm, group='head')
    elif bk == 'long':
        m.box('beak', [7.4, by, hz0 - blen], [8.6, by + 1.0, hz0 + 0.2], beakm, group='head')
    elif bk == 'curved':   # ibis
        m.box('beak', [7.5, by - 2.0, hz0 - blen], [8.5, by + 0.6, hz0 + 0.2], beakm, group='head', rot=('x', 22.5, [8, by, hz0]))
    elif bk == 'flat':     # duck-like
        m.box('beak', [6.8, by, hz0 - blen], [9.2, by + 1.0, hz0 + 0.2], beakm, group='head')
    elif bk == 'jaws':     # pterosaur / dino-bird with teeth look
        m.box('beak', [7.0, by, hz0 - blen], [9.0, by + 1.8, hz0 + 0.2], beakm, group='head')
    eyes(m, hs / 2, hy0 + hs * 0.62, hz0 + hs * 0.35, s.get('er', 0.6), col=s.get('eye', EYE), glow=s.get('glow', False),
         ring=s.get('ering'), ring_color=s.get('eringc'))
    if s.get('facedisc'):
        m.box('face', [8 - hs / 2 + 0.4, hy0 + 0.4, hz0 - 0.5], [8 + hs / 2 - 0.4, hy0 + hs - 0.4, hz0 + 0.1], M(s['facedisc']), group='head')
        for sx in (-1, 1):
            m.decal([8 + sx * hs * 0.22, hy0 + hs * 0.6, hz0 - 0.5], [hs * 0.15, hs * 0.15, 0.5], EYE, groups=['face'], ring=0.5, ring_color=s.get('eye', '#f0b528'), hl=[0.2, 0.2, -0.3])
    if s.get('crest'):
        cm = M(s.get('crestc', s.get('c3', '#d03020')))
        ck = s['crest']
        if ck == 'comb':
            m.box('crest', [7.4, hy0 + hs - 0.2, hz0 + 0.5], [8.6, hy0 + hs + 1.8, hz0 + hs - 0.5], cm, group='head')
        elif ck == 'plume':
            m.box('crest', [7.5, hy0 + hs - 0.3, hz0 + hs * 0.4], [8.5, hy0 + hs + 3.5, hz0 + hs * 0.4 + 1.0], cm, group='head', rot=('x', 30.0, [8, hy0 + hs, hz0 + hs * 0.4]))
        elif ck == 'tufts':
            m.mbox('tuft', [8 - hs / 2 + 0.3, hy0 + hs - 0.3, hz0 + 1.0], [8 - hs / 2 + 1.6, hy0 + hs + 2.0, hz0 + 2.4], cm, group='head', rot=('z', 22.5, [8 - hs / 2 + 1, hy0 + hs, hz0 + 1.7]))
        elif ck == 'crown':
            gm = M('#e8c040', grain=0.03)
            m.box('crown', [8 - hs * 0.35, hy0 + hs - 0.1, hz0 + hs * 0.2], [8 + hs * 0.35, hy0 + hs + 1.6, hz0 + hs * 0.8], gm, group='head')
        elif ck == 'fire':
            fm = M('#ff9a20', 'glow', '#fff060')
            for i, (dx, hh) in enumerate(((0, 4.0), (-1.2, 2.8), (1.2, 2.8))):
                m.box(f'flame{i}', [7.4 + dx, hy0 + hs - 0.3, hz0 + hs * 0.5], [8.6 + dx, hy0 + hs + hh, hz0 + hs * 0.5 + 1.2], fm, group='head', rot=('x', 22.5, [8, hy0 + hs, hz0 + hs * 0.5]), uvkey=f'flame{i}')
    if s.get('wattle'):
        m.box('wattle', [7.5, hy0 - 1.2, hz0 - 0.2], [8.5, hy0 + 0.6, hz0 + 1.0], M('#c82a20'), group='head')
    # wings
    if s.get('spread'):
        wings_spread(m, bw, y1 - 2.0, z0 + 0.5, z0 + bl * 0.8, s.get('span', bw * 1.5), wing, up=s.get('wingup', 20.0))
        m.flap = True; m.fold = True
    else:
        m.mbox('wing', [8 - bw / 2 - 0.9, y0 + bh * 0.25, z0 + 0.6], [8 - bw / 2 + 0.2, y1 - 0.6, z1 + 0.3], wing, group='wing')
    tk = s.get('tail', 'fan'); tm = M(s.get('tailc', s.get('c3', s['c1'])), s.get('tpat'), s.get('pc'))
    if tk == 'fan': tail(m, 'fan', 8, y0 + bh * 0.55, z1 - 0.3, tm, s.get('ts', 1.0))
    elif tk == 'long': tail(m, 'longbird', 8, y0 + bh * 0.6, z1 - 0.3, tm, s.get('ts', 1.0))
    elif tk == 'plume':
        for i, a in enumerate((-25, 0, 25)):
            m.box(f'plume{i}', [7.2, y0 + bh * 0.5, z1 - 0.5], [8.8, y0 + bh * 0.5 + 1.0, z1 + 10 * s.get('ts', 1.0)], tm, rot=('y', float(a), [8, y0 + bh * 0.5, z1]), uvkey='plume')
    elif tk == 'short': m.box('tail', [7.0, y0 + bh * 0.3, z1 - 0.5], [9.0, y0 + bh * 0.7, z1 + 2.0], tm)
    # legs
    lw = s.get('lw', 1.0)
    for g, x, ph in (('legL', 8 - bw * 0.22 - lw / 2, 1), ('legR', 8 + bw * 0.22 - lw / 2, -1)):
        m.box(g, [x, 0.6, 8 - lw / 2], [x + lw, legh + 0.4, 8 + lw / 2], legm, group=g, uvkey='leg')
        m.box(g + 'f', [x - 0.6, 0, 8 - lw / 2 - 1.4], [x + lw + 0.6, 0.6, 8 + lw / 2 + 0.3], legm, group=g, uvkey='foot')
        m.leg(g, [x + lw / 2, legh + 0.4, 8], ph)
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1, hy0=hy0, hz0=hz0, hs=hs))
    sc = s.get('sc', 1.0)
    m.swing = s.get('swing', 30)
    m.custom_walk = lambda mm: bob_walk(mm, 0.5)
    m.custom_sit = lambda mm: [drop(b, legh * 0.85) for b in mm.boxes if b.group not in ('legL', 'legR')]
    return m

# ------------------------------------------------------------------ FLYER (bats, pterosaurs, manta, moth, wyverns)
def flyer(mid, s):
    """hovering animal with big wings; walk = flapping in the air; sit = landed, wings folded."""
    m = Model(mid, den=s.get('den', 2))
    bw, bh, bl = s.get('bw', 4.0), s.get('bh', 4.0), s.get('bl', 6.0)
    hover = s.get('hover', 6.0)
    body = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('c2'))
    wingm = M(s.get('c3', s['c1']), s.get('wpat'), s.get('wpc'), grain=0.08)
    headm = M(s.get('hc', s['c1']), s.get('hpat'), s.get('pc'))
    z0 = 8 - bl / 2; z1 = 8 + bl / 2
    y0 = hover; y1 = hover + bh
    m.box('body', [8 - bw / 2, y0, z0], [8 + bw / 2, y1, z1], body)
    hs = s.get('hs', bw * 0.9)
    hy0 = y0 + bh * 0.4; hz1 = z0 + 0.6; hz0 = hz1 - s.get('hl', hs)
    m.box('head', [8 - hs / 2, hy0, hz0], [8 + hs / 2, hy0 + hs * s.get('hhf', 0.85), hz1], headm, group='head')
    if s.get('beak'):
        bl_ = s.get('blen', 4.0)
        m.box('beak', [7.3, hy0 + 0.3, hz0 - bl_], [8.7, hy0 + 1.6, hz0 + 0.2], M(s.get('beakc', '#d9c27a')), group='head')
    if s.get('crest'):
        m.box('crest', [7.6, hy0 + hs * 0.6, hz1 - 0.5], [8.4, hy0 + hs * 0.6 + 1.0, hz1 + s['crest']], M(s.get('crestc', s.get('c3', s['c1']))), group='head', rot=('x', 22.5, [8, hy0 + hs * 0.6, hz1]))
    if s.get('ears'):
        ears(m, s['ears'], hs / 2 - 0.5, hy0 + hs * 0.8, hz0 + 1.0, headm, size=s.get('earsize', 1.0))
    if s.get('antennae'):
        am = M(s.get('antc', '#3a2a20'))
        m.mbox('antenna', [8 - 1.2, hy0 + hs * 0.8, hz0 + 0.6], [8 - 0.6, hy0 + hs * 0.8 + 4.0, hz0 + 1.2], am, group='head', rot=('x', -30.0, [8 - 0.9, hy0 + hs * 0.8, hz0 + 0.9]))
    eyes(m, hs / 2, hy0 + hs * 0.55, hz0 + s.get('hl', hs) * 0.3, s.get('er', 0.55), col=s.get('eye', EYE), glow=s.get('glow', False), ring=s.get('ering'), ring_color=s.get('eringc'))
    if s.get('eyefront'):
        for sx in (-1, 1):
            m.decal([8 + sx * hs * 0.24, hy0 + hs * 0.55, hz0], [s.get('er', 0.6)] * 3, s.get('eye', EYE), groups=['head'], hl=None if s.get('glow') else [0, 0.2, -0.2])
    span = s.get('span', 10.0); wl = s.get('wl', bl * 0.8)
    wings_spread(m, bw, y1 - 1.2, z0 + 0.3, z0 + 0.3 + wl, span, wingm, up=s.get('wingup', 8.0))
    if s.get('wing2'):   # moth / manta: second wing pair / tip panel
        wings_spread(m, bw, y1 - 1.4, z0 + wl * 0.7, z0 + wl * 0.7 + s.get('wl2', wl * 0.7), s.get('span2', span * 0.7), M(s.get('c4', s.get('c3', s['c1'])), s.get('wpat'), s.get('wpc')), up=s.get('wingup', 8.0), name='wingb')
    m.flap = True
    if s.get('tail'):
        tail(m, s['tail'], 8, y0 + bh * 0.5, z1 - 0.3, M(s.get('tailc', s['c1'])), s.get('ts', 1.0), tip=M(s['tipc']) if s.get('tipc') else None)
    if s.get('legs'):
        lm = M(s.get('legc', s['c1']))
        for g, x, ph in (('legL', 8 - bw * 0.25 - 0.5, 1), ('legR', 8 + bw * 0.25 - 0.5, -1)):
            m.box(g, [x, y0 - s['legs'], 8], [x + 1.0, y0 + 0.5, 9.0], lm, group=g, uvkey='leg')
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1, hy0=hy0, hz0=hz0, hs=hs))
    def walk(mm):
        out = []
        for b in mm.boxes:
            if b.group in ('wingL', 'wingR'):
                for ang, fr, dy in ((24.0, (0,), 0.0), (0.0, (1, 3), 0.4), (-22.0, (2,), 0.8)):
                    c = drop(b.copy(frames=fr), -dy)
                    ax, a0, org = c.rot
                    sgn = 1 if b.group == 'wingL' else -1
                    c.rot = ('z', float(np.clip(a0 - sgn * ang, -45, 45)), org)
                    out.append(c)
            else:
                for fr, dy in (((0,), 0.0), ((1, 3), 0.4), ((2,), 0.8)):
                    out.append(drop(b.copy(frames=fr), -dy))
        return out
    def sit(mm):
        out = []
        for b in mm.boxes:
            nb = drop(b, hover - s.get('legs', 0) * 0.0 - (s.get('legs', 0)))
            if b.group in ('wingL', 'wingR'):
                # folded: a slim panel along the body side
                side = -1 if b.group == 'wingL' else 1
                x0 = 8 + side * (bw / 2 + 0.4)
                lo = np.array([min(x0, x0 + side * 0.9), nb.lo[1] - bh * 0.4, nb.lo[2]]); hi = np.array([max(x0, x0 + side * 0.9), nb.lo[1] + bh * 0.4, nb.hi[2] + 1.0])
                out.append(nb.copy(lo=lo, hi=hi, rot=None, uvkey=b.uvkey + '_f'))
            elif b.group in ('legL', 'legR'):
                continue
            else:
                out.append(nb)
        return out
    m.custom_walk = walk; m.custom_sit = sit
    return m

# ------------------------------------------------------------------ SERPENT
def serpent(mid, s):
    """snakes / wyrms: zig-zag body segments on the ground, head raised (cobra hood)."""
    m = Model(mid, den=2)
    n = s.get('segs', 6); sw = s.get('sw', 2.4); seg = s.get('seg', 4.0)
    body = M(s['c1'], s.get('pat', 'scales'), s.get('pc'), belly=s.get('c2'))
    headm = M(s.get('hc', s['c1']), s.get('hpat', s.get('pat', 'scales')), s.get('pc'))
    zs = 8 - n * seg / 2 + 3
    for i in range(n):
        x = 8 + math.sin(i * 1.1) * s.get('wig', 1.6) - sw / 2
        z = zs + i * seg
        w = sw * (1 - 0.35 * max(0, i - n + 3) / 3)
        m.box(f'seg{i}', [x, 0, z], [x + w, w * 0.85, z + seg + 0.6], body, group='sway', uvkey=f'seg{round(w, 1)}')
    heads = s.get('heads', 1)
    rise = s.get('rise', 4.0)
    for h in range(heads):
        dx = 0 if heads == 1 else (-1 + 2 * h / (heads - 1)) * 3.5
        tag = '' if heads == 1 else str(h)
        nb_x = 8 + dx
        m.box('neck' + tag, [nb_x - sw * 0.45, 0, zs - 1.5], [nb_x + sw * 0.45, rise + 1.0, zs + 1.0], body, group='head',
              rot=('z', float(-dx * 5), [8, 0, zs]) if dx else None, uvkey='neck')
        if s.get('hood'):
            m.box('hood' + tag, [nb_x - sw * 1.3, rise - 2.5, zs - 0.6], [nb_x + sw * 1.3, rise + 1.0, zs + 0.2], M(s.get('hoodc', s['c1']), s.get('pat', 'scales'), s.get('pc')), group='head', uvkey='hood')
        hw = sw * 1.15
        m.box('head' + tag, [nb_x - hw / 2, rise, zs - 3.8], [nb_x + hw / 2, rise + 2.0, zs + 0.4], headm, group='head', uvkey='head')
        for sx in (-1, 1):
            m.decal([nb_x + sx * hw / 2, rise + 1.3, zs - 2.6], [0.4, 0.45, 0.45], s.get('eye', '#e0c020'), groups=['head' + tag], hl=None)
        m.box('tongue' + tag, [nb_x - 0.25, rise + 0.3, zs - 5.0], [nb_x + 0.25, rise + 0.5, zs - 3.8], M('#c02030'), group='head', uvkey='tongue')
    if s.get('legs'):   # lindworm: two small front legs
        lm = M(s.get('legc', s['c1']))
        add_legs(m, [('legL', 8 - sw - 0.6, zs + 1.0, 1.4, 1.4, 2.0, 1), ('legR', 8 + sw - 0.8, zs + 1.0, 1.4, 1.4, 2.0, -1)], lm)
    if s.get('wings'):
        wings_spread(m, sw, 2.5, zs, zs + 7, s.get('span', 9.0), M(s.get('c3', s['c1']), s.get('wpat')), up=15)
        m.flap = True
    if s.get('spikes'):
        sm = M(s.get('spikec', '#d0c8b0'))
        for i in range(n):
            x = 8 + math.sin(i * 1.1) * s.get('wig', 1.6)
            m.box(f'sp{i}', [x - 0.4, sw * 0.8, zs + i * seg + 1.0], [x + 0.4, sw * 0.8 + 1.2, zs + i * seg + 2.4], sm, group='sway', uvkey='sp')
    if s.get('extra'): s['extra'](m, s, dict(zs=zs))
    m.custom_walk = lambda mm: wag_walk(mm)
    def sit(mm):   # coiled: segments pushed together toward the middle
        out = []
        for b in mm.boxes:
            if b.name.startswith('seg') or b.name.startswith('sp'):
                i = int(''.join(ch for ch in b.name if ch.isdigit()) or 0)
                ang = i * 1.15
                cx, cz = 8 + math.cos(ang) * 3.2, 12 + math.sin(ang) * 3.2
                w = b.hi - b.lo
                out.append(b.copy(lo=np.array([cx - w[0] / 2, b.lo[1], cz - w[2] / 2]), hi=np.array([cx + w[0] / 2, b.hi[1], cz + w[2] / 2]), rot=('y', float(np.clip(-math.degrees(ang) % 90 - 45, -45, 45)), [cx, 0, cz])))
            else:
                out.append(drop(b, rise * 0.5))
        return out
    m.custom_sit = sit
    return m

# ------------------------------------------------------------------ LIZARD (sprawling: lizard, croc, salamander, axolotl)
def lizard(mid, s):
    m = Model(mid, den=s.get('den', 2))
    L, W, H = s['L'], s['W'], s['H']; legh = s.get('legh', 1.5)
    body = M(s['c1'], s.get('pat', 'scales'), s.get('pc'), belly=s.get('c2'))
    z0 = 8 - L / 2; z1 = 8 + L / 2; y0 = legh; y1 = legh + H
    m.box('body', [8 - W / 2, y0, z0], [8 + W / 2, y1, z1], body)
    hw, hh, hl = s.get('hw', W * 0.8), s.get('hh', H * 0.85), s.get('hl', L * 0.35)
    m.box('head', [8 - hw / 2, y0, z0 - hl], [8 + hw / 2, y0 + hh, z0 + 0.5], body, group='head')
    if s.get('jaw'):
        m.box('jaw', [8 - hw * 0.4, y0, z0 - hl - s['jaw']], [8 + hw * 0.4, y0 + hh * 0.6, z0 - hl + 0.2], body, group='head')
        for sx in (-1, 1):   # teeth
            m.decal([8 + sx * hw * 0.4, y0 + hh * 0.35, z0 - hl - s['jaw'] * 0.5], [0.2, 0.25, s['jaw'] * 0.45], '#f0ece0', groups=['jaw'])
    eyes(m, hw / 2, y0 + hh * 0.8, z0 - hl * 0.45, s.get('er', 0.55), col=s.get('eye', '#d0a020'), glow=s.get('glow', False))
    if s.get('gills'):
        gm = M(s.get('gillc', '#e06a90'))
        for sx in (-1, 1):
            for j, a in enumerate((-30, 0, 30)):
                m.box(f'gill{sx}{j}', [8 + sx * hw / 2 - 0.4, y0 + hh * 0.5, z0 - hl * 0.3], [8 + sx * hw / 2 + 0.4, y0 + hh * 0.5 + 3.0, z0 - hl * 0.3 + 0.8], gm, group='head',
                      rot=('z', float(np.clip(sx * (-25 + a * 0.6), -45, 45)), [8 + sx * hw / 2, y0 + hh * 0.5, z0 - hl * 0.3]), uvkey='gill')
    lm = M(s.get('legc', s['c1']), s.get('pat', 'scales'), s.get('pc'))
    lx = W / 2 + 0.2
    add_legs(m, [('legFL', 8 - lx - 1.6, z0 + 0.8, 1.8, 1.8, legh + 1.0, 1), ('legFR', 8 + lx - 0.2, z0 + 0.8, 1.8, 1.8, legh + 1.0, -1),
                 ('legBL', 8 - lx - 1.6, z1 - 2.8, 1.8, 1.8, legh + 1.0, -1), ('legBR', 8 + lx - 0.2, z1 - 2.8, 1.8, 1.8, legh + 1.0, 1)], lm)
    # tail (wagging)
    tl = s.get('tl', L * 0.9)
    t1 = Box('tail', [8 - W * 0.35, y0 + 0.2, z1 - 0.5], [8 + W * 0.35, y0 + H * 0.7, z1 + tl * 0.55], body, group='tailw')
    t1.wag_origin = [8, y0, z1]
    t2 = Box('tail2', [8 - W * 0.2, y0 + 0.2, z1 + tl * 0.5], [8 + W * 0.2, y0 + H * 0.45, z1 + tl], body, group='tailw')
    t2.wag_origin = [8, y0, z1]
    m.boxes += [t1, t2]
    if s.get('sail'):
        sm = M(s.get('sailc', '#c05030'), 'stripes', s.get('pc', '#602818'))
        m.box('sail', [7.6, y1 - 0.3, z0 + 1.0], [8.4, y1 + s['sail'], z1 - 1.0], sm)
    if s.get('spikes'):
        sm = M(s.get('spikec', '#504030'))
        for i, zz in enumerate(np.linspace(z0 + 1, z1 - 1, s['spikes'])):
            m.box(f'spk{i}', [7.4, y1 - 0.3, zz], [8.6, y1 + 1.0, zz + 1.0], sm, uvkey='spk')
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1))
    m.swing = 30; m.swing_axis = 'y'
    def walk(mm):
        out = walk_legs(mm)
        res = []
        for b in out:
            if b.group == 'tailw':
                for ang, fr in ((15.0, (0,)), (0.0, (1, 3)), (-15.0, (2,))):
                    c = b.copy(frames=fr); c.rot = ('y', ang, list(b.wag_origin)); res.append(c)
            else:
                res.append(b)
        return res
    m.custom_walk = walk
    m.sit_drop = legh * 0.8
    m.custom_sit = sit_quad
    return m

# ------------------------------------------------------------------ DINO / BIPED BEAST (T-Rex, raptors, gallimimus, spinosaurus)
def dino(mid, s):
    m = Model(mid, den=s.get('den', 2))
    L, W, H = s['L'], s['W'], s['H']; legh = s['legh']
    body = M(s['c1'], s.get('pat', 'scales'), s.get('pc'), belly=s.get('c2'))
    z0 = 8 - L / 2; z1 = 8 + L / 2; y0 = legh; y1 = legh + H
    m.box('body', [8 - W / 2, y0, z0], [8 + W / 2, y1, z1], body)
    nl = s.get('nl', 3.0); nw = s.get('nw', W * 0.6)
    m.box('neck', [8 - nw / 2, y1 - 2.5, z0 - 0.5], [8 + nw / 2, y1 - 2.5 + nl, z0 + nw - 0.5], body, group='head', rot=('x', -s.get('na', 30.0), [8, y1 - 2.5, z0 + nw / 2 - 0.5]))
    na = math.radians(s.get('na', 30.0))
    ty = y1 - 2.5 + nl * math.cos(na); tz = z0 + nw / 2 - 0.5 - nl * math.sin(na)
    hw, hh, hl = s.get('hw', W * 0.8), s.get('hh', 4.0), s.get('hl', 6.0)
    hz1 = tz + 1.5; hz0 = hz1 - hl; hy0 = ty - hh * 0.5
    m.box('head', [8 - hw / 2, hy0, hz0], [8 + hw / 2, hy0 + hh, hz1], body, group='head')
    if s.get('jaw', True):
        m.box('jaw', [8 - hw * 0.42, hy0 - hh * 0.35, hz0 + 0.3], [8 + hw * 0.42, hy0 + 0.2, hz1 - 1.0], body, group='head')
        m.decal([8, hy0 + 0.1, hz0 + hl * 0.4], [hw * 0.5, 0.2, hl * 0.45], '#efe8d8', groups=['head', 'jaw'])   # teeth line
    eyes(m, hw / 2, hy0 + hh * 0.72, hz0 + hl * 0.65, 0.55, col=s.get('eye', '#d8a020'), glow=s.get('glow', False))
    if s.get('beak'):
        m.box('beak', [8 - hw * 0.3, hy0 + hh * 0.1, hz0 - 2.0], [8 + hw * 0.3, hy0 + hh * 0.6, hz0 + 0.2], M('#3a3028'), group='head')
    if s.get('crest'):
        m.box('crest', [7.6, hy0 + hh - 0.3, hz0 + 1.0], [8.4, hy0 + hh + s['crest'], hz1 - 0.5], M(s.get('crestc', '#c04020')), group='head')
    # arms
    am = M(s['c1'], s.get('pat', 'scales'), s.get('pc'))
    al = s.get('arml', 3.0)
    m.mbox('arm', [8 - W / 2 - 0.5, y0 + H * 0.3, z0 + 0.8], [8 - W / 2 + 0.7, y0 + H * 0.3 + al * 0.5, z0 + 0.8 + al], am, rot=('x', 30.0, [8 - W / 2, y0 + H * 0.3, z0 + 0.8]))
    if s.get('feathers'):
        fm = M(s['feathers'], 'feathers')
        m.mbox('wingf', [8 - W / 2 - 1.0, y0 + H * 0.2, z0 + 1.0], [8 - W / 2 + 0.2, y0 + H * 0.8, z0 + 1.0 + al + 2.0], fm, group='wing')
    # legs (thick thigh + shin)
    lm = M(s.get('legc', s['c1']), s.get('pat', 'scales'), s.get('pc'))
    lw = s.get('lw', 2.4)
    for g, x, ph in (('legL', 8 - W / 2 + 0.2, 1), ('legR', 8 + W / 2 - lw - 0.2, -1)):
        zc = 8 + L * 0.05
        m.box(g, [x, 0.8, zc - lw / 2], [x + lw, legh + 1.5, zc + lw / 2], lm, group=g, uvkey='leg')
        m.box(g + 'f', [x - 0.3, 0, zc - lw / 2 - 2.0], [x + lw + 0.3, 0.9, zc + lw / 2], lm, group=g, uvkey='foot')
        m.leg(g, [x + lw / 2, legh + 1.5, zc], ph)
    tl = s.get('tl', L * 1.2)
    t1 = Box('tail', [8 - W * 0.38, y0 + H * 0.25, z1 - 0.5], [8 + W * 0.38, y1 - H * 0.15, z1 + tl * 0.55], body, group='tailw', rot=None)
    t1.wag_origin = [8, y0 + H * 0.5, z1]
    t2 = Box('tail2', [8 - W * 0.22, y0 + H * 0.35, z1 + tl * 0.5], [8 + W * 0.22, y0 + H * 0.65, z1 + tl], body, group='tailw')
    t2.wag_origin = [8, y0 + H * 0.5, z1]
    m.boxes += [t1, t2]
    if s.get('sail'):
        m.box('sail', [7.6, y1 - 0.5, z0 + 1.0], [8.4, y1 + s['sail'], z1 - 0.5], M(s.get('sailc', '#c05030'), 'stripes', s.get('pc', '#602818')))
    if s.get('spikes'):
        sm = M(s.get('spikec', '#504030'))
        for i, zz in enumerate(np.linspace(z0 + 1, z1 - 1, s['spikes'])):
            m.box(f'spk{i}', [7.4, y1 - 0.3, zz], [8.6, y1 + 1.2, zz + 1.0], sm, uvkey='spk')
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1))
    m.swing = 28
    def walk(mm):
        res = []
        for b in walk_legs(mm):
            if b.group == 'tailw':
                for ang, fr in ((10.0, (0,)), (0.0, (1, 3)), (-10.0, (2,))):
                    c = b.copy(frames=fr); c.rot = ('y', ang, list(b.wag_origin)); res.append(c)
            else:
                res.append(b)
        return res
    m.custom_walk = walk
    def sit(mm):
        out = []
        d = legh * 0.8
        for b in mm.boxes:
            if b.group in ('legL', 'legR'):
                if b.name.endswith('f'): continue
                lo, hi = b.lo, b.hi
                out.append(b.copy(lo=np.array([lo[0], 0, lo[2] - 3.0]), hi=np.array([hi[0], 2.0, hi[2] + 1.0]), rot=None, uvkey=b.uvkey + '_f'))
            else:
                out.append(drop(b, d))
        return out
    m.custom_sit = sit
    return m

# ------------------------------------------------------------------ FISH / SEA CREATURES (hover above ground, tail wags)
def fish(mid, s):
    m = Model(mid, den=s.get('den', 2))
    L, W, H = s['L'], s['W'], s['H']
    hover = s.get('hover', 3.0)
    body = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('c2'), grain=0.08)
    finm = M(s.get('c3', s['c1']), s.get('fpat'), s.get('pc'), grain=0.07)
    z0 = 8 - L / 2; z1 = 8 + L / 2; y0 = hover; y1 = hover + H
    m.box('body', [8 - W / 2, y0, z0], [8 + W / 2, y1, z1], body)
    if s.get('nose'):
        nl = s['nose']
        m.box('nose', [8 - W * 0.32, y0 + H * 0.2, z0 - nl], [8 + W * 0.32, y1 - H * 0.2, z0 + 0.3], body, group='head')
    if s.get('bill'):   # swordfish
        m.box('bill', [7.6, y0 + H * 0.45, z0 - s['bill']], [8.4, y0 + H * 0.6, z0 + 0.2], M(s.get('billc', '#3a4048')), group='head')
    eyes(m, W / 2, y0 + H * 0.62, z0 + L * 0.12, s.get('er', 0.6), col=s.get('eye', EYE), glow=s.get('glow', False), groups=('body',), ring=s.get('ering'), ring_color=s.get('eringc'))
    if s.get('mouth'):
        m.decal([8, y0 + H * 0.3, z0], [W * 0.35, 0.3, 0.4], s.get('mouthc', '#2a1a18'), groups=['body'])
    if s.get('teeth'):
        m.box('jaw', [8 - W * 0.42, y0 - 0.8, z0 - 0.5], [8 + W * 0.42, y0 + H * 0.35, z0 + L * 0.3], body, group='head')
        m.decal([8, y0 + H * 0.3, z0 - 0.5], [W * 0.45, 0.35, 0.5], '#f2efe6', groups=['jaw', 'body'])
    # dorsal / pectoral fins
    if s.get('dorsal', True):
        dh = s.get('dh', H * 0.6)
        m.box('dorsal', [7.6, y1 - 0.3, 8 - L * 0.15], [8.4, y1 + dh, 8 + L * 0.12], finm, rot=('x', 22.5, [8, y1, 8]))
    if s.get('pecs', True):
        m.mbox('pec', [8 - W / 2 - s.get('pl', 2.5), y0 + 0.3, z0 + L * 0.25], [8 - W / 2 + 0.3, y0 + 0.9, z0 + L * 0.25 + s.get('pw', 2.5)], finm,
               rot=('z', -22.5, [8 - W / 2, y0 + 0.5, z0 + L * 0.3]))
    # tail (wags)
    tlen = s.get('tlen', L * 0.35)
    tb = Box('tail', [8 - W * 0.25, y0 + H * 0.25, z1 - 0.5], [8 + W * 0.25, y1 - H * 0.25, z1 + tlen * 0.6], body, group='tailw')
    tb.wag_origin = [8, y0, z1 - 0.5]
    th = s.get('th', H * 1.3)
    if s.get('flukes'):   # whales / seals: horizontal flukes
        tf = Box('fin', [8 - s['flukes'], y0 + H * 0.4, z1 + tlen * 0.5], [8 + s['flukes'], y0 + H * 0.4 + 0.8, z1 + tlen * 0.5 + 3.0], finm, group='tailw')
    else:
        tf = Box('fin', [7.6, y0 + H / 2 - th / 2, z1 + tlen * 0.5], [8.4, y0 + H / 2 + th / 2, z1 + tlen * 0.5 + s.get('tfl', 2.5)], finm, group='tailw')
    tf.wag_origin = [8, y0, z1 - 0.5]
    m.boxes += [tb, tf]
    if s.get('lure'):   # anglerfish
        m.box('lurestem', [7.7, y1 - 0.2, z0 + 0.5], [8.3, y1 + 4.5, z0 + 1.1], M('#3a3a48'), group='head', rot=('x', -35.0, [8, y1, z0 + 0.8]))
        m.box('lure', [7.2, y1 + 1.2, z0 - 3.6], [8.8, y1 + 2.8, z0 - 2.0], M(s.get('lurec', '#f0ff90'), 'glow', '#ffffff'), group='head')
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1, W=W, H=H, L=L))
    m.custom_walk = lambda mm: wag_walk(mm, 'y', s.get('wag', 20.0))
    m.custom_sit = lambda mm: [drop(b, hover * 0.7) for b in mm.boxes]
    return m

# ------------------------------------------------------------------ HUMANOID (golems, gorillas, witches, ghosts with legs)
def biped(mid, s):
    m = Model(mid, den=s.get('den', 2))
    bw, bh, bd = s.get('bw', 8.0), s.get('bh', 9.0), s.get('bd', 5.0)
    legh = s.get('legh', 7.0); lw = s.get('lw', 3.0)
    body = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('c2') if s.get('belly') else None)
    headm = M(s.get('hc', s['c1']), s.get('hpat', s.get('pat')), s.get('pc'))
    legm = M(s.get('legc', s['c1']), s.get('legpat', s.get('pat')), s.get('pc'))
    armm = M(s.get('armc', s['c1']), s.get('pat'), s.get('pc'))
    y0 = legh; y1 = legh + bh
    z0 = 8 - bd / 2; z1 = 8 + bd / 2
    hunch = s.get('hunch', 0.0)
    m.box('body', [8 - bw / 2, y0, z0], [8 + bw / 2, y1, z1], body, rot=('x', -hunch, [8, y0, 8]) if hunch else None)
    hs = s.get('hs', 6.0)
    hz_shift = -math.sin(math.radians(hunch)) * bh if hunch else 0
    hy_shift = -(1 - math.cos(math.radians(hunch))) * bh if hunch else 0
    if not s.get('headless'):
        hy0 = y1 - 0.5 + hy_shift
        m.box('head', [8 - hs / 2, hy0, 8 - hs / 2 + hz_shift - s.get('hfwd', 0)], [8 + hs / 2, hy0 + hs * s.get('hhf', 1.0), 8 + hs / 2 + hz_shift - s.get('hfwd', 0)], headm, group='head')
        hz0 = 8 - hs / 2 + hz_shift - s.get('hfwd', 0)
        ex = hs * 0.22
        for sx in (-1, 1):
            m.decal([8 + sx * ex, hy0 + hs * s.get('ey', 0.6), hz0], [hs * 0.09, hs * 0.09, 0.4], s.get('eye', EYE), groups=['head'],
                    hl=None if s.get('glow') else [0, 0.15, -0.2])
        if s.get('mouth'):
            m.decal([8, hy0 + hs * 0.28, hz0], [hs * 0.22, hs * 0.07, 0.4], s['mouth'], groups=['head'])
        if s.get('muzzle'):
            m.box('muzzle', [8 - hs * 0.3, hy0, hz0 - 1.5], [8 + hs * 0.3, hy0 + hs * 0.45, hz0 + 0.2], M(s['muzzle']), group='head')
        if s.get('hat'):
            hk, hc = s['hat']
            hm = M(hc)
            if hk == 'witch':
                m.box('brim', [8 - hs * 0.85, hy0 + hs - 0.2, hz0 - hs * 0.35], [8 + hs * 0.85, hy0 + hs + 0.5, hz0 + hs * 1.35], hm, group='head')
                m.box('hat1', [8 - hs * 0.4, hy0 + hs + 0.5, hz0 + hs * 0.1], [8 + hs * 0.4, hy0 + hs + 3.5, hz0 + hs * 0.9], hm, group='head')
                m.box('hat2', [8 - hs * 0.2, hy0 + hs + 3.5, hz0 + hs * 0.35], [8 + hs * 0.2, hy0 + hs + 6.5, hz0 + hs * 0.75], hm, group='head', rot=('x', 22.5, [8, hy0 + hs + 3.5, hz0 + hs * 0.5]))
            elif hk == 'top':
                m.box('brim', [8 - hs * 0.7, hy0 + hs - 0.2, hz0 - hs * 0.2], [8 + hs * 0.7, hy0 + hs + 0.4, hz0 + hs * 1.2], hm, group='head')
                m.box('hat1', [8 - hs * 0.4, hy0 + hs + 0.4, hz0 + hs * 0.1], [8 + hs * 0.4, hy0 + hs + 5.0, hz0 + hs * 0.9], hm, group='head')
            elif hk == 'straw':
                m.box('brim', [8 - hs * 0.95, hy0 + hs - 0.3, hz0 - hs * 0.45], [8 + hs * 0.95, hy0 + hs + 0.3, hz0 + hs * 1.45], hm, group='head')
                m.box('hat1', [8 - hs * 0.45, hy0 + hs + 0.3, hz0 + hs * 0.05], [8 + hs * 0.45, hy0 + hs + 2.4, hz0 + hs * 0.95], hm, group='head')
            elif hk == 'pirate':
                m.box('hat1', [8 - hs * 0.75, hy0 + hs - 0.2, hz0 + hs * 0.1], [8 + hs * 0.75, hy0 + hs + 2.2, hz0 + hs * 0.9], hm, group='head')
            elif hk == 'crown':
                m.box('hat1', [8 - hs * 0.45, hy0 + hs - 0.2, hz0 + hs * 0.05], [8 + hs * 0.45, hy0 + hs + 2.0, hz0 + hs * 0.95], M('#e8c040', grain=0.03), group='head')
            elif hk == 'hood':
                m.box('hood', [8 - hs / 2 - 0.6, hy0 - 0.4, hz0 + 0.4], [8 + hs / 2 + 0.6, hy0 + hs + 0.8, hz0 + hs + 0.8], hm, group='head')
        if s.get('horns'):
            horns(m, s['horns'], hs / 2 - 0.4, hy0 + hs - 0.6, hz0 + hs * 0.35, M(s.get('hornc', '#e8dcc0')), s.get('hornsize', 1.0))
        if s.get('ears'):
            ears(m, s['ears'], hs / 2 - 0.4, hy0 + hs - 0.5, hz0 + hs * 0.4, headm, size=s.get('earsize', 1.0))
    # arms
    al = s.get('al', bh + 1.5); aw = s.get('aw', 2.4)
    for g, x, ph in (('armL', 8 - bw / 2 - aw, -1), ('armR', 8 + bw / 2, 1)):
        m.box(g, [x, y1 - al, 8 - aw / 2 + hz_shift * 0.5], [x + aw, y1, 8 + aw / 2 + hz_shift * 0.5], armm, group=g, uvkey='arm')
        m.leg(g, [x + aw / 2, y1 - 0.5, 8 + hz_shift * 0.5], ph)
    if s.get('noarms'):
        m.boxes = [b for b in m.boxes if b.group not in ('armL', 'armR')]
        for g in ('armL', 'armR'): m.legs.pop(g, None)
    # legs
    if legh > 0:
        for g, x, ph in (('legL', 8 - bw / 2 + 0.3, 1), ('legR', 8 + bw / 2 - lw - 0.3, -1)):
            m.box(g, [x, 0, 8 - lw / 2], [x + lw, legh + 0.5, 8 + lw / 2], legm, group=g, uvkey='leg')
            m.leg(g, [x + lw / 2, legh + 0.5, 8], ph)
    if s.get('cape'):
        m.box('cape', [8 - bw / 2 - 0.3, y0 - legh * 0.6, z1], [8 + bw / 2 + 0.3, y1, z1 + 0.8], M(s['cape']))
    if s.get('wings'):
        wings_spread(m, bw * 0.6, y1 - 3.0, z1 - 0.5, z1 + 1.5, s.get('span', 8.0), M(s.get('wingc', '#3a3030'), s.get('wpat')), up=s.get('wingup', 25.0))
        m.fold = True
        # spread wings sit behind the body: shift them back
        for b in m.boxes:
            if b.group in ('wingL', 'wingR'):
                b.lo[2] += 0; b.hi[2] += 0
        m.flap = True
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, y1=y1, z0=z0, z1=z1, bw=bw, hs=hs))
    m.swing = s.get('swing', 25)
    m.custom_walk = lambda mm: walk_legs(mm)
    def sit(mm):
        out = []
        d = legh * 0.75
        for b in mm.boxes:
            if b.group in ('legL', 'legR'):
                lo, hi = b.lo, b.hi
                out.append(b.copy(lo=np.array([lo[0], 0, lo[2] - (hi[1] - lo[1]) * 0.7]), hi=np.array([hi[0], hi[0] - lo[0], hi[2]]), rot=None, uvkey=b.uvkey + '_f'))
            else:
                out.append(drop(b, d))
        return out
    m.custom_sit = sit
    return m

# ------------------------------------------------------------------ FLOATER (ghosts, slimes, jellyfish, spirits)
def floater(mid, s):
    m = Model(mid, den=s.get('den', 2))
    w, h = s.get('w', 8.0), s.get('h', 10.0)
    hover = s.get('hover', 3.0)
    mat = M(s['c1'], s.get('pat'), s.get('pc'), grain=0.06)
    if s.get('alpha'): mat.alpha = s['alpha']
    y0 = hover
    kind = s.get('kind', 'ghost')
    if kind == 'ghost':
        m.box('body', [8 - w / 2, y0 + 2, 8 - w / 2], [8 + w / 2, y0 + h, 8 + w / 2], mat)
        for i, (dx, dz) in enumerate(((-w / 4, -w / 4), (w / 4, -w / 4), (-w / 4, w / 4), (w / 4, w / 4))):
            m.box(f'wisp{i}', [8 + dx - w / 4 + 0.3, y0 - 0.5 + (i % 2), 8 + dz - w / 4 + 0.3], [8 + dx + w / 4 - 0.3, y0 + 2.2, 8 + dz + w / 4 - 0.3], mat, uvkey='wisp')
        m.mbox('arm', [8 - w / 2 - 1.8, y0 + h * 0.45, 8 - 2.5], [8 - w / 2 + 0.2, y0 + h * 0.45 + 1.8, 8 + 0.5], mat, rot=('x', -22.5, [8 - w / 2, y0 + h * 0.5, 8]))
        for sx in (-1, 1):
            m.decal([8 + sx * w * 0.2, y0 + h * 0.7, 8 - w / 2], [max(1.1, w * 0.13), max(1.3, h * 0.12), 0.6], s.get('eye', '#101018'), groups=['body'], hl=None)
        m.decal([8, y0 + h * 0.45, 8 - w / 2], [max(1.3, w * 0.15), max(0.9, h * 0.08), 0.6], s.get('mouthc', '#101018'), groups=['body'])
    elif kind == 'slime':
        m.box('body', [8 - w / 2, 0, 8 - w / 2], [8 + w / 2, h, 8 + w / 2], mat)
        m.box('core', [8 - w * 0.25, h * 0.25, 8 - w * 0.25], [8 + w * 0.25, h * 0.7, 8 + w * 0.25], M(s.get('c2', s['c1']), 'glow', s.get('pc')))
        for sx in (-1, 1):
            m.decal([8 + sx * w * 0.22, h * 0.68, 8 - w / 2], [w * 0.09, h * 0.1, 0.4], s.get('eye', '#102010'), groups=['body'], hl=None)
        hover = 0
    elif kind == 'jelly':
        m.box('bell', [8 - w / 2, y0 + h * 0.5, 8 - w / 2], [8 + w / 2, y0 + h, 8 + w / 2], mat)
        m.box('bell2', [8 - w * 0.35, y0 + h, 8 - w * 0.35], [8 + w * 0.35, y0 + h + 1.5, 8 + w * 0.35], mat)
        tm = M(s.get('c2', s['c1']), grain=0.05)
        for i in range(6):
            a = i * math.pi / 3
            x, z = 8 + math.cos(a) * w * 0.3, 8 + math.sin(a) * w * 0.3
            m.box(f'tent{i}', [x - 0.4, y0 - 1.0 + (i % 2), z - 0.4], [x + 0.4, y0 + h * 0.5, z + 0.4], tm, uvkey='tent', group='sway')
    elif kind == 'spire':   # siren spire / idol: stacked crystal
        m.box('base', [8 - w / 2, y0, 8 - w / 2], [8 + w / 2, y0 + h * 0.4, 8 + w / 2], mat)
        m.box('mid', [8 - w * 0.35, y0 + h * 0.4, 8 - w * 0.35], [8 + w * 0.35, y0 + h * 0.8, 8 + w * 0.35], M(s.get('c2', s['c1']), s.get('pat'), s.get('pc')))
        m.box('top', [8 - w * 0.2, y0 + h * 0.8, 8 - w * 0.2], [8 + w * 0.2, y0 + h * 1.15, 8 + w * 0.2], M(s.get('c3', s['c1']), 'glow', s.get('pc')))
        for sx in (-1, 1):
            m.decal([8 + sx * w * 0.18, y0 + h * 0.6, 8 - w * 0.35], [0.6, 0.6, 0.4], s.get('eye', '#f0f0ff'), groups=['mid'], hl=None)
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, w=w, h=h))
    def walk(mm):
        out = []
        for b in mm.boxes:
            if b.group in ('wingL', 'wingR') and getattr(mm, 'flap', False):
                for ang, fr, dy in ((20.0, (0,), 0), (0.0, (1, 3), 0.6), (-15.0, (2,), 1.0)):
                    c = drop(b.copy(frames=fr), -dy); ax, a0, org = c.rot
                    sgn = 1 if b.group == 'wingL' else -1
                    c.rot = ('z', float(np.clip(a0 - sgn * ang, -45, 45)), org); out.append(c)
                continue
            if kind == 'slime':
                out.append(b.copy(frames=(0, 2)))
                sq = b.copy(frames=(1, 3)); c = (b.lo + b.hi) / 2
                sq.lo = np.array([c[0] - (b.hi[0] - b.lo[0]) * 0.55, b.lo[1] * 0.8, c[2] - (b.hi[2] - b.lo[2]) * 0.55]); sq.hi = np.array([c[0] + (b.hi[0] - b.lo[0]) * 0.55, b.hi[1] * 0.8, c[2] + (b.hi[2] - b.lo[2]) * 0.55])
                out.append(sq)
            else:
                for fr, dy in (((0,), 0.0), ((1, 3), 0.6), ((2,), 1.2)):
                    out.append(drop(b.copy(frames=fr), -dy))
        return out
    m.custom_walk = walk
    m.custom_sit = lambda mm: [drop(b, hover * 0.8) for b in mm.boxes]
    return m

# ------------------------------------------------------------------ TURTLE / TORTOISE / ARMADILLO-BALL
def turtle(mid, s):
    m = Model(mid, den=2)
    L, W, H = s.get('L', 12.0), s.get('W', 10.0), s.get('H', 5.0)
    legh = s.get('legh', 2.0)
    shell = M(s['c1'], s.get('pat', 'shell'), s.get('pc'), grain=0.06)
    skin = M(s.get('c2', '#7a8a50'), 'scales', None)
    y0 = legh
    m.box('shell', [8 - W / 2, y0, 8 - L / 2], [8 + W / 2, y0 + H, 8 + L / 2], shell)
    m.box('dome', [8 - W * 0.35, y0 + H, 8 - L * 0.35], [8 + W * 0.35, y0 + H + H * 0.4, 8 + L * 0.35], shell)
    m.box('plastron', [8 - W / 2 + 0.3, y0 - 0.4, 8 - L / 2 + 0.3], [8 + W / 2 - 0.3, y0 + 0.2, 8 + L / 2 - 0.3], M(s.get('c3', '#c8b880')))
    hs = s.get('hs', 3.5)
    m.box('head', [8 - hs / 2, y0 + 0.5, 8 - L / 2 - hs], [8 + hs / 2, y0 + 0.5 + hs * 0.8, 8 - L / 2 + 0.6], skin, group='head')
    eyes(m, hs / 2, y0 + 0.5 + hs * 0.55, 8 - L / 2 - hs * 0.6, 0.45)
    lm = skin
    lx = W / 2 - 1.5
    add_legs(m, [('legFL', 8 - lx - 1.0, 8 - L / 2 + 1.0, 2.2, 2.2, legh + 0.6, 1), ('legFR', 8 + lx - 1.2, 8 - L / 2 + 1.0, 2.2, 2.2, legh + 0.6, -1),
                 ('legBL', 8 - lx - 1.0, 8 + L / 2 - 3.2, 2.2, 2.2, legh + 0.6, -1), ('legBR', 8 + lx - 1.2, 8 + L / 2 - 3.2, 2.2, 2.2, legh + 0.6, 1)], lm)
    m.box('tail', [7.4, y0 + 0.2, 8 + L / 2 - 0.5], [8.6, y0 + 1.2, 8 + L / 2 + 1.8], skin)
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, H=H, W=W, L=L))
    m.swing = 22
    m.custom_walk = walk_legs
    m.sit_drop = legh
    def sit(mm):
        return [drop(b, legh) for b in mm.boxes if b.group not in mm.legs and b.group != 'head'] + [drop(b, legh).moved([0, 0, 1.5]) for b in mm.boxes if b.group == 'head']
    m.custom_sit = sit
    return m

# ------------------------------------------------------------------ ARTHROPOD (crab, mantis shrimp, mantis)
def crab(mid, s):
    m = Model(mid, den=2)
    W, L, H = s.get('W', 10.0), s.get('L', 7.0), s.get('H', 3.5)
    legh = s.get('legh', 3.0)
    shell = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('c2'), grain=0.07)
    legm = M(s.get('legc', s['c1']))
    y0 = legh
    m.box('shell', [8 - W / 2, y0, 8 - L / 2], [8 + W / 2, y0 + H, 8 + L / 2], shell)
    for sx in (-1, 1):
        m.box(f'stalk{sx}', [8 + sx * 1.5 - 0.35, y0 + H - 0.2, 8 - L / 2 + 0.6], [8 + sx * 1.5 + 0.35, y0 + H + 1.6, 8 - L / 2 + 1.3], legm, group='head', uvkey='stalk')
        m.decal([8 + sx * 1.5, y0 + H + 1.6, 8 - L / 2 + 0.95], 0.55, EYE, groups=[f'stalk{sx}'])
    cm = M(s.get('clawc', s['c1']))
    cs = s.get('claw', 3.0)
    m.mbox('arm', [8 - W / 2 - 1.5, y0 + 0.5, 8 - L / 2 - 1.0], [8 - W / 2 + 0.5, y0 + 1.5, 8 - L / 2 + 1.5], legm)
    m.mbox('claw', [8 - W / 2 - cs - 0.5, y0, 8 - L / 2 - cs - 0.5], [8 - W / 2 + 0.5, y0 + cs * 0.75, 8 - L / 2 + 0.2], cm, group='clawg')
    legs = []
    for i in range(3):
        z = 8 - L / 2 + 1.5 + i * (L - 3) / 2
        for sx, nm in ((-1, 'L'), (1, 'R')):
            g = f'leg{i}{nm}'
            x0 = 8 + sx * W / 2 - (2.5 if sx > 0 else 0) + (0 if sx > 0 else -2.5)
            x0 = 8 + W / 2 - 0.5 if sx > 0 else 8 - W / 2 - 2.0
            m.box(g, [x0, 0, z], [x0 + 2.5, legh + 0.6, z + 0.9], legm, group=g, uvkey='cleg',
                  rot=('z', float(-sx * 30), [x0 + (0 if sx > 0 else 2.5), legh + 0.6, z]))
            m.leg(g, [x0 + 1.25, legh + 0.6, z + 0.45], 1 if (i % 2 == 0) == (sx > 0) else -1)
    if s.get('extra'): s['extra'](m, s, dict(y0=y0, H=H, W=W, L=L))
    m.swing = 25
    def walk(mm):
        out = []
        for b in mm.boxes:
            if b.group in mm.legs:
                piv, ph = mm.legs[b.group]
                for dz, fr in ((0.8 * ph, (0,)), (0, (1, 3)), (-0.8 * ph, (2,))):
                    out.append(b.copy(frames=fr).moved([0, 0, dz]))
            else:
                out.append(b.copy())
        return out
    m.custom_walk = walk
    m.custom_sit = lambda mm: [drop(b, legh * 0.7) if b.group not in mm.legs else b.copy() for b in mm.boxes]
    return m
