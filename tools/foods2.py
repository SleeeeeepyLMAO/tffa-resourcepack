"""All 54 TFFA foods as 3D item models. FOOD_ITEMS: food id -> vanilla item it replaces."""
import numpy as np
from core import Model, Mat, hexc, vnoise, fbm
from arch import M, _pattern
import foods as f1

def mk(mid):
    return Model(mid, den=2)

def ball(m, c, r=4.0, cy=7.0, mat=None, name='ball'):
    mat = mat or M(c, grain=0.06)
    m.box(name + 'c', [8 - r, cy - r, 8 - r * 0.7], [8 + r, cy + r, 8 + r * 0.7], mat)
    m.box(name + 'x', [8 - r * 0.7, cy - r * 0.7, 8 - r], [8 + r * 0.7, cy + r * 0.7, 8 + r], mat)
    m.box(name + 'y', [8 - r * 0.7, cy - r * 0.85, 8 - r * 0.7], [8 + r * 0.7, cy + r * 1.05, 8 + r * 0.7], mat)
    return mat

def stem(m, y, c='#5a3b1e', leaf=None):
    m.box('stem', [7.6, y, 7.6], [8.4, y + 2.0, 8.4], M(c))
    if leaf:
        m.box('leaf', [8.4, y + 0.5, 7.6], [11.0, y + 1.0, 9.0], M(leaf), rot=('z', 22.5, [8.4, y + 0.5, 8]))

def layer_cake(m, cols, w=10.0, h=2.2, top=None, glow=None):
    y = 1.0
    for i, c in enumerate(cols):
        ww = w - i * 1.2
        m.box(f'l{i}', [8 - ww / 2, y, 8 - ww / 2], [8 + ww / 2, y + h, 8 + ww / 2], M(c, 'glow' if glow else None, glow))
        y += h
    if top:
        m.box('topper', [7.0, y, 7.0], [9.0, y + 2.0, 9.0], M(top, 'glow', '#ffffff'))
    return y

def donut(m, c, icing, sprinkle=None, glow=None):
    dm = M(c, grain=0.07); im = M(icing, 'spots' if sprinkle else ('glow' if glow else None), sprinkle or glow)
    for n, (lo, hi) in enumerate((([3, 4, 3], [13, 7, 6]), ([3, 4, 10], [13, 7, 13]), ([3, 4, 6], [6, 7, 10]), ([10, 4, 6], [13, 7, 10]))):
        m.box(f'd{n}', lo, hi, dm, uvkey=f'd{n}')
        m.box(f'i{n}', [lo[0] + 0.3, 7, lo[2] + 0.3], [hi[0] - 0.3, 7.8, hi[2] - 0.3], im, uvkey=f'i{n}')

def drumstick(m, c, bone='#f0e8d8', glaze=None):
    mt = M(c, 'glow' if glaze else None, glaze, grain=0.1)
    m.box('meat', [5.0, 3.0, 5.5], [11.0, 9.0, 11.5], mt)
    m.box('meat2', [6.0, 2.0, 6.5], [10.0, 10.0, 10.5], mt)
    m.box('bone', [7.3, 8.5, 7.3], [8.7, 13.0, 8.7], M(bone))
    m.box('knob', [6.6, 12.5, 6.8], [9.4, 14.0, 9.2], M(bone))

def slab(m, c, fat=None, w=11, h=3, d=8, pat=None, pc=None, name='slab'):
    m.box(name, [8 - w / 2, 2, 8 - d / 2], [8 + w / 2, 2 + h, 8 + d / 2], M(c, pat, pc, grain=0.1))
    if fat:
        m.box(name + 'fat', [8 - w / 2 - 0.3, 2.3, 8 + d / 2 - 1.2], [8 + w / 2 + 0.3, 2 + h - 0.3, 8 + d / 2 + 0.3], M(fat))

def bowl(m, soup, rim='#d8c8a8', bits=None):
    bm = M(rim, grain=0.05)
    m.box('base', [5, 1, 5], [11, 3, 11], bm)
    m.box('wall', [3.5, 3, 3.5], [12.5, 7, 12.5], bm)
    m.box('soup', [4.3, 7, 4.3], [11.7, 7.4, 11.7], M(soup, 'spots' if bits else None, bits))

