"""Forest biome animals: Snail, Frog, Bunny, Owl, Kookaburra, Badger, Cow, Pony."""
import numpy as np
from core import Model, Mat, Box, hexc, fbm, vnoise, mix

# ------------------------------------------------------------------ helpers
def holstein(p, n, face, box, c):
    s = fbm(p * np.array([1, 1.3, 1]), 7.0, 41, 3)
    black = s > 0.56
    out = c.copy()
    out[black] = out[black] * 0.13 + np.array([14, 12, 12])
    return out

def white_low(y_lim, col='#efeae2'):
    w = hexc(col)
    def f(p, n, face, box, c):
        t = np.clip((y_lim - p[:, 1]) / 1.5, 0, 1)
        return mix(c, w, t * 0.95)
    return f

def chain(*fs):
    def f(p, n, face, box, c):
        for g in fs:
            c = g(p, n, face, box, c)
        return c
    return f

def barring(scale=1.6, amount=0.35, axis=1, seed=3):
    def f(p, n, face, box, c):
        b = 0.5 + 0.5 * np.sin(p[:, axis] * (6.283 / scale) + 2.0 * vnoise(p, 2.5, seed))
        return c * (1 - amount * (b > 0.72))[:, None]
    return f

def specks(col, density=0.12, scale=0.55, seed=7):
    cc = hexc(col)
    def f(p, n, face, box, c):
        m = vnoise(p, scale, seed) > (1 - density)
        c = c.copy(); c[m] = cc
        return c
    return f

def legs_quad(m, xs, zs, top, w, mat, hoof=None, hoofh=1.0, groups=('legFL', 'legFR', 'legBL', 'legBR'), d=None):
    """4 legs; xs = (left x, right x) lower corner, zs = (front z, back z)."""
    d = d or w
    phase = {'legFL': 1, 'legBR': 1, 'legFR': -1, 'legBL': -1}
    names = {}
    for g, x, z in ((groups[0], xs[0], zs[0]), (groups[1], xs[1], zs[0]), (groups[2], xs[0], zs[1]), (groups[3], xs[1], zs[1])):
        m.box(g, [x, 0, z], [x + w, top, z + d], mat, group=g, uvkey='leg')
        if hoof:
            m.box(g + 'h', [x - 0.01, 0, z - 0.01], [x + w + 0.01, hoofh, z + d + 0.01], hoof, group=g, uvkey='hoof')
        m.leg(g, [x + w / 2, top, z + d / 2], phase[g])

EYE = '#141012'

# ------------------------------------------------------------------ snail
def snail():
    m = Model('snail', den=2); m.kind = 'snail'
    skin = Mat('#b9a58c', '#8f7c66', '#d6c6ad', grain=0.10, grain_scale=0.45, seed=3, belly='#cdbca3')
    def spiral(p, n, f, b, c):
        y, z = p[:, 1] - 5.0, p[:, 2] - 9.25
        r = np.sqrt(y ** 2 + z ** 2); th = np.arctan2(y, z)
        groove = np.sin(r * 3.1 - th * 1.0)
        k = np.where(groove > 0.55, 0.55, np.where(groove > 0.2, 0.85, 1.08))
        if f in ('up', 'down', 'north', 'south'):
            k = np.where(np.sin(p[:, 0] * 2.2) > 0.7, 0.7, 1.0)
        return c * k[:, None]
    shell = Mat('#93612f', '#5a3417', '#c9965a', grain=0.07, seed=4, fn=spiral)
    m.box('foot', [6.5, 0, 3.5], [9.5, 1.5, 13.5], skin)
    m.box('neck', [6.75, 0, 2.0], [9.25, 3.5, 4.5], skin, group='head')
    m.box('stalkL', [6.9, 3.5, 2.6], [7.4, 6.0, 3.1], skin, group='head', rot=('x', -22.5, [7.15, 3.5, 2.85]), uvkey='stalk')
    m.box('stalkR', [8.6, 3.5, 2.6], [9.1, 6.0, 3.1], skin, group='head', rot=('x', -22.5, [8.85, 3.5, 2.85]), uvkey='stalk')
    m.box('shell', [5.5, 1.5, 6.0], [10.5, 8.5, 12.5], shell)
    m.box('shellcore', [5.0, 3.0, 7.5], [11.0, 7.0, 11.0], Mat('#6e431f', '#4a2a12', '#9a6a38', grain=0.07, seed=8))
    m.decal([7.15, 6.0, 2.85], 0.42, EYE, groups=['stalkL', 'stalkR'])
    m.decal([8.85, 6.0, 2.85], 0.42, EYE, groups=['stalkL', 'stalkR'])
    def walk(mm):
        out = []
        for b in mm.boxes:
            if b.name in ('foot', 'neck', 'stalkL', 'stalkR'):
                out.append(b.copy(frames=(0, 1)))
                st = b.copy(frames=(2, 3))
                if b.name == 'foot': st.lo = st.lo + np.array([0.25, 0, -1.0]); st.hi = st.hi - np.array([0.25, 0.25, 0])
                else: st = st.moved([0, 0, -1.0])
                out.append(st)
            else:
                out.append(b.copy())
        return out
    def sit(mm):   # pulled into the shell
        out = []
        for b in mm.boxes:
            if b.name == 'foot': out.append(b.copy(lo=np.array([6.75, 0, 6.5]), hi=np.array([9.25, 1.5, 12.0]), uvkey='foot_s'))
            elif b.group == 'head': continue
            else: out.append(b.copy())
        return out
    m.custom_walk = walk; m.custom_sit = sit
    return m

