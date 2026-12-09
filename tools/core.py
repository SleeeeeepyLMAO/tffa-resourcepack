"""TFFA model core: cuboid animal models -> Minecraft item models + baked textures.

Units: model units (16 = 1 block). Animals stand on y=0, centred on x=8, z=8,
head toward -z (north). Textures are painted procedurally in 3D (noise, patterns,
decals) and baked into a box-UV atlas, so patterns stay continuous across faces.

Poses: stand / walk / sit. Walk legs exist in 3 swing copies; each copy uses an
animated texture that is only visible in its frames (4-frame cycle), so the walk
plays entirely on the client: no server cost.
"""
import json, math, os, hashlib
import numpy as np
from PIL import Image

FRAMES = 4          # walk cycle frames
FRAMETIME = 3       # ticks per frame -> 12 tick stride

# ------------------------------------------------------------------ noise
def _hash3(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1274126177 + seed * 1013904223) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0

def vnoise(p, scale, seed=0):
    """3D value noise in [0,1]; p: (N,3) array."""
    q = p / scale
    i = np.floor(q).astype(np.int64); f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out

def fbm(p, scale, seed=0, octaves=3):
    v = 0; a = 1; tot = 0
    for o in range(octaves):
        v = v + a * vnoise(p, scale / (2 ** o), seed + o * 17); tot += a; a *= 0.5
    return v / tot

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)

def mix(a, b, t):
    t = np.asarray(t, float)[..., None] if np.ndim(t) else t
    return a * (1 - t) + b * t

# ------------------------------------------------------------------ materials
class Mat:
    """A procedural surface. color(p, n, face, box) -> (N,3) rgb 0..255"""
    def __init__(self, base, dark=None, light=None, grain=0.10, grain_scale=0.7, patch=0.12,
                 patch_scale=5.0, streak=0.0, belly=None, fn=None, seed=1, shade=0.12):
        self.base = hexc(base); self.dark = hexc(dark) if dark else self.base * 0.72
        self.light = hexc(light) if light else np.minimum(self.base * 1.18 + 12, 255)
        self.grain, self.grain_scale, self.patch, self.patch_scale = grain, grain_scale, patch, patch_scale
        self.streak, self.belly, self.fn, self.seed, self.shade = streak, (hexc(belly) if belly else None), fn, seed, shade

    def color(self, p, n, face, box):
        N = len(p)
        big = fbm(p, self.patch_scale, self.seed, 2)                       # soft colour patches
        c = mix(self.dark, self.light, np.clip(0.5 + (big - 0.5) * 2.2, 0, 1))
        c = mix(self.base, c, self.patch * 4) if self.patch < 0.25 else c
        g = vnoise(p * np.array([1, 0.35 if self.streak else 1, 1]), self.grain_scale, self.seed + 5)
        c = c * (1 - self.grain + 2 * self.grain * g)[:, None]                # fur / grain
        if self.streak:
            s = vnoise(p * np.array([3.0, 0.25, 3.0]), 1.0, self.seed + 9)
            c = c * (1 - self.streak + 2 * self.streak * s)[:, None]
        if self.belly is not None:
            y0, y1 = box.lo[1], box.hi[1]
            t = np.clip(1 - (p[:, 1] - y0) / max(0.01, (y1 - y0) * 0.45), 0, 1)
            if face == 'down': t = np.ones(N)
            c = mix(c, self.belly, t * 0.85)
        # baked soft shading: darker toward the underside of each part
        y0, y1 = box.lo[1], box.hi[1]
        h = np.clip((p[:, 1] - y0) / max(0.01, y1 - y0), 0, 1)
        c = c * (1 - self.shade + self.shade * h)[:, None]
        if self.fn is not None:
            c = self.fn(p, n, face, box, c)
        return np.clip(c, 0, 255)

# ------------------------------------------------------------------ geometry
class Box:
    def __init__(self, name, lo, hi, mat, group='body', rot=None, uvkey=None, frames=None, shade=True):
        self.name, self.lo, self.hi, self.mat = name, np.array(lo, float), np.array(hi, float), mat
        self.group, self.rot, self.frames, self.shade = group, rot, frames, shade
        self.uvkey = uvkey or name
    def copy(self, **kw):
        import copy as _c
        b = _c.copy(self)
        b.lo = self.lo.copy(); b.hi = self.hi.copy()
        for k, v in kw.items(): setattr(b, k, v)
        return b
    def moved(self, d):
        return self.copy(lo=self.lo + np.array(d, float), hi=self.hi + np.array(d, float))
    @property
    def size(self): return self.hi - self.lo

