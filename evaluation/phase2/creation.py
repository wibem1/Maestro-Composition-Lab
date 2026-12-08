"""One event model realized as MusicXML, typed Lua and controlled native JSON."""
from fractions import Fraction
import time

from common import *
from score_cases import add,note

TITLE="Abendstimmen"
UPPER=[
    [("16",p) for p in ("C5","D5","E5","F5","G5")]+[("q",p) for p in ("A5","G5","E5")],
    [("q",p) for p in ("F5","E5","D5","C5")],
    [("h","G4"),("q","C5"),("q","E5")],
    [("q","F5"),("q","D5"),("h","G4")],
    [("q","C5"),("q","E5"),("q","G5"),("q","F5")],
    [("h","E5"),("q","D5"),("q","C5")],
    [("q","D5"),("q","F5"),("q","E5"),("q","D5")],
    [("w","C5")],
]
INNER=[[("h",p),("h",q)] for p,q in [("G4","A4"),("A4","G4"),("E4","G4"),("F4","D4"),
                                     ("E4","F4"),("G4","E4"),("F4","B3"),("E4","C4")]]
LOWER=[[("h",p),("h",q)] for p,q in [("C3","F3"),("D3","G3"),("C3","E3"),("F3","G3"),
                                     ("C3","F3"),("E3","A2"),("F3","G2"),("C3","C3")]]
LYRICS=[dict(text=t,verse=1,hyphen=i==0)
        for i,t in enumerate(("A","bend","wird","still"))]
DURATION={"16":(5,12,"16th"),"q":(3,60,"quarter"),"h":(2,120,"half"),"w":(1,240,"whole")}


def blank():
    baseline=prior_model("results/07/native.maestro")
    model={k:baseline[k] for k in ("key","time","tempo","playbackStyle","playbackStyleExact",
                                      "hidesStartMetronome")}
    model.update(title=TITLE,composer="")
    staff={k:baseline["staves"][0][k] for k in ("clef","family","midiProgram")}
    staff.update(name="Sopran",id=uid("voice-a"),measures=[{"layers":[]}])
    model["staves"]=[staff]
    return model


def native_note(kind,pitch,tag):
    return {"id":uid(tag),"tiedToNext":False,
            "duration":{"value":DURATION[kind][0],"dots":0},
            "pitches":[{"step":"CDEFGAB".index(pitch[0]),"octave":int(pitch[-1]),"alter":0}]}


def direct_file(seed):
    bass=dict(id=uid("voice-b"),name="Violoncello",clef="bass",family="strings",midiProgram=42)
    model=dict(seed,staves=[dict(seed["staves"][0]),bass])
    for s,groups in enumerate(((UPPER,INNER),(LOWER,))):
        measures=[]
        for bar in range(8):
            layers=[[native_note(k,p,f"c:{s}:{v}:{bar}:{i}") for i,(k,p) in enumerate(voice[bar])]
                    for v,voice in enumerate(groups)]
            measures.append({"layers":layers})
        model["staves"][s]["measures"]=measures
    bars=model["staves"][0]["measures"]
    for i,entry in enumerate(bars[0]["layers"][0][:5]):
        entry["tuplet"]={"actual":5,"normal":4,"isStart":i==0}
    bars[0]["dynamics"]=[dict(tick=0,above=False,marking="p")]
    for item,lyric in zip(bars[1]["layers"][0],LYRICS):
        item["lyrics"]=[lyric]
    model["slurs"]=[{"start":bars[0]["layers"][0][0]["id"],"end":bars[0]["layers"][0][-1]["id"]}]
    return model