# ------------------------------------------------------------------ frog
def frog():
    m = Model('frog', den=2); m.kind = 'hop'
    skin = Mat('#5f8f3a', '#3c6324', '#86b34e', grain=0.08, grain_scale=0.5, seed=11, belly='#d8cf8a',
               fn=specks('#2e4a1a', 0.10, 0.9, 12))
    m.box('body', [4.5, 1.0, 5.0], [11.5, 5.0, 12.0], skin)
    m.box('head', [4.0, 1.5, 1.5], [12.0, 5.5, 5.5], skin, group='head')
    for side, x in (('L', 4.3), ('R', 9.7)):
        m.box('eye' + side, [x, 5.0, 2.5], [x + 2.0, 6.8, 4.5], skin, group='head', uvkey='eye')
    m.decal([5.3, 6.1, 2.6], [0.9, 0.7, 0.4], '#1a1410', groups=['eyeL', 'eyeR'], ring=0.35, ring_color='#c9a032', hl=[0.3, 0.3, -0.2])
    m.decal([10.7, 6.1, 2.6], [0.9, 0.7, 0.4], '#1a1410', groups=['eyeL', 'eyeR'], ring=0.35, ring_color='#c9a032', hl=[-0.3, 0.3, -0.2])
    m.decal([8, 3.0, 1.5], [3.6, 0.25, 0.3], '#2b3a1a', groups=['head'])   # mouth line
    m.mbox('thigh', [3.0, 0.0, 8.5], [5.0, 3.5, 12.5], skin, group='legB')
    m.mbox('foot', [2.5, 0.0, 5.5], [4.5, 0.8, 9.0], skin, group='legB')
    m.mbox('arm', [5.0, 0.0, 4.0], [6.2, 2.0, 5.2], skin, group='legF')
    m.hop_height = 3.0
    m.custom_walk = hop_walk; m.custom_sit = lambda mm: [b.copy() for b in mm.boxes]
    return m

def hop_walk(mm):
    """frames 0,1: crouch; 2: airborne (body up, back legs stretched); 3: landing."""
    out = []
    H = mm.hop_height
    for b in mm.boxes:
        out.append(b.copy(frames=(0, 1)))
        if b.group.startswith('legB'):
            ext = b.copy(frames=(2,), rot=('x', -40.0, [float((b.lo[0] + b.hi[0]) / 2), float(b.hi[1]), float(b.lo[2])]))
            out.append(ext.moved([0, H * 0.7, 0.6]))
            out.append(b.copy(frames=(3,)).moved([0, H * 0.25, 0]))
        else:
            out.append(b.copy(frames=(2,)).moved([0, H, 0]))
            out.append(b.copy(frames=(3,)).moved([0, H * 0.35, 0]))
    return out

