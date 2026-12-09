"""All TFFA animals outside the Forest batch: (id, builder, spec)."""
import math
import numpy as np
from core import Model, Box
from arch import (M, quad, hopper, bird, flyer, serpent, lizard, dino, fish, biped, floater, turtle, crab,
                  wings_spread, wings_folded, eyes, drop, bob_walk, wag_walk, walk_legs, horns, tail, EYE)

# vanilla stand-in mob extents in blocks (old in-game size = extent x species scale)
MOB = {'turtle': 1.2, 'frog': 0.6, 'rabbit': 0.6, 'parrot': 0.9, 'armadillo': 0.8, 'cow': 1.6, 'horse': 1.9, 'chicken': 0.8,
       'llama': 1.9, 'wolf': 1.0, 'donkey': 1.7, 'sniffer': 2.2, 'ocelot': 0.9, 'silverfish': 0.5, 'fox': 0.9, 'axolotl': 0.8,
       'bat': 0.6, 'panda': 1.6, 'iron golem': 2.7, 'squid': 1.0, 'guardian': 0.9, 'tropical fish': 0.5, 'salmon': 0.7,
       'dolphin': 1.5, 'pig': 1.0, 'phantom': 1.6, 'hoglin': 1.6, 'goat': 1.3, 'allay': 0.6, 'polar bear': 1.6, 'ravager': 2.4,
       'camel': 2.4, 'pufferfish': 0.7, 'elder guardian': 2.0, 'vex': 0.8, 'zoglin': 1.6, 'wither skeleton': 2.4,
       'piglin brute': 2.0, 'warden': 2.9, 'ender dragon': 8.0, 'blaze': 1.8, 'cat': 0.7, 'skeleton horse': 1.6,
       'snow golem': 1.9, 'witch': 1.95, 'stray': 2.0, 'drowned': 1.95, 'breeze': 1.8, 'slime': 1.0, 'spider': 1.4,
       'evoker': 1.95, 'sheep': 1.3, 'bee': 0.6}

# ------------------------------------------------------------------ extras
def beard(col):
    def f(m, s, g):
        hb = [b for b in m.boxes if b.name == 'head'][0]
        cx = (hb.lo[0] + hb.hi[0]) / 2
        m.box('beard', [cx - 1.0, hb.lo[1] - 2.2, hb.lo[2] + 0.3], [cx + 1.0, hb.lo[1] + 0.3, hb.lo[2] + 1.8], M(col), group='head')
    return f

def crown_on(name='head', col='#e8c040'):
    def f(m, s, g):
        hb = [b for b in m.boxes if b.name == name][0]
        cx, cz = (hb.lo[0] + hb.hi[0]) / 2, (hb.lo[2] + hb.hi[2]) / 2
        w = (hb.hi[0] - hb.lo[0]) * 0.35
        m.box('crown', [cx - w, hb.hi[1] - 0.2, cz - w], [cx + w, hb.hi[1] + 1.6, cz + w], M(col, grain=0.03), group='head')
    return f

def witch_hat(col='#2a1a3a'):
    def f(m, s, g):
        hb = [b for b in m.boxes if b.name == 'head'][0]
        cx, cz = (hb.lo[0] + hb.hi[0]) / 2, (hb.lo[2] + hb.hi[2]) / 2
        hm = M(col)
        m.box('brim', [cx - 3.0, hb.hi[1] - 0.2, cz - 3.0], [cx + 3.0, hb.hi[1] + 0.4, cz + 3.0], hm, group='head')
        m.box('hat1', [cx - 1.5, hb.hi[1] + 0.4, cz - 1.5], [cx + 1.5, hb.hi[1] + 3.0, cz + 1.5], hm, group='head')
        m.box('hat2', [cx - 0.7, hb.hi[1] + 3.0, cz - 0.7], [cx + 0.7, hb.hi[1] + 5.0, cz + 0.7], hm, group='head', rot=('x', 22.5, [cx, hb.hi[1] + 3, cz]))
    return f

def multi(*fs):
    def f(m, s, g):
        for x in fs: x(m, s, g)
    return f

def back_mantle(col):
    def f(m, s, g):
        W = g['W']
        m.box('mantle', [8 - W / 2 - 0.15, g['y1'] - 1.8, g['z0'] - 0.1], [8 + W / 2 + 0.15, g['y1'] + 0.15, g['z1'] + 0.1], M(col, streak=0.2))
    return f

def rider(col='#1a1a1a', cape='#4a0a10', pumpkin=True):
    def f(m, s, g):
        bm = M(col, 'metal', '#3a3a40')
        y1 = g['y1']; zc = 8 + g['L'] * 0.1
        m.box('rbody', [5.0, y1 - 0.5, zc - 2.0], [11.0, y1 + 9.0, zc + 2.0], bm)
        m.box('rcape', [4.8, y1 + 1.0, zc + 2.0], [11.2, y1 + 9.0, zc + 2.8], M(cape))
        m.mbox('rleg', [3.6, y1 - 4.0, zc - 1.5], [5.4, y1 + 0.8, zc + 1.0], bm)
        m.mbox('rarm', [3.2, y1 + 3.0, zc - 1.0], [5.0, y1 + 9.0, zc + 1.0], bm)
        if pumpkin:
            m.box('pumpkin', [1.2, y1 + 1.5, zc - 3.5], [4.8, y1 + 5.0, zc - 0.1], M('#e07a1a', 'stripes', '#b0561a'))
            m.decal([1.2, y1 + 3.8, zc - 2.6], [0.3, 0.5, 0.5], '#ffd040', groups=['pumpkin'])
            m.decal([1.2, y1 + 3.8, zc - 1.0], [0.3, 0.5, 0.5], '#ffd040', groups=['pumpkin'])
    return f

def halo(col='#fff070', y=None):
    def f(m, s, g):
        hb = [b for b in m.boxes if b.name in ('head', 'body')][0]
        cx, cz = (hb.lo[0] + hb.hi[0]) / 2, (hb.lo[2] + hb.hi[2]) / 2
        yy = hb.hi[1] + 1.2
        hm = M(col, 'glow', '#ffffff')
        r = 2.6
        m.box('halo1', [cx - r, yy, cz - r], [cx + r, yy + 0.5, cz - r + 0.7], hm, uvkey='haloA')
        m.box('halo2', [cx - r, yy, cz + r - 0.7], [cx + r, yy + 0.5, cz + r], hm, uvkey='haloA')
        m.box('halo3', [cx - r, yy, cz - r], [cx - r + 0.7, yy + 0.5, cz + r], hm, uvkey='haloB')
        m.box('halo4', [cx + r - 0.7, yy, cz - r], [cx + r, yy + 0.5, cz + r], hm, uvkey='haloB')
    return f

def angel_wings(col='#f0fff0', span=8.0):
    def f(m, s, g):
        w = g.get('w', 6.0); y0 = g['y0']; h = g.get('h', 8.0)
        wings_spread(m, w * 0.6, y0 + h * 0.55, 8 + w / 2 - 1.0, 8 + w / 2 + 1.0, span, M(col, 'feathers', None), up=25.0)
        m.flap = True
    return f

def tanuki_mask(m, s, g):
    hb = [b for b in m.boxes if b.name == 'head'][0]
    cx = (hb.lo[0] + hb.hi[0]) / 2
    m.decal([cx, hb.lo[1] + (hb.hi[1] - hb.lo[1]) * 0.62, hb.lo[2] + 0.8], [3.2, 0.9, 1.6], '#2a2018', groups=['head'])

def glow_core(col='#80ff40'):
    def f(m, s, g):
        m.box('core', [8 - 2.0, g['y0'] + 3.0, g['z0'] - 0.6], [8 + 2.0, g['y0'] + 7.0, g['z0'] + 0.2], M(col, 'glow', '#ffffff'))
    return f

def scythes(m, s, g):
    bm = M('#c8c8c0', 'metal', '#808078')
    for sx in (-1, 1):
        x = 8 + sx * (g['bw'] / 2 + 1.2)
        m.box(f'blade{sx}', [x - 0.4, g['y1'] - 9.0, 8 - 6.0], [x + 0.4, g['y1'] - 7.5, 8 + 0.5], bm, uvkey='blade', group='arm' + ('L' if sx < 0 else 'R'))

