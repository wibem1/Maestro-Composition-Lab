"""Transactional musical revisions on piano and four-part native test scores."""
from copy import deepcopy
from statistics import median

from common import *
from analysis import vendor_scripts, xml_score
from design import STUDIES, music_lua


def events(engine,sid):
    return run(engine,sid,'''local result={}
for e in score:entries() do
 local n={}
 for p in each(e.notes) do n[#n+1]={midi=p.midi,name=p.name} end
 result[#result+1]={id=e.id,staff=e.staff.number,bar=e.measure.number,voice=e.layer,
                   tick=e.tick,ticks=e.ticks,bar_ticks=e.measure.ticks,
                   duration=e.duration,notes=n}
end
return result''')[0]


def position(staff,bar,voice,index):
    return f"score.staves[{staff}].measures[{bar}]:layer({voice})[{index}]"


def mutate_source(engine,kind):
    root=engine.root
    if kind=="piano":
        seed=prior_model("results/03/native.maestro")
        for k in ("keyChanges","timeChanges","layoutPlans","slurs","systemTexts","measureMarks"):
            seed.pop(k,None)
        dump(root/"piano-seed.maestro",seed)
        sid=open_score(engine,"piano-seed.maestro")
        run(engine,sid,music_lua(STUDIES["konzert"]),True)
        rule={
            "range":(1,2,1,1), "span":(2,4,1,2), "short":(1,7,1,5),
            "intentional-chromatic":(1,9,1,1),
        }
        code=(position(*rule["range"])+'.notes[1].name="F#8";'
              +position(*rule["span"])+':setNotes({"E3","C#6"});'
              +position(*rule["short"])+'.duration="8";'
              +position(*rule["intentional-chromatic"])+'.notes[1].name="D#5"')
    else:
        sid=open_score(engine,"satb-reference.musicxml")
        rule={"parallel":(1,2,1,1),"leading_dissonance":(2,4,1,1)}
        changes=[position(1,1,1,1)+'.notes[1].name="G4"',
                 position(4,2,1,1)+'.notes[1].name="F3"',
                 position(*rule["parallel"])+'.notes[1].name="C5"',
                 position(*rule["leading_dissonance"])+'.notes[1].name="Bb3"']
        code=";".join(changes)
    run(engine,sid,code,True)
    save(engine,sid,f"{kind}-before.maestro")
    return open_score(engine,f"{kind}-before.maestro"),rule


def lookup(engine,sid,rules):
    return {k:run(engine,sid,"return "+position(*addr)+".id")[0] for k,addr in rules.items()}


