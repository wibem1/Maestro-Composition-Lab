"""Deterministic musical assessment of drafts and native Maestro snapshots."""
from collections import defaultdict
from copy import deepcopy
from itertools import combinations
import re
from statistics import median

import composition as composition
import expression


PITCH = re.compile(r"([A-G])(bb|##|b|#|x)?(-?\d+)")
PIANO = re.compile(r"\b(?:piano\w*|klavier\w*|flügel\w*|grand)\b", re.I)
RANGES = (
    (re.compile(r"sopran|soprano", re.I), (60, 81)),
    (re.compile(r"\balt(?:o)?\b", re.I), (55, 74)),
    (re.compile(r"tenor", re.I), (48, 69)),
    (re.compile(r"violoncello|\bcello\b", re.I), (36, 84)),
    (re.compile(r"\bviolin[ea]?\b", re.I), (55, 103)),
    (re.compile(r"\bflute\b|\bflöte\b", re.I), (60, 96)),
)


def midi(pitch):
    token = PITCH.fullmatch(pitch)
    if token is None:
        return None
    step, sign, octave = token.groups()
    return (int(octave) + 1) * 12 + dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))[step] + {
        None: 0, "b": -1, "bb": -2, "#": 1, "##": 2, "x": 2,
    }[sign]


def format_findings(report):
    return [f"{i['kind']} · System {i['staff']}, Takt {i['bar']}, Stimme {i['layer']}: {i['message']}"
            for i in report["findings"]]


def generated_rows(score):
    rows = []
    for si, staff in enumerate(score["staves"], 1):
        for bi, bar in enumerate(staff["bars"], 1):
            beats, denominator = bar.get("time", score["time"])
            _, effective = expression.groups(bar, composition.duration_ticks)
            for vi, voice in enumerate(bar["voices"], 1):
                tick = 0
                for ei, event in enumerate(voice, 1):
                    ticks = effective.get((vi, ei), composition.duration_ticks(event[0]))
                    rows.append(dict(staff=si, bar=bi, layer=vi, index=ei, tick=tick,
                                     ticks=ticks, bar_ticks=beats*3840//denominator,
                                     pitches=event[1], tied=event[3], name=staff["name"]))
                    tick += ticks
    return rows


def native_rows(source):
    return [dict(e, name=staff["name"], bar_ticks=bar.get("ticks"))
            for staff in source["staves"] for bar in staff["measures"] for e in bar["entries"]]


def inspect(rows):
    findings = []
    voices = defaultdict(list)
    onsets = defaultdict(list)

    def finding(row, kind, message):
        findings.append({**{k: row[k] for k in ("staff", "bar", "layer", "tick")},
                         "kind":kind, "message":message})

    for row in rows:
        voice = (row["staff"], row["bar"], row["layer"])
        if not row.get("is_grace") and type(row.get("ticks")) is int:
            voices[voice].append(row)
        values = [midi(pitch) for pitch in row["pitches"]]
        values = [value for value in values if value is not None]
        if not values:
            continue
        piano = PIANO.search(row["name"])
        if piano and any(not 21 <= value <= 108 for value in values):
            finding(row, "Klavierumfang", "Ton außerhalb A0–C8: " + ", ".join(row["pitches"]))
        if piano and max(values)-min(values)>12:
            finding(row, "Handspanne", "Griff über einer Oktave. Handwechsel oder Arpeggio prüfen.")
        for instrument, (lower, upper) in RANGES:
            if instrument.search(row["name"]) and any(not lower <= value <= upper for value in values):
                finding(row, "Register", "Ton außerhalb des Richtbereichs für diese Stimme. Klingende Lage prüfen.")
                break
        if not row.get("is_grace") and len(values)==1:
            onsets[(row["bar"],row["tick"])].append((row,values[0]))

    for group in voices.values():
        limit = group[-1].get("bar_ticks")
        if type(limit) is not int:
            continue
        end = max(row["tick"]+row["ticks"] for row in group)
        if end!=limit:
            finding(group[-1], "Taktfüllung",
                    f"Stimme endet bei {end} statt {limit} Ticks. Auftakt, Pause oder Taktwechsel prüfen.")

    previous = {}
    for location, simultaneous in sorted(onsets.items()):
        adjacent = {}
        for (lower, first), (upper, second) in combinations(sorted(
            simultaneous,key=lambda p:(p[0]["staff"],p[0]["layer"])),2):
            a = (lower["staff"],lower["layer"])
            b = (upper["staff"],upper["layer"])
            pair = (a,b)
            interval = abs(first-second)%12
            if interval in (1, 2, 6, 10, 11) and location[1]==0:
                finding(lower,"Dissonanz","Spannungsintervall am Taktbeginn. Absicht und Auflösung prüfen.")
            if pair in previous:
                _, old_first, old_second = previous[pair]
                if (interval in (0,7) and abs(old_first-old_second)%12==interval
                    and (first-old_first)*(second-old_second)>0):
                    finding(lower,"Stimmführung",
                            "Parallele Oktaven oder Quinten bei gemeinsamen Einsätzen. Satzstil prüfen.")
            adjacent[pair]=(location,first,second)
        previous=adjacent
    return {"entry_count":len(rows),"findings":findings[:100],
            "additional_findings":max(0,len(findings)-100)}


def assess_native(source):
    return inspect(native_rows(source))