def scarecrow_arms(col='#d8c070'):
    def f(m, s, g):
        am = M(col, streak=0.3)
        m.box('arms', [8 - g['bw'] / 2 - 6.0, g['y1'] - 2.5, 7.0], [8 + g['bw'] / 2 + 6.0, g['y1'] - 0.8, 9.0], am)
    return f

def carried_head(col='#d8d0c0', eye='#60f0ff'):
    def f(m, s, g):
        x = 8 - g['bw'] / 2 - 3.2
        m.box('chead', [x - 1.8, g['y0'] + 2.0, 6.2], [x + 1.8, g['y0'] + 5.6, 9.8], M(col))
        for dz in (-0.8, 0.8):
            m.decal([x, g['y0'] + 4.4, 8 + dz], [0.6, 0.5, 0.45], eye, groups=['chead'])
    return f

def silver_back(m, s, g):
    m.box('silver', [8 - g['bw'] / 2 - 0.15, g['y0'] + 1.0, g['z1'] - 0.5], [8 + g['bw'] / 2 + 0.15, g['y1'] - 1.0, g['z1'] + 0.15], M('#b8b8c0', streak=0.2),
          rot=('x', -22.5, [8, g['y0'], 8]))

def goat_head_back(m, s, g):
    gm = M('#d8d0c0')
    m.box('ghead', [6.5, g['y1'] - 0.5, 8], [9.5, g['y1'] + 4.0, 11], gm)
    horns(m, 'goat', 1.0, g['y1'] + 3.8, 9.0, M('#e0d8c0'), 0.8)
    m.decal([6.5, g['y1'] + 2.8, 8.6], 0.45, '#d8a020', groups=['ghead'])
    m.decal([9.5, g['y1'] + 2.8, 8.6], 0.45, '#d8a020', groups=['ghead'])

def lantern_tail(m, s, g):
    m.box('lantern', [7.0, g['y0'] + 0.5, g['z1'] + 6.0], [9.0, g['y0'] + 3.0, g['z1'] + 8.0], M('#ffd860', 'glow', '#ffffff'))

def crescent_moon(m, s, g):
    hm = M('#f0e080', 'glow', '#ffffff')
    y = g['hy0'] + g['hs'] + 1.5; z = g['hz0'] + g['hs'] / 2
    m.box('moon1', [7.6, y, z - 1.6], [8.4, y + 3.2, z - 0.8], hm, uvkey='moonA')
    m.box('moon2', [7.6, y + 2.6, z - 0.8], [8.4, y + 3.4, z + 1.2], hm, uvkey='moonB')
    m.box('moon3', [7.6, y - 0.2, z - 0.8], [8.4, y + 0.6, z + 1.2], hm, uvkey='moonB')

def orrery(m, s, g):
    gm = M('#e8c040', grain=0.03)
    y = g['y1'] + 2.5
    m.box('ring1', [2.0, y, 7.6], [14.0, y + 0.4, 8.4], gm, uvkey='ring')
    m.box('ring2', [7.6, y, 2.0], [8.4, y + 0.4, 14.0], gm, uvkey='ring')
    for i, (x, z, c) in enumerate(((2.0, 8.0, '#60a0ff'), (14.0, 8.0, '#ff8040'), (8.0, 2.0, '#a0ff80'), (8.0, 14.0, '#f0f0f0'))):
        m.box(f'planet{i}', [x - 0.9, y - 0.7, z - 0.9], [x + 0.9, y + 1.1, z + 0.9], M(c, 'glow', '#ffffff'), uvkey=f'pl{i}')

def tortoise_ring(m, s, g):
    gm = M('#c0a0ff', 'glow', '#ffffff')
    y = g['y0'] + g['H'] * 0.7; W, L = g['W'] + 5, g['L'] + 5
    m.box('ringA', [8 - W / 2, y, 8 - L / 2], [8 + W / 2, y + 0.4, 8 - L / 2 + 0.8], gm, uvkey='rA')
    m.box('ringB', [8 - W / 2, y, 8 + L / 2 - 0.8], [8 + W / 2, y + 0.4, 8 + L / 2], gm, uvkey='rA')
    m.box('ringC', [8 - W / 2, y, 8 - L / 2], [8 - W / 2 + 0.8, y + 0.4, 8 + L / 2], gm, uvkey='rB')
    m.box('ringD', [8 + W / 2 - 0.8, y, 8 - L / 2], [8 + W / 2, y + 0.4, 8 + L / 2], gm, uvkey='rB')
    m.box('moon', [8 + W / 2 - 1.5, y + 0.4, 8 - 1.0], [8 + W / 2 + 0.5, y + 2.4, 8 + 1.0], M('#e0e0f0', 'stone'))

def triceratops_horns(m, s, g):
    hb = [b for b in m.boxes if b.name == 'head'][0]
    hm = M('#e8dcc0')
    for sx in (-1, 1):
        x = 8 + sx * 1.8
        m.box(f'brow{sx}', [x - 0.6, hb.hi[1] - 1.5, hb.lo[2] + 1.0], [x + 0.6, hb.hi[1] + 5.0, hb.lo[2] + 2.2], hm, group='head', rot=('x', -40.0, [x, hb.hi[1] - 1.5, hb.lo[2] + 1.6]), uvkey='brow')

def antennae_extra(m, s, g):
    hb = [b for b in m.boxes if b.name == 'head'][0]
    am = M('#2a2020')
    for sx in (-1, 1):
        x = 8 + sx * 1.0
        m.box(f'ant{sx}', [x - 0.3, hb.hi[1] - 0.2, hb.lo[2] + 1.0], [x + 0.3, hb.hi[1] + 4.0, hb.lo[2] + 1.6], am, group='head', rot=('z', float(sx * 22.5), [x, hb.hi[1], hb.lo[2] + 1.3]), uvkey='ant')

def wyvern_wings(m, s, g):
    wings_spread(m, s['W'], g['y1'] - 1.5, g['z0'] + 1, g['z0'] + s['L'] * 0.7, s.get('span', 12.0), M(s.get('wingc', '#5a1a1a'), 'scales', None), up=22.0)
    m.flap = True; m.fold = True

def mutant_tail_fish(m, s, g):
    # hippocampus: no back legs, a fish tail instead
    m.boxes = [b for b in m.boxes if b.group not in ('legBL', 'legBR') and b.name != 'tail']
    m.legs.pop('legBL', None); m.legs.pop('legBR', None)
    fm = M(s['c1'], 'scales', s.get('pc'))
    z1, y0 = g['z1'], g['y0']
    m.box('ftail', [8 - g['W'] * 0.35, y0 - 2.0, z1 - 1.0], [8 + g['W'] * 0.35, y0 + g['H'] * 0.6, z1 + 6.0], fm, rot=('x', -30.0, [8, y0, z1]))
    m.box('ffin', [8 - 4.0, y0 - 5.5, z1 + 3.0], [8 + 4.0, y0 - 4.5, z1 + 7.0], M(s.get('c2', '#2aa0a0')), rot=('x', -30.0, [8, y0, z1]))

def lamassu_extra(m, s, g):
    beard('#2a1a10')(m, s, g)
    crown_on('head')(m, s, g)

def rat_ribs(m, s, g):
    pass

