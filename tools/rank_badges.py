"""Rank badges (glyphs in minecraft:default): OWNER U+E020, MEMBER U+E021."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
RANKS = {
    "owner":  ("", "OWNER",  [(255, 59, 59), (255, 140, 40), (255, 214, 60)], (90, 10, 10)),
    "admin":  ("\ue022", "ADMIN",  [(255, 70, 140), (190, 70, 255), (90, 120, 255)], (50, 10, 70)),
    "member": ("", "MEMBER", [(46, 230, 214), (61, 139, 255), (120, 90, 255)], (10, 30, 80)),
}
H = 40  # drawn at 4x of the 10 px glyph

def grad(w, h, cols):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    n = len(cols) - 1
    for x in range(w):
        t = x / max(1, w - 1) * n
        i = min(int(t), n - 1); f = t - i
        c = tuple(int(cols[i][k] + (cols[i + 1][k] - cols[i][k]) * f) for k in range(3))
        for y in range(h):
            # vertical shine: lighter top half
            s = 1.18 - 0.36 * (y / h)
            px[x, y] = tuple(min(255, int(v * s)) for v in c) + (255,)
    return im

def badge(text, cols, dark):
    f = ImageFont.truetype(FONT, 27)
    tw = f.getbbox(text)[2] - f.getbbox(text)[0]
    w = tw + 26
    out = Image.new("RGBA", (w + 4, H), (0, 0, 0, 0))
    mask = Image.new("L", (w, H - 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, H - 5), radius=10, fill=255)
    g = grad(w, H - 4, cols); g.putalpha(mask)
    # dark outline
    ol = Image.new("RGBA", (w + 4, H), dark + (255,))
    om = Image.new("L", (w + 4, H), 0)
    ImageDraw.Draw(om).rounded_rectangle((0, 0, w + 3, H - 1), radius=12, fill=255)
    ol.putalpha(om)
    out.alpha_composite(ol)
    out.alpha_composite(g, (2, 2))
    # glossy band
    gl = Image.new("RGBA", (w, H - 4), (255, 255, 255, 0))
    gm = Image.new("L", (w, H - 4), 0)
    ImageDraw.Draw(gm).rounded_rectangle((4, 3, w - 5, (H - 4) // 2 - 2), radius=6, fill=70)
    gm = Image.composite(gm, Image.new("L", gm.size, 0), mask)
    gl.putalpha(gm)
    out.alpha_composite(gl, (2, 2))
    d = ImageDraw.Draw(out)
    d.text(((w + 4) / 2, H / 2 + 1), text, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=dark + (255,))
    return out

def main(pack):
    ftex = os.path.join(pack, "assets/tffa/textures/font"); os.makedirs(ftex, exist_ok=True)
    provs = []
    sheet = Image.new("RGBA", (420, 170), (54, 60, 72, 255)); y = 10
    for k, (ch, text, cols, dark) in RANKS.items():
        im = badge(text, cols, dark)
        im.save(os.path.join(ftex, "rank_%s.png" % k))
        provs.append({"type": "bitmap", "file": "tffa:font/rank_%s.png" % k, "ascent": 8, "height": 10, "chars": [ch]})
        big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        sheet.alpha_composite(big if big.width < 400 else im, (10, y)); y += 50
    sheet.save("/home/claude/rank_sheet.png")
    return provs

if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/tffa-resourcepack/pack"))