def mug(m, drink, cup='#8a5a2a', foam=None):
    cm = M(cup)
    m.box('cup', [5, 1, 5], [11, 10, 11], cm)
    m.box('drink', [5.4, 10, 5.4], [10.6, 10.4, 10.6], M(drink))
    m.box('handle', [11, 3.5, 7.2], [13, 8, 8.8], cm)
    if foam: m.box('foam', [5.2, 10.4, 5.2], [10.8, 11.4, 10.8], M(foam))

def crystal(m, c, glow='#ffffff', h=12):
    gm = M(c, 'glow', glow)
    m.box('c1', [6, 1, 6], [10, 1 + h, 10], gm, rot=('y', 22.5, [8, 1, 8]))
    m.box('c2', [4, 1, 7], [7, 1 + h * 0.6, 10], gm, rot=('z', 22.5, [5.5, 1, 8.5]))
    m.box('c3', [9.5, 1, 5.5], [12, 1 + h * 0.5, 8.5], gm, rot=('z', -22.5, [10.5, 1, 7]))

FOODS = {}
def food(fid, item):
    def deco(fn):
        FOODS[fid] = (item, fn)
        return fn
    return deco

@food('carrot', 'carrot')
def _carrot(): return f1.carrot()
@food('apple', 'apple')
def _apple(): return f1.apple()
@food('banana', 'yellow_dye')
def _banana(): return f1.banana()
@food('toast', 'cookie')
def _toast(): return f1.toast()

@food('orange', 'orange_dye')
def orange():
    m = mk('orange'); ball(m, '#f08a1a', 4.0, mat=M('#f08a1a', 'spots', '#d87010', grain=0.05)); stem(m, 11.0, leaf='#4f9a2e'); return m

@food('pear', 'kelp')
def pear():
    m = mk('pear'); mt = M('#b8c840', 'spots', '#8a9a30', grain=0.05)
    ball(m, None, 4.0, 5.5, mat=mt); m.box('top', [6.0, 9.0, 6.0], [10.0, 12.5, 10.0], mt); stem(m, 12.5, leaf='#5a9a2e'); return m

@food('cheese', 'honeycomb')
def cheese():
    m = mk('cheese')
    def holes(p, n, f, b, c):
        h = vnoise(p, 1.2, 9) > 0.72; c = c.copy(); c[h] = c[h] * 0.72; return c
    cm = Mat('#f2c84a', '#d8a830', '#ffe080', grain=0.05, seed=91, fn=holes)
    m.box('wedge', [3, 1, 4], [13, 7, 12], cm)
    m.box('wedge2', [3, 7, 4], [9, 9, 12], cm)
    return m

@food('bread_loaf', 'bread')
def bread():
    m = mk('bread_loaf'); cr = M('#b8742e', 'stripes', '#8a501a', grain=0.08)
    m.box('loaf', [3, 1, 5], [13, 7, 11], cr); m.box('dome', [4, 7, 5.5], [12, 9, 10.5], cr); return m

@food('watermelon', 'melon_slice')
def watermelon():
    m = mk('watermelon')
    m.box('rind', [2, 1, 6.5], [14, 3, 9.5], M('#3a8a2a', 'stripes', '#2a5a1a'))
    flesh = M('#e8384a', 'spots', '#1a1010', grain=0.05)
    m.box('flesh', [3, 3, 6.7], [13, 7, 9.3], flesh); m.box('flesh2', [5, 7, 6.7], [11, 10, 9.3], flesh); return m

@food('croissant', 'pumpkin_pie')
def croissant():
    m = mk('croissant'); cm = M('#d89a40', 'stripes', '#a86a20', grain=0.06)
    m.box('mid', [5, 1, 5], [11, 6, 11], cm)
    m.box('left', [2, 1, 6], [5.5, 4.5, 10], cm, rot=('y', 22.5, [5, 1, 8]))
    m.box('right', [10.5, 1, 6], [14, 4.5, 10], cm, rot=('y', -22.5, [11, 1, 8])); return m