# ------------------------------------------------------------------ custom builders
def seahorse(mid, s):
    m = Model(mid, den=2)
    c = M(s['c1'], s.get('pat', 'scales'), s.get('pc'), belly=s.get('c2'))
    leaf = M(s.get('leafc', '#8ab040'), 'stripes', '#5a8020')
    m.box('body', [6.5, 6.0, 6.0], [9.5, 13.0, 10.0], c, group='sway')
    m.box('belly', [6.8, 5.0, 5.4], [9.2, 10.5, 7.0], c, group='sway')
    m.box('neck', [6.8, 12.0, 6.5], [9.2, 15.0, 9.0], c, group='sway')
    m.box('head', [6.6, 14.0, 5.0], [9.4, 17.0, 9.0], c, group='sway')
    m.box('snout', [7.3, 14.6, 1.5], [8.7, 15.8, 5.2], c, group='sway')
    m.box('tail1', [7.0, 2.0, 7.5], [9.0, 6.5, 9.5], c, group='sway')
    m.box('tail2', [7.2, 0.5, 9.0], [8.8, 2.5, 12.0], c, group='sway')
    m.box('tail3', [7.3, 1.5, 11.0], [8.7, 4.0, 12.5], c, group='sway')
    m.box('fin', [7.6, 8.0, 10.0], [8.4, 11.0, 11.5], M(s.get('c3', s['c1'])), group='sway')
    m.decal([6.6, 15.8, 6.4], 0.55, EYE, groups=['head'])
    m.decal([9.4, 15.8, 6.4], 0.55, EYE, groups=['head'])
    if s.get('leafy'):
        for i, (y, z, a) in enumerate(((13, 7, 22.5), (9, 10, -22.5), (5, 9, 22.5), (16, 8, -22.5), (3, 11, 22.5))):
            for sx in (-1, 1):
                x = 8 + sx * 1.8
                m.box(f'leaf{i}{sx}', [x - 0.3, y, z], [x + 0.3, y + 3.5, z + 2.0], leaf, group='sway', rot=('z', float(sx * a), [x, y, z + 1]), uvkey='leaf')
    hover = 2.0
    for b in m.boxes:
        b.lo[1] += hover; b.hi[1] += hover
        if b.rot: b.rot = (b.rot[0], b.rot[1], [b.rot[2][0], b.rot[2][1] + hover, b.rot[2][2]])
    for d in m.decals: d.c[1] += hover
    m.custom_walk = lambda mm: [drop(b.copy(frames=fr), -dy) for b in mm.boxes for fr, dy in (((0, 2), 0.0), ((1, 3), 0.8))]
    m.custom_sit = lambda mm: [drop(b, hover) for b in mm.boxes]
    return m

def kraken(mid, s):
    m = Model(mid, den=2)
    c = M(s['c1'], s.get('pat', 'spots'), s.get('pc'), belly=s.get('c2'))
    m.box('mantle', [3.0, 6.0, 4.0], [13.0, 18.0, 14.0], c)
    m.box('top', [4.5, 18.0, 5.5], [11.5, 21.0, 12.5], c)
    m.box('headb', [3.5, 3.0, 3.5], [12.5, 7.0, 12.5], c)
    m.decal([3.0, 10.0, 6.5], [0.5, 1.6, 1.6], s.get('eye', '#e0c020'), groups=['mantle'], ring=0.3, ring_color='#2a1010')
    m.decal([13.0, 10.0, 6.5], [0.5, 1.6, 1.6], s.get('eye', '#e0c020'), groups=['mantle'], ring=0.3, ring_color='#2a1010')
    for i in range(8):
        a = i * math.pi / 4
        x, z = 8 + math.cos(a) * 5.0, 8 + math.sin(a) * 5.0
        tb = Box(f'tent{i}', [x - 1.0, 0, z - 1.0], [x + 1.0, 4.0, z + 1.0], c, group='sway', uvkey='tentA')
        m.boxes.append(tb)
        x2, z2 = 8 + math.cos(a) * 8.0, 8 + math.sin(a) * 8.0
        m.boxes.append(Box(f'tentb{i}', [x2 - 0.8, 0, z2 - 0.8], [x2 + 0.8, 1.4, z2 + 0.8], c, group='sway', uvkey='tentB'))
    m.custom_walk = lambda mm: wag_walk(mm)
    m.custom_sit = lambda mm: [b.copy() for b in mm.boxes]
    return m

def mantis(mid, s):
    m = Model(mid, den=2)
    c = M(s['c1'], s.get('pat'), s.get('pc'), belly=s.get('c2'))
    legm = M(s.get('legc', s['c1']))
    m.box('abdomen', [6.5, 5.0, 8.0], [9.5, 8.0, 18.0], c, rot=('x', 12.0, [8, 6.5, 8]))
    m.box('thorax', [7.0, 6.0, 3.0], [9.0, 14.0, 5.5], c, rot=('x', -22.5, [8, 6, 5]))
    m.box('head', [6.0, 13.0, -0.5], [10.0, 16.0, 2.5], c, group='head')
    m.decal([6.0, 15.0, 0.4], [0.5, 0.9, 0.9], s.get('eye', '#40ff60'), groups=['head'])
    m.decal([10.0, 15.0, 0.4], [0.5, 0.9, 0.9], s.get('eye', '#40ff60'), groups=['head'])
    m.mbox('arm', [5.6, 9.0, -0.5], [6.6, 12.0, 4.0], legm, rot=('x', 30.0, [6.1, 12.0, 4.0]))
    m.mbox('claw', [5.5, 7.0, -2.5], [6.7, 8.5, 1.5], legm)
    for g, x, z, ph in (('legFL', 4.0, 6.0, 1), ('legFR', 11.0, 6.0, -1), ('legBL', 4.0, 11.0, -1), ('legBR', 11.0, 11.0, 1)):
        m.box(g, [x, 0, z], [x + 1.0, 6.5, z + 1.0], legm, group=g, uvkey='leg', rot=('z', 22.5 if x < 8 else -22.5, [x + 0.5, 6.5, z + 0.5]))
        m.leg(g, [x + 0.5, 6.5, z + 0.5], ph)
    if s.get('strings'):
        sm = M('#e8e8e8', grain=0.0)
        for i, (x, z) in enumerate(((7.5, 1.0), (8.5, 6.0), (6.0, 12.0), (10.0, 14.0))):
            m.box(f'string{i}', [x - 0.1, 8.0, z - 0.1], [x + 0.1, 30.0, z + 0.1], sm, uvkey='string')
        m.box('bar', [4.0, 29.5, 0.0], [12.0, 30.5, 16.0], M('#8a4a20'))
    if s.get('wings'):
        wings_folded(m, 3.0, 7.0, 9.0, 6.0, 17.0, M(s['wings'], 'stripes', s.get('pc')))
    m.swing = 25
    m.custom_walk = walk_legs
    m.custom_sit = lambda mm: [drop(b, 3.0) if b.group not in mm.legs else b.copy(hi=np.array([b.hi[0], 3.5, b.hi[2]])) for b in mm.boxes]
    return m

# ------------------------------------------------------------------ spec helpers
def Q(**k): return (quad, k)
def HOP(**k): return (hopper, k)
def BIRD(**k): return (bird, k)
def FLY(**k): return (flyer, k)
def SNK(**k): return (serpent, k)
def LIZ(**k): return (lizard, k)
def DINO(**k): return (dino, k)
def FISH(**k): return (fish, k)
def BIP(**k): return (biped, k)
def GHO(**k): return (floater, k)
def TUR(**k): return (turtle, k)
def CRAB(**k): return (crab, k)
def CUST(fn, **k): return (fn, k)

# reusable bodies
def HORSE(c1, mane, **k):
    d = dict(L=16, W=7, H=8, legh=12, lw=2.6, nl=9, nw=4, na=30, hw=4, hh=4, hl=7.5, sl=2, snc='#2a1e18', ears='pointy', earsize=0.9,
             mane='horse', c2=mane, tail='horse', tailc=mane, hoof='#2a221c', hoofh=1.4, c1=c1, ey=0.72, ez=0.55)
    d.update(k); return Q(**d)

def WOLF(c1, **k):
    d = dict(L=11, W=5, H=5.5, legh=6.5, lw=2.0, hw=4.4, hh=4.2, hl=4, sl=3, sh=2.2, ears='pointy', tail='bushy', c1=c1, eyefront=False, er=0.55)
    d.update(k); return Q(**d)

def CAT(c1, **k):
    d = dict(L=10, W=4.5, H=4.5, legh=5.5, lw=1.6, hw=4.0, hh=3.8, hl=3.5, sl=1.2, sh=1.8, ears='pointy', tail='up', tails_s=0.7, c1=c1, eyefront=True, er=0.6)
    d.update(k); return Q(**d)

def BIGCAT(c1, **k):
    d = dict(L=13, W=6, H=6, legh=6, lw=2.2, hw=5, hh=5, hl=4.5, sl=2, sh=2.6, ears='round', earsize=0.8, tail='long', c1=c1, eyefront=True, er=0.65)
    d.update(k); return Q(**d)

def BEAR(c1, **k):
    d = dict(L=14, W=9, H=9, legh=5, lw=3, hw=6.5, hh=6, hl=5, sl=2.5, sh=3, ears='round', tail='stub', c1=c1, streak=0.15, eyefront=True, er=0.6)
    d.update(k); return Q(**d)

