"""Research helpers for the vendor Linux preview."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import uuid
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine_probe import Engine, render, snapshot

BINARY_HASH = "1b4a3aa15399aeed5e7a3dec92e071a67680f429e746007bf08e50e5c4125e94"


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def lua(value):
    if isinstance(value, dict):
        return "{" + ",".join(f"[{lua(k)}]={lua(v)}" for k,v in value.items()) + "}"
    if isinstance(value, (tuple,list)):
        return "{" + ",".join(map(lua,value)) + "}"
    if value is None:
        return "nil"
    return json.dumps(value, ensure_ascii=False)


def run(engine, sid, code, edit=False):
    reply = engine.script(sid, code, read_only=not edit)
    if "error" in reply:
        raise RuntimeError(reply["error"])
    return reply["values"]


def open_score(engine, path):
    return engine.call("open_score", path=path)["score_id"]


def save(engine, sid, path):
    engine.call("save_score", score_id=sid, path=path)
    return json.loads((engine.root/path).read_text())


def layout(engine, sid):
    return run(engine, sid, "return score:layout()")[0]


def render_all(engine, sid, folder):
    folder.mkdir(exist_ok=True)
    total = len(layout(engine,sid)["pages"])
    for page in range(1,total+1):
        render(engine,sid,folder,page)
    return sorted(folder.glob("page-*.svg"))


def uid(label):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "maestro-evaluation-2/" + label)).upper()


def image_obj(asset, label, x, y, width, **extra):
    return dict(id=uid(label), data=base64.b64encode(asset.read_bytes()).decode(),
                x=x, y=y, width=width, pages="first", scope="score", **extra)


def svg_images(paths):
    images = []
    for page in paths:
        for x in ET.parse(page).iter("{http://www.w3.org/2000/svg}image"):
            header, data = x.get("href").split(",",1)
            images.append(dict(page=page.name, mime=header.split(";")[0][5:],
                               sha256=hashlib.sha256(base64.b64decode(data)).hexdigest(),
                               **{k:float(x.get(k)) for k in ("x","y","width","height")}))
    return images


def prior_model(member):
    archive = Path(__file__).resolve().parents[1]/"results/evidence.zip"
    with zipfile.ZipFile(archive) as z:
        return json.loads(z.read(member))