@food('chocolate', 'cocoa_beans')
def chocolate():
    m = mk('chocolate'); ch = M('#5a2e18', grain=0.04)
    for i in range(3):
        for j in range(2):
            m.box(f'sq{i}{j}', [3 + i * 3.4, 1, 4 + j * 4.2], [6.1 + i * 3.4, 3, 7.9 + j * 4.2], ch, uvkey='sq')
    m.box('base', [3, 0.5, 4], [13.2, 1.2, 12.3], ch)
    m.box('wrap', [3, 0.5, 9], [13.2, 2.4, 12.5], M('#c02a2a')); return m

@food('mushroom', 'red_mushroom')
def mushroom():
    m = mk('mushroom')
    m.box('stalk', [6.5, 1, 6.5], [9.5, 7, 9.5], M('#efe6d2'))
    cap = M('#d02a20', 'spots', '#ffffff', grain=0.05)
    m.box('cap', [3, 7, 3], [13, 10, 13], cap); m.box('cap2', [5, 10, 5], [11, 12, 11], cap); return m

@food('bacon', 'porkchop')
def bacon():
    m = mk('bacon'); st = M('#c8504a', 'stripes', '#f0c8b0', grain=0.08)
    m.box('strip1', [2, 2, 6], [14, 3, 10], st, rot=('z', 12.0, [8, 2.5, 8]))
    m.box('strip2', [3, 4, 5.5], [13, 5, 9.5], st, rot=('z', -12.0, [8, 4.5, 8])); return m

@food('burger', 'cooked_rabbit')
def burger():
    m = mk('burger')
    bun = M('#d89040', 'spots', '#f8f0d8', grain=0.05)
    m.box('bot', [3, 1, 3], [13, 3, 13], M('#d89040'))
    m.box('patty', [2.6, 3, 2.6], [13.4, 5, 13.4], M('#5a3018', grain=0.15))
    m.box('cheese', [2.4, 5, 2.4], [13.6, 5.6, 13.6], M('#f8c030'))
    m.box('lettuce', [2.2, 5.6, 2.2], [13.8, 6.2, 13.8], M('#5aa83a'))
    m.box('top', [3, 6.2, 3], [13, 9, 13], bun); m.box('dome', [4, 9, 4], [12, 10.5, 12], bun); return m

@food('shank', 'cooked_chicken')
def shank():
    m = mk('shank'); drumstick(m, '#b8682a'); return m

@food('fillet', 'cooked_salmon')
def fillet():
    m = mk('fillet'); slab(m, '#f08a6a', w=12, h=3, d=6, pat='stripes', pc='#f8c8b0')
    m.box('skin', [2, 1.5, 4.8], [14, 2.1, 11.2], M('#8a8a90')); return m

@food('steak', 'cooked_beef')
def steak():
    m = mk('steak'); slab(m, '#8a3a22', fat='#f0e0c0', pat='stripes', pc='#5a2010')
    m.box('bone', [7, 5, 4], [9, 5.6, 12], M('#f0e8d8')); return m

@food('royal_steak', 'cooked_mutton')
def royal_steak():
    m = mk('royal_steak'); slab(m, '#7a2a1a', fat='#f0e0c0', pat='stripes', pc='#4a1408')
    m.box('crown', [6, 5, 6], [10, 7, 10], M('#e8c040', grain=0.02)); return m

@food('golden_apple', 'glistering_melon_slice')
def golden_apple():
    m = mk('golden_apple'); ball(m, None, 4.0, mat=M('#f0c030', 'glow', '#fff8b0', grain=0.04)); stem(m, 11.0, leaf='#7ac040'); return m

@food('crystal_melon', 'prismarine_shard')
def crystal_melon():
    m = mk('crystal_melon'); ball(m, None, 4.5, 6.5, mat=M('#60e0d0', 'glow', '#ffffff', grain=0.03))
    m.box('stripes', [3.4, 2.0, 7.6], [12.6, 11.0, 8.4], M('#30a090')); return m

@food('ember_bacon', 'magma_cream')
def ember_bacon():
    m = mk('ember_bacon'); st = M('#c03a1a', 'lava', '#ffd020')
    m.box('strip1', [2, 2, 6], [14, 3, 10], st, rot=('z', 12.0, [8, 2.5, 8]))
    m.box('strip2', [3, 4, 5.5], [13, 5, 9.5], st, rot=('z', -12.0, [8, 4.5, 8])); return m

