"""Generate original evaluation scores and measure real Maestro round trips."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import os
import signal
import time
import xml.etree.ElementTree as ET

from engine_probe import Engine, render, snapshot


def add(parent, tag, value=None, **attrs):
    child = ET.SubElement(parent, tag, attrs)
    if value is not None:
        child.text = str(value)
    return child


def note(measure, step, octave, duration=12, kind="quarter", voice=1, staff=None,
         alter=None, grace=False, ratio=None, unpitched=False, chord=False):
    item = add(measure, "note")
    if grace:
        add(item, "grace", slash="yes")
    if chord:
        add(item, "chord")
    pitch = add(item, "unpitched" if unpitched else "pitch")
    add(pitch, "display-step" if unpitched else "step", step)
    if alter is not None:
        add(pitch, "alter", alter)
    add(pitch, "display-octave" if unpitched else "octave", octave)
    if not grace:
        add(item, "duration", duration)
    add(item, "voice", voice)
    add(item, "type", kind)
    if ratio:
        tm = add(item, "time-modification")
        add(tm, "actual-notes", ratio[0])
        add(tm, "normal-notes", ratio[1])
    if staff:
        add(item, "staff", staff)
    return item


def fixture(case, path, count=None):
    piano = case in (2, 3, 4, 9, 11)
    vocal = case in (7, 11)
    orchestra = case in (5, 12)
    names = (["Flöte", "Oboe", "Klarinette in B", "Horn in F", "Violine", "Viola",
              "Violoncello", "Schlagzeug"] if orchestra else
             ["Sopran", "Alt", "Tenor", "Bass"] if case in (6, 7) else
             ["Klavier"] if piano else ["Flöte"])
    count = count or {2:32, 3:32, 4:8, 5:16, 6:8, 7:4, 8:4, 9:4, 10:4, 11:8, 12:100}[case]
    root = ET.Element("score-partwise", {"version": "4.0"})
    add(root, "movement-title", "Dornröschen" if case == 4 else f"Maestro · Paket {case:02}")
    if case == 4:
        credit = add(root, "credit", page="1")
        add(credit, "credit-words", "Dornröschen", **{"font-size":"30", "font-family":"serif",
            "default-x":"300", "default-y":"740", "justify":"center", "color":"#543064"})
        picture = add(root, "credit", page="1")
        add(picture, "credit-image", source="rose.svg", type="image/svg+xml",
            **{"default-x":"270", "default-y":"600", "width":"120", "height":"120"})
        path.with_name("rose.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">'
            '<path fill="#38203d" d="M58 115Q32 86 55 60Q18 59 20 24Q43 4 60 25Q82 4 100 24Q104 56 65 61Q48 90 66 115Z"/>'
            '<path fill="#7d2366" d="M60 28Q90 12 90 31Q87 49 62 52Q37 52 33 32Q39 17 60 28Z"/></svg>')
    listing = add(root, "part-list")
    if orchestra:
        group = add(listing, "part-group", type="start", number="1")
        add(group, "group-name", "Orchester")
        add(group, "group-symbol", "bracket")
    for p, name in enumerate(names):
        part = add(listing, "score-part", id=f"P{p+1}")
        add(part, "part-name", name)
        add(part, "part-abbreviation", name[:3] + ".")
    if orchestra:
        add(listing, "part-group", type="stop", number="1")
    for p, _ in enumerate(names):
        part = add(root, "part", id=f"P{p+1}")
        for bar in range(1, count+1):
            measure = add(part, "measure", number=str(bar))
            if case == 3 and bar in (5, 9, 13, 17, 21, 25, 29):
                add(measure, "print", **{"new-page" if bar == 17 else "new-system":"yes"})
            beats = 3 if piano and bar >= 17 else 4
            if bar in (1, 17):
                attributes = add(measure, "attributes")
                add(attributes, "divisions", 12)
                add(add(attributes, "key"), "fifths", 2 if bar == 17 else 0)
                meter = add(attributes, "time")
                add(meter, "beats", beats)
                add(meter, "beat-type", 4)
                if bar == 1:
                    if piano:
                        add(attributes, "staves", 2)
                    for staff in range(1, 3 if piano else 2):
                        clef = add(attributes, "clef", **({"number":str(staff)} if piano else {}))
                        bass = staff == 2 or (case in (6, 7) and p >= 2) or (orchestra and p == 6)
                        add(clef, "sign", "percussion" if orchestra and p == 7 else "F" if bass else "G")
                        add(clef, "line", 4 if bass else 2)
                    if orchestra and p in (2, 3):
                        transpose = add(attributes, "transpose")
                        add(transpose, "diatonic", -1 if p == 2 else -4)
                        add(transpose, "chromatic", -2 if p == 2 else -7)
            if piano and bar in (1, 2):
                direction = add(measure, "direction", placement="below")
                subtype = add(direction, "direction-type")
                add(subtype, "pedal", type="start" if bar == 1 else "stop", line="yes")
                add(add(add(direction, "direction-type"), "dynamics"), "p" if bar == 1 else "f")
                add(direction, "staff", 1)
            if case == 8 and bar == 1:
                note(measure, "D", 4, grace=True, kind="eighth")
                for i in range(9):
                    entry = note(measure, "CDE"[i%3], 5, 4, "16th", ratio=(9, 8))
                    if i in (0, 8):
                        notation = add(entry, "notations")
                        for n in (1, 2) if i == 0 else (2, 1):
                            add(notation, "tuplet", number=str(n), type="start" if i == 0 else "stop")
                entry = note(measure, "F", 5, alter="0.5")
                add(entry, "accidental", "quarter-sharp")
                add(add(add(entry, "notations"), "articulations"), "breath-mark")
                add(add(measure, "backup"), "duration", 48)
                for step in "CGC":
                    note(measure, step, 4, 16, "half", voice=2, ratio=(3, 2))
                continue
            if piano and bar in (1, 3):
                for i, step in enumerate("DEF"):
                    entry = note(measure, step, 5, 4, "eighth", staff=1, ratio=(3, 2))
                    if i in (0, 2):
                        add(add(entry, "notations"), "tuplet", type="start" if i == 0 else "stop")
                start = 1
            else:
                start = 0
            theme = ("CDEG","FEDC","GABC","DCAG","GCDB","AGFE","DEFG","EDCC")
            for beat in range(start, beats):
                step = theme[(bar-1)%len(theme)][beat]
                octave = 5 if piano else (4 if p < 3 else 3)
                if case == 6:
                    # C–G followed by D–A is a deliberately inserted parallel fifth.
                    step = ("GAEC" if p == 0 else "CDEG" if p == 3 else theme[(bar-1-p)%8])[beat] if bar == 1 else theme[(bar-1-p)%8][beat]
                if case == 9:
                    step, octave = ("C", 7) if bar == 4 else ("CDEG"[beat], 4)
                entry = note(measure, step, octave, staff=1 if piano else None,
                             alter=1 if case == 3 and beat in (1, 3) else None,
                             unpitched=orchestra and p == 7)
                if piano and ((bar, beat) in ((1,1),(2,2)) or case == 3 and beat in (0,3)):
                    add(add(entry,"notations"),"slur",number="1",
                        type="start" if (bar, beat) == (1,1) or case == 3 and beat == 0 else "stop")
                if vocal and beat < 3:
                    for verse, syllables in [(1, ("Blü", "ten", "süß")), (2, ("Schö", "ne", "Nacht"))]:
                        lyric = add(entry, "lyric", number=str(verse))
                        add(lyric, "syllabic", ("begin","end","single")[beat])
                        add(lyric, "text", syllables[beat] if p % 2 == 0 else ("Früh", "ling", "grüßt")[beat])
                        if beat == 2:
                            add(lyric, "extend", type="start")
                if case == 9 and bar == 4:
                    note(measure, "B", 7, staff=1, chord=True)
            if piano:
                for voice, staff, step, octave in ((2, 1, "G", 4), (3, 2, "C", 3)):
                    add(add(measure, "backup"), "duration", beats*12)
                    if case == 9 and staff == 2:
                        step, octave = [("C",4),("B",3),("F",5),("C",3)][bar-1]
                    entry = note(measure, step, octave, beats*12, "whole" if beats == 4 else "half",
                                 voice=voice, staff=staff)
                    if beats == 3:
                        add(entry, "dot")
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def signature(path):
    """Note starts and durations in rational quarters, disregarding XML divisions."""
    xml = ET.parse(path)
    events = Counter()
    groups = Counter()
    accents = Counter()
    for part in xml.findall("./part"):
        pid = part.get("id")
        div = 1
        for measure in part.findall("measure"):
            bar = int(measure.get("number"))
            div = int(measure.findtext("attributes/divisions", str(div)))
            cursor = Fraction()
            onset = Fraction()
            for item in measure:
                duration = Fraction(int(item.findtext("duration", "0")), div)
                if item.tag == "note":
                    if item.find("chord") is None:
                        onset = cursor
                        cursor += duration
                    pitch = item.find("pitch")
                    unpitched = item.find("unpitched")
                    if pitch is not None:
                        key = (pitch.findtext("step"), pitch.findtext("octave"), str(Fraction(pitch.findtext("alter","0"))))
                    elif unpitched is not None:
                        key = ("unpitched", unpitched.findtext("display-step"), unpitched.findtext("display-octave"))
                    else:
                        continue
                    events[(pid, bar, item.findtext("staff","1"), str(onset), str(duration), key)] += 1
                    groups[(pid, bar, item.findtext("staff","1"), item.findtext("voice","1"))] += 1
                    for lyric in item.findall("lyric"):
                        accents[("lyric", pid, bar, str(onset), lyric.get("number","1"),
                                 lyric.findtext("syllabic"), lyric.findtext("text"),
                                 lyric.find("extend") is not None)] += 1
                elif item.tag == "backup":
                    cursor -= duration
                elif item.tag == "forward":
                    cursor += duration
    return events, groups, accents


def features(path):
    root = ET.parse(path)
    paths = ["part", ".//staves", ".//time", ".//key", ".//transpose", ".//part-group",
             ".//slur", ".//pedal", ".//dynamics", ".//tuplet", ".//time-modification",
             ".//credit-image", ".//credit-words", ".//lyric", ".//extend", ".//grace", ".//unpitched"]
    return {path:len(root.findall(path)) for path in paths}


def compare(source, exported):
    source_events, source_voices, source_lyrics = signature(source)
    events, voices, lyrics = signature(exported)
    source_ids = list(dict.fromkeys(key[0] for key in source_events))
    dest_ids = list(dict.fromkeys(key[0] for key in events))
    ids = dict(zip(dest_ids, source_ids))
    def normalize(counter, index):
        return Counter({(*key[:index], ids.get(key[index], key[index]), *key[index+1:]):n
                        for key, n in counter.items()})
    events, voices, lyrics = normalize(events,0), normalize(voices,0), normalize(lyrics,1)
    def difference(expected, received):
        return {"source":sum(expected.values()), "export":sum(received.values()),
                "missing":sum((expected-received).values()), "extra":sum((received-expected).values()),
                "missing_examples":list(expected-received)[:6], "extra_examples":list(received-expected)[:6]}
    return {"notes":difference(source_events,events), "voice_numbers":difference(source_voices,voices),
            "lyrics":difference(source_lyrics,lyrics), "features_source":features(source),
            "features_export":features(exported)}


def run_case(binary, root, case, count=None):
    limit = 300 if case == 12 else 120
    source = root / "source.musicxml"
    fixture(case, source, count)
    result = {"case":case, "counts":count}
    with Engine(binary, root, limit) as engine:
        if case == 12:
            for label, args in [
                ("read", ["eval","assert(score.measureCount == "+str(count)+")",source]),
                ("write", ["eval","assert(score.measureCount == "+str(count)+")",source,"-o",root/"cli-native"]),
            ]:
                command = [str(binary), *map(str,args), "--seconds", "300"]
                started = time.monotonic()
                with subprocess.Popen(command, stdout=(root/"stdout").open("w"),
                                      stderr=(root/"stderr").open("w")) as proc:
                    import select
                    pidfd = os.pidfd_open(proc.pid)
                    try:
                        if not select.select([pidfd], [], [], 300)[0]:
                            proc.send_signal(signal.SIGKILL)
                        _, status, usage = os.wait4(proc.pid, 0)
                        proc.returncode = os.waitstatus_to_exitcode(status)
                    finally:
                        os.close(pidfd)
                result[label] = {"elapsed_s":round(time.monotonic()-started,3),
                                 "peak_rss_kib":usage.ru_maxrss,"exit":proc.returncode,
                                 "command":command,"stdout":(root/"stdout").read_text(),
                                 "stderr":(root/"stderr").read_text()}
        opened = engine.call("open_score", path=source.name)
        sid = opened["score_id"]
        result["open"] = opened
        before = None if case == 12 else snapshot(engine,sid)
        started = time.monotonic()
        layout = engine.script(sid, "return score:layout()")["values"][0]
        result["layout_s"] = round(time.monotonic()-started, 3)
        result["layout"] = {key:len(layout.get(key,[])) for key in ("pages","systems","measures","entries","slurs")}
        result["system_breaks"] = [[s["firstMeasure"],s["lastMeasure"],s["page"]] for s in layout["systems"]]
        for name,value in [("snapshot",before),("layout",layout)]:
            if value is not None:
                (root/f"{name}.json").write_text(json.dumps(value,ensure_ascii=False,sort_keys=True))
        result["render"] = {}
        pages = range(1,len(layout["pages"])+1) if case != 12 else sorted({1,len(layout["pages"])})
        for page in pages:
            started = time.monotonic()
            size = render(engine,sid,root,page)
            result["render"][page] = {"chars":size,"elapsed_s":round(time.monotonic()-started,3)}
        engine.call("save_score",score_id=sid,path="native.maestro")
        engine.call("save_score",score_id=sid,path="export.musicxml")
        if before is not None:
            reopened = engine.call("open_score",path="native.maestro")["score_id"]
            result["native_snapshot_equal"] = snapshot(engine,reopened) == before
        result["round_trip"] = compare(source,root/"export.musicxml")
        if case in (3,4,5,6,8,9,10,11,12):
            special(engine,sid,root,case,result,before)
    return result


def special(engine, sid, root, case, result, before):
    if case == 3:
        result["breaks"] = engine.script(sid,"return score:breaks()")
    if case in (4,5,8,9,11):
        result["inspection"] = engine.script(sid, '''return {
          fields=score:fields(), pageTexts=#score.pageTexts, parts=#score.parts,
          blankPages=#score.blankPages, firstMeasure=score.staves[1].measures[1]:fields(),
          staves=(function() local out={}; for s in eachstaff(score) do
            out[#out+1]={name=s.name,abbr=s.abbreviatedName,x=s.transposition,perc=s.isPercussion}
          end; return out end)()
        }''')
    if case == 6:
        result["commands"] = engine.script(sid,"return editor.commands()")
    if case in (4,11):
        before_hash = hashlib.sha256((root/"source.musicxml").read_bytes()).hexdigest()
        if case == 4:
            edit = "score:insertMeasures(3,1)"
        else:
            edit = """local e=score.staves[1].measures[1]:layer(1)[1];
              assert(score.measureCount==8 and score.title=='Maestro · Paket 11' and e.notes[1].name=='D5');
              e.notes[1].name='E5'"""
            result["wrong_target"] = engine.script(sid, edit.replace("==8","==9"), read_only=False, allow_error=True)
            assert snapshot(engine,sid) == before
        result["edit"] = engine.script(sid,edit,read_only=False,allow_error=True)
        changed = snapshot(engine,sid)
        result["edit_changed"] = changed != before
        engine.call("save_score",score_id=sid,path="edited.maestro")
        reloaded = engine.call("open_score",path="edited.maestro")["score_id"]
        result["edited_reopen_equal"] = snapshot(engine,reloaded) == changed
        edited_root = root / "edited-render"
        edited_root.mkdir()
        edited_layout = engine.script(reloaded,"return score:layout()")["values"][0]
        result["edited_render"] = [render(engine,reloaded,edited_root,page)
                                   for page in range(1,len(edited_layout["pages"])+1)]
        engine.call("undo",score_id=sid)
        result["undo_equal"] = snapshot(engine,sid) == before
        result["source_unchanged"] = before_hash == hashlib.sha256((root/"source.musicxml").read_bytes()).hexdigest()
        (root/"edited.json").write_text(json.dumps(changed,ensure_ascii=False,sort_keys=True))
    if case == 10:
        result["formats"] = {}
        for ext in ["mxl","mid","musx"]:
            filename = "exchange."+ext
            saved = engine.call("save_score",score_id=sid,path=filename,allow_error=True)
            record = {"save":saved}
            result["formats"][ext] = record
            if not (root/filename).is_file():
                continue
            opened = engine.call("open_score",path=filename,allow_error=True)
            record["open"] = opened
            if isinstance(opened,dict) and "score_id" in opened:
                path = "exchange-"+ext+".musicxml"
                engine.call("save_score",score_id=opened["score_id"],path=path)
                record["compare"] = compare(root/"source.musicxml",root/path)
    if case == 12:
        status = Path(f"/proc/{engine.process.pid}/status").read_text()
        result["mcp_session_peak"] = next(line for line in status.splitlines() if line.startswith("VmHWM:"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("cases",nargs="+",type=int)
    args = parser.parse_args()
    for case in args.cases:
        for count in (100,300) if case == 12 else (None,):
            folder = args.output.resolve() / (f"{case:02}-{count}" if count else f"{case:02}")
            folder.mkdir(parents=True,exist_ok=False)
            try:
                result = run_case(args.binary.resolve(),folder,case,count)
            except Exception as error:
                result = {"case":case,"error":repr(error)}
                import traceback
                traceback.print_exc()
            (folder/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
            print(case,count,"error" if "error" in result else "measured",flush=True)