def BOVINE(c1, **k):
    d = dict(L=18, W=11, H=11, legh=9, lw=3.5, hw=7, hh=7, hl=6, sl=2, sh=4, snc='#3a2a24', ears='side', horns='bull', tail='thin', tipc='#1a1412',
             hoof='#1e1814', hoofh=1.5, c1=c1, er=0.7)
    d.update(k); return Q(**d)

def DEER(c1, **k):
    d = dict(L=12, W=5.5, H=6, legh=9, lw=1.8, nl=5, nw=3, na=20, hw=3.6, hh=3.4, hl=4.5, sl=2, sh=2, ears='pointy', horns='antlers', hornc='#b89a70',
             tail='stub', hoof='#2a2420', c1=c1)
    d.update(k); return Q(**d)

def ELEPHANT(c1, **k):
    d = dict(L=16, W=11, H=11, legh=8, lw=4, hw=8, hh=8, hl=6, sl=0, sw=4, ears='big', earsize=1.4, trunk=9, tusks=True, tail='thin', tipc='#2a2a2a',
             c1=c1, pat='stone', er=0.7)
    d.update(k); return Q(**d)

def GRIFFIN(c1, hc, wingc, **k):
    d = dict(L=12, W=6, H=6, legh=6, lw=2.2, hw=5, hh=5, hl=5, hc=hc, beak=True, beakc='#e8b830', wings='spread', span=10, wingc=wingc, tail='thin',
             tipc='#7a5028', c1=c1, eye='#e0a020', eyefront=False)
    d.update(k); return Q(**d)

def DRAGON(c1, **k):
    d = dict(L=14, W=8, H=7, legh=6, lw=2.6, nl=8, nw=3, na=30, hw=4.5, hh=4, hl=6, sl=3, sh=2.4, horns='devil', wings='spread', span=13,
             wingpat='scales', c1=c1, pat='scales', tail='thick', spikes=6, eye='#ffd020', glow=True)
    d.update(k); return Q(**d)

def GORILLA(c1, **k):
    d = dict(bw=10, bh=10, bd=7, legh=5, lw=3.5, hs=6, hunch=22.5, al=14, aw=3.5, c1=c1, hc=c1, muzzle='#4a4442', hfwd=1.0)
    d.update(k); return BIP(**d)

def SCARECROW(c1, **k):
    d = dict(bw=6, bh=7, bd=3, legh=8, lw=1.4, hs=5.5, hc='#d8b880', hpat=None, pat='plaid', pc='#3a2a5a', c1=c1, noarms=True,
             hat=('straw', '#c8a050'), mouth='#2a1a10', extra=scarecrow_arms())
    d.update(k); return BIP(**d)

