import json, sys, base64, io
from PIL import Image
from core import element, ukey
import pipeline

def spec_for(info, den, kind):
    out = {"id": info["id"], "kind": kind, "atlas": int(info["atlas"]), "poses": {}}
    buf = io.BytesIO(); Image.fromarray(info["atlas_img"], 'RGBA').save(buf, 'PNG')
    out["png"] = base64.b64encode(buf.getvalue()).decode()
    for pose, boxes in info["poses"].items():
        L = []
        for b in boxes:
            if b.frames and 0 not in b.frames: continue
            if b.frames:   # walk-frame parts were baked in the static atlas too (same uvkey)
                pass
            e = element(b, info["pos"][ukey(b, den)], info["atlas"], den, "0")
            L.append({"from": e["from"], "to": e["to"], "rot": e.get("rotation"), "faces": {k: v["uv"] for k, v in e["faces"].items()}})
        out["poses"][pose] = L
    return out

if __name__ == '__main__':
    infos, report = pipeline.build_all('/tmp/tffa_test')
    spec = [spec_for(i, i['den'], 'animal') for i in infos]
    json.dump(spec, open('/mnt/user-data/outputs/tffa_blender/spec_all.json', 'w'))
    print(len(spec))
