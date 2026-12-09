"""Builds the TFFA resource pack (models, textures, item definitions) + a Blender spec."""
import json, os, shutil, zipfile, hashlib, base64, io, sys
import numpy as np
from PIL import Image
from core import export_model, bounds, gui_display, bake, element
import forest, foods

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
    m = {"texture_size": [size, size], "textures": {"0": f"tffa:item/food/{model.id}", "particle": f"tffa:item/food/{model.id}"},
         "elements": [element(b, pos[b.uvkey], size, model.den, "0") for b in boxes], "display": food_display(boxes)}
    json.dump(m, open(os.path.join(mdir, f'{model.id}.json'), 'w'), separators=(',', ':'))
    json.dump({"model": {"type": "minecraft:model", "model": f"tffa:item/food/{model.id}"}}, open(os.path.join(idir, f'{vanilla}.json'), 'w'))
    return {"id": model.id, "poses": {"stand": boxes}, "pos": pos, "atlas": size, "atlas_img": atlas, "den": model.den}

def spec_for(info, den, kind):
    """Boxes in Blender space for previews (only frame-0 / always-visible geometry)."""
    out = {"id": info["id"], "kind": kind, "atlas": int(info["atlas"]), "poses": {}}
    buf = io.BytesIO(); Image.fromarray(info["atlas_img"], 'RGBA').save(buf, 'PNG')
    out["png"] = base64.b64encode(buf.getvalue()).decode()
    for pose, boxes in info["poses"].items():
        L = []
        for b in boxes:
            if b.frames and 0 not in b.frames: continue
            e = element(b, info["pos"][b.uvkey], info["atlas"], den, "0")
            L.append({"from": e["from"], "to": e["to"], "rot": e.get("rotation"), "faces": {k: v["uv"] for k, v in e["faces"].items()}})
        out["poses"][pose] = L
    return out

def main():
    if os.path.exists(PACK): shutil.rmtree(PACK)
    os.makedirs(PACK)
    json.dump({"pack": {"description": "§6§lThrow Food For Animals §7- animal & food models",
                        "min_format": 97, "max_format": 120}}, open(os.path.join(PACK, 'pack.mcmeta'), 'w'), ensure_ascii=False)
    spec = []; report = []
    for fn in forest.ANIMALS:
        m = fn()
        info = export_model(m, PACK)
        report.append((info["id"], info["atlas"], info["boxes"], round(info["height"], 2), round(info["length"], 2)))
        spec.append(spec_for(info, m.den, 'animal'))
    for vanilla, fn in foods.FOODS.items():
        m = fn()
        info = export_food(vanilla, m)
        report.append((info["id"], info["atlas"], len(info["poses"]["stand"])))
        spec.append(spec_for(info, m.den, 'food'))
    # pack icon
    icon = Image.new('RGBA', (64, 64), (40, 120, 40, 255)); icon.save(os.path.join(PACK, 'pack.png'))
    if os.path.exists(OUTZIP): os.remove(OUTZIP)
    with zipfile.ZipFile(OUTZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(PACK):
            for f in sorted(files):
                full = os.path.join(base, f)
                z.write(full, os.path.relpath(full, PACK))
    sha = hashlib.sha1(open(OUTZIP, 'rb').read()).hexdigest()
    json.dump(spec, open('/home/claude/tffa_models/spec.json', 'w'))
    for r in report: print(r)
    print('zip', os.path.getsize(OUTZIP), 'sha1', sha)

if __name__ == '__main__':
    main()