S = {
 # -------------------------------------------------- Savanna
 'ostrich': BIRD(c1='#2a2624', c3='#f2eee6', bw=7, bh=6, bl=8, legh=9, nl=9, na=5, nw=1.4, nc='#c9a8a0', hc='#c9a8a0', hs=3, beak='flat', blen=1.5,
                 beakc='#d8b098', legc='#d8b2a0', tail='short', tailc='#f2eee6', lw=1.3),
 'quokka': HOP(c1='#8a6a4a', earlen=2.6, belly='#c8b090'),
 'giraffe': Q(L=14, W=7, H=7, legh=14, lw=2, nl=14, nw=3.2, na=15, hw=3.6, hh=3.4, hl=5, sl=2.5, sh=2, snc='#d8b070', ears='pointy', horns='small',
              hornc='#5a3a1a', pat='patches', pc='#8a4a1a', c1='#e8c27a', mane='horse', c2='#8a4a1a', tail='thin', tipc='#3a2410', hoof='#3a2a1a'),
 'hyena': WOLF('#b89a6a', L=10, H=5.5, legh=6, ears='round', tail='bushy', pat='spots', pc='#3a2a1a', mane='back', c2='#5a4028', snc='#3a2e26'),
 'zebra': HORSE('#f0ece6', '#151515', L=14, W=6, H=7, legh=10, lw=2.2, nl=8, nw=3, na=28, hw=3.6, hh=3.6, hl=6.5, pat='stripes', pc='#151515', tailc='#151515'),
 'aardvark': Q(L=11, W=5.5, H=5.5, legh=3.5, hw=3.4, hh=3.2, hl=3.5, sl=5, sh=1.8, sw=1.8, ears='long', earsize=0.8, tail='long', tails_s=0.8,
               c1='#b8977a', snc='#c8a090', nose='#c08070'),
 'elephant': ELEPHANT('#8d8a86'),
 'lion': BIGCAT('#d0a060', belly='#e8cfa0', mane='lion', c2='#7a4a1e', tail='thin', tipc='#5a3412', snc='#d8b890', eye='#c08020'),
 # -------------------------------------------------- Desert
 'hamster': Q(L=6, W=5, H=4.5, legh=1.2, lw=1.2, hw=4.5, hh=4, hl=3.5, sl=1.2, sh=2, snc='#f0d0c0', ears='round', earsize=0.8, tail='stub',
              c1='#d8a060', belly='#f4ece0', eyefront=False, nose='#c07070'),
 'vulture': BIRD(c1='#3a2f28', c3='#2a221e', bw=6, bh=6, bl=7, legh=2.5, nl=3, nw=1.5, na=30, nc='#d8a0a0', hc='#c89090', hs=3, beak='hook', blen=2,
                 beakc='#e8d8b0', tail='fan', tailc='#2a221e', legc='#9a8a7a'),
 'emu': BIRD(c1='#5a4838', c3='#4a3a2c', bw=6, bh=7, bl=8, legh=8, nl=7, na=5, nc='#5a6a7a', hc='#4a5a6a', hs=2.8, beak='flat', blen=1.4, beakc='#3a3a3a',
             legc='#7a6a5a', tail='short', tailc='#4a3a2c', lw=1.3),
 'snake': SNK(c1='#9a8a5a', pat='spots', pc='#5a4a2a', c2='#d8c898', rise=3),
 'dingo': WOLF('#c8864a', belly='#f0e0c8', tipc='#f0e8d8', ears='pointy', earsize=1.1),
 'jackal': WOLF('#c09060', L=9, W=4.5, H=4.5, legh=6, ears='pointy', earsize=1.3, sl=3.5, tipc='#2a2420', pat='patches', pc='#3a3530'),
 'horse': HORSE('#6a4026', '#1e1612', legc='#2a1e18', legpat=False),
 'kangaroo': HOP(c1='#b07a4a', belly='#e8d0b0', upright=True),
 # -------------------------------------------------- Jungle
 'lizard': LIZ(L=7, W=3, H=2, legh=1, hw=2.6, hh=1.8, hl=2.5, c1='#5a9a3a', pc='#3a6a2a', c2='#c8d090', tl=8),
 'bat': FLY(c1='#3a2e2a', c3='#4a3a34', bw=3.5, bh=4, bl=3.5, hs=3, hl=3, ears='pointy', earsize=1.1, span=7, wl=4, hover=6),
 'parrot': BIRD(c1='#d02a20', c3='#2a60d0', bw=4.5, bh=6, bl=5, legh=2, hs=4, beak='hook', blen=1.6, beakc='#2a2a2a', tail='long', tailc='#d02a20',
                legc='#5a5a5a', ering=0.6, eringc='#f0f0e8', wpat='feathers', wpc='#f0d020'),
 'koala': Q(L=7, W=6, H=6, legh=3, lw=2, hw=6, hh=5.5, hl=4, sl=0.8, sh=2.2, sw=2.2, snc='#2a2626', nose='#1a1616', ears='round', earsize=1.6,
            earc='#d8d4d0', c1='#9a9894', belly='#e0dcd8', tail=None, eyefront=True, er=0.5),
 'cobra': SNK(hood=True, c1='#3a3a30', pat='scales', pc='#c8b070', c2='#d8c890', rise=6, hoodc='#4a4436'),
 'crocodile': LIZ(L=16, W=6, H=3.5, legh=1.5, hw=5, hh=3, hl=5, jaw=4, c1='#4a5a32', pc='#2a3a1e', c2='#c8c08a', spikes=6, spikec='#3a4a26', tl=16, den=2),
 'tiger': BIGCAT('#e0802a', pat='stripes', pc='#1a1410', belly='#f4ece0', tailpat='stripes', snc='#f0e8dc', face='#f4ece0'),
 'gorilla': GORILLA('#2a2828'),
 # -------------------------------------------------- Ocean
 'crab': CRAB(c1='#d0502a', legc='#c04a26', clawc='#d85a30'),
 'turtle': TUR(L=13, W=11, H=4, c1='#5a6a3a', pc='#3a4a28', c2='#8a9a60'),
 'jellyfish': GHO(kind='jelly', w=8, h=8, c1='#d090e0', alpha=170, c2='#f0c0f8', hover=6),
 'goblin_shark': FISH(L=16, W=4.5, H=4.5, nose=4, teeth=True, c1='#d8a8a8', c2='#f0d8d8', c3='#c89090'),
 'seahorse': CUST(seahorse, c1='#f0a030', pc='#c07020', c2='#f8d080', c3='#f8c060'),
 'mantis_shrimp': CRAB(W=4.5, L=11, H=3, legh=2.5, c1='#2aa060', pat='stripes', pc='#e04a2a', legc='#e06a2a', clawc='#3a70e0', claw=2.0),
 'leafy_sea_dragon': CUST(seahorse, leafy=True, c1='#c8a040', pc='#8a6a20', leafc='#9ab040', c3='#c8b060'),
 'seal': FISH(L=14, W=6, H=5, hover=0.2, flukes=2.5, nose=1.5, dorsal=False, c1='#7a7a80', pat='spots', pc='#5a5a60', c2='#b8b8b8', c3='#5a5a60', er=0.8),
 # -------------------------------------------------- Mountains
 'llama': Q(L=11, W=6, H=7, legh=10, lw=2.2, nl=9, nw=3.4, na=8, hw=3.8, hh=3.6, hl=4.5, sl=2, sh=2, ears='pointy', earsize=1.4, c1='#e8dcc8',
            pat='patches', pc='#9a6a4a', tail='stub', hoof='#3a2a1a', streak=0.15),
 'guinea_pig': Q(L=7, W=5, H=4, legh=1, lw=1.2, hw=4.4, hh=3.6, hl=3, sl=1, sh=2, ears='round', earsize=0.7, c1='#e8e0d4', pat='patches', pc='#c8743a',
                 tail=None, nose='#c07070'),
 'roc': BIRD(c1='#6a4a2e', c3='#5a3e26', bw=7, bh=7, bl=8, legh=4, hs=4.5, hc='#d8c8a8', beak='hook', blen=3, beakc='#e8c050', tail='fan',
             spread=True, span=12, legc='#d8b050'),
 'capybara': Q(L=11, W=6, H=6, legh=3, hw=5, hh=5, hl=5, sl=1.5, sh=3, snc='#5a3a26', ears='round', earsize=0.6, c1='#8a6040', tail=None, streak=0.1),
 'thunderbird': BIRD(c1='#2a3a6a', c3='#3a5aa0', pat='feathers', pc='#f0e060', bw=6, bh=6, bl=7, legh=3, hs=4, beak='hook', blen=2.2, beakc='#e8c040',
                     spread=True, span=11, crest='plume', crestc='#f0d040', eye='#f0f060', glow=True, tail='fan'),
 'bull': BOVINE('#3a2620'),
 'yak': BOVINE('#3a2e28', L=16, W=10, H=10, legh=7, lw=3, hump=3, hw=6, hh=6, hl=5, hornc='#e8e0d0', hornsize=0.9, streak=0.3, mane='back', c2='#2a201c',
               tail='horse', tailc='#2a201c'),
 'griffin': GRIFFIN('#c8965a', '#f0ece4', '#8a6038'),
 # -------------------------------------------------- Taiga
 'honey_badger': Q(L=11, W=6, H=5, legh=3, lw=2, hw=4.5, hh=4, hl=3.5, sl=2, sh=2.2, ears='round', earsize=0.5, c1='#1e1c1a', tail='stub',
                   extra=back_mantle('#d8d4cc')),
 'cockatrice': BIRD(c1='#3a7a3a', pat='scales', c3='#2a5a2a', bw=6, bh=6, bl=6, legh=3, hs=3.5, beak='short', crest='comb', wattle=True,
                    tail='long', tailc='#2a5a2a', eye='#e0d020'),
 'caracal': CAT('#c8905a', earsize=1.6, earc='#2a2420', tail='thin', belly='#f0e0c8'),
 'wolf': WOLF('#7a7a7a', belly='#d0ccc4', streak=0.15, tipc='#3a3a3a'),
 'jackalope': HOP(c1='#9a7a5a', antlers=True),
 'bear': BEAR('#5a3a22', snc='#8a6a4a'),
 'kitsune': Q(L=9, W=4.5, H=4.5, legh=5.5, lw=1.6, hw=4.2, hh=4, hl=3.5, sl=3, sh=1.8, ears='pointy', earsize=1.4, c1='#f0ece4', pat='glow', pc='#ff9ad0',
              tail='multi', tails=9, tipc='#ff7a30', eye='#d02040', earc='#f0ece4'),
 'fenrir': WOLF('#3a3e48', L=12, W=6, H=6.5, legh=7, pat='glow', pc='#80d0ff', eye='#60d0ff', glow=True, mane='back', c2='#2a2e38', chest=True),
 # -------------------------------------------------- Winter
 'husky': WOLF('#5a5e66', belly='#f0f0f0', face='#f4f4f4', eye='#60a0e0', tail='up', tipc='#f0f0f0'),
 'goat': Q(L=10, W=5, H=6, legh=6, lw=1.8, hw=4, hh=4, hl=4.5, sl=1.5, sh=2.2, ears='side', earsize=0.7, horns='goat', c1='#f0ece4', tail='stub',
           hoof='#3a3a3a', extra=beard('#e0dcd4')),
 'tanuki': Q(L=9, W=5.5, H=5, legh=3.5, lw=1.8, hw=4.6, hh=4, hl=3.5, sl=2, sh=2, ears='round', c1='#7a6248', belly='#b8a080', tail='bushy',
             tailpat='stripes', pc='#3a2a1e', legc='#2a2018', legpat=False, extra=tanuki_mask),
 'caladrius': BIRD(c1='#f8f8ff', c3='#e8f0ff', pat='feathers', pc='#c0e0ff', bw=5, bh=6, bl=6, legh=2.5, hs=4, beak='short', beakc='#f0e0a0',
                   spread=True, span=8, tail='long', tailc='#f0f4ff', eye='#60b0ff', glow=True),
 'polar_bear': BEAR('#f0ece0', snc='#e8e0d0', nose='#1a1a1a'),
 'mammoth': ELEPHANT('#6a4a30', pat=None, streak=0.3, hump=3, ears='side', earsize=1.0, trunk=10),
 'lindworm': SNK(legs=True, c1='#3a5a7a', pat='scales', pc='#8ab0d0', c2='#b8d0e0', spikes=True, segs=8, sw=3, rise=5, eye='#e0f0ff'),
 'sabertooth_tiger': BIGCAT('#c89a5a', pat='spots', pc='#8a6a3a', tusks=True, sl=2, tail='stub', L=13, W=6.5, H=6.5),
 # -------------------------------------------------- Prehistoric Forest
 'pterodactyl': FLY(c1='#8a6a4a', c3='#a07a58', bw=3.5, bh=3.5, bl=6, hs=3, hl=4, beak=True, blen=5, beakc='#c8a878', crest=4, crestc='#c05030',
                    span=12, wl=4, legs=2),
 'triceratops': Q(L=16, W=9, H=9, legh=6, lw=3.2, hw=7, hh=6, hl=6, sl=2, sh=3, frill=True, frillc='#c87a3a', horns='rhino', hornsize=0.8,
                  c1='#6a7a4a', pat='scales', tail='thick', tails_s=0.9, extra=triceratops_horns),
 'dimetrodon': LIZ(L=12, W=4.5, H=3.5, legh=2, sail=7, sailc='#c06030', c1='#7a6a4a', jaw=2, tl=10),
 'gallimimus': DINO(L=7, W=4, H=4, legh=9, lw=1.6, nl=7, na=15, hw=2.4, hh=2.4, hl=3.5, beak=True, jaw=False, c1='#a08a5a', c2='#d8c8a0', arml=3, tl=10),
 'brachiosaurus': Q(L=18, W=9, H=9, legh=12, lw=3.2, nl=22, nw=3.5, na=12, hw=4, hh=3.5, hl=5, sl=1.5, sh=2, tail='thick', c1='#7a8a6a',
                    pat='scales', pc='#5a6a4a', belly='#a8b090'),
 'spinosaurus': DINO(L=12, W=6, H=7, legh=8, lw=2.8, nl=4, na=35, hw=4, hh=3.5, hl=8, sail=8, sailc='#b04a2a', c1='#5a6a4a', tl=14),
 't_rex': DINO(L=12, W=7, H=8, legh=9, lw=3.2, nl=3, na=30, hw=6, hh=5.5, hl=8, arml=2.5, c1='#5a5a3a', pc='#3a3a26', c2='#a8a070', tl=16),
 'velociraptor': DINO(L=8, W=4, H=4.5, legh=6, lw=1.8, nl=4, na=25, hw=3, hh=3, hl=5, feathers='#6a4a3a', c1='#8a6a4a', pat='stripes', pc='#4a3424', tl=10),
 # -------------------------------------------------- Deep Waters
 'anglerfish': FISH(L=9, W=7, H=7, lure=True, c1='#3a3a4a', pat='spots', pc='#2a2a36', teeth=True, eye='#e0e0a0', dh=1.5, hover=2.5),
 'swordfish': FISH(L=16, W=3.5, H=5, bill=9, c1='#3a4a6a', c2='#c8d0d8', c3='#3a4a6a', dh=5),
 'shark': FISH(L=18, W=5, H=5.5, nose=3, teeth=True, c1='#7a8a96', c2='#e8ecef', c3='#6a7a86', dh=5, th=7),
 'whale': FISH(L=22, W=9, H=8, nose=2, flukes=5, dh=1.5, c1='#3a4a5a', c2='#d8dce0', c3='#2a3a4a', mouth=True, er=0.7),
 'megalodon': FISH(L=20, W=7, H=7, nose=3, teeth=True, c1='#5a5e66', pat='stone', c2='#d0d4d8', c3='#4a4e56', dh=5, th=8),
 'mosasaurus': LIZ(L=16, W=5, H=4, legh=0.8, jaw=5, c1='#3a5a6a', c2='#d8dccc', pc='#2a4a5a', tl=16),
 'kraken': CUST(kraken, c1='#8a2a3a', pc='#5a1a2a', c2='#d8a0a0'),
 'plesiosaur': Q(L=14, W=8, H=6, legh=1.5, lw=4, nl=14, nw=2.5, na=30, hw=3, hh=2.5, hl=4, sl=1, sh=1.4, tail='long', c1='#3a6a6a', belly='#c8d8d0',
                 pat='spots', pc='#2a5050'),
 # -------------------------------------------------- Hell
 'mothman': BIP(bw=5, bh=7, bd=3, legh=6, lw=1.8, hs=4.5, c1='#2a2424', eye='#ff2020', glow=True, wings=True, span=9, wingc='#3a3030', wpat='feathers',
                extra=antennae_extra),
 'bunyip': Q(L=13, W=7, H=6, legh=4, hw=5.5, hh=5, hl=4.5, sl=3, sh=2.6, ears='droopy', tusks=True, c1='#3a3a2a', streak=0.3, tail='long', eye='#c0ff60', glow=True),
 'gargoyle_bat': FLY(c1='#6a6a6a', pat='stone', c3='#5a5a5a', wpat='stone', bw=4, bh=4.5, bl=4, hs=3.4, hl=3.4, ears='pointy', earsize=1.2, span=9, wl=4.5,
                     eye='#ff3020', glow=True, legs=2),
 'winged_imp': BIP(bw=4, bh=4.5, bd=3, legh=3.5, lw=1.5, hs=4.5, c1='#c03020', horns='devil', hornc='#2a2020', wings=True, span=6, wingc='#7a1a14',
                   eye='#ffe040', glow=True, mouth='#3a0a08'),
 'manticore': BIGCAT('#a8502a', mane='lion', c2='#6a2a1a', tail='scorpion', tipc='#2a2020', wings='folded', wingc='#5a2a1a', wingpat=None, eye='#ff3020', glow=True),
 'chupacabra': WOLF('#5a6a50', L=10, W=4.5, H=5, legh=6, ears='pointy', earsize=1.3, spikes=6, spikec='#3a5a2a', tail='thin', eye='#ff2020', glow=True, streak=0.2),
 'dullahan': BIP(bw=7, bh=9, bd=4, legh=8, c1='#2a2a30', pat='metal', pc='#6a6a7a', cape='#4a0a10', headless=True, extra=carried_head()),
 'cerberus': WOLF('#2a2424', heads=3, pat='lava', pc='#ff6020', eye='#ff4010', glow=True, W=7, L=12, H=6, legh=6.5, tail='thin', hw=3.6, hh=3.6, hl=3.6, sl=2.4),
 # -------------------------------------------------- Ancient Ruins
 'triple_cobra': SNK(hood=True, heads=3, c1='#c8a040', pat='scales', pc='#2a6a8a', hoodc='#2a5a8a', c2='#e8d8a0', rise=6),
 'leviathan': SNK(segs=8, sw=4, seg=4.5, rise=7, spikes=True, c1='#2a5a6a', pat='scales', pc='#5aa0a0', c2='#c8d8c0', eye='#60f0e0'),
 'microraptor': DINO(L=5, W=3, H=3, legh=3.5, lw=1, nl=2.5, na=25, hw=2.2, hh=2, hl=3, feathers='#2a3040', c1='#2a2a3a', pat='feathers', pc='#4a70a0', tl=8),
 'archaeopteryx': BIRD(c1='#5a4a3a', c3='#3a2e24', bw=5, bh=5, bl=6, legh=3, hs=3.5, beak='jaws', blen=2, beakc='#4a3a2a', tail='long', spread=True, span=7),
 'qilin': HORSE('#e0b040', '#2a8a6a', pat='scales', pc='#b07a20', horns='antlers', hornc='#e8d080', hoof='#2a2a20'),
 'sphinx': BIGCAT('#d8b070', L=13, W=6.5, H=6.5, legh=5, hc='#c89860', mane='lion', c2='#2a4aa0', c2pat='stripes', pc='#e0b030', tail='thin', eyefront=True),
 'minotaur': BIP(bw=8, bh=9, bd=5, legh=8, hs=6, c1='#5a3a26', horns='bull', hornsize=0.9, muzzle='#3a2a20', hunch=10, legc='#3a2a20', ears='side'),
 'hydra': Q(L=14, W=9, H=8, legh=5, lw=3, nl=9, nw=2.6, na=20, heads=5, hw=3, hh=2.5, hl=4, sl=1.5, sh=1.4, c1='#3a6a3a', pat='scales', pc='#2a4a2a',
            eye='#f0e040', glow=True, tail='thick', spikes=5),
 # -------------------------------------------------- Mythical Paradise
 'raiju': WOLF('#2a3a8a', pat='glow', pc='#f0f060', eye='#f0f060', glow=True, tipc='#f0f060', mane='back', c2='#f0e040'),
 'unicorn': HORSE('#f4f2ee', '#e080c0', tailc='#c080e0', horns='unicorn', hornc='#f0d860', hoof='#d8c060'),
 'pegasus': HORSE('#f8f8f8', '#c8d8f0', wings='spread', span=12, wingc='#ffffff', wingup=20),
 'simurgh': BIRD(c1='#2a7aa0', c3='#e09030', pat='feathers', pc='#f0c040', bw=6, bh=7, bl=7, legh=3, nl=4, hs=3.5, crest='plume', crestc='#40c0a0',
                 tail='plume', ts=1.2, tailc='#30a070', spread=True, span=10),
 'amphiptere': SNK(wings=True, c1='#4aa060', pat='scales', pc='#e0c040', segs=7, rise=5, span=10, c3='#70c080'),
 'wyvern': DINO(L=10, W=6, H=6, legh=6, nl=6, na=30, hw=4, hh=3.5, hl=6, c1='#7a2a2a', pc='#4a1a1a', tl=14, spikes=5, span=12, wingc='#5a1a1a',
                extra=wyvern_wings),
 'dragon': DRAGON('#b02020', pc='#6a1010', belly='#e8b060', wingc='#8a1818'),
 'phoenix': BIRD(c1='#e04010', pat='lava', pc='#ffd020', c3='#ff8020', crest='fire', tail='plume', tailc='#ffb020', spread=True, span=10, eye='#ffff80',
                 glow=True, beakc='#ffd040', bw=6, bh=7, bl=7, legh=3, hs=4),
 # -------------------------------------------------- Shadow Realm
 'black_cat': CAT('#1a1a1e', L=8, W=3.5, H=3.5, legh=4, lw=1.2, hw=3.6, hh=3.2, hl=3, sl=0.8, eye='#e0d020', glow=True),
 'cursed_raven': BIRD(c1='#141418', c3='#202028', beak='long', blen=2.5, beakc='#2a2a2a', eye='#d02020', glow=True, pat='feathers', pc='#5a2a7a', legc='#2a2a2a'),
 'cursed_owl': BIRD(c1='#2a2030', c3='#2a2030', facedisc='#3a2a4a', eye='#a020f0', crest='tufts', crestc='#2a2030', bw=7, bh=9, bl=6, legh=1.5, hs=7,
                    beak='short', beakc='#2a2a2a', pat='feathers', pc='#5a3a7a', legc='#5a5050'),
 'shadow_wolf': WOLF('#1a1a24', pat='glow', pc='#6a3aa0', eye='#c060ff', glow=True, tipc='#6a3aa0'),
 'phantom_dog': WOLF('#b8c8e0', alpha=170, eye='#80e0ff', glow=True),
 'hellhound': WOLF('#2a1a1a', pat='lava', pc='#ff5010', eye='#ff6020', glow=True, spikes=5, spikec='#3a2a2a', tail='thin', tipc='#ff6020'),
 'shadow_demon': BIP(bw=9, bh=10, bd=5, legh=8, hs=6, c1='#141018', pat='glow', pc='#7a2aa0', horns='devil', hornc='#2a1a2a', eye='#ff30ff', glow=True,
                     wings=True, span=10, wingc='#1a1020'),
 'nightmare': HORSE('#141416', '#ff4a10', c2pat='lava', pc='#ffd020', eye='#ff3010', glow=True, hoof='#3a1a10', tailpat='lava'),
 # -------------------------------------------------- Harvest Fields
 'raven': BIRD(c1='#18181c', c3='#22222a', beak='long', blen=2.2, beakc='#2a2a2a', pat='feathers', pc='#3a3a6a', legc='#2a2a2a'),
 'zombie_crow': BIRD(c1='#3a4a3a', pat='feathers', pc='#6a8a4a', c3='#2a3a2a', eye='#a0ff60', glow=True, beak='long', beakc='#5a5a40', legc='#5a5a40'),
 'scarecrow': SCARECROW('#6a5a8a'),
 'witchs_cat': CAT('#1e1e22', eye='#60ff60', glow=True, extra=witch_hat()),
 'jack_o_lantern': BIP(bw=5, bh=6, bd=3, legh=5, lw=1.6, hs=7, hc='#e07a1a', hpat='stripes', pc='#b0561a', c1='#3a5a2a', eye='#ffd040', glow=True,
                       mouth='#ffd040', aw=1.6),
 'witch': BIP(bw=6, bh=8, bd=4, legh=6, hs=5.5, hc='#7ab070', hpat=None, c1='#3a2a4a', hat=('witch', '#2a1a3a'), muzzle='#6aa060', mouth='#2a1a10', legc='#2a1a2a'),
 'pumpkin_golem': BIP(bw=10, bh=10, bd=7, legh=7, hs=8, hc='#e07a1a', hpat='stripes', pc='#b0561a', c1='#4a6a2a', pat='stripes', eye='#ffcf40', glow=True,
                      mouth='#ffcf40', legc='#3a5a22', aw=3.2),
 'headless_horseman': HORSE('#1a1a1a', '#3a1010', eye='#ff4010', glow=True, extra=rider()),
 # -------------------------------------------------- Phantom Harbor
 'ghost': GHO(kind='ghost', c1='#e8eef8', alpha=190, w=8, h=10),
 'poltergeist': GHO(kind='ghost', c1='#c0e0f0', alpha=170, pat='glow', pc='#80c0ff', w=6, h=8),
 'wraith': GHO(kind='ghost', c1='#2a2a3a', alpha=220, eye='#60f0ff', w=7, h=12, extra=crown_on('body', '#3a3a50')),
 'specter': GHO(kind='ghost', c1='#a0c8ff', alpha=160, pat='glow', pc='#ffffff', w=7, h=11),
 'banshee': GHO(kind='ghost', c1='#e0e8f0', alpha=180, w=7, h=12, mouthc='#202030'),
 'ghostly_horse': HORSE('#c8dcf0', '#e8f4ff', alpha=170, eye='#80e0ff', glow=True),
 'lich': BIP(bw=6, bh=9, bd=4, legh=7, hs=5, hc='#e8e4d8', hpat=None, c1='#3a2a5a', cape='#2a1a4a', eye='#60f0ff', glow=True, hat=('crown', '#e8c040'),
             legc='#3a2a5a', mouth='#2a2a2a'),
 'ghost_pirate': BIP(bw=7, bh=8, bd=4, legh=7, hs=5.5, c1='#3a4a5a', alpha=200, hat=('pirate', '#1a1a1a'), eye='#80ffe0', glow=True, hc='#a8c8c0', hpat=None),
 # -------------------------------------------------- Nuclear Wasteland
 'reactor_hound': WOLF('#3a3e3a', pat='metal', pc='#80ff40', eye='#80ff40', glow=True, spikes=5, spikec='#60e030', tipc='#80ff40'),
 'uranium_stag': DEER('#5a6a4a', pat='glow', pc='#80ff40', hornc='#80ff40', eye='#80ff40', glow=True),
 'barrel_brute': BIP(bw=10, bh=10, bd=8, legh=6, hs=6, c1='#d8c020', pat='metal', pc='#2a2a2a', hc='#4a5a3a', hpat=None, eye='#80ff40', glow=True, legc='#3a3a30'),
 'sludge_mimic': GHO(kind='slime', c1='#5aa030', alpha=200, c2='#c0ff40', pc='#e0ff80', eye='#103010', w=10, h=9),
 'reactor_golem': BIP(bw=11, bh=11, bd=7, legh=8, hs=7, c1='#7a7e84', pat='metal', pc='#80ff40', eye='#80ff40', glow=True, extra=glow_core()),
 'siren_spire': GHO(kind='spire', w=6, h=14, c1='#3a4a5a', c2='#5a7a9a', c3='#80ffff', pat='glow', pc='#80ffff', hover=0.5),
 'glassback_colossus': Q(L=16, W=10, H=9, legh=7, lw=3.5, hw=7, hh=6, hl=5, sl=2, sh=3, c1='#5a5a4a', pat='stone', spikes=7, spikec='#b0fff0',
                         ears='side', earsize=0.8, tail='stub', eye='#a0fff0', glow=True),
 'isotope_angel': GHO(kind='ghost', c1='#e0ffe0', alpha=200, pat='glow', pc='#80ff40', w=6, h=10, eye='#40a020', extra=multi(angel_wings('#f0fff0'), halo('#a0ff60'))),
 'ferro_wyrm': SNK(c1='#6a6a70', pat='metal', pc='#ff6020', segs=8, spikes=True, spikec='#a0a0a8', eye='#ff6020'),
 'rad_scarecrow': SCARECROW('#4a5a3a', pat='glow', pc='#80ff40', hat=('straw', '#8aa060'), eye='#80ff40', glow=True),
 'meltdown_idol': BIP(bw=10, bh=10, bd=6, legh=6, hs=7, c1='#4a4a40', pat='lava', pc='#80ff40', eye='#a0ff60', glow=True, mouth='#80ff40'),
 'waste_harvester': BIP(bw=10, bh=10, bd=6, legh=8, hs=6, c1='#5a5a3a', pat='metal', pc='#e0c020', hc='#3a3a2a', hpat=None, eye='#ff4020', glow=True, extra=scythes),
 # -------------------------------------------------- Cursed Carnival
 'vampire_bat': FLY(c1='#2a1418', c3='#4a1820', bw=4, bh=4.5, bl=4, hs=3.4, hl=3.4, ears='pointy', earsize=1.3, span=9, wl=4.5, eye='#ff2020', glow=True),
 'harlequin_hyena': WOLF('#e8e0f0', L=10, H=5.5, legh=6, ears='round', pat='plaid', pc='#c02060', face='#ffffff', eye='#a020a0', mane='back', c2='#2a2a2a'),
 'silverback_gorilla': GORILLA('#2a2828', extra=silver_back),
 'black_panther': BIGCAT('#141418', L=11, W=5, H=5, legh=5.5, pat='rosettes', pc='#0a0a0c', eye='#40e060', glow=True),
 'marionette_mantis': CUST(mantis, c1='#7ab040', pc='#4a7a2a', c2='#c8e080', strings=True, wings='#a0c060'),
 'ironhide_rhino': Q(L=16, W=10, H=9, legh=6, lw=3.5, hw=6.5, hh=6, hl=5, sl=3, sh=3.5, horns='rhino', hornsize=1.4, c1='#6a6e74', pat='metal', pc='#9aa0a8',
                     ears='side', earsize=0.8, tail='thin', tipc='#3a3a3a'),
 'phantom_tiger': BIGCAT('#c8d8f0', alpha=180, pat='stripes', pc='#4060a0', eye='#60c0ff', glow=True, tailpat='stripes'),
 'spectral_mammoth': ELEPHANT('#b8d0f0', pat=None, alpha=170, eye='#80e0ff', glow=True, ears='side', earsize=1.0, hump=3, trunk=10),
 'nightmare_griffin': GRIFFIN('#2a2030', '#3a2a4a', '#1a1020', eye='#ff2060', glow=True, beakc='#a0a0a0'),
 'circus_chimera': BIGCAT('#d0a040', mane='lion', c2='#c02040', pat='spots', pc='#8a5a20', tail='scorpion', tipc='#3a8a3a', extra=goat_head_back),
 'ringmaster_revenant': BIP(bw=6, bh=9, bd=4, legh=7, hs=5, hc='#d8d4c8', hpat=None, c1='#b01020', legc='#1a1a1a', hat=('top', '#1a1a1a'), eye='#ffd040',
                            glow=True, cape='#1a1a1a', mouth='#2a2a2a'),
 'dreadmane_behemoth': Q(L=18, W=11, H=10, legh=7, lw=4, hw=7, hh=7, hl=6, sl=3, sh=3.5, mane='lion', c2='#3a0a1a', horns='bull', c1='#2a2028', pat='lava',
                         pc='#ff2040', eye='#ff2040', glow=True, tusks=True, tail='thick', tails_s=0.8),
 # -------------------------------------------------- Eclipse Kingdom
 'sunspot_jerboa': HOP(c1='#e0b060', pat='spots', pc='#a05a20', earlen=6, tufttail=True, taillen=2, tuftc='#f0e0c0'),
 'crescent_ibis': BIRD(c1='#f0f0f8', c3='#c0c8e8', bw=5, bh=6, bl=7, legh=6, nl=6, na=10, hs=3, beak='curved', blen=5, beakc='#2a2a3a', legc='#2a2a3a',
                       extra=crescent_moon),
 'lantern_pangolin': Q(L=10, W=5.5, H=4.5, legh=2.5, hw=3, hh=2.8, hl=3, sl=3, sh=1.5, sw=1.5, c1='#8a6a3a', pat='scales', pc='#f0c040', tail='thick',
                       tails_s=0.6, extra=lantern_tail, eye='#f0c040'),
 'crown_ibex': Q(L=10, W=5, H=6, legh=6.5, lw=1.8, hw=4, hh=4, hl=4.5, sl=1.5, sh=2.2, ears='side', earsize=0.7, horns='ibex', hornc='#e8c040',
                 c1='#a88860', tail='stub', hoof='#3a3a3a', extra=crown_on()),
 'moondial_ram': Q(L=11, W=7, H=7, legh=5, hw=4, hh=4, hl=4, sl=1.5, sh=2, horns='ram', hornc='#c8c8e0', c1='#e8e4f0', streak=0.2, pat='glow', pc='#a0a0ff',
                   hc='#3a3a5a', hpat=None, tail='stub', hoof='#2a2a3a'),
 'orrery_crane': BIRD(c1='#e8e8f0', c3='#2a2a3a', bw=5, bh=6, bl=7, legh=9, nl=8, na=8, hs=2.8, beak='long', blen=5, crest='crown', legc='#2a2a3a',
                      extra=orrery),
 'veilwing_lynx': CAT('#8a7aa0', pat='spots', pc='#4a3a6a', earsize=1.6, earc='#2a2030', wings='folded', wingc='#c0b0e0', wingpat='feathers', tail='stub', L=11, W=5, H=5),
 'gilded_hippocampus': HORSE('#e8c050', '#2aa0a0', pat='scales', pc='#b08020', extra=mutant_tail_fish),
 'corona_salamander': LIZ(L=10, W=4, H=2.5, legh=1.2, c1='#e05a10', pat='lava', pc='#ffd020', gills=True, gillc='#ffb020', eye='#ffff80', glow=True),
 'royal_lamassu': Q(L=15, W=8, H=8, legh=9, lw=2.8, hw=5, hh=5.5, hl=4.5, hc='#c89a6a', hpat=None, c1='#d8b060', pat='feathers', wings='spread', span=11,
                    wingc='#e8c860', tail='thin', tipc='#2a1a10', hoof='#3a2a1a', extra=lamassu_extra, eyefront=True),
 'crownbreak_aurochs': BOVINE('#2a1e1a', hornsize=1.4, hornc='#e8c040', pat='glow', pc='#e8c040'),
 'eclipse_dragon': DRAGON('#1a1a24', pat='galaxy', pc='#e8a020', wingc='#2a2030', eye='#ffd040'),
 # -------------------------------------------------- Starfall Heights
 'stardust_marmot': Q(L=8, W=5, H=5, legh=2, lw=1.6, hw=4, hh=3.8, hl=3.2, sl=1.2, sh=2, ears='round', earsize=0.8, tail='bushy', tails_s=0.6,
                      c1='#a08a6a', pat='glow', pc='#e0e8ff', belly='#d8c8a8'),
 'meteor_armadillo': Q(L=10, W=6, H=5, legh=2, hw=3, hh=3, hl=3, sl=2.5, sh=1.6, ears='pointy', earsize=0.6, c1='#5a4a4a', pat='lava', pc='#ff8020',
                       tail='thick', tails_s=0.5),
 'comet_hare': HOP(c1='#d8e0f8', pat='glow', pc='#80c0ff', tufttail=True, taillen=2.4, tuftc='#a0e0ff', eye='#4080ff'),
 'nebula_axolotl': LIZ(L=9, W=4, H=2.5, legh=1, gills=True, gillc='#ff60c0', c1='#4a2a8a', pat='galaxy', pc='#e060c0', eye='#101018'),
 'orbit_tortoise': TUR(L=13, W=11, H=5, c1='#3a3a6a', pat='galaxy', pc='#8060e0', c2='#5a5a7a', extra=tortoise_ring),
 'aurora_moth': FLY(c1='#d8d0f0', c3='#60e0c0', wpat='galaxy', wpc='#c060e0', bw=3, bh=3, bl=5, hs=2.5, hl=2.5, antennae=True, wing2=True, c4='#c060e0',
                    span=7, span2=5, wl=4, eye='#202020'),
 'constellation_stag': DEER('#1a2040', pat='galaxy', pc='#4a60c0', hornc='#e0f0ff', eye='#ffffff', glow=True),
 'gravity_manta': FLY(c1='#1a2a4a', pat='galaxy', pc='#6080e0', c2='#e0e8f0', c3='#1a2a4a', wpat='galaxy', wpc='#6080e0', bw=8, bh=2, bl=8, hs=6, hl=2,
                      hhf=0.5, span=10, wl=7, tail='thin', ts=1.5, hover=6, wingup=5),
 'quasar_jaguar': BIGCAT('#1a1a30', pat='rosettes', pc='#60c0ff', eye='#60c0ff', glow=True),
 'starforged_griffin': GRIFFIN('#3a3a5a', '#e8e8f8', '#c0c8f0', pat='galaxy', pc='#e0c040', beakc='#e8c040'),
 'supernova_lion': BIGCAT('#f0c040', pat='glow', pc='#ffffff', mane='lion', c2='#ff6020', c2pat='lava', eye='#ffff80', glow=True),
 'galaxy_leviathan': SNK(segs=8, sw=4, seg=4.5, rise=7, spikes=True, spikec='#e0c0ff', c1='#1a1440', pat='galaxy', pc='#a060f0', c2='#3a2a70', eye='#ffffff'),
}