# ------------------------------------------------------------------ bunny
def bunny():
    m = Model('bunny', den=2); m.kind = 'hop'
    fur = Mat('#8a7158', '#5e4a39', '#b49a7c', grain=0.13, grain_scale=0.35, streak=0.06, seed=21, belly='#e9e0d2')
    m.box('body', [5.0, 2.0, 6.5], [11.0, 8.0, 13.5], fur)
    m.box('chest', [5.5, 2.5, 5.0], [10.5, 7.0, 7.0], fur)
    m.box('head', [5.5, 5.5, 1.5], [10.5, 10.0, 6.0], fur, group='head')
    m.box('nose', [6.75, 5.75, 0.75], [9.25, 7.75, 1.5], fur, group='head')
    m.mbox('ear', [6.0, 9.5, 3.75], [7.25, 15.0, 4.75], fur, group='head', rot=('z', 10.0, [6.6, 9.5, 4.25]))
    m.decal([6.6, 12.5, 3.75], [0.45, 2.4, 0.2], '#d9a39a', groups=['earL', 'earR'])
    m.decal([9.4, 12.5, 3.75], [0.45, 2.4, 0.2], '#d9a39a', groups=['earL', 'earR'])
    m.box('tail', [7.0, 5.0, 13.5], [9.0, 7.5, 15.0], Mat('#f4efe6', '#d9d2c6', '#ffffff', grain=0.1, seed=22))
    m.decal([5.5, 8.4, 2.9], 0.65, '#120c08', groups=['head'], hl=[-0.2, 0.25, -0.2])
    m.decal([10.5, 8.4, 2.9], 0.65, '#120c08', groups=['head'], hl=[0.2, 0.25, -0.2])
    m.decal([8, 7.2, 0.75], [0.6, 0.35, 0.2], '#b0706c', groups=['nose'])
    m.mbox('haunch', [4.3, 0.5, 9.0], [6.0, 4.5, 13.0], fur, group='legB')
    m.mbox('hfoot', [4.3, 0.0, 7.5], [6.0, 1.0, 12.5], fur, group='legB')
    m.mbox('arm', [6.0, 0.0, 5.0], [7.0, 3.0, 6.0], fur, group='legF')
    m.hop_height = 3.0
    m.custom_walk = hop_walk
    def sit(mm):
        return [b.copy() for b in mm.boxes if b.name not in ('armL', 'armR')] + \
               [b.copy(lo=b.lo + np.array([0, 0, -0.5]), hi=b.hi + np.array([0, -1.5, 0.5]), uvkey='arm_s') for b in mm.boxes if b.name in ('armL', 'armR')]
    m.custom_sit = sit
    return m

# ------------------------------------------------------------------ owl
def owl():
    m = Model('owl', den=2); m.kind = 'bird'
    feath = Mat('#7a5a3c', '#4f3824', '#a7845e', grain=0.12, grain_scale=0.4, seed=31,
                fn=chain(barring(1.4, 0.3, 1, 32), specks('#eadcc2', 0.07, 0.5, 33)))
    breast = Mat('#d8c3a0', '#b29a76', '#efe2c8', grain=0.10, seed=34, fn=barring(1.1, 0.35, 1, 35))
    disc = Mat('#e4d3b4', '#c4ae8a', '#f6ecd8', grain=0.07, seed=36)
    m.box('body', [4.5, 2.0, 5.5], [11.5, 11.0, 11.5], feath)
    m.box('breast', [5.0, 2.5, 4.9], [11.0, 10.0, 5.6], breast)
    m.box('head', [4.0, 10.5, 4.5], [12.0, 17.0, 11.0], feath, group='head')
    m.box('face', [4.5, 11.0, 4.0], [11.5, 16.5, 4.6], disc, group='head')
    m.mbox('tuft', [4.5, 16.5, 5.0], [5.8, 18.5, 6.5], feath, group='head', rot=('z', 22.5, [5.2, 16.5, 5.75]))
    m.box('beak', [7.4, 12.0, 3.2], [8.6, 13.8, 4.1], Mat('#3b3430', '#241f1c', '#5a514a', grain=0.05, seed=37), group='head')
    for x in (6.0, 10.0):
        m.decal([x, 14.0, 4.0], [1.25, 1.25, 0.5], '#0d0a08', groups=['face'], ring=0.55, ring_color='#f0b528', hl=[0.35, 0.35, -0.3])
    m.mbox('wing', [3.5, 3.5, 5.75], [4.5, 10.5, 11.0], feath, group='wing')
    m.box('tail', [6.0, 2.0, 11.0], [10.0, 6.0, 12.5], feath)
    m.mbox('foot', [5.5, 0.0, 5.0], [7.0, 2.0, 6.75], Mat('#8a7a60', '#5f523f', '#a8977a', grain=0.1, seed=38), group='leg')
    m.leg('legL', [6.25, 2.0, 5.9], 1); m.leg('legR', [9.75, 2.0, 5.9], -1)
    m.swing = 30
    m.custom_walk = bird_walk
    m.sit_drop = 2.0
    def sit(mm):
        return [b.moved([0, -2.0, 0]) for b in mm.boxes if b.group != 'legL' and b.group != 'legR']
    m.custom_sit = sit
    return m

