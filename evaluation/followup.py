"""Focused probes to disambiguate import, layout, and musical checks."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from engine_probe import Engine, render, snapshot
from score_cases import add, compare

TITLES = {3:"Layout",4:"Dornröschen",5:"Orchestral part",6:"Counterpoint",
          8:"Modern notation",9:"Musical diagnosis",10:"Exchange",11:"Revision"}


def lua(engine, sid, code, edit=False):
    return engine.script(sid,code,read_only=not edit,allow_error=True)


def music(engine, sid, case):
    voices = lua(engine,sid,'''local result={}
      for s in eachstaff(score) do
        for e in s:entries() do
          local notes={}
          for n in each(e.notes) do notes[#notes+1]=n.midi end
          result[#result+1]={s.number,e.measure.number,e.layer,e.tick,notes}
        end
      end
      return result''')["values"][0]
    by_time = {}
    ranges = {}
    for staff,bar,voice,tick,notes in voices:
        if notes:
            by_time.setdefault((bar,tick),{})[(staff,voice)] = notes
            ranges.setdefault((staff,voice),[]).extend(notes)
    result = {"ranges":{str(key):[min(notes),max(notes)] for key,notes in ranges.items()}}
    if case == 6:
        outer = [(when, cell[(1,1)][0],cell[(4,1)][0]) for when,cell in sorted(by_time.items())
                 if (1,1) in cell and (4,1) in cell]
        suspects = []
        for (start, high,low),(end, next_high,next_low) in zip(outer,outer[1:]):
            if (high-low)%12 == (next_high-next_low)%12 == 7 and (next_high-high)*(next_low-low)>0:
                suspects.append([start,end,[high,low],[next_high,next_low]])
        assert any(start == (1,0) for start, *_ in suspects)
        result["parallel_fifths_outer_voices"] = suspects
    else:
        findings = []
        for when,cell in sorted(by_time.items()):
            upper,lower = cell.get((1,1),[]),cell.get((2,1),[])
            if upper and lower:
                if set(upper)&set(lower):
                    findings.append([when,"same pitch across hands",sorted(set(upper)&set(lower))])
                elif min(upper)<max(lower):
                    findings.append([when,"hand crossing",[min(upper),max(lower)]])
                elif (min(upper)-max(lower))%12 in (1,2,6,10,11):
                    findings.append([when,"interval for musical review",min(upper)-max(lower)])
            if len(upper)>1 and max(upper)-min(upper)>12:
                findings.append([when,"right-hand span",max(upper)-min(upper)])
            if any(not 21<=pitch<=108 for notes in cell.values() for pitch in notes):
                findings.append([when,"outside A0–C8"])
        assert any(kind=="right-hand span" for _,kind,*_ in findings)
        assert any(kind=="same pitch across hands" for _,kind,*_ in findings)
        result["findings"] = findings
    return result


def normalized_music(model):
    return [model[key] for key in ("entries","measures")]


def layout(engine, sid):
    return lua(engine,sid,"return score:layout()")["values"][0]


def render_all(engine,sid,folder):
    number = len(layout(engine,sid)["pages"])
    return [render(engine,sid,folder,page) for page in range(1,number+1)]


def bounds(model):
    return [[s["page"],s["firstMeasure"],s["lastMeasure"],s["y"],s["height"]]
            for s in model["systems"]]


def native_edit_diff(before, after):
    import copy
    expected = copy.deepcopy(before)
    entry = expected["entries"][0]
    assert entry["notes"][0]["step"] == 1
    entry["notes"][0]["step"] = 2
    entry["raw"]["pitches"][0]["step"] = 2
    expected["measures"][0]["layers"][0][0]["pitches"][0]["step"] = 2
    return expected == after


def probe(binary, source_dir, root, case, finale):
    from shutil import copyfile
    copyfile(source_dir/"source.musicxml",root/"source.musicxml")
    original = ET.parse(root/"source.musicxml")
    if case == 9:
        measures = original.findall("./part/measure")
        first_lower = next(n for n in measures[0].findall("note") if n.findtext("staff") == "2")
        first_lower.find("pitch/step").text = "D"
        first_lower.find("pitch/octave").text = "5"
        for item in measures[3].findall("note"):
            if item.find("chord") is not None:
                item.find("pitch/step").text = "D"
                item.find("pitch/octave").text = "8"
        original.write(root/"source.musicxml",encoding="utf-8")
    if case == 8:
        # A regular eighth-note triplet is the valid positive control.
        first = original.find("./part/measure")
        for item in list(first):
            if item.tag != "attributes":
                first.remove(item)
        from score_cases import note
        note(first,"D",4,grace=True,kind="eighth")
        for i, step in enumerate("CDE"):
            item = note(first,step,5,4,"eighth",ratio=(3,2))
            if i in (0,2):
                add(add(item,"notations"),"tuplet",type="start" if i==0 else "stop")
        item = note(first,"F",5,alter="0.5")
        add(item,"accidental","quarter-sharp")
        note(first,"G",5,24,"half")
        original.write(root/"source.musicxml",encoding="utf-8")
    if case == 5:
        copyfile(source_dir/"native.maestro",root/"native.maestro")
    if case == 10 and finale:
        copyfile(finale,root/"manufacturer.musx")
    with Engine(binary,root) as engine:
        sid=engine.call("open_score",path="source.musicxml")["score_id"]
        before=snapshot(engine,sid)
        result={}
        if case in (6,9):
            return music(engine,sid,case)
        if case==3:
            native_id=engine.call("open_score",path="source.musicxml")["score_id"]
            original_native=snapshot(engine,native_id)
            engine.call("save_score",score_id=native_id,path="layout-baseline.maestro")
            native_reopen=engine.call("open_score",path="layout-baseline.maestro")["score_id"]
            reopened=snapshot(engine,native_reopen)
            result["native_notes_and_measures_equal"]=normalized_music(original_native)==normalized_music(reopened)
            result["native_break_sets_equal"]=sorted(lua(engine,native_id,"return score:breaks()")["values"][0]["systems"])==sorted(lua(engine,native_reopen,"return score:breaks()")["values"][0]["systems"])
            result["native_sounding_layout_equal"]=bounds(layout(engine,native_id))==bounds(layout(engine,native_reopen))
            result["before"]=bounds(layout(engine,sid))
            result["edit"]=lua(engine,sid,'''score:setBreaks({systems={5,9,13,21,25,29},pages={17}});
                 for s in eachstaff(score) do s.abbreviatedName="" end''',True)
            result["after"]=bounds(layout(engine,sid))
            result["music_equal"]=normalized_music(before)==normalized_music(snapshot(engine,sid))
            result["staff_label_after"]=lua(engine,sid,"return score.staves[1].abbreviatedName")
            result["render"]=render_all(engine,sid,root)
        if case==4:
            result["schema"]=lua(engine,sid,'return maestro.schema("item"), maestro.schema("list")')
            result["edit"]=lua(engine,sid,'''score.subtitle="Eine Rose für Dornröschen"
                score.composer="Testpartitur"
                score.pageTexts:add({text="Dornröschen · Titelrahmen",page=1,x=100,y=95,
                  fontSize=24,color="#543064"})''',True)
            result["texts"]=lua(engine,sid,'''local t={}; for x in each(score.pageTexts) do
                t[#t+1]=x:raw() end; return t''')
            result["render"]=render_all(engine,sid,root)
            result["svg_contains_subtitle"]="Eine Rose" in (root/"page-001.svg").read_text()
            result["svg_contains_frame"]="Titelrahmen" in (root/"page-001.svg").read_text()
            result["music_equal"]=normalized_music(before)==normalized_music(snapshot(engine,sid))
        if case==5:
            result["part_layout"]=lua(engine,sid,'''local out={}; for i=1,#score.parts do
              local l=score:layout(i)
              out[#out+1]={i,#l.pages,#l.systems,#l.measures}
            end; return out''')
            result["written_and_concert"]=lua(engine,sid,'''local out={}; for _,i in ipairs({1,3,4}) do
               local s=score.staves[i]; local n=s.measures[1]:layer(1)[1].notes[1]
               out[#out+1]={staff=s.name,midi=n.midi,name=n.name,transposition=s.transposition}
            end; return out''')
        if case==8:
            engine.call("save_score",score_id=sid,path="control.musicxml")
            result["control"]=compare(root/"source.musicxml",root/"control.musicxml")
            result["render"]=render_all(engine,sid,root)
        if case==8:
            from score_cases import note
            tree=ET.parse(root/"source.musicxml")
            measures=tree.findall("./part/measure")
            for item in list(measures[0]):
                if item.tag!="attributes":
                    measures[0].remove(item)
            measures[0].find("attributes/divisions").text="36"
            for i,step in enumerate("CDEFGABCD"):
                item=note(measures[0],step,5,8,"eighth",ratio=(9,4))
                tags=[]
                if i==0: tags.append((1,"start"))
                if i%3==0: tags.append((2,"start"))
                if i%3==2: tags.append((2,"stop"))
                if i==8: tags.append((1,"stop"))
                if tags:
                    notation=add(item,"notations")
                    for number,typ in tags:
                        add(notation,"tuplet",number=str(number),type=typ)
            note(measures[0],"G",5,72,"half")
            for m in measures[1:]:
                for n in m.findall("note/duration"):
                    n.text=str(int(n.text)*3)
            assert sum(int(x.text) for x in measures[0].findall("note/duration"))==144
            tree.write(root/"nested.musicxml",encoding="utf-8")
            nested=engine.call("open_score",path="nested.musicxml")["score_id"]
            engine.call("save_score",score_id=nested,path="nested-roundtrip.musicxml")
            result["nested_control"]=compare(root/"nested.musicxml",root/"nested-roundtrip.musicxml")
            nested_root=root/"nested-render"
            nested_root.mkdir()
            result["nested_render"]=render_all(engine,nested,nested_root)
        if case==10:
            copyfile(source_dir.parent/"07/source.musicxml",root/"vocal.musicxml")
            vocal=engine.call("open_score",path="vocal.musicxml")["score_id"]
            for ext in ("mid","mxl"):
                engine.call("save_score",score_id=vocal,path="vocal."+ext)
                reload=engine.call("open_score",path="vocal."+ext)["score_id"]
                target="vocal-"+ext+".musicxml"
                engine.call("save_score",score_id=reload,path=target)
                result["vocal_"+ext]=compare(root/"vocal.musicxml",root/target)
        if case==10 and finale:
            result["manufacturer_finale"]=engine.call("open_score",path="manufacturer.musx",allow_error=True)
        if case==11:
            result["first_entry"]=before["entries"][0]
            lua(engine,sid,'score.staves[1].measures[1]:layer(1)[1].notes[1].name="E5"',True)
            result["exact_note_only"]=native_edit_diff(before,snapshot(engine,sid))
        return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("first_results",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--finale",type=Path)
    a=p.parse_args()
    for case in TITLES:
        folder=a.output.resolve()/f"{case:02}"
        folder.mkdir(parents=True,exist_ok=False)
        try:
            result=probe(a.binary.resolve(),a.first_results/f"{case:02}",folder,case,a.finale)
        except Exception as error:
            import traceback
            traceback.print_exc()
            result={"error":repr(error)}
        (folder/"followup.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