@food('lava_steak', 'fire_charge')
def lava_steak():
    m = mk('lava_steak'); slab(m, '#3a1a10', pat='lava', pc='#ff6010'); return m

@food('elder_strawberry', 'sweet_berries')
def elder_strawberry():
    m = mk('elder_strawberry'); mt = M('#d01a3a', 'spots', '#f8e060', grain=0.05)
    m.box('b1', [4, 2, 4], [12, 8, 12], mt); m.box('b2', [5, 0.5, 5], [11, 2, 11], mt); m.box('tip', [6.5, -0.5, 6.5], [9.5, 0.5, 9.5], mt)
    m.box('leaves', [3.5, 8, 3.5], [12.5, 9, 12.5], M('#3a8a2a')); m.box('stem', [7.5, 9, 7.5], [8.5, 11, 8.5], M('#3a8a2a')); return m

@food('phoenix_fillet', 'blaze_rod')
def phoenix_fillet():
    m = mk('phoenix_fillet'); slab(m, '#f07a20', w=12, h=3, d=6, pat='lava', pc='#ffe060')
    m.box('feather', [7, 5, 7], [9, 11, 8], M('#ff4a10', 'glow', '#ffd040'), rot=('z', 22.5, [8, 5, 7.5])); return m

@food('star_jelly', 'slime_block')
def star_jelly():
    m = mk('star_jelly'); jm = M('#a060f0', 'glow', '#ffffff', grain=0.03); jm.alpha = 200
    m.box('jelly', [3.5, 1, 3.5], [12.5, 8, 12.5], jm); m.box('top', [5, 8, 5], [11, 10, 11], jm)
    m.box('star', [7, 10, 7], [9, 12, 9], M('#ffe040', 'glow', '#ffffff')); return m

@food('dragons_apple', 'enchanted_golden_apple')
def dragons_apple():
    m = mk('dragons_apple'); ball(m, None, 4.2, mat=M('#c01a1a', 'scales', '#ffb020', grain=0.04))
    m.box('hornL', [5, 10.5, 7.4], [6.2, 13, 8.6], M('#f0d060'), rot=('z', 22.5, [5.6, 10.5, 8]))
    m.box('hornR', [9.8, 10.5, 7.4], [11, 13, 8.6], M('#f0d060'), rot=('z', -22.5, [10.4, 10.5, 8])); return m

@food('starlight_donut', 'glowstone_dust')
def starlight_donut():
    m = mk('starlight_donut'); donut(m, '#d8a060', '#30306a', sprinkle='#ffffa0'); return m

@food('glowshroom', 'glow_berries')
def glowshroom():
    m = mk('glowshroom')
    m.box('stalk', [6.5, 1, 6.5], [9.5, 7, 9.5], M('#e0f0e8'))
    cap = M('#40e0c0', 'glow', '#e0fff8', grain=0.04)
    m.box('cap', [3, 7, 3], [13, 10, 13], cap); m.box('cap2', [5, 10, 5], [11, 12, 11], cap); return m

@food('sundae_tower', 'snowball')
def sundae():
    m = mk('sundae_tower')
    m.box('cup', [5, 1, 5], [11, 4, 11], M('#e0e8f0')); m.box('cup2', [4, 4, 4], [12, 6, 12], M('#e0e8f0'))
    for i, c in enumerate(('#f8f0e0', '#f0a0c0', '#7a4a2a')):
        r = 3.8 - i * 0.6
        m.box(f's{i}', [8 - r, 6 + i * 2.8, 8 - r], [8 + r, 8.8 + i * 2.8, 8 + r], M(c))
    m.box('cherry', [7, 14.4, 7], [9, 16.4, 9], M('#d01a2a')); return m

@food('golden_corn', 'dried_kelp')
def golden_corn():
    m = mk('golden_corn')
    m.box('cob', [6, 1, 6], [10, 14, 10], M('#f0c830', 'spots', '#c89a10', grain=0.05))
    lf = M('#8ab040')
    m.box('husk1', [5, 0.5, 7], [6.2, 8, 9], lf, rot=('z', 15.0, [6, 0.5, 8]))
    m.box('husk2', [9.8, 0.5, 7], [11, 8, 9], lf, rot=('z', -15.0, [10, 0.5, 8])); return m

