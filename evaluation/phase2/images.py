"""Native image insertion, rendering, anchors and explicit whitespace reserve."""
import subprocess

from PIL import Image

from common import *


def package(engine):
    root = engine.root
    seed = prior_model("results/03/native.maestro")
    dump(root/"seed.maestro",seed)
    sid = open_score(engine,"seed.maestro")
    artwork = root/"test.svg"
    artwork.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="80">'
                       '<rect width="160" height="80" fill="#20445c"/>'
                       '<circle cx="80" cy="40" r="28" fill="#e1aa54"/></svg>')
    raster = Image.new("RGB",(160,80),"#20445c")
    from PIL import ImageDraw
    ImageDraw.Draw(raster).ellipse((52,12,108,68),fill="#e1aa54")
    raster.save(root/"test.png")
    raster.save(root/"test.jpg")
    original_music = snapshot(engine,sid)["entries"]
    baseline = layout(engine,sid)
    staff = seed["staves"][0]["id"]
    assets = [image_obj(root/"test.png","page-png",125,30,70),
              image_obj(root/"test.jpg","measure-jpeg",10,-35,84,
                        anchor=dict(staff=0,measure=8,staffID=staff,fromSystemStart=False)),
              image_obj(root/"test.png","system-png",170,-20,60,
                        anchor=dict(staff=0,measure=8,staffID=staff,fromSystemStart=True)),
              image_obj(artwork,"vector-svg",240,30,80)]
    injection = "score:set('pageImages',"+lua(assets)+")"
    run(engine,sid,injection,True)
    with_images = layout(engine,sid)
    assert snapshot(engine,sid)["entries"] == original_music
    before = svg_images(render_all(engine,sid,root/"before"))
    native = save(engine,sid,"with-images.maestro")
    assert native["pageImages"] == assets
    reopened = open_score(engine,"with-images.maestro")
    assert svg_images(render_all(engine,reopened,root/"reopened")) == before
    run(engine,reopened,"score:set('pageImages.1.width',96); score:set('pageImages.1.x',145); "
        "score:insertMeasures(3,1); score:setBreaks({systems={5,10,14,18,22,26,30},pages={10,22}})",True)
    after = svg_images(render_all(engine,reopened,root/"relayout"))
    post = save(engine,reopened,"edited.maestro")
    raw_fallback = dict(seed,pageImages=assets)
    dump(root/"raw-injection.maestro",raw_fallback)
    raw_sid = open_score(engine,"raw-injection.maestro")
    assert svg_images(render_all(engine,raw_sid,root/"raw")) == before
    controls = dict(seed.get("pageFormat",{}), width=595,height=842,left=48,right=42,
                    top=165,bottom=48,staffHeight=24)
    run(engine,raw_sid,"score.pageFormat="+lua(controls),True)
    reserved = layout(engine,raw_sid)
    reserved_images = svg_images(render_all(engine,raw_sid,root/"reserved"))
    headers = [{**{k:v for k,v in obj.items() if k!="data"},
                "payload_sha256":hashlib.sha256(base64.b64decode(obj["data"])).hexdigest()} for obj in assets]
    assert len(before)==3 and len(after)==3
    assert post["pageImages"][1]["anchor"]["measure"]==9
    return dict(status="PARTIAL", objects=headers, payloads_roundtrip=True, native_raw_matches=True,
                initial=before, after=after, after_anchors=[i.get("anchor") for i in post["pageImages"]],
                first_system_y=[x["systems"][0]["y"] for x in (baseline,with_images,reserved)],
                image_insertion_changes_system_geometry=baseline["systems"]!=with_images["systems"],
                reserved=reserved_images, music_unchanged_on_image_creation=True,
                svg_bytes_persist=True,svg_renders=False)