class Decal:
    """3D sphere/ellipsoid painted onto parts: eyes, noses, spots."""
    def __init__(self, center, radius, color, groups=None, ring=None, ring_color=None, hl=None):
        self.c = np.array(center, float); self.r = np.array(radius if np.ndim(radius) else [radius] * 3, float)
        self.color = hexc(color); self.groups = groups
        self.ring = ring; self.ring_color = hexc(ring_color) if ring_color else None
        self.hl = hl   # highlight offset (eyes)

# ------------------------------------------------------------------ model
class Model:
    def __init__(self, mid, den=2):
        self.id, self.den = mid, den
        self.boxes, self.decals = [], []
        self.legs = {}           # group -> (pivot, phase sign)
        self.kind = 'quad'       # quad | hop | bird | snail | static
        self.sit_drop = 0
        self.hop_height = 2.5
        self.swing = 28

    def box(self, name, lo, hi, mat, group='body', rot=None, uvkey=None):
        b = Box(name, lo, hi, mat, group, rot, uvkey); self.boxes.append(b); return b

    def mbox(self, name, lo, hi, mat, group='body', rot=None):
        """box + its mirror across x=8 (group/name get L/R)."""
        a = self.box(name + 'L', lo, hi, mat, group + ('L' if group.startswith('leg') or group.startswith('wing') else ''), rot, uvkey=name)
        mlo = [16 - hi[0], lo[1], lo[2]]; mhi = [16 - lo[0], hi[1], hi[2]]
        mrot = None
        if rot:
            ax, ang, org = rot
            mrot = (ax, -ang if ax in ('y', 'z') else ang, [16 - org[0], org[1], org[2]])
        b = self.box(name + 'R', mlo, mhi, mat, group + ('R' if group.startswith('leg') or group.startswith('wing') else ''), mrot, uvkey=name)
        return a, b

    def decal(self, *a, **k): self.decals.append(Decal(*a, **k))

    def leg(self, group, pivot, phase):
        self.legs[group] = (np.array(pivot, float), phase)

    # ---- poses ------------------------------------------------------
    def pose_boxes(self, pose):
        if pose == 'stand':
            out = [b.copy() for b in self.boxes]
            return fold_wings(out) if getattr(self, 'fold', False) else out
        if pose == 'sit':
            out = self.sit_boxes()
            return fold_wings(out) if getattr(self, 'fold', False) else out
        if pose == 'walk': return self.walk_boxes()
        raise ValueError(pose)

    def sit_boxes(self):
        if hasattr(self, 'custom_sit'): return self.custom_sit(self)
        out = []
        d = self.sit_drop
        for b in self.boxes:
            if b.group in self.legs:
                if b.name != b.group:      # hooves etc. fold with the leg
                    continue
                lo, hi = b.lo.copy(), b.hi.copy()
                # folded leg: a short pad lying under the body, pointing forward
                h = min(2.0, hi[1] - lo[1])
                length = min(hi[1] - lo[1], 6.0) * 0.6
                lo2 = [lo[0], 0, lo[2] - length * 0.6]; hi2 = [hi[0], h, hi[2] + length * 0.2]
                out.append(b.copy(lo=np.array(lo2), hi=np.array(hi2), rot=None, uvkey=b.uvkey + '_f'))
            else:
                out.append(b.moved([0, -d, 0]))
        return out

    def walk_boxes(self):
        if hasattr(self, 'custom_walk'): return self.custom_walk(self)
        out = []
        sw = self.swing
        for b in self.boxes:
            if b.group in self.legs:
                piv, ph = self.legs[b.group]
                for ang, fr in ((sw * ph, (0,)), (0, (1, 3)), (-sw * ph, (2,))):
                    c = b.copy(frames=fr)
                    if ang: c.rot = ('x', float(ang), list(piv))
                    out.append(c)
            else:
                out.append(b.copy())
        return out

def fold_wings(boxes):
    """spread wings (groups wingL/wingR) -> slim panels folded along the body sides."""
    out = []
    for b in boxes:
        if b.group in ('wingL', 'wingR') and b.rot:
            px, py, pz = b.rot[2]
            z0, z1 = float(b.lo[2]), float(b.hi[2])
            h = min(5.0, max(2.5, (z1 - z0) * 0.55))
            if b.group == 'wingL':
                lo = [px - 1.0, py - h + 1.0, z0]; hi = [px + 0.05, py + 1.0, z1 + 1.5]
            else:
                lo = [px - 0.05, py - h + 1.0, z0]; hi = [px + 1.0, py + 1.0, z1 + 1.5]
            out.append(b.copy(lo=np.array(lo), hi=np.array(hi), rot=None, uvkey=b.uvkey + '_fold'))
        else:
            out.append(b)
    return out

# ------------------------------------------------------------------ texture baking
FACES = ('up', 'down', 'west', 'north', 'east', 'south')

