"""Bounded engraving search using real page geometry and reversible candidates."""
from itertools import combinations
from statistics import median

from common import *


def area(a,b):
    return max(0,min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0]))*max(
                 0,min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1]))


def rect(value):
    return tuple(value[k] for k in ("x","y","width","height"))


def geometry(model, entries, images, phrase):
    adornments={}
    heads={}
    chords={x["raw"]["id"]:(x["tick"],{(n["step"],n["octave"],n["alter"]) for n in x["notes"]}) for x in entries}
    for eid,item in model["entries"].items():
        key=(item["page"],item.get("system"),item["staff"])
        for attr in ("heads","accidentals","articulations","lyrics"):
            boxes=item.get(attr,[])
            if isinstance(boxes,dict):
                boxes=[boxes]
            for box in boxes:
                if all(k in box for k in ("x","y","width","height")):
                    adornments.setdefault(key,[]).append((eid,attr,rect(box)))
                    if attr=="heads":
                        heads.setdefault(item["page"],[]).append((eid,rect(box)))
    collisions=[]
    shared=0
    for collection in adornments.values():
        for (i,kind,a),(j,other,b) in combinations(collection,2):
            if i==j or area(a,b)<1.0:
                continue
            if (kind==other=="heads" and i in chords and j in chords and
                chords[i][0]==chords[j][0] and chords[i][1]&chords[j][1]):
                shared+=1
                continue
            collisions.append((i,kind,j,other))
    slur_hits=0
    for curve in model.get("slurs",[]):
        a,b=curve["start"],curve["end"]
        for pos in range(1,20):
            t=pos/20
            x=a["x"]+(b["x"]-a["x"])*t
            y=a["y"]+(b["y"]-a["y"])*t+(-1 if curve["above"] else 1)*curve["height"]*4*t*(1-t)
            slur_hits+=any(i not in (curve.get("startEntry"),curve.get("endEntry")) and
                           r[0]<=x<=r[0]+r[2] and r[1]<=y<=r[1]+r[3]
                           for i,r in heads.get(curve["page"],[]))
    page_info=[]
    image_hits=0
    for page in model["pages"]:
        systems=[s for s in model["systems"] if s["page"]==page["number"]]
        if not systems:
            continue
        first=systems[0]["y"]
        last=max(s["y"]+s["height"] for s in systems)
        gaps=[b["y"]-a["y"]-a["height"] for a,b in zip(systems,systems[1:])]
        for item in images:
            if int(item["page"][5:8])==page["number"]:
                image_hits+=sum(area(rect(item),rect(s))>1 for s in systems)
        page_info.append(dict(page=page["number"],systems=len(systems),
                              first_y=first,last_bottom=round(last,2),occupied=round((last-first)/page["height"],4),
                              body_ink_ratio=round(sum(s["height"] for s in systems)/page["height"],4),
                              trailing_space=round(page["height"]-last,2),
                              minimum_gap=round(min(gaps),2) if gaps else None))
    tails=[p["trailing_space"] for p in page_info]
    widths=[m["width"] for m in model["measures"] if "width" in m]
    breaks=[s["firstMeasure"] for s in model["systems"][1:]]
    violations=sum(b not in phrase for b in breaks)
    spread=max(tails)-min(tails)
    # Compare one fixed-size two-page edition. Hard negatives dominate the score.
    score=(1000*abs(len(page_info)-2)+300*image_hits+3*len(collisions)+0.4*slur_hits+
           12*violations+0.7*spread+0.12*abs(median(tails)-145))
    return dict(cost=round(score,3),pages=page_info,page_bottom_spread=round(spread,2),
                image_system_intersections=image_hits,phrase_break_violations=violations,
                geometric_candidates=len(collisions),shared_heads=shared,
                slur_near_head_samples=slur_hits,min_measure_width=min(widths),
                max_measure_width=max(widths),systems=[(s["page"],s["firstMeasure"],s["lastMeasure"])
                                                      for s in model["systems"]])


def package(engine):
    root=engine.root
    seed=prior_model("results/03/native.maestro")
    from PIL import Image,ImageDraw
    asset=root/"plate.png"
    img=Image.new("RGB",(240,60),"#ece1cf")
    ImageDraw.Draw(img).polygon([(10,46),(63,12),(110,40),(154,10),(228,47)],fill="#735244")
    img.save(asset)
    seed["pageImages"]=[image_obj(asset,"layout-plate",345,130,130,inFront=True)]
    dump(root/"source.maestro",seed)
    sid=open_score(engine,"source.maestro")
    baseline=snapshot(engine,sid)
    def assess(label):
        model=layout(engine,sid)
        aid=svg_images(render_all(engine,sid,root/label))
        dump(root/label/"geometry.json",model)
        verdict=geometry(model,baseline["entries"],aid,list(range(5,32,4)))
        return {"trial":label,**verdict}
    rows=[assess("before")]
    candidates=[
        ("margin-and-image","score:set('pageImages.1.y',60); score:set('pageImages.1.x',400)"),
        ("space-and-system-size","local p=score.pageFormat; p.staffHeight=22; score.pageFormat=p;"
         "editor.perform('systemDistance',score,{distance=34})"),
        ("phrase-and-page-breaks","score:setBreaks({systems={5,9,13,17,21,25,29},pages={17}});"
         "editor.perform('systemDistance',score,{distance=65,systemsPerPage=4})"),
        ("alternate-page-break","score:setBreaks({systems={5,9,13,17,21,25,29},pages={21}});"
         "editor.perform('systemDistance',score,{distance=48,systemsPerPage=4})"),
    ]
    accepted=[]
    best=rows[0]
    for label,edit in candidates:
        run(engine,sid,edit,True)
        actual=snapshot(engine,sid)
        assert all(actual[k]==baseline[k] for k in ("entries","measures"))
        row=assess(label)
        row["accepted"]=row["cost"]<best["cost"]
        rows.append(row)
        if row["accepted"]:
            accepted.append(label)
            best=row
        else:
            engine.call("undo",score_id=sid)
    save(engine,sid,"optimized.maestro")
    reopened=open_score(engine,"optimized.maestro")
    assert snapshot(engine,reopened)["entries"]==baseline["entries"]
    after=geometry(layout(engine,reopened),baseline["entries"],
                   svg_images(render_all(engine,reopened,root/"after")),list(range(5,32,4)))
    assert after=={k:v for k,v in best.items() if k not in ("trial","accepted")}
    return dict(status="PARTIAL",iterations=rows,accepted=accepted,after=after,
                maximum_iterations=len(candidates),music_preserved=True)