def review_draft(score, auto_revise=True):
    """Repair an impossible piano pitch only if octave relocation is unambiguous in context."""
    revised = deepcopy(score)
    rows = generated_rows(revised)
    before = inspect(rows)
    edits = []
    by_voice = defaultdict(list)
    for row in rows:
        by_voice[row["staff"],row["layer"]].append(row)
    for group in by_voice.values():
        if not auto_revise or not PIANO.search(group[0]["name"]):
            continue
        staff = revised["staves"][group[0]["staff"]-1]
        if staff.get("lyrics"):
            continue
        for index,row in enumerate(group):
            names = row["pitches"]
            if len(names)!=1 or row["tied"] or (index and group[index-1]["tied"]):
                continue
            pitch = names[0]
            current = midi(pitch)
            if current is None or 21<=current<=108:
                continue
            neighbors = [midi(e["pitches"][0]) for e in group[max(0,index-2):index+3]
                         if e is not row and len(e["pitches"])==1 and not e["tied"]]
            neighbors = [n for n in neighbors if n is not None and 21<=n<=108]
            if len(neighbors)<2:
                continue
            candidate = PITCH.fullmatch(pitch)
            options = [pitch[:candidate.start(3)]+str(octave) for octave in range(9)]
            center = median(neighbors)
            possible = sorted((abs(midi(name)-center),name) for name in options if 21<=midi(name)<=108)
            if len(possible)>1 and possible[0][0]==possible[1][0]:
                continue
            replacement = possible[0][1]
            names[0]=replacement
            edits.append({**{k:row[k] for k in ("staff","bar","layer","tick","index")},
                          "before":pitch,"after":replacement,
                          "reason":"Außerhalb des Klavierumfangs. Oktavlage an unmittelbare Stimme angepasst."})
    final = inspect(rows)
    # A pitch correction must not create an additional independent warning.
    known = {(f["staff"],f["bar"],f["layer"],f["tick"],f["kind"]) for f in before["findings"]}
    if any((f["staff"],f["bar"],f["layer"],f["tick"],f["kind"]) not in known
           for f in final["findings"]):
        revised, final, edits = score, before, []
    return revised, {**final,"corrections":edits,"original_findings":before["findings"]}


def attach_source_report(source):
    source["score_intelligence"] = assess_native(source)
    return source


def plan_native(source):
    """Propose an octave-only correction on an explicitly selected native note."""
    rows = native_rows(source)
    chosen = set(source["selected_ids"])
    by_voice = defaultdict(list)
    for row in rows:
        by_voice[row["staff"],row["layer"]].append(row)
    changes=[]
    for group in by_voice.values():
        group.sort(key=lambda e:(e["bar"],e["tick"]))
        if not PIANO.search(group[0]["name"]):
            continue
        for index,row in enumerate(group):
            if (row["id"] not in chosen or len(row["pitches"])!=1 or row["tied"]
                    or row.get("is_grace") or row["raw"].get("lyrics")
                    or (index and group[index-1]["tied"])):
                continue
            pitch=row["pitches"][0]
            current=midi(pitch)
            if current is None or 21<=current<=108:
                continue
            near=[midi(e["pitches"][0]) for e in group[max(0,index-2):index+3]
                  if e is not row and len(e["pitches"])==1 and not e.get("is_grace")]
            near=[note for note in near if note is not None and 21<=note<=108]
            if len(near)<2:
                continue
            token=PITCH.fullmatch(pitch)
            candidates=[pitch[:token.start(3)]+str(octave) for octave in range(9)]
            distances=sorted((abs(midi(p)-median(near)),p) for p in candidates if 21<=midi(p)<=108)
            if len(distances)>1 and distances[0][0]==distances[1][0]:
                continue
            changes.append(dict(id=row["id"],before=pitch,after=distances[0][1],
                                staff=row["staff"],bar=row["bar"],layer=row["layer"],tick=row["tick"]))
    return changes


def native_revision_lua(source,changes):
    """Verify all note data and annotations in the same native transaction."""
    import workspace

    expected=[dict(id=e["id"],staff=e["staff"],bar=e["bar"],layer=e["layer"],tick=e["tick"],
                   raw=e["raw"]) for e in workspace.entries(source)]
    return workspace.LUA_JSON+"\nlocal expected="+workspace.lua(expected)+"""
assert(json(score:raw())=="""+workspace.lua(source["guard"])+""",'Partiturkopf wurde veraendert')
local refs={};local count=0
for e in score:entries() do refs[e.id]=e;count=count+1 end
assert(count==#expected,'Anzahl der Eintraege wurde veraendert')
for _,x in ipairs(expected) do local e=assert(refs[x.id],'Eintrag fehlt')
 assert(e.staff.number==x.staff and e.measure.number==x.bar and e.layer==x.layer and e.tick==x.tick
        and json(e:raw())==json(x.raw),'Partitur wurde seit dem Einlesen veraendert')
end
local edits="""+workspace.lua(changes)+"""
local touched={}
for _,change in ipairs(edits) do
 local e=assert(refs[change.id],'Ziel fehlt');local n=e.notes[1]
 assert(#e.notes==1 and n.name==change.before,'Tonhoehe weicht von der Vorschau ab')
 n.name=change.after
 assert(n.name==change.after and n.midi>=21 and n.midi<=108,'Tonhoehe konnte nicht geschrieben werden')
 touched[e.id]=true
end
for _,x in ipairs(expected) do
 local r=refs[x.id]:raw()
 if touched[x.id] then
  for _,k in ipairs({'step','octave','alter'}) do r.pitches[1][k]=x.raw.pitches[1][k] end
 end
 assert(json(r)==json(x.raw),'Musik ausserhalb der erlaubten Tonhoehe wurde veraendert')
end
assert(json(score:raw())=="""+workspace.lua(source["guard"])+""",'Partiturmerkmale wurden veraendert')
print('WORKSPACE_APPLIED')
"""