def face_layout(sz, den):
    """box-UV layout in px: returns {face: (u, v, w, h)} and region (W, H)."""
    w, h, d = [int(round(s * den)) for s in sz]
    w, h, d = max(w, 1), max(h, 1), max(d, 1)
    L = {'up': (d, 0, w, d), 'down': (d + w, 0, w, d),
         'west': (0, d, d, h), 'north': (d, d, w, h), 'east': (d + w, d, d, h), 'south': (2 * d + w, d, w, h)}
    return L, (2 * d + 2 * w, d + h)

def face_points(box, face, u, v, w, h, den):
    lo, hi = box.lo, box.hi
    ii, jj = np.meshgrid(np.arange(w), np.arange(h))
    a = (ii.ravel() + 0.5) / w; b = (jj.ravel() + 0.5) / h
    x1, y1, z1 = lo; x2, y2, z2 = hi
    if face == 'north': P = np.stack([x2 - a * (x2 - x1), y2 - b * (y2 - y1), np.full_like(a, z1)], 1); n = (0, 0, -1)
    elif face == 'south': P = np.stack([x1 + a * (x2 - x1), y2 - b * (y2 - y1), np.full_like(a, z2)], 1); n = (0, 0, 1)
    elif face == 'east': P = np.stack([np.full_like(a, x2), y2 - b * (y2 - y1), z2 - a * (z2 - z1)], 1); n = (1, 0, 0)
    elif face == 'west': P = np.stack([np.full_like(a, x1), y2 - b * (y2 - y1), z1 + a * (z2 - z1)], 1); n = (-1, 0, 0)
    elif face == 'up': P = np.stack([x1 + a * (x2 - x1), np.full_like(a, y2), z1 + b * (z2 - z1)], 1); n = (0, 1, 0)
    else: P = np.stack([x1 + a * (x2 - x1), np.full_like(a, y1), z2 - b * (z2 - z1)], 1); n = (0, -1, 0)
    return P, np.array(n, float), ii.ravel(), jj.ravel()

def apply_decals(model, box, P, c):
    for d in model.decals:
        if d.groups and box.group not in d.groups and box.name not in d.groups: continue
        q = (P - d.c) / d.r
        r = np.sqrt((q ** 2).sum(1))
        if d.ring is not None and d.ring_color is not None:
            m2 = r < 1.0 + d.ring
            c[m2] = d.ring_color
        m = r < 1.0
        c[m] = d.color
        if d.hl is not None:
            hq = (P - (d.c + np.array(d.hl))) / (d.r * 0.38)
            c[np.sqrt((hq ** 2).sum(1)) < 1.0] = np.array([250, 250, 250])
    return c

class Packer:
    def __init__(self, size): self.size = size; self.x = self.y = self.rowh = 0
    def add(self, w, h):
        if self.x + w > self.size:
            self.x = 0; self.y += self.rowh; self.rowh = 0
        if self.y + h > self.size or w > self.size: return None
        pos = (self.x, self.y); self.x += w; self.rowh = max(self.rowh, h); return pos

def ukey(b, den):
    return (b.uvkey, tuple(int(round(v * den)) for v in b.size))

def bake(model, all_boxes):
    """Allocate UV regions for every distinct (uvkey, size), paint the atlas."""
    keys = {}
    for b in all_boxes:
        keys.setdefault(ukey(b, model.den), b)
    items = []
    for k, b in keys.items():
        L, (W, H) = face_layout(b.size, model.den)
        items.append((H, W, k, b, L))
    items.sort(key=lambda t: (-t[0], -t[1]))
    for size in (32, 64, 128, 256):
        pk = Packer(size); pos = {}
        ok = True
        for H, W, k, b, L in items:
            p = pk.add(W, H)
            if p is None: ok = False; break
            pos[k] = p
        if ok: break
    else:
        raise RuntimeError(f"{model.id}: atlas too big")
    img = np.zeros((size, size, 4), np.uint8)
    for H, W, k, b, L in items:
        ox, oy = pos[k]
        for face, (u, v, w, h) in L.items():
            P, n, ii, jj = face_points(b, face, u, v, w, h, model.den)
            c = b.mat.color(P, n, face, b)
            c = apply_decals(model, b, P, c)
            img[oy + v + jj, ox + u + ii, :3] = c.astype(np.uint8)
            img[oy + v + jj, ox + u + ii, 3] = getattr(b.mat, 'alpha', None) or 255
    return img, size, pos

