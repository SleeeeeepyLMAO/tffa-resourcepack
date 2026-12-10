"""Full TFFA resource pack: 176 animals + 54 foods -> pack/, tffa_pack.zip, Skript data lines."""
import json, os, shutil, zipfile, hashlib, sys
from PIL import Image
import numpy as np
from core import bake, element, ukey, gui_display
import pipeline, foods2, species

ROOT = '/home/claude/tffa-resourcepack'
PACK = os.path.join(ROOT, 'pack')
OUTZIP = os.path.join(ROOT, 'tffa_pack.zip')

def food_display(boxes):
    d = gui_display(boxes)
    d["thirdperson_righthand"] = {"rotation": [0, -90, 25], "translation": [0, 3, 1], "scale": [0.55, 0.55, 0.55]}
    d["firstperson_righthand"] = {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]}
    d["ground"] = {"translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]}
    d["fixed"] = {"scale": [1, 1, 1]}
    return d

def export_food(vanilla, model):
    boxes = model.pose_boxes('stand')
    atlas, size, pos = bake(model, boxes)
    tdir = os.path.join(PACK, 'assets/tffa/textures/item/food'); os.makedirs(tdir, exist_ok=True)
    mdir = os.path.join(PACK, 'assets/tffa/models/item/food'); os.makedirs(mdir, exist_ok=True)
    idir = os.path.join(PACK, 'assets/minecraft/items'); os.makedirs(idir, exist_ok=True)
    Image.fromarray(atlas, 'RGBA').save(os.path.join(tdir, f'{model.id}.png'), optimize=True)
    m = {"textures": {"0": f"tffa:item/food/{model.id}", "particle": f"tffa:item/food/{model.id}"},
         "elements": [element(b, pos[ukey(b, model.den)], size, model.den, "0") for b in boxes], "display": food_display(boxes)}
    json.dump(m, open(os.path.join(mdir, f'{model.id}.json'), 'w'), separators=(',', ':'))
    json.dump({"model": {"type": "minecraft:model", "model": f"tffa:item/food/{model.id}"}}, open(os.path.join(idir, f'{vanilla}.json'), 'w'))

def main():
    if os.path.exists(PACK): shutil.rmtree(PACK)
    os.makedirs(PACK)
    json.dump({"pack": {"description": "§6§lThrow Food For Animals §7- 176 animals & 54 foods",
                        "min_format": 97, "max_format": 120}}, open(os.path.join(PACK, 'pack.mcmeta'), 'w'), ensure_ascii=False)
    infos, report = pipeline.build_all(PACK)
    warns = [(r[0], r[5]) for r in report if r[5]]
    # Skript data: id:height:mscale (model size multiplier so it matches the old in-game size)
    forest = {'snail', 'frog', 'bunny', 'owl', 'kookaburra', 'badger', 'cow', 'pony'}
    sizes = {}
    for mid, (b, spec) in species.S.items(): sizes[mid] = None
    import re
    defs = open('/home/claude/tffa/09_animals.sk').read()
    mob = {m.group(1): (m.group(2), float(m.group(3))) for m in re.finditer(r'tfAnimalDef\("([a-z_0-9]+)", "[^"]*", \d+, \d+, \d+, [\d.]+, \d+, "([a-z ]+)", ([\d.]+)', defs)}
    lines = []
    for i in infos:
        mid = i['id']; ext = i['ext']; hgt = i['hgt']
        if mid in forest:
            ms = 1.0
        else:
            mb, sc = mob[mid]
            target = species.MOB[mb] * sc
            ms = target / ext
        lines.append(f"{mid}:{round(hgt, 3)}:{round(ms, 3)}")
    open('/home/claude/tffa_models/skript_models.txt', 'w').write('|'.join(lines))
    for fid, (vanilla, fn) in foods2.FOODS.items():
        m = fn(); m.id = fid
        export_food(vanilla, m)
    extras()
    zip_pack(infos)

DESC = "§6§lThrow Food For Animals §7- 176 animals, 54 foods, custom UI & sounds"

def extras():
    import ui_icons, ui_sounds, pack_icon
    json.dump({"pack": {"description": DESC, "min_format": 97, "max_format": 120}},
              open(os.path.join(PACK, 'pack.mcmeta'), 'w'), ensure_ascii=False)
    ui_icons.main(PACK)
    ui_sounds.build(PACK)
    pack_icon.make(PACK)

def zip_pack(infos=None):
    if os.path.exists(OUTZIP): os.remove(OUTZIP)
    with zipfile.ZipFile(OUTZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base, _, files in sorted(os.walk(PACK)):
            for f in sorted(files):
                full = os.path.join(base, f)
                zi = zipfile.ZipInfo(os.path.relpath(full, PACK), date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, open(full, 'rb').read())
    sha = hashlib.sha1(open(OUTZIP, 'rb').read()).hexdigest()
    if infos is not None: print('animals', len(infos), 'foods', len(foods2.FOODS))
    print('zip', os.path.getsize(OUTZIP), 'sha1', sha)
    open('/home/claude/tffa_models/sha1.txt', 'w').write(sha)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'extras':
        extras(); zip_pack()
    else:
        main()