@food('roast_turkey', 'rabbit_stew')
def roast_turkey():
    m = mk('roast_turkey'); tm = M('#b8682a', grain=0.1)
    m.box('plate', [1.5, 0, 1.5], [14.5, 1, 14.5], M('#f0f0f0'))
    m.box('body', [4, 1, 3.5], [12, 7, 12.5], tm); m.box('top', [5, 7, 4.5], [11, 8.5, 11.5], tm)
    for sx in (-1, 1):
        x = 8 + sx * 4.5
        m.box(f'leg{sx}', [x - 1, 4, 11], [x + 1, 6, 14], tm, uvkey='leg')
        m.box(f'bone{sx}', [x - 0.5, 4.5, 14], [x + 0.5, 5.5, 15.5], M('#f0e8d8'), uvkey='bone')
    return m

@food('caramel_apple', 'honey_bottle')
def caramel_apple():
    m = mk('caramel_apple'); ball(m, None, 3.8, 6.0, mat=M('#c8782a', grain=0.04))
    m.box('drip', [3.8, 4.5, 5], [12.2, 6.5, 11], M('#a85a1a'))
    m.box('stick', [7.5, 9.5, 7.5], [8.5, 15, 8.5], M('#e8d0a0')); return m

@food('candy_corn', 'beetroot')
def candy_corn():
    m = mk('candy_corn')
    m.box('base', [4, 1, 6], [12, 5, 10], M('#f8c020')); m.box('mid', [5, 5, 6.2], [11, 9, 9.8], M('#f08020'))
    m.box('tip', [6.5, 9, 6.5], [9.5, 12, 9.5], M('#fafaf0')); return m

@food('hot_cider', 'mushroom_stew')
def hot_cider():
    m = mk('hot_cider'); mug(m, '#c8782a', '#8a5a2a')
    m.box('cinnamon', [8, 9, 7], [9, 14, 8], M('#7a4a2a'), rot=('z', 22.5, [8.5, 9, 7.5])); return m

@food('golden_pumpkin', 'pumpkin')
def golden_pumpkin():
    m = mk('golden_pumpkin'); pm = M('#f0c030', 'stripes', '#c89010', grain=0.04)
    m.box('body', [2.5, 1, 3.5], [13.5, 9, 12.5], pm); m.box('body2', [3.5, 1, 2.5], [12.5, 9, 13.5], pm)
    m.box('stem', [7.2, 9, 7.2], [8.8, 11.5, 8.8], M('#6a8a2a')); return m

@food('ghost_chowder', 'beetroot_soup')
def ghost_chowder():
    m = mk('ghost_chowder'); bowl(m, '#e8f0f8', '#8090a0', bits='#a0c0e0')
    gm = M('#f0f8ff'); gm.alpha = 190
    m.box('ghost', [6.5, 7.4, 6.5], [9.5, 11.5, 9.5], gm)
    m.decal([7.3, 10.3, 6.5], [0.4, 0.5, 0.3], '#202030', groups=['ghost']); m.decal([8.7, 10.3, 6.5], [0.4, 0.5, 0.3], '#202030', groups=['ghost'])
    return m

@food('calamari_rings', 'ink_sac')
def calamari():
    m = mk('calamari_rings'); rm = M('#e8b060', 'spots', '#c08030', grain=0.1)
    for i, (x, z) in enumerate(((5, 6), (10, 6), (7.5, 10.5))):
        for n, (lo, hi) in enumerate((([x - 2.5, 1, z - 2.5], [x + 2.5, 3, z - 1.3]), ([x - 2.5, 1, z + 1.3], [x + 2.5, 3, z + 2.5]),
                                      ([x - 2.5, 1, z - 1.3], [x - 1.3, 3, z + 1.3]), ([x + 1.3, 1, z - 1.3], [x + 2.5, 3, z + 1.3]))):
            m.box(f'r{i}{n}', lo, hi, rm, uvkey=f'rn{n}')
    return m