# ------------------------------------------------------------------ export
def element(b, layout_pos, size, den, texkey):
    L, _ = face_layout(b.size, den)
    ox, oy = layout_pos
    k = 16.0 / size
    faces = {}
    for face, (u, v, w, h) in L.items():
        faces[face] = {"uv": [round((ox + u) * k, 4), round((oy + v) * k, 4), round((ox + u + w) * k, 4), round((oy + v + h) * k, 4)],
                       "texture": "#" + texkey}
    e = {"name": b.name, "from": [round(float(x), 4) for x in b.lo], "to": [round(float(x), 4) for x in b.hi], "faces": faces}
    if b.rot:
        ax, ang, org = b.rot
        e["rotation"] = {"angle": round(float(ang), 3), "axis": ax, "origin": [round(float(x), 4) for x in org]}
    if not b.shade: e["shade"] = False
    return e

def bounds(boxes):
    lo = np.min([b.lo for b in boxes], 0); hi = np.max([b.hi for b in boxes], 0); return lo, hi

def gui_display(boxes):
    lo, hi = bounds(boxes)
    ext = float(max(hi - lo)); c = (lo + hi) / 2
    s = min(1.6, 13.0 / ext)
    # translation in item units after scale: move model centre to the slot centre
    t = [round(float((8 - c[0]) * s), 3), round(float((8 - c[1]) * s), 3), 0]
    return {"gui": {"rotation": [25, 145, 0], "translation": t, "scale": [round(s, 3)] * 3},
            "ground": {"translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
            "fixed": {"rotation": [0, 180, 0], "scale": [0.8, 0.8, 0.8]},
            "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [0, 2, 0], "scale": [0.45, 0.45, 0.45]},
            "firstperson_righthand": {"rotation": [0, 90, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
            "head": {"translation": [0, 8, 0]}}

def anim_texture(atlas, frameset):
    size = atlas.shape[0]
    frames = []
    blank = np.zeros_like(atlas)
    for f in range(FRAMES):
        frames.append(atlas if f in frameset else blank)
    return np.concatenate(frames, 0)

def export_model(model, outroot, poses=None):
    """Writes textures + 3 models + 3 item definitions. Returns info dict.
    Static atlas: every part. Walk atlas: only the parts that animate (legs,
    or the whole body for hoppers/birds), copied into one animated texture per
    frame set, so big animals keep small animated textures."""
    poses = poses or {p: model.pose_boxes(p) for p in ('stand', 'walk', 'sit')}
    allb = [b for bs in poses.values() for b in bs]
    atlas, size, pos = bake(model, allb)
    animb = [b for b in poses['walk'] if b.frames]
    tdir = os.path.join(outroot, 'assets/tffa/textures/item/animals'); os.makedirs(tdir, exist_ok=True)
    mdir = os.path.join(outroot, 'assets/tffa/models/item/animals'); os.makedirs(mdir, exist_ok=True)
    idir = os.path.join(outroot, 'assets/tffa/items'); os.makedirs(idir, exist_ok=True)
    Image.fromarray(atlas, 'RGBA').save(os.path.join(tdir, f'{model.id}.png'), optimize=True)
    fkey = {}
    if animb:
        aatlas, asize, apos = bake(model, animb)
        fsets = sorted({tuple(b.frames) for b in animb})
        for i, fs in enumerate(fsets):
            name = f'{model.id}_f' + ''.join(str(x) for x in fs)
            Image.fromarray(anim_texture(aatlas, fs), 'RGBA').save(os.path.join(tdir, name + '.png'), optimize=True)
            json.dump({"animation": {"frametime": FRAMETIME, "interpolate": False}}, open(os.path.join(tdir, name + '.png.mcmeta'), 'w'))
            fkey[fs] = (f'f{i}', f'tffa:item/animals/{name}')
    disp = gui_display(poses['stand'])
    for pose, bs in poses.items():
        tex = {"0": f"tffa:item/animals/{model.id}", "particle": f"tffa:item/animals/{model.id}"}
        els = []
        for b in bs:
            if b.frames:
                key, path = fkey[tuple(b.frames)]; tex[key] = path
                e = element(b, apos[ukey(b, model.den)], asize, model.den, key)
            else:
                e = element(b, pos[ukey(b, model.den)], size, model.den, "0")
            els.append(e)
        m = {"textures": tex, "elements": els, "display": disp}
        json.dump(m, open(os.path.join(mdir, f'{model.id}_{pose}.json'), 'w'), separators=(',', ':'))
        json.dump({"model": {"type": "minecraft:model", "model": f"tffa:item/animals/{model.id}_{pose}"}},
                  open(os.path.join(idir, f'{model.id}_{pose}.json'), 'w'))
    lo, hi = bounds(poses['stand'])
    return {"id": model.id, "atlas": size, "boxes": {p: len(b) for p, b in poses.items()},
            "height": float(hi[1] - lo[1]) / 16, "length": float(hi[2] - lo[2]) / 16,
            "pos": pos, "poses": poses, "atlas_img": atlas}
