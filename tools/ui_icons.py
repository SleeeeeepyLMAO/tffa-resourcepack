"""Cartoon UI icons (Roblox-TFFA style: bright colour, soft shading, thick dark
outline) for menu items + inline HUD glyphs.  Drawn at 256 px, downscaled.

Writes into <pack>/assets/tffa/...:
  textures/item/ui/<name>.png (64x64)   models/item/ui/<name>.json
  items/ui_<name>.json                   textures/font/<name>.png (32x32)
and <pack>/assets/minecraft/font/default.json (private-use glyphs).
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

S = 256
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(im, top=1.18, bottom=0.78):
    """vertical light->dark gradient inside the shape (keeps alpha)."""
    r, g, b, a = im.split()
    grad = Image.linear_gradient("L").resize((S, S))  # 0 top .. 255 bottom
    out = []
    for ch in (r, g, b):
        px = ch.load()
        gp = grad.load()
        new = Image.new("L", (S, S))
        npx = new.load()
        for y in range(S):
            f = top + (bottom - top) * (y / (S - 1))
            for x in range(S):
                v = px[x, y]
                npx[x, y] = max(0, min(255, int(v * f)))
        out.append(new)
    return Image.merge("RGBA", out + [a])


def outline(im, width=16, color=(25, 22, 35, 255)):
    a = im.split()[3]
    big = a.filter(ImageFilter.MaxFilter(width | 1))
    big = big.point(lambda v: 255 if v > 40 else 0)
    base = Image.new("RGBA", (S, S), color)
    base.putalpha(big)
    base.alpha_composite(im)
    return base


def gloss(im, box=(40, 30, 150, 90)):
    """small white highlight blob top-left, clipped to the shape."""
    hl = Image.new("L", (S, S), 0)
    ImageDraw.Draw(hl).ellipse(box, fill=110)
    hl = hl.filter(ImageFilter.GaussianBlur(10))
    hl = ImageChops.multiply(hl, im.split()[3])
    white = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    white.putalpha(hl)
    out = im.copy()
    out.alpha_composite(white)
    return out


def finish(im, ow=18, hl=None, doshade=True):
    if doshade:
        im = shade(im)
    if hl:
        im = gloss(im, hl)
    im = outline(im, ow)
    # pad so the outline never touches the edge
    return im


def poly_rot(cx, cy, pts, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


# ------------------------------------------------------------------ icons
def paw():
    im = canvas(); d = ImageDraw.Draw(im)
    col = hexc("FF9A2E")
    d.ellipse((66, 112, 190, 214), fill=col)
    for (x, y, r) in ((62, 92, 27), (102, 58, 29), (154, 58, 29), (194, 92, 27)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return finish(im, hl=(80, 120, 150, 160))


def book():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 190, 206, 226), 10, fill=hexc("F4F1E6"))
    d.rounded_rectangle((56, 30, 200, 206), 18, fill=hexc("3D8BFF"))
    d.rounded_rectangle((56, 30, 84, 206), 12, fill=hexc("2A64C8"))
    # emblem: paw-ish dots
    e = hexc("9CCBFF")
    d.ellipse((112, 96, 168, 146), fill=e)
    for (x, y) in ((108, 82), (128, 68), (152, 68), (172, 82)):
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=e)
    return finish(im, hl=(90, 40, 170, 90))


def candy():
    im = canvas(); d = ImageDraw.Draw(im)
    w = hexc("FF9BE0")
    d.polygon([(70, 128), (14, 82), (26, 128), (14, 174)], fill=w)
    d.polygon([(186, 128), (242, 82), (230, 128), (242, 174)], fill=w)
    d.ellipse((62, 76, 194, 180), fill=hexc("FF4FBF"))
    st = Image.new("L", (S, S), 0); sd = ImageDraw.Draw(st)
    for k in range(-3, 4):
        x = 128 + k * 34
        sd.polygon([(x - 40, 190), (x - 22, 190), (x + 40, 66), (x + 22, 66)], fill=255)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((62, 76, 194, 180), fill=255)
    st = ImageChops.multiply(st, mask)
    white = Image.new("RGBA", (S, S), (255, 255, 255, 255)); white.putalpha(st)
    im.alpha_composite(white)
    return finish(im, hl=(80, 84, 150, 120))


def gear():
    im = canvas(); d = ImageDraw.Draw(im)
    col = hexc("A8B3C4")
    for i in range(8):
        a = i * math.pi / 4
        d.polygon(poly_rot(128, 128, [(-20, -104), (20, -104), (24, -60), (-24, -60)], a), fill=col)
    d.ellipse((40, 40, 216, 216), fill=col)
    d.ellipse((96, 96, 160, 160), fill=(0, 0, 0, 0))
    return finish(im, hl=(60, 50, 150, 110))


def gift():
    im = canvas(); d = ImageDraw.Draw(im)
    red, red2, yel = hexc("F2453D"), hexc("FF6A5C"), hexc("FFD43B")
    # bow
    d.ellipse((62, 28, 132, 92), fill=yel)
    d.ellipse((124, 28, 194, 92), fill=yel)
    d.rounded_rectangle((52, 116, 204, 222), 12, fill=red)
    d.rounded_rectangle((38, 80, 218, 126), 12, fill=red2)
    d.rectangle((112, 80, 144, 222), fill=yel)
    d.ellipse((110, 62, 146, 96), fill=hexc("FFB800"))
    return finish(im, hl=(60, 84, 150, 120))


def clover():
    im = canvas(); d = ImageDraw.Draw(im)
    g = hexc("37C85E")
    d.line((128, 128, 196, 232), fill=hexc("2A9A48"), width=18)
    cx0, cy0 = 124, 118
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        # heart leaf pointing at the centre: two lobes + a wedge
        lob = 30
        for side in (-1, 1):
            lx, ly = poly_rot(0, 0, [(side * 26, -66)], a)[0]
            d.ellipse((cx0 + lx - lob, cy0 + ly - lob, cx0 + lx + lob, cy0 + ly + lob), fill=g)
        d.polygon(poly_rot(cx0, cy0, [(-54, -62), (54, -62), (0, -4)], a), fill=g)
    d.ellipse((cx0 - 40, cy0 - 40, cx0 + 40, cy0 + 40), fill=g)
    # fill tiny enclosed holes between the lobes
    m = im.split()[3].point(lambda v: 255 if v > 0 else 0)
    ImageDraw.floodfill(m, (0, 0), 128)
    holes = m.point(lambda v: 255 if v == 0 else 0)
    fillg = Image.new("RGBA", (S, S), g); fillg.putalpha(holes)
    im.alpha_composite(fillg)
    d = ImageDraw.Draw(im)
    dk = hexc("1F8F44")
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line((cx0, cy0, cx0 + dx * 92, cy0 + dy * 92), fill=dk, width=7)
    im = finish(im, hl=(60, 40, 150, 110))
    # sparkle
    sp = ImageDraw.Draw(im)
    sp.polygon([(212, 26), (220, 48), (242, 56), (220, 64), (212, 86), (204, 64), (182, 56), (204, 48)], fill=(255, 255, 255, 255))
    return im


def trophy():
    im = canvas(); d = ImageDraw.Draw(im)
    gold, g2 = hexc("FFC531"), hexc("F0A800")
    d.ellipse((22, 50, 94, 130), outline=gold, width=20)
    d.ellipse((162, 50, 234, 130), outline=gold, width=20)
    d.pieslice((52, -20, 204, 170), 0, 180, fill=gold)
    d.rectangle((52, 30, 204, 76), fill=gold)
    d.rectangle((112, 150, 144, 196), fill=g2)
    d.rounded_rectangle((70, 190, 186, 226), 8, fill=hexc("8A5A2B"))
    d.polygon([(128, 60), (138, 84), (164, 86), (144, 102), (150, 128), (128, 114), (106, 128), (112, 102), (92, 86), (118, 84)], fill=hexc("FFE58A"))
    return finish(im, hl=(70, 34, 150, 80))


def coin():
    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((24, 24, 232, 232), fill=hexc("E9A400"))
    d.ellipse((46, 46, 210, 210), fill=hexc("FFCF3A"))
    f = ImageFont.truetype(FONT, 150)
    d.text((128, 136), "$", font=f, fill=hexc("C98600"), anchor="mm")
    return finish(im, hl=(60, 40, 150, 110))


def bolt():
    im = canvas(); d = ImageDraw.Draw(im)
    d.polygon([(150, 14), (52, 146), (118, 146), (94, 242), (204, 98), (136, 98), (168, 14)], fill=hexc("FFDD33"))
    return finish(im, hl=(90, 30, 170, 110))


def star():
    im = canvas(); d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        r = 112 if i % 2 == 0 else 48
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((128 + r * math.cos(a), 136 + r * math.sin(a)))
    d.polygon(pts, fill=hexc("FFD02E"))
    return finish(im, hl=(80, 40, 150, 110))


def clock():
    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((22, 22, 234, 234), fill=hexc("3D8BFF"))
    d.ellipse((50, 50, 206, 206), fill=hexc("FFFFFF"))
    d.line((128, 128, 128, 72), fill=hexc("23233A"), width=16)
    d.line((128, 128, 170, 150), fill=hexc("23233A"), width=16)
    d.ellipse((116, 116, 140, 140), fill=hexc("F2453D"))
    return finish(im, hl=(60, 40, 150, 100))


def lock():
    im = canvas(); d = ImageDraw.Draw(im)
    d.arc((64, 18, 192, 150), 180, 360, fill=hexc("A8B3C4"), width=26)
    d.rectangle((64, 80, 90, 120), fill=hexc("A8B3C4"))
    d.rectangle((166, 80, 192, 120), fill=hexc("A8B3C4"))
    d.rounded_rectangle((40, 110, 216, 234), 18, fill=hexc("FFC531"))
    d.ellipse((112, 146, 144, 178), fill=hexc("7A5200"))
    d.rectangle((122, 168, 134, 204), fill=hexc("7A5200"))
    return finish(im, hl=(60, 112, 150, 150))


def check():
    im = canvas(); d = ImageDraw.Draw(im)
    d.line([(40, 132), (100, 194), (220, 62)], fill=hexc("37D35E"), width=48, joint="curve")
    for p in ((40, 132), (220, 62)):
        d.ellipse((p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24), fill=hexc("37D35E"))
    return finish(im, hl=(80, 60, 200, 120))


def cross():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 26, 230, 230), 40, fill=hexc("F2453D"))
    d.line((80, 80, 176, 176), fill=hexc("FFFFFF"), width=34)
    d.line((176, 80, 80, 176), fill=hexc("FFFFFF"), width=34)
    return finish(im, hl=(40, 30, 160, 90))


def comet():
    im = canvas(); d = ImageDraw.Draw(im)
    cols = ["FF4D4D", "FF9A2E", "FFE14D", "4CE06A", "3D8BFF", "B05CFF"]
    for i, c in enumerate(cols):
        off = (i - 2.5) * 13
        d.line((40 + off * 0.7, 220 + off * 0.7, 150 + off * 0.7, 110 + off * 0.7), fill=hexc(c), width=14)
    d.ellipse((130, 30, 230, 130), fill=hexc("FFF4A8"))
    return finish(im, hl=(140, 40, 210, 90))


def arrow_up():
    im = canvas(); d = ImageDraw.Draw(im)
    d.polygon([(128, 16), (232, 122), (168, 122), (168, 232), (88, 232), (88, 122), (24, 122)], fill=hexc("4CE06A"))
    return finish(im, hl=(80, 30, 170, 110))


def sparkle():
    im = canvas(); d = ImageDraw.Draw(im)
    d.polygon([(128, 8), (150, 106), (248, 128), (150, 150), (128, 248), (106, 150), (8, 128), (106, 106)], fill=hexc("FFE14D"))
    d.polygon([(204, 20), (212, 44), (236, 52), (212, 60), (204, 84), (196, 60), (172, 52), (196, 44)], fill=hexc("FFFFFF"))
    return finish(im, hl=(90, 60, 160, 120))


def moneybag():
    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((34, 80, 222, 240), fill=hexc("5DBB4A"))
    d.polygon([(92, 40), (164, 40), (150, 92), (106, 92)], fill=hexc("5DBB4A"))
    d.rectangle((96, 84, 160, 100), fill=hexc("8A5A2B"))
    f = ImageFont.truetype(FONT, 110)
    d.text((128, 168), "$", font=f, fill=hexc("E8FFD8"), anchor="mm")
    return finish(im, hl=(60, 100, 150, 150))


def eye():
    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((14, 64, 242, 192), fill=hexc("FFFFFF"))
    d.ellipse((84, 74, 172, 182), fill=hexc("3D8BFF"))
    d.ellipse((110, 100, 146, 156), fill=hexc("1B1B2B"))
    return finish(im, doshade=False)


ICONS = {
    "paw": paw, "book": book, "candy": candy, "gear": gear, "gift": gift,
    "clover": clover, "trophy": trophy, "coin": coin, "bolt": bolt, "star": star,
    "clock": clock, "lock": lock, "check": check, "cross": cross, "comet": comet,
    "arrow_up": arrow_up, "sparkle": sparkle, "moneybag": moneybag,
}

# inline glyphs in minecraft:default (private use area)
GLYPHS = {
    "": "coin", "": "bolt", "": "clover", "": "star",
    "": "paw", "": "clock", "": "gift", "": "trophy",
    "": "candy", "": "book", "": "check", "": "lock",
    "": "comet", "": "sparkle", "": "moneybag", "": "arrow_up",
}


def main(pack):
    tex = os.path.join(pack, "assets/tffa/textures/item/ui")
    ftex = os.path.join(pack, "assets/tffa/textures/font")
    mdl = os.path.join(pack, "assets/tffa/models/item/ui")
    itm = os.path.join(pack, "assets/tffa/items")
    for p in (tex, ftex, mdl, itm, os.path.join(pack, "assets/minecraft/font")):
        os.makedirs(p, exist_ok=True)
    imgs = {}
    for name, fn in ICONS.items():
        big = fn()
        # keep a margin: shrink 256 art to 232 inside 256
        pad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        pad.alpha_composite(big.resize((236, 236), Image.LANCZOS), (10, 10))
        imgs[name] = pad
        pad.resize((64, 64), Image.LANCZOS).save(os.path.join(tex, name + ".png"))
        pad.resize((32, 32), Image.LANCZOS).save(os.path.join(ftex, name + ".png"))
        with open(os.path.join(mdl, name + ".json"), "w") as f:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "tffa:item/ui/" + name}}, f)
        with open(os.path.join(itm, "ui_" + name + ".json"), "w") as f:
            json.dump({"model": {"type": "minecraft:model", "model": "tffa:item/ui/" + name}}, f)
    providers = [{"type": "bitmap", "file": "tffa:font/%s.png" % n, "ascent": 8, "height": 9, "chars": [c]}
                 for c, n in GLYPHS.items()]
    # full-screen black glyph for camera fades (shown as a title: fades in/out smoothly)
    Image.new("RGBA", (32, 16), (0, 0, 0, 255)).save(os.path.join(ftex, "fade.png"))
    providers.append({"type": "bitmap", "file": "tffa:font/fade.png", "ascent": 125, "height": 256, "chars": ["\ue0ff"]})
    # rank badges (OWNER / MEMBER) with colour-fade fills
    import rank_badges
    providers += rank_badges.main(pack)
    with open(os.path.join(pack, "assets/minecraft/font/default.json"), "w") as f:
        json.dump({"providers": providers}, f, indent=1)
    # contact sheet for review
    sheet = Image.new("RGBA", (6 * 140, 3 * 140), (54, 60, 72, 255))
    for i, (n, im) in enumerate(imgs.items()):
        sheet.alpha_composite(im.resize((128, 128), Image.LANCZOS), ((i % 6) * 140 + 6, (i // 6) * 140 + 6))
    sheet.save("/home/claude/ui_sheet.png")
    print("icons", len(imgs), "glyphs", len(GLYPHS))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/tffa-resourcepack/pack")
