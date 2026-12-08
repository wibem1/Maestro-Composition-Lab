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


def _satb_repairs(source, rows, selected):
    """Apply local chord-function evidence to selected, strong-beat SATB notes."""
    names=[s["name"] for s in source["staves"]]
    if len(names)!=4 or not all(re.fullmatch(pattern,name.strip(),re.I)
            for pattern,name in zip(("sopran(?:o)?","alt(?:o)?","tenor","bass"),names)):
        return []
    key=source.get("key")
    if not isinstance(key,dict) or key.get("mode","major")!="major" or key.get("minor"):
        return []
    fifths=key.get("fifths")
    if type(fifths) is not int:
        return []
    tonic=fifths*7%12
    first=defaultdict(dict)
    for row in rows:
        if row["layer"]==1 and row["tick"]==0 and len(row["pitches"])==1:
            tone=midi(row["pitches"][0])
            if tone is not None:
                first[row["bar"]][row["staff"]]=(row,tone)

    def can_change(row):
        return (row["id"] in selected and not row["tied"] and not row.get("is_grace")
                and not row["raw"].get("lyrics")
                and not any(e["staff"]==row["staff"] and e["layer"]==row["layer"]
                            and e["bar"]==row["bar"]-1 and e["tied"] for e in rows))

    def edit(row,replacement,reason):
        name=("C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B")[replacement%12]+str(replacement//12-1)
        return dict(id=row["id"],before=row["pitches"][0],after=name,reason=reason,
                    note_index=1,count=1,staff=row["staff"],bar=row["bar"],layer=1,tick=0)

    changes=[]
    for bar,current in sorted(first.items()):
        prior=first.get(bar-1,{})
        if len(current)!=4 or len(prior)!=4:
            continue
        pitches={k:v[1] for k,v in current.items()}
        previous={k:v[1] for k,v in prior.items()}
        # Dominant seventh to root-position tonic. The three other voices must
        # independently identify the tonic triad and the previous bass its dominant.
        dominant={(tonic+i)%12 for i in (7,11,2,5)}
        triad={(tonic+i)%12 for i in (0,4,7)}
        chord_before={t%12 for t in previous.values()}
        for staff in (2,3):
            row,current_tone=current[staff]
            other={n%12 for i,n in pitches.items() if i!=staff}
            lead=previous[staff]
            if (can_change(row) and pitches[4]%12==tonic and other==triad
                    and previous[4]%12==(tonic+7)%12 and chord_before<=dominant
                    and (tonic+5)%12 in chord_before and lead%12==(tonic+11)%12
                    and current_tone%12 not in triad
                    and pitches[staff-1]>=lead+1>=pitches[staff+1]):
                changes.append(edit(row,lead+1,"Nicht aufgelöster Leitton in eindeutiger Dominant-Tonika-Kadenz"))
        row,sop=current[1]
        bass=pitches[4]
        old_sop,old_bass=previous[1],previous[4]
        following=first.get(bar+1,{})
        if not (can_change(row) and 1 in following and (sop-bass)%12==(old_sop-old_bass)%12==7
                and (sop-old_sop)*(bass-old_bass)>0):
            continue
        other={pitches[i]%12 for i in (2,3,4)}
        implied=[{root,(root+third)%12,(root+7)%12} for root in range(12) for third in (3,4)
                 if {root,(root+third)%12,(root+7)%12}==other]
        if len(implied)!=1 or sop%12 not in other:
            continue
        next_tone=following[1][1]
        replacements=sorted((abs(n-old_sop)+abs(n-next_tone),n) for n in range(max(60,pitches[2]),82)
                            if n%12 in other and (n-bass)%12 not in (0,7))
        if replacements and (len(replacements)==1 or replacements[0][0]<replacements[1][0]):
            changes.append(edit(row,replacements[0][1],"Außenstimmenquinte bei eindeutigem Dreiklang"))
    return changes


def plan_native(source):
    """Propose reversible, same-pitch-class corrections in the selected piano voice."""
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
            names=row["pitches"]
            raw=row["raw"]
            if (row["id"] not in chosen or not names or row["tied"]
                    or row.get("is_grace") or raw.get("lyrics") or raw.get("arpeggio")
                    or (index and group[index-1]["tied"])):
                continue
            values=[midi(pitch) for pitch in names]
            if any(value is None for value in values):
                continue
            if len(names)==1 and not 21<=values[0]<=108:
                near=[midi(e["pitches"][0]) for e in group[max(0,index-2):index+3]
                      if e is not row and len(e["pitches"])==1 and not e.get("is_grace")]
                near=[note for note in near if note is not None and 21<=note<=108]
                if len(near)<2:
                    continue
                note_index=0
                low,high=21,108
                target=median(near)
                reason="Klavierumfang"
            elif len(names)==2 and max(values)-min(values)>24 and min(values)>=21:
                note_index=values.index(max(values))
                low,high=min(values)+1,min(min(values)+12,108)
                target=high
                reason="Klaviergriff"
            else:
                continue
            pitch=names[note_index]
            match=PITCH.fullmatch(pitch)
            candidates=[pitch[:match.start(3)]+str(octave) for octave in range(9)]
            distances=sorted((abs(midi(p)-target),p) for p in candidates if low<=midi(p)<=high)
            if not distances or len(distances)>1 and distances[0][0]==distances[1][0]:
                continue
            changes.append(dict(id=row["id"],before=pitch,after=distances[0][1],reason=reason,
                                note_index=note_index+1,count=len(names),staff=row["staff"],
                                bar=row["bar"],layer=row["layer"],tick=row["tick"]))
    changes.extend(_satb_repairs(source,rows,chosen))
    candidate=deepcopy(rows)
    by_id={row["id"]:row for row in candidate}
    for change in changes:
        by_id[change["id"]]["pitches"][change["note_index"]-1]=change["after"]
    def keys(report):
        return {(f["staff"],f["bar"],f["layer"],f["tick"],f["kind"]) for f in report["findings"]}
    if keys(inspect(candidate))-keys(inspect(rows)):
        return []
    return changes


def patch_preview(source,changes):
    import workspace

    original={e["id"]:e["pitches"] for e in workspace.entries(source)}
    preview=[]
    for change in changes:
        pitches=original[change["id"]][:]
        pitches[change["note_index"]-1]=change["after"]
        preview.append({"id":change["id"],"pitches":pitches})
    return preview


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
 local e=assert(refs[change.id],'Ziel fehlt');local n=e.notes[change.note_index]
 assert(#e.notes==change.count and n.name==change.before,'Tonhoehe weicht von der Vorschau ab')
 n.name=change.after
 assert(n.name==change.after and n.midi>=21 and n.midi<=108,'Tonhoehe konnte nicht geschrieben werden')
 touched[e.id]=change.note_index
end
for _,x in ipairs(expected) do
 local r=refs[x.id]:raw()
 if touched[x.id] then
  local index=touched[x.id]
  for _,k in ipairs({'step','octave','alter'}) do r.pitches[index][k]=x.raw.pitches[index][k] end
 end
 assert(json(r)==json(x.raw),'Musik ausserhalb der erlaubten Tonhoehe wurde veraendert')
end
assert(json(score:raw())=="""+workspace.lua(source["guard"])+""",'Partiturmerkmale wurden veraendert')
print('WORKSPACE_APPLIED')
"""


def complete_regular_draft_bars(score):
    """Complete an arithmetic gap in a regular, generated quarter-note pattern."""
    if not isinstance(score,dict):
        return score,[]
    revised=deepcopy(score)
    edits=[]
    for si,staff in enumerate(revised.get("staves",[]),1):
        if not isinstance(staff,dict) or staff.get("lyrics"):
            continue
        for bi,bar in enumerate(staff.get("bars",[]),1):
            if not isinstance(bar,dict) or bar.get("time",revised.get("time"))!=[4,4] or bar.get("tuplets"):
                continue
            for vi,voice in enumerate(bar.get("voices",[]),1):
                if not isinstance(voice,list) or len(voice)!=4:
                    continue
                if any(not isinstance(e,list) or not 2<=len(e)<=4 or not e[1] or
                       len(e)==4 and e[3] for e in voice):
                    continue
                if [e[0] for e in voice]!=["q","q","q","8"]:
                    continue
                voice[-1][0]="q"
                edits.append(dict(staff=si,bar=bi,layer=vi,tick=2880,index=4,before="8",after="q",
                                  reason="Vollständiger 4/4-Takt mit regelmäßigem Viertelpuls im Entwurf."))
    return revised,edits