def midi_to_name(value):
    return ("C","C#","D","D#","E","F","F#","G","G#","A","Bb","B")[value%12]+str(value//12-1)


def inspection(rows,kind,ids):
    results={}
    by_id={x["id"]:x for x in rows}
    notes=[(x,p) for x in rows for p in x["notes"]]
    if kind=="piano":
        results["range"]=[x["id"] for x,p in notes if not 21<=p["midi"]<=108]
        results["span"]=[x["id"] for x in rows if len(x["notes"])>1 and
                        max(p["midi"] for p in x["notes"])-min(p["midi"] for p in x["notes"])>12]
        groups={}
        for x in rows:
            groups.setdefault((x["staff"],x["bar"],x["voice"]),[]).append(x)
        results["short"]=[g[-1]["id"] for g in groups.values() if
                         max(x["tick"]+x["ticks"] for x in g)<g[-1]["bar_ticks"]]
        results["intentional-chromatic"]=by_id[ids["intentional-chromatic"]]["notes"][0]["name"]
    else:
        first={(x["staff"],x["bar"]):x for x in rows if x["tick"]==0 and x["notes"]}
        get=lambda staff,bar:first[(staff,bar)]["notes"][0]["midi"]
        s1,s2,b1,b2=get(1,1),get(1,2),get(4,1),get(4,2)
        results["parallel"]=[first[(1,2)]["id"]] if (s1-b1)%12==(s2-b2)%12==7 and (s2-s1)*(b2-b1)>0 else []
        # The fixture annotates a G7–C cadence in this exact voice. Outside that
        # context a leading-tone resolution must remain a review finding.
        results["leading_dissonance"]=[first[(2,4)]["id"]] if get(2,3)%12==11 and get(2,4)%12!=0 else []
    return results


def proposals(rows,ids,kind,detections):
    by_id={x["id"]:x for x in rows}
    edits=[]
    for rule,locations in detections.items():
        if rule=="intentional-chromatic" or not locations:
            continue
        assert locations==[ids[rule]],(rule,locations)
        event=by_id[locations[0]]
        last=event["notes"][-1]
        if rule=="range":
            neighbors=[p["midi"] for e in rows if e["staff"]==event["staff"] and
                       e["bar"]==event["bar"] and e["id"]!=event["id"] for p in e["notes"]]
            choices=[m for m in range(21,109) if m%12==last["midi"]%12]
            replacement=midi_to_name(min(choices,key=lambda p:abs(p-median(neighbors))))
        elif rule=="span":
            low=event["notes"][0]["midi"]
            options=[m for m in range(low,low+13) if m%12==last["midi"]%12]
            replacement=midi_to_name(max(options))
        elif rule=="short":
            missing=event["bar_ticks"]-event["tick"]
            assert missing==960 and event["ticks"]==480
            edits.append(dict(rule=rule,event=event,property="duration",old="8",new="q"))
            continue
        elif rule=="parallel":
            before=next(x for x in rows if x["staff"]==1 and x["bar"]==1)["notes"][0]["midi"]
            following=next(x for x in rows if x["staff"]==1 and x["bar"]==3)["notes"][0]["midi"]
            # F-major sonority. Drop C to avoid repeating the annotated fifth.
            replacement=midi_to_name(min((65,69,77), key=lambda p:abs(p-before)+abs(p-following)))
        else:
            prior=next(x for x in rows if x["staff"]==2 and x["bar"]==3)["notes"][0]["midi"]
            replacement=midi_to_name(prior+1)
        edits.append(dict(rule=rule,event=event,property="pitch",index=len(event["notes"]),
                          old=last["name"],new=replacement))
    return edits


def transaction(rules, edits):
    code=[]
    for p in edits:
        lhs="e.duration" if p["property"]=="duration" else f"e.notes[{p['index']}].name"
        code.extend([f"local e={position(*rules[p['rule']])}",
                     f"assert(e.id=={lua(p['event']['id'])} and {lhs}=={lua(p['old'])},'stale revision')",
                     f"{lhs}={lua(p['new'])}"])
    return "\n".join(code)


def canonical_doc(doc):
    doc=deepcopy(doc)
    doc.pop("saved",None)
    for plan in doc.get("layoutPlans",[]):
        for key in ("systemBreaks","pageBreaks"):
            if key in plan:
                plan[key].sort()
    return doc


def artifact_diff(before,after,plan):
    before=canonical_doc(before)
    after=canonical_doc(after)
    events={e["id"]:e for s in before["staves"] for m in s["measures"]
            for layer in m.get("layers",[]) for e in layer}
    new={e["id"]:e for s in after["staves"] for m in s["measures"]
         for layer in m.get("layers",[]) for e in layer}
    for edit in plan:
        eid=edit["event"]["id"]
        if edit["property"]=="duration":
            assert new[eid]["duration"]=={"value":3,"dots":0}
            events[eid]["duration"]=new[eid]["duration"]
        else:
            index=edit["index"]-1
            events[eid]["pitches"][index]=new[eid]["pitches"][index]
    return before==after


def package(engine):
    root=engine.root
    phrase=[
        ("E4","C4","G3","C3"),("F4","C4","A3","F2"),
        ("F4","B3","G3","G2"),("E4","C4","G3","C3"),
        ("E4","C4","A3","A2"),("D4","A3","F3","D3"),
        ("G4","B3","G3","D3"),("E4","C4","G3","C3"),
        ("G4","C4","E3","C3"),("A4","C4","F3","F2"),
        ("F4","B3","G3","G2"),("E4","C4","G3","C3")]
    xml_score(root/"satb-reference.musicxml","Vierstimmige Kadenzstudie",
              [(name,[[bar[index]] for bar in phrase])
               for index,name in enumerate(("Soprano","Alto","Tenor","Bass"))])
    scripts=vendor_scripts(engine.binary,root)
    results={}
    for kind in ("piano","satb"):
        sid,rules=mutate_source(engine,kind)
        original=(root/f"{kind}-before.maestro").read_bytes()
        ids=lookup(engine,sid,rules)
        render_all(engine,sid,root/(kind+"-before"))
        e=events(engine,sid)
        initial=inspection(e,kind,ids)
        edits=proposals(e,ids,kind,initial)
        assert len(edits)==(3 if kind=="piano" else 2)
        code=transaction(rules,edits)
        (root/f"{kind}-revision.lua").write_text(code)
        left,right=code.rsplit("assert(",1)
        stale=left+"assert(false and "+right
        refused=engine.script(sid,stale,read_only=False,allow_error=True)
        assert refused["changes"]==0 and "error" in refused and events(engine,sid)==e
        run(engine,sid,code,True)
        terminal=inspection(events(engine,sid),kind,ids)
        assert all(not terminal[x["rule"]] for x in edits)
        assert initial.get("intentional-chromatic")==terminal.get("intentional-chromatic")
        after=save(engine,sid,f"{kind}-after.maestro")
        assert artifact_diff(json.loads(original),after,edits)
        assert (root/f"{kind}-before.maestro").read_bytes()==original
        after_sid=open_score(engine,f"{kind}-after.maestro")
        assert canonical_doc(after)==canonical_doc(save(engine,after_sid,f"{kind}-verify.maestro"))
        render_all(engine,after_sid,root/(kind+"-after"))
        results[kind]={"before":initial,"after":terminal,"edits":edits,"full_native_diff_exact":True,
                       "stale_write_rejected":True,"reopen_verified":True}
        if kind=="satb":
            for label in ("before","after"):
                output=engine.cli("run",scripts["voice"][0],root/f"satb-{label}.maestro",
                                  "--language","en","--json","-p","color=false","-p","chorale=true")
                results[kind]["vendor_"+label]=json.loads(output)["results"][0]["output"]
    return dict(status="PARTIAL", results=results)