def bird_walk(mm):
    """legs swing + the whole body waddles (rocks) between two frames."""
    out = []
    for b in mm.boxes:
        if b.group in mm.legs:
            piv, ph = mm.legs[b.group]
            for ang, fr in ((mm.swing * ph, (0,)), (0, (1, 3)), (-mm.swing * ph, (2,))):
                c = b.copy(frames=fr)
                if ang: c.rot = ('x', float(ang), list(piv))
                out.append(c)
        else:
            out.append(b.copy(frames=(0, 2)))
            out.append(b.copy(frames=(1, 3)).moved([0, 0.5, 0]))
    return out

# ------------------------------------------------------------------ kookaburra
def kookaburra():
    m = Model('kookaburra', den=2); m.kind = 'bird'
    cream = Mat('#e8dcc4', '#c9b897', '#f8f0e0', grain=0.09, seed=41)
    brown = Mat('#6b4a2e', '#45301d', '#8f6a45', grain=0.11, seed=42, fn=specks('#d9c8a8', 0.05, 0.5, 43))
    blue = Mat('#4f86b8', '#335d86', '#79a8d6', grain=0.08, seed=44)
    rufous = Mat('#a5552a', '#6e3517', '#c9763f', grain=0.08, seed=45, fn=barring(1.2, 0.45, 2, 46))
    m.box('body', [5.0, 2.5, 6.0], [11.0, 9.5, 12.0], cream)
    m.box('back', [4.8, 5.0, 6.5], [11.2, 9.8, 12.2], brown)
    m.box('head', [5.0, 8.5, 2.5], [11.0, 14.0, 8.5], cream, group='head')
    m.box('cap', [4.9, 12.5, 2.8], [11.1, 14.2, 8.6], brown, group='head')
    m.box('beak', [7.0, 9.3, -1.5], [9.0, 11.3, 2.6], Mat('#2f2a26', '#1c1916', '#4b4440', grain=0.05, seed=47), group='head')
    m.box('beaklow', [7.1, 9.0, -1.2], [8.9, 9.6, 2.6], Mat('#d8cbb0', '#b3a588', '#efe4cc', seed=48), group='head')
    m.decal([5.0, 11.3, 4.6], [0.2, 0.6, 2.4], '#4a3220', groups=['head'])   # eye stripe
    m.decal([11.0, 11.3, 4.6], [0.2, 0.6, 2.4], '#4a3220', groups=['head'])
    m.decal([5.0, 11.5, 4.2], 0.55, '#0e0a08', groups=['head'], hl=[0, 0.2, -0.2])
    m.decal([11.0, 11.5, 4.2], 0.55, '#0e0a08', groups=['head'], hl=[0, 0.2, -0.2])
    m.mbox('wing', [4.0, 4.0, 6.5], [5.0, 9.0, 12.0], brown, group='wing')
    m.mbox('wingblue', [3.9, 6.5, 7.0], [4.2, 8.0, 9.5], blue, group='wing')
    m.box('tail', [6.5, 5.5, 12.0], [9.5, 7.0, 17.0], rufous, rot=('x', 22.5, [8, 6.5, 12.0]))
    m.mbox('foot', [5.75, 0.0, 6.5], [7.0, 2.5, 7.75], Mat('#8d8778', '#605b50', '#aaa392', seed=49), group='leg')
    m.leg('legL', [6.4, 2.5, 7.1], 1); m.leg('legR', [9.6, 2.5, 7.1], -1)
    m.custom_walk = bird_walk
    m.custom_sit = lambda mm: [b.moved([0, -2.3, 0]) for b in mm.boxes if b.group not in ('legL', 'legR')]
    return m