def to_xml(path):
    root=ET.Element("score-partwise",version="4.0")
    add(root,"movement-title",TITLE)
    listing=add(root,"part-list")
    for s,voices in enumerate(((UPPER,INNER),(LOWER,))):
        pid=f"P{s+1}"
        add(add(listing,"score-part",id=pid),"part-name",("Sopran","Violoncello")[s])
        part=add(root,"part",id=pid)
        for bar in range(8):
            measure=add(part,"measure",number=str(bar+1))
            if bar==0:
                a=add(measure,"attributes")
                add(a,"divisions",60)
                add(add(a,"key"),"fifths",0)
                tm=add(a,"time");add(tm,"beats",4);add(tm,"beat-type",4)
                clef=add(a,"clef");add(clef,"sign","F" if s else "G");add(clef,"line",4 if s else 2)
                if s==0:
                    add(add(add(add(measure,"direction",placement="below"),"direction-type"),"dynamics"),"p")
            if bar==4:
                add(measure,"print",**{"new-system":"yes"})
            for voice,events in enumerate(voices):
                if voice:
                    add(add(measure,"backup"),"duration",240)
                for j,(kind,pitch) in enumerate(events[bar]):
                    _,length,label=DURATION[kind]
                    entry=note(measure,pitch[0],int(pitch[-1]),length,label,voice+1,
                               ratio=(5,4) if kind=="16" else None)
                    if s==voice==bar==0 and j in (0,4,7):
                        n=add(entry,"notations")
                        if j in (0,4):
                            add(n,"tuplet",type="start" if j==0 else "stop",number="1")
                        if j in (0,7):
                            add(n,"slur",type="start" if j==0 else "stop",number="1")
                    if s==voice==0 and bar==1:
                        lyric=add(entry,"lyric",number="1")
                        add(lyric,"syllabic",("begin","end","single","single")[j])
                        add(lyric,"text",LYRICS[j]["text"])
    ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)


def build_lua():
    return "local distribution="+lua([[UPPER,INNER],[LOWER]])+"""
local lyrics="""+lua(LYRICS)+"""
score:appendMeasures(7)
score:addStaff({name="Violoncello",clef="bass",program=42})
for s,layers in ipairs(distribution) do
  for l,voice in ipairs(layers) do
    for b,entries in ipairs(voice) do
      local m=score.staves[s].measures[b]
      for i,pair in ipairs(entries) do
        local e=m:append(pair[1],{pair[2]},l)
        if s==1 and l==1 and b==1 and i<=5 then e:set("tuplet",{actual=5,normal=4,isStart=i==1}) end
        if s==1 and l==1 and b==2 then e:set("lyrics",{lyrics[i]}) end
      end
    end
  end
end
local m=score.staves[1].measures[1]
m.dynamics:add({tick=0,above=false,marking="p"})
local l=m:layer(1)
score.slurs:add({start=l[1].id,["end"]=l[#l].id})
score:setBreaks({systems={5}})
"""


def music_signature(model):
    entries=model["entries"]
    note_ids={x["raw"]["id"]:[x["s"],x["m"],x["l"],x["tick"]] for x in entries}
    ordered=[]
    for e in entries:
        if e["notes"]:
            raw=e["raw"]
            ordered.append([e["s"],e["m"],e["l"],e["tick"],e["duration"],e["notes"],
                      raw.get("tuplet"), raw.get("lyrics",[])])
    slurs=[[note_ids.get(slur["start"]),note_ids.get(slur["end"])] for slur in model["score"].get("slurs",[])]
    dynamics=[(i,x["marking"],x["tick"]) for i,m in enumerate(model["measures"])
              for x in m.get("dynamics",[])]
    return dict(notes=sorted(ordered,key=lambda x:x[:4]),slurs=slurs,dynamics=dynamics)


