"""First foods: Carrot, Apple, Banana, Toast (vanilla item overrides)."""
import numpy as np
from core import Model, Mat, hexc, vnoise, fbm

def carrot():
    m = Model('carrot', den=2)
    orange = Mat('#e8792a', '#b9531a', '#ff9a48', grain=0.08, seed=81,
                 fn=lambda p, n, f, b, c: c * (1 - 0.22 * (np.sin(p[:, 1] * 4.0) > 0.85))[:, None])
    green = Mat('#4f9a2e', '#2f6a1a', '#78c24a', grain=0.1, seed=82)
    m.box('root1', [6.5, 6.0, 6.5], [9.5, 11.0, 9.5], orange)
    m.box('root2', [7.0, 3.0, 7.0], [9.0, 6.0, 9.0], orange)
    m.box('tip', [7.5, 1.5, 7.5], [8.5, 3.0, 8.5], orange)
    for i, (dx, dz, a) in enumerate(((0, 0, 0), (-0.8, 0, 22.5), (0.8, 0, -22.5), (0, 0.8, 0))):
        m.box(f'leaf{i}', [7.5 + dx, 11.0, 7.5 + dz], [8.5 + dx, 15.0, 8.5 + dz], green, rot=('z', a, [8 + dx, 11, 8]) if a else None, uvkey='leaf')
    return m

def apple():
    m = Model('apple', den=2)
    red = Mat('#c3262a', '#8c1518', '#e8504a', grain=0.05, seed=83, patch=0.2, patch_scale=3.0,
              fn=lambda p, n, f, b, c: c + np.outer(vnoise(p, 1.2, 84) > 0.78, [30, 45, 8]))
    m.box('core', [5.0, 2.5, 5.0], [11.0, 10.5, 11.0], red)
    m.box('sideX', [4.0, 3.5, 5.75], [12.0, 9.5, 10.25], red)
    m.box('sideZ', [5.75, 3.5, 4.0], [10.25, 9.5, 12.0], red)
    m.box('stem', [7.6, 10.5, 7.6], [8.4, 12.5, 8.4], Mat('#5a3b1e', seed=85))
    m.box('leaf', [8.4, 11.0, 7.6], [11.0, 11.5, 9.0], Mat('#4f9a2e', '#2f6a1a', '#78c24a', seed=86), rot=('z', 22.5, [8.4, 11.0, 8]))
    return m

def banana():
    m = Model('banana', den=2)
    y = Mat('#f2cf3a', '#c9a21c', '#ffe46a', grain=0.05, seed=87)
    tip = Mat('#4a3a1c', seed=88)
    m.box('mid', [7.0, 3.0, 5.0], [9.0, 5.0, 11.0], y)
    m.box('end1', [7.0, 4.0, 2.0], [9.0, 6.0, 5.5], y, rot=('x', -22.5, [8, 4, 5]))
    m.box('end2', [7.0, 4.0, 10.5], [9.0, 6.0, 14.0], y, rot=('x', 22.5, [8, 4, 11]))
    m.box('stalk', [7.5, 6.0, 0.5], [8.5, 7.0, 2.5], tip, rot=('x', -22.5, [8, 4, 5]))
    m.box('tipb', [7.5, 6.0, 13.5], [8.5, 7.0, 14.5], tip, rot=('x', 22.5, [8, 4, 11]))
    return m

def toast():
    m = Model('toast', den=2)
    crust = Mat('#a7652c', '#74421a', '#c98548', grain=0.08, seed=89)
    def crumb(p, n, f, b, c):
        if f in ('north', 'south'):
            t = np.array([229, 178, 102]) * (0.85 + 0.3 * vnoise(p, 0.35, 90))[:, None]
            edge = (p[:, 0] < 3.6) | (p[:, 0] > 12.4) | (p[:, 1] < 2.6) | (p[:, 1] > 12.4)
            t[edge] = c[edge]
            return t
        return c
    body = Mat('#a7652c', '#74421a', '#c98548', grain=0.08, seed=91, fn=crumb)
    m.box('slice', [3.0, 2.0, 7.0], [13.0, 12.0, 9.0], body)
    m.box('dome', [4.0, 12.0, 7.0], [12.0, 14.0, 9.0], crust)
    return m

FOODS = {'carrot': carrot, 'apple': apple, 'yellow_dye': banana, 'cookie': toast}