@food('phantom_lobster', 'tropical_fish')
def phantom_lobster():
    m = mk('phantom_lobster'); lm = M('#a0c8f0', 'glow', '#ffffff'); lm.alpha = 210
    m.box('body', [6, 1, 3], [10, 4, 12], lm); m.box('tail', [6.5, 1, 12], [9.5, 3, 15], lm)
    m.box('clawL', [2.5, 1, 0.5], [5.5, 3.5, 4], lm, uvkey='claw'); m.box('clawR', [10.5, 1, 0.5], [13.5, 3.5, 4], lm, uvkey='claw')
    m.decal([6, 3.4, 4], 0.45, '#103050', groups=['body']); m.decal([10, 3.4, 4], 0.45, '#103050', groups=['body']); return m

@food('toxic_donut', 'fermented_spider_eye')
def toxic_donut():
    m = mk('toxic_donut'); donut(m, '#7a5a3a', '#80ff40', glow='#e0ff80'); return m

@food('mutant_melon', 'melon')
def mutant_melon():
    m = mk('mutant_melon'); ball(m, None, 5.0, 6.5, mat=M('#4aa02a', 'glow', '#c0ff40', grain=0.06))
    m.decal([3.0, 8.0, 6.5], [0.4, 0.8, 0.8], '#ff3020', groups=['ballc']); m.decal([3.0, 8.0, 9.5], [0.4, 0.8, 0.8], '#ff3020', groups=['ballc'])
    return m

@food('atomic_pizza', 'spider_eye')
def atomic_pizza():
    m = mk('atomic_pizza')
    m.box('base', [2, 1, 2], [14, 2.5, 14], M('#e8b060'))
    m.box('cheese', [2.6, 2.5, 2.6], [13.4, 3.0, 13.4], M('#f0c840', 'spots', '#c02a1a'))
    m.box('crust', [2, 1, 12.5], [14, 3.5, 14], M('#c08040'))
    m.box('glow', [6.5, 3, 6.5], [9.5, 3.6, 9.5], M('#80ff40', 'glow', '#ffffff')); return m

@food('uranium_cake', 'rabbit_hide')
def uranium_cake():
    m = mk('uranium_cake'); layer_cake(m, ['#3a8a2a', '#f0f0e0', '#3a8a2a'], top='#80ff40', glow='#a0ff60'); return m

@food('ghost_popcorn', 'bone_meal')
def ghost_popcorn():
    m = mk('ghost_popcorn')
    m.box('box', [4, 1, 4], [12, 9, 12], M('#f0f0f0', 'stripes', '#6070e0'))
    pm = M('#f8f8f0', 'spots', '#c0d0f0'); pm.alpha = 220
    m.box('pop', [4.2, 9, 4.2], [11.8, 11.5, 11.8], pm); m.box('pop2', [5.5, 11.5, 5.5], [10.5, 13, 10.5], pm); return m

@food('cursed_candy_apple', 'chorus_fruit')
def cursed_candy_apple():
    m = mk('cursed_candy_apple'); ball(m, None, 3.8, 6.0, mat=M('#5a0a3a', 'glow', '#c040ff', grain=0.04))
    m.box('stick', [7.5, 9.5, 7.5], [8.5, 15, 8.5], M('#3a2a2a')); return m

@food('spectral_cotton_candy', 'pink_dye')
def cotton_candy():
    m = mk('spectral_cotton_candy'); cm = M('#f0a0e0', 'glow', '#a0e0ff', grain=0.12); cm.alpha = 220
    ball(m, None, 4.5, 9.5, mat=cm)
    m.box('stick', [7.5, 0, 7.5], [8.5, 6, 8.5], M('#f0f0f0')); return m

@food('ringmaster_cake', 'cake')
def ringmaster_cake():
    m = mk('ringmaster_cake'); layer_cake(m, ['#c02040', '#f8f0e0', '#c02040'])
    m.box('hat', [6.5, 7.6, 6.5], [9.5, 11, 9.5], M('#1a1a1a')); m.box('brim', [5.5, 7.6, 5.5], [10.5, 8.0, 10.5], M('#1a1a1a')); return m

