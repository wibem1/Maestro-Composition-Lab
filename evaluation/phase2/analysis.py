"""Run unmodified vendor Lua extracted locally from the pinned vendor binary."""
import re
import time

from common import *
from score_cases import add, note
from followup import music as phase1_music


SCRIPTS = {
    "voice": "Check voice leading",
    "species": "Check species counterpoint",
    "fugue": "Analyze the fugue",
}


def vendor_scripts(binary, root):
    data=binary.read_bytes()
    scripts={}
    for token in re.finditer(rb'--\[\[ maestro\n',data):
        offset=token.start()
        source=data[offset:data.index(b"\0",offset)]
        for label,title in SCRIPTS.items():
            if ('en = "'+title+'"').encode() in source[:410]:
                assert label not in scripts
                path=root/(label+".lua")
                path.write_bytes(source)
                scripts[label]=(path,hashlib.sha256(source).hexdigest())
    assert scripts.keys()==SCRIPTS.keys()
    return scripts


def xml_score(path,title,parts,fifths=0):
    root=ET.Element("score-partwise",version="4.0")
    add(root,"movement-title",title)
    listing=add(root,"part-list")
    for p,(name,bars) in enumerate(parts):
        pid=f"P{p+1}"
        add(add(listing,"score-part",id=pid),"part-name",name)
        part=add(root,"part",id=pid)
        for bar,events in enumerate(bars,1):
            measure=add(part,"measure",number=str(bar))
            if bar==1:
                attrs=add(measure,"attributes")
                add(attrs,"divisions",12)
                add(add(attrs,"key"),"fifths",fifths)
                meter=add(attrs,"time")
                add(meter,"beats",4)
                add(meter,"beat-type",4)
                clef=add(attrs,"clef")
                add(clef,"sign","F" if name in ("Bass","Tenor") else "G")
                add(clef,"line",4 if name in ("Bass","Tenor") else 2)
            amounts={1:(48,"whole"),2:(24,"half"),4:(12,"quarter")}
            length,kind=amounts[len(events)]
            for pitch in events:
                if pitch=="r":
                    event=add(measure,"note"); add(event,"rest")
                    add(event,"duration",length); add(event,"type",kind)
                else:
                    offset={"#":1,"b":-1}.get(pitch[1]) if len(pitch)==3 else None
                    note(measure,pitch[0],int(pitch[-1]),length,kind,alter=offset)
    ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)


def score_fixtures(root):
    cad = [("E4","C4","G3","C3"),("F4","C4","A3","F2"),("F4","B3","G3","G2"),("E4","C4","G3","C3")]
    bad = [("G4","E4","C4","C3"),("A4","F4","D4","D3"),cad[2],cad[3]]
    unresolved = cad[:3]+[("E4","Bb3","G3","C3")]
    for tag,chords in (("satb-clean",cad),("satb-parallel",bad),("satb-leading-tone",unresolved)):
        xml_score(root/(tag+".musicxml"),tag,[(n,[[ch[i]] for ch in chords])
                  for i,n in enumerate(("Soprano","Alto","Tenor","Bass"))])
    for tag,tone in (("species-clean","A3"),("species-tritone","B3")):
        xml_score(root/(tag+".musicxml"),tag,[("Counterpoint",[[p] for p in ("D4",tone,"C#4","D4")]),
                  ("Bass",[[p] for p in ("D3","F3","E3","D3")])])
    upper=["C4 G4 E4 F4","D4 E4 D4 C4","E4 G4 F4 E4","D4 C4 B3 G4","C5 B4 A4 G4","E4 D4 B3 C4"]
    for tag,answer in (("fugue-real","G3 D4 B3 C4"),("fugue-tonal","G3 C4 B3 C4"),
                       ("fugue-mutant","G3 F4 C#4 Eb4")):
        lower=["r","r",answer,"A3 B3 A3 G3","A3 F3 D3 G3","C3 B2 G2 C3"]
        xml_score(root/(tag+".musicxml"),tag,[("Soprano",[x.split() for x in upper]),
                  ("Bass",[x.split() for x in lower])])


def bin_metric(clean,target,check):
    predicted=[check(clean),check(target)]
    return dict(tp=int(predicted[1]),fn=int(not predicted[1]),fp=int(predicted[0]),tn=int(not predicted[0]))


def package(engine):
    root=engine.root
    scripts=vendor_scripts(engine.binary,root)
    score_fixtures(root)
    dump(root/"phase1-parallel.maestro",prior_model("results/06/native.maestro"))
    outputs={}
    native_ids={}
    all_fixtures=sorted(root.glob("*.musicxml"))
    for source in all_fixtures:
        sid=open_score(engine,source.name)
        native_ids[source.stem]=sid
        save(engine,sid,source.stem+".maestro")
    cases={"voice":["satb-clean","satb-parallel","satb-leading-tone","phase1-parallel"],
           "species":["species-clean","species-tritone"],
           "fugue":["fugue-real","fugue-tonal","fugue-mutant"]}
    options={"voice":["chorale=true","color=false","hidden=true","contrary=true"],
             "species":["species=1","color=false"],
             "fugue":["style=instrumental","dissonances=true","color=false"]}
    for kind,names in cases.items():
        outputs[kind]={}
        for name in names:
            args=[v for arg in options[kind] for v in ("-p",arg)]
            started=time.monotonic()
            result=json.loads(engine.cli("run",scripts[kind][0],root/(name+".maestro"),
                                        "--language","en","--json",*args))["results"][0]
            assert result["ok"]
            assert result["changes"]==0
            outputs[kind][name]={"lines":result["output"],"elapsed_s":round(time.monotonic()-started,3)}
    independent=phase1_music(engine,open_score(engine,"phase1-parallel.maestro"),6)
    def lines(kind,name):
        return "\n".join(outputs[kind][name]["lines"]).lower()
    metrics={
        "satb_outer_parallel_fifths":bin_metric(lines("voice","satb-clean"),lines("voice","satb-parallel"),
                                               lambda x: bool(re.search(r"soprano.bass: parallel fifths",x))),
        "first_species_dissonance":bin_metric(lines("species","species-clean"),lines("species","species-tritone"),
                                              lambda x: bool(re.search(r"m\. 2 .*dissonan",x))),
    }
    metrics["chorale_unresolved_leading_tone"]=bin_metric(
        lines("voice","satb-clean"),lines("voice","satb-leading-tone"),lambda x:"unresolved leading tone" in x)
    baseline_found="sopran–bass: parallel fifths" in lines("voice","phase1-parallel")
    matches={n:[x for x in outputs["fugue"][n]["lines"] if re.search(r"answer|subject|entr",x,re.I)]
             for n in cases["fugue"]}
    return dict(status="PARTIAL", hashes={k:v[1] for k,v in scripts.items()},vendor=outputs,
                targeted_binary_metrics=metrics, phase1_case=independent,
                vendor_confirms_phase1_outer_fifth=baseline_found,fugue_classification=matches)