def package(engine):
    root=engine.root
    to_xml(root/"A.musicxml")
    seed=blank()
    dump(root/"blank.maestro",seed)
    c=direct_file(seed)
    dump(root/"C-input.maestro",c)
    (root/"B.lua").write_text(build_lua(),encoding="utf-8")
    (root/"plate.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="40">'
                                 '<path d="M5 25H95 M30 19H70" stroke="#887451"/></svg>')
    from design import png
    png(root/"plate.svg",root/"plate.png",300)
    plate=image_obj(root/"plate.png","creation-mark",255,28,85)
    data={}
    signatures={}
    for mode,source in (("A","A.musicxml"),("B","blank.maestro"),("C","C-input.maestro")):
        started=time.monotonic()
        sid=open_score(engine,source)
        if mode=="B":
            run(engine,sid,build_lua(),True)
        if mode=="C":
            run(engine,sid,"score:setBreaks({systems={5}})",True)
        elapsed=round(time.monotonic()-started,4)
        sig=music_signature(snapshot(engine,sid))
        assert len(sig["notes"])==len(sum(UPPER,[]))+len(sum(INNER,[]))+len(sum(LOWER,[]))
        assert len(sig["slurs"])==len(sig["dynamics"])==1
        signatures[mode]=sig
        if mode in ("B","C"):
            run(engine,sid,"score:set('pageImages',{"+lua(plate)+"})",True)
        save(engine,sid,mode+".maestro")
        reopened=open_score(engine,mode+".maestro")
        assert music_signature(snapshot(engine,reopened))==sig
        imgs=svg_images(render_all(engine,reopened,root/mode))
        starts=run(engine,reopened,"return score:breaks()")
        data[mode]=dict(create_open_s=elapsed,notes=len(sig["notes"]),breaks=starts,
                        lyrics=sum(len(x[-1]) for x in sig["notes"]),image_count=len(imgs),
                        first_tuplet=[x[3] for x in sig["notes"][:6]],roundtrip_equal=True)
    for mode,sig in signatures.items():
        data[mode]["matches_lua"]=sig==signatures["B"]
        data[mode]["diff_against_lua"]={k:[signatures["B"][k],v] for k,v in sig.items()
                                       if v!=signatures["B"][k] and k!="notes"}
        data[mode]["note_field_diffs"]=[(a,b) for a,b in zip(sig["notes"],signatures["B"]["notes"]) if a!=b][:6]
    with zipfile.ZipFile(Path(__file__).resolve().parents[1]/"results/evidence.zip") as z:
        (root/"nested.musicxml").write_bytes(z.read("finalprobes/08/nested.musicxml"))
    from score_cases import compare
    nesting={}
    tune="CDEFGABCD"
    fixture=dict(seed)
    staff=dict(seed["staves"][0])
    fixture["staves"]=[staff]
    new=[]
    for i,step in enumerate(tune):
        n=native_note("16",step+"5",f"nested-{i}")
        n["duration"]["value"]=4
        n["tuplet"]=dict(actual=3,normal=2,isStart=i==0)
        n["innerTuplet"]=dict(actual=3,normal=2,isStart=i%3==0)
        new.append(n)
    new.append(native_note("h","G5","nested-end"))
    staff["measures"]=[dict(layers=[new])]
    dump(root/"nested-c-input.maestro",fixture)
    sample_code="""local out={}
for n in each(score.staves[1].measures[1]:layer(1)) do
  out[#out+1]={n.tick,n.ticks,n:get('tuplet') or false,n:get('innerTuplet') or false}
end
return out"""
    uncorrected=open_score(engine,"nested-c-input.maestro")
    uncorrected_ticks=run(engine,uncorrected,sample_code)[0]
    for i,entry in enumerate(new[:9]):
        ideal=round(Fraction((i+1)*640,3))-round(Fraction(i*640,3))
        if ideal!=213:
            entry["tickAdjust"]=ideal-213
    dump(root/"nested-c-rounded.maestro",fixture)
    nested_code = """local m=score.staves[1].measures[1]
for i=1,9 do local step=string.sub('CDEFGABCD',i,i)
  local n=m:append('8',{step..'5'},1)
  n:set('tuplet',{actual=3,normal=2,isStart=i==1})
  n:set('innerTuplet',{actual=3,normal=2,isStart=(i-1)%3==0})
end
m:append('h',{'G5'},1)"""
    for mode,source in (("A","nested.musicxml"),("B","blank.maestro"),("C","nested-c-rounded.maestro")):
        sid=open_score(engine,source)
        if mode=="B":
            run(engine,sid,nested_code,True)
        sample=run(engine,sid,sample_code)[0]
        assert [x[0] for x in sample]==[0,213,427,640,853,1067,1280,1493,1707,1920]
        assert sum(x[1] for x in sample)==3840
        save(engine,sid,"nested-"+mode+".maestro")
        restored=open_score(engine,"nested-"+mode+".maestro")
        assert music_signature(snapshot(engine,restored))==music_signature(snapshot(engine,sid))
        svg=render_all(engine,restored,root/("nested-"+mode))
        rendered=ET.parse(svg[0])
        numeral=[el.text for el in rendered.iter("{http://www.w3.org/2000/svg}text") if el.text in ("3","9")]
        engine.call("save_score",score_id=restored,path="nested-"+mode+"-export.musicxml")
        exported=open_score(engine,"nested-"+mode+"-export.musicxml")
        exported_ticks=run(engine,exported,sample_code)[0]
        nesting[mode]=dict(entries=sample,numeral_labels=numeral,
                           exported_reimported_ticks=exported_ticks,
                           engine_semantics_after_xml_roundtrip=music_signature(snapshot(engine,restored))==
                                                               music_signature(snapshot(engine,exported)))
    nesting["C"]["before_tick_adjustment"]=uncorrected_ticks
    nesting["A"]["four_bar_roundtrip"]=compare(root/"nested.musicxml",root/"nested-A-export.musicxml")
    return dict(status="PARTIAL",paths=data,nesting=nesting,
                note_definition="written pitch; staff, measure, layer, tick, duration; tuplets and lyrics")