@food('crescent_pear', 'prismarine_crystals')
def crescent_pear():
    m = mk('crescent_pear'); mt = M('#d8e0f8', 'glow', '#ffffff', grain=0.04)
    ball(m, None, 4.0, 5.5, mat=mt); m.box('top', [6.0, 9.0, 6.0], [10.0, 12.5, 10.0], mt)
    m.box('moon', [10.0, 10.0, 7.6], [11.0, 14.0, 8.4], M('#f0e080', 'glow', '#ffffff')); return m

@food('sunwheel_tart', 'sunflower')
def sunwheel_tart():
    m = mk('sunwheel_tart')
    m.box('crust', [2, 1, 2], [14, 3.5, 14], M('#d89a40'))
    m.box('fill', [3, 3.5, 3], [13, 4.0, 13], M('#f8c020', 'stripes', '#f08010'))
    m.box('sun', [6, 4, 6], [10, 5, 10], M('#ffe060', 'glow', '#ffffff')); return m

@food('royal_mooncake', 'amethyst_shard')
def mooncake():
    m = mk('royal_mooncake'); mc = M('#c8a060', 'stripes', '#8a6a30')
    m.box('cake', [3, 1, 3], [13, 6, 13], mc)
    m.box('top', [4, 6, 4], [12, 6.6, 12], M('#e8c870', 'spots', '#8a6a30'))
    m.box('gem', [7, 6.6, 7], [9, 8.2, 9], M('#b060f0', 'glow', '#ffffff')); return m

@food('black_sun_souffle', 'charcoal')
def souffle():
    m = mk('black_sun_souffle')
    m.box('ramekin', [3.5, 1, 3.5], [12.5, 6, 12.5], M('#f0f0f0'))
    sm = M('#2a1a2a', 'glow', '#e8a020')
    m.box('rise', [4, 6, 4], [12, 10, 12], sm); m.box('dome', [5.5, 10, 5.5], [10.5, 11.5, 10.5], sm); return m

@food('stardust_macaron', 'phantom_membrane')
def macaron():
    m = mk('stardust_macaron'); sh = M('#6a70e0', 'glow', '#ffffff', grain=0.04)
    m.box('bot', [3, 1, 3], [13, 4, 13], sh); m.box('cream', [3.5, 4, 3.5], [12.5, 5.5, 12.5], M('#f0f0ff'))
    m.box('top', [3, 5.5, 3], [13, 8.5, 13], sh); return m

@food('nebula_jelly', 'lapis_lazuli')
def nebula_jelly():
    m = mk('nebula_jelly'); jm = M('#3a2a8a', 'galaxy', '#e060c0', grain=0.03); jm.alpha = 215
    m.box('jelly', [3.5, 1, 3.5], [12.5, 7, 12.5], jm); m.box('top', [5, 7, 5], [11, 10, 11], jm); return m

@food('comet_pie', 'nautilus_shell')
def comet_pie():
    m = mk('comet_pie')
    m.box('crust', [2, 1, 2], [14, 4, 14], M('#d89a40'))
    m.box('top', [2.5, 4, 2.5], [13.5, 5, 13.5], M('#d0a050', 'stripes', '#a87020'))
    m.box('comet', [6.5, 5, 6.5], [9.5, 8, 9.5], M('#a0e0ff', 'glow', '#ffffff'))
    m.box('trail', [7.2, 5.5, 9.5], [8.8, 7.2, 14], M('#60a0ff', 'glow', '#c0e0ff')); return m

@food('supernova_cake', 'heart_of_the_sea')
def supernova_cake():
    m = mk('supernova_cake'); layer_cake(m, ['#1a1440', '#f08020', '#1a1440', '#ffd040'], top='#ffffff', glow='#ffe080'); return m

# Skript names (aliases) for the 9 foods that now use different vanilla items
SKRIPT_ITEM = {'pear': 'kelp', 'golden_apple': 'glistering melon slice', 'crystal_melon': 'prismarine shard', 'golden_corn': 'dried kelp',
               'uranium_cake': 'rabbit hide', 'black_sun_souffle': 'charcoal', 'stardust_macaron': 'phantom membrane',
               'comet_pie': 'nautilus shell', 'supernova_cake': 'heart of the sea'}