# ------------------------------------------------------------------ badger
def badger():
    m = Model('badger', den=2)
    grey = Mat('#8c8a86', '#5c5a57', '#b8b5b0', grain=0.16, grain_scale=0.35, streak=0.12, seed=51)
    black = Mat('#262422', '#121110', '#3d3a37', grain=0.10, seed=52)
    def face_stripes(p, n, face, box, c):
        x = np.abs(p[:, 0] - 8)
        stripe = (x > 1.0) & (x < 2.4)
        c = c.copy()
        c[stripe] = np.array([28, 26, 24]) * (0.9 + 0.2 * vnoise(p[stripe], 0.4, 53))[:, None]
        c[(x <= 1.0)] = np.array([236, 232, 224])
        c[(x >= 2.4)] = np.array([232, 228, 220])
        return c
    whiteface = Mat('#e8e4dc', '#c9c4ba', '#f7f4ee', grain=0.06, seed=54, fn=face_stripes)
    m.box('body', [4.0, 2.5, 3.0], [12.0, 8.0, 15.0], grey)
    m.box('rump', [4.5, 2.5, 13.0], [11.5, 7.0, 16.0], grey)
    m.box('head', [5.0, 3.0, -1.5], [11.0, 7.5, 3.5], whiteface, group='head')
    m.box('snout', [6.5, 3.2, -3.5], [9.5, 5.6, -1.5], whiteface, group='head')
    m.box('nose', [7.25, 4.4, -4.0], [8.75, 5.4, -3.5], black, group='head')
    m.mbox('ear', [5.0, 7.0, 1.5], [6.0, 8.0, 2.3], Mat('#dcd8d0', seed=55), group='head')
    m.decal([6.1, 5.9, -1.5], 0.5, '#050404', groups=['head'], hl=[-0.15, 0.15, -0.2])
    m.decal([9.9, 5.9, -1.5], 0.5, '#050404', groups=['head'], hl=[0.15, 0.15, -0.2])
    m.box('tail', [7.0, 5.0, 16.0], [9.0, 6.5, 18.0], grey)
    legs_quad(m, (4.5, 9.5), (3.5, 12.0), 3.5, 2.0, black)
    m.sit_drop = 2.0; m.swing = 30
    return m

# ------------------------------------------------------------------ cow
def cow():
    m = Model('cow', den=2)
    hide = Mat('#f1ede6', '#cfc8bd', '#ffffff', grain=0.07, grain_scale=0.6, seed=61, fn=holstein)
    head = Mat('#f1ede6', '#cfc8bd', '#ffffff', grain=0.06, seed=62,
               fn=lambda p, n, f, b, c: holstein(p + np.array([3, 0, 0]), n, f, b, c))
    pink = Mat('#d99a94', '#b9736e', '#f0b8b0', grain=0.06, seed=63)
    horn = Mat('#e8dcc0', '#b9a983', '#fff5dc', grain=0.04, seed=64)
    m.box('body', [2.0, 10.0, -2.0], [14.0, 22.0, 18.0], hide)
    m.box('head', [4.0, 15.0, -9.0], [12.0, 23.0, -1.0], head, group='head')
    m.box('muzzle', [4.5, 15.0, -11.0], [11.5, 19.5, -9.0], pink, group='head')
    m.decal([6.2, 17.3, -11.0], [0.6, 0.8, 0.3], '#5a2b28', groups=['muzzle'])
    m.decal([9.8, 17.3, -11.0], [0.6, 0.8, 0.3], '#5a2b28', groups=['muzzle'])
    m.mbox('horn', [2.5, 21.0, -6.0], [4.0, 22.5, -4.5], horn, group='head')
    m.mbox('ear', [1.5, 19.0, -5.0], [4.0, 20.5, -3.5], head, group='head')
    m.decal([4.0, 20.0, -9.0], 0.75, '#0f0c0b', groups=['head'], hl=[-0.25, 0.25, -0.3])
    m.decal([12.0, 20.0, -9.0], 0.75, '#0f0c0b', groups=['head'], hl=[0.25, 0.25, -0.3])
    m.box('udder', [5.5, 8.5, 10.0], [10.5, 10.0, 14.0], pink)
    m.box('tail', [7.5, 11.0, 18.0], [8.5, 21.0, 19.0], hide)
    m.box('tailtuft', [7.0, 9.0, 17.8], [9.0, 11.5, 19.2], Mat('#1c1816', seed=65))
    legmat = Mat('#f1ede6', '#cfc8bd', '#ffffff', grain=0.06, seed=66, fn=chain(holstein, white_low(5.0)))
    legs_quad(m, (2.5, 9.5), (0.0, 13.0), 10.0, 4.0, legmat, hoof=Mat('#2a2522', '#161311', '#3e3833', seed=67), hoofh=1.5)
    m.sit_drop = 7.0; m.swing = 22
    return m

# ------------------------------------------------------------------ pony
def pony():
    m = Model('pony', den=2)
    coat = Mat('#9a5a2c', '#6c3c1b', '#bd7a45', grain=0.08, grain_scale=0.6, streak=0.05, seed=71)
    mane = Mat('#2b1d14', '#160e09', '#4a3324', grain=0.12, streak=0.25, seed=72)
    def blaze(p, n, face, box, c):
        m_ = (np.abs(p[:, 0] - 8) < 1.0 + 0.3 * np.sin(p[:, 1])) & (face == 'north' or face == 'up')
        c = c.copy(); c[m_] = np.array([238, 232, 222]); return c
    headm = Mat('#9a5a2c', '#6c3c1b', '#bd7a45', grain=0.07, seed=73, fn=blaze)
    m.box('body', [3.5, 11.0, -1.0], [12.5, 20.0, 17.0], coat)
    m.box('neck', [5.0, 16.0, -5.0], [11.0, 27.0, 1.0], coat, group='head', rot=('x', -22.5, [8, 16, -2]))
    m.box('mane', [7.0, 18.0, 0.4], [9.0, 28.0, 2.6], mane, group='head', rot=('x', -22.5, [8, 16, -2]))
    m.box('head', [5.5, 23.5, -11.5], [10.5, 29.0, -3.0], headm, group='head')
    m.box('nose', [6.0, 23.5, -13.0], [10.0, 27.0, -11.5], Mat('#5a3a2a', '#3a2418', '#77503c', seed=74), group='head')
    m.mbox('ear', [5.6, 28.5, -4.5], [6.8, 31.0, -3.3], coat, group='head')
    m.decal([5.5, 27.0, -8.0], 0.75, '#0b0807', groups=['head'], hl=[-0.25, 0.25, -0.3])
    m.decal([10.5, 27.0, -8.0], 0.75, '#0b0807', groups=['head'], hl=[0.25, 0.25, -0.3])
    m.box('tail', [6.5, 8.0, 17.0], [9.5, 19.5, 19.5], mane, rot=('x', -22.5, [8, 19.5, 17.0]))
    sock = Mat('#9a5a2c', '#6c3c1b', '#bd7a45', grain=0.06, seed=75, fn=white_low(3.5, '#ece6dc'))
    legs_quad(m, (4.0, 9.0), (0.0, 13.5), 11.0, 3.0, sock, hoof=Mat('#2b2520', '#171310', '#40372f', seed=76), hoofh=1.2)
    m.sit_drop = 8.0; m.swing = 25
    return m

ANIMALS = [snail, frog, bunny, owl, kookaburra, badger, cow, pony]
