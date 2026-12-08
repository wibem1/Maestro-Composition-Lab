"""Three original scores with native cover plates and printable editions."""
from html import escape
import math
import subprocess

from common import *


STUDIES = {
    "dornroeschen": {
        "title":"Dornröschen", "subtitle":"Drei Bilder für Klavier", "tempo":66, "time":(3,4), "key":-1,
        "parts":["Wiegenlied","Dornenhecke","Erwachen"], "colors":("#f7efdf","#321d30","#a24f57"),
        "chords":[("D3","A3","F4"),("Bb2","F3","D4"),("G2","D3","Bb3"),("A2","E3","C#4"),
                  ("D3","A3","F4"),("C3","G3","E4"),("Bb2","F3","D4"),("A2","E3","G3"),
                  ("D3","A3","F4"),("E3","Bb3","G4"),("F3","C4","A4"),("G3","D4","Bb4"),
                  ("Bb2","F3","D4"),("G2","D3","Bb3"),("A2","E3","C#4"),("D3","A3","F4")],
        "melody":["A4 Bb4 A4","F4 E4 D4","Bb4 A4 G4","E4 G4 C#5",
                  "D5 C5 A4","G4 C5 Bb4","A4 G4 F4","E4 G4 C#5",
                  "D5 E5 F5","G5 F5 E5","A5 G5 F5","Bb5 A5 G5",
                  "F5 D5 Bb4","G4 Bb4 D5","C#5 Bb4 A4","D5 A4 D4"],
    },
    "drehung": {
        "title":"Drehung um i", "subtitle":"Vier Zustände für Klavier", "tempo":88, "time":(4,4), "key":-3,
        "parts":["Reelle Achse","Vierteldrehung","Rückkehr"],"colors":("#edf4f2","#133542","#a45234"),
        "chords":[("C3","G3","Eb4"),("Gb2","Db3","Bb3"),("C3","G3","Eb4"),("Gb2","Db3","Bb3"),
                  ("Db3","Ab3","F4"),("F#2","C#3","A3"),("C3","G3","Eb4"),("G2","D3","B3"),
                  ("Ab2","Eb3","C4"),("Gb2","Db3","Bb3"),("C3","G3","Eb4"),("Db3","Ab3","F4"),
                  ("F2","C3","Ab3"),("G2","D3","B3"),("G2","F3","B3"),("C3","G3","E4")],
        "melody":["C5 Eb5 G5 F#5","Db5 Bb4 Gb4 F4","C5 G4 Eb4 G4","Gb4 Db5 Bb4 Ab4",
                  "F5 Ab5 Db6 C6","C#6 A5 F#5 E5","Eb5 G5 C6 G5","F5 D5 B4 G4",
                  "Ab4 C5 Eb5 G5","Gb5 Bb5 Db6 Bb5","G5 Eb5 C5 Eb5","Db5 F5 Ab5 F5",
                  "Ab5 F5 C5 Ab4","B4 D5 F5 G5","F5 D5 B4 G4","E5 G5 C6 C5"],
    },
    "konzert": {
        "title":"Di sera", "subtitle":"Andante cantabile für Klavier", "tempo":74,"time":(4,4),"key":2,
        "parts":["Andante","Cantabile","Coda"],"colors":("#f6f1e7","#272823","#8f753c"),
        "chords":[("D3","A3","F#4"),("B2","F#3","D4"),("G2","D3","B3"),("A2","E3","C#4"),
                  ("F#2","C#3","A3"),("B2","F#3","D4"),("E3","B3","G4"),("A2","E3","C#4"),
                  ("D3","A3","F#4"),("G2","D3","B3"),("E3","B3","G4"),("F#2","C#3","A3"),
                  ("B2","F#3","D4"),("G2","D3","B3"),("A2","E3","C#4"),("D3","A3","F#4")],
        "melody":["F#4 A4 D5 E5","F#5 E5 D5 B4","D5 B4 A4 G4","A4 C#5 E5 C#5",
                  "F#5 C#5 A4 C#5","D5 F#5 B5 A5","G5 F#5 E5 G5","E5 D5 C#5 A4",
                  "D5 F#5 A5 F#5","G5 E5 D5 B4","E5 G5 B5 G5","F#5 E5 C#5 A4",
                  "B4 D5 F#5 E5","D5 B4 G4 A4","B4 A4 G4 C#5","D5 F#5 E5 D5"],
    },
}


def art(code, key, chapter=None):
    paper, ink, accent=code["colors"]
    is_cover=chapter is None
    content=[]

    def text(x,y,value,size,color=ink,family="DejaVu Serif",attrs=""):
        return f'<text x="{x}" y="{y}" text-anchor="middle" fill="{color}" font-family="{family}" font-size="{size}" {attrs}>{escape(value)}</text>'
    def line(x1,y1,x2,y2,stroke=accent,weight=1):
        return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{stroke}" stroke-width="{weight}"/>'
    if key=="dornroeschen":
        tree='<path d="M0 300C47 267 44 185 50 131C55 93 48 62 22 17C62 38 84 78 87 126C110 109 122 90 126 60C141 102 127 141 92 161C98 246 105 273 140 300Z"/>'
        castle='<path d="M130 270V140L167 90L203 140V172H232V118L267 69L302 118V186H330V151L363 111L397 151V270Z"/>'
        windows=''.join(f'<path d="M{x} {y}v-24a6 6 0 0 1 12 0v24Z" fill="{paper}"/>' for x,y in [(159,177),(260,152),(260,205),(356,191),(233,250)])
        rose="".join(f'<ellipse cx="0" cy="-13" rx="8" ry="15" transform="rotate({a})"/>' for a in range(0,360,60))
        sleepers='<path d="M163 247Q199 207 239 223Q263 197 280 211Q297 232 314 234L359 247V264H163Z"/><circle cx="271" cy="214" r="13"/>'
        figure =castle+windows if chapter in (None,1) else sleepers if chapter==0 else castle+windows+'<circle cx="281" cy="52" r="20" fill="'+accent+'"/>'
        artbody=f'<g transform="translate(52 3)" fill="{ink}">{tree}<g transform="translate(480 0) scale(-1 1)">{tree}</g>{figure}<path d="M0 276Q120 235 220 284T480 270V304H0Z"/></g>'
        artbody+=f'<g fill="{accent}" transform="translate(130 220) scale(.8)">{rose}</g><g fill="{accent}" transform="translate(457 210) scale(.68)">{rose}</g>'
    elif key=="drehung":
        artbody=line(113,151,482,151,ink)+line(297,4,297,297,ink)
        artbody+=''.join(f'<circle cx="297" cy="151" r="{r}" fill="none" stroke="{ink}" stroke-opacity=".27"/>' for r in (42,80,119))
        points=[(416,151),(297,32),(178,151),(297,270)]
        artbody+=f'<path d="M416 151 L297 32 L178 151 L297 270 Z" fill="{accent}" fill-opacity=".08" stroke="{accent}" stroke-width="2"/>'
        for i,((x,y),label) in enumerate(zip(points,("1","i","−1","−i"))):
            artbody+=f'<circle cx="{x}" cy="{y}" r="5" fill="{accent if chapter in (None,i) else ink}"/>'+text(x+(19 if i==0 else -21),y+(20 if i%2 else -12),label,18)
        artbody+=text(452,177,"Re z",11)+text(320,25,"Im z",11)
    else:
        artbody=f'<g fill="none" stroke="{accent}" stroke-width="1.1"><path d="M112 160H483 M192 173H403"/>'
        for a in range(5):
            angle=(a-2)*.28
            artbody+=f'<ellipse cx="298" cy="{133-a*4}" rx="{21+a*9}" ry="{5+a*2}" transform="rotate({math.degrees(angle)} 298 133)"/>'
        artbody+='</g>'
        artbody+=f'<circle cx="298" cy="133" r="2" fill="{ink}"/>'
    if is_cover:
        content.append(f'<rect width="595" height="842" fill="{paper}"/>')
        content.append(f'<rect x="34" y="34" width="527" height="774" fill="none" stroke="{accent}" stroke-opacity=".5"/>')
        content.append(text(297.5,102,"MAESTRO  ·  STUDIENPARTITUR",11,accent,"DejaVu Sans",'letter-spacing="3.3"'))
        content.append(text(297.5,186,code["title"],55 if key!="dornroeschen" else 60))
        content.append(text(297.5,232,code["subtitle"],19,ink,attrs='font-style="italic"'))
        content.append(f'<g transform="translate(0 286)">{artbody}</g>')
        foot={"dornroeschen":"Wiegenlied  ·  Dornenhecke  ·  Erwachen",
              "drehung":"z → iz      i² = −1      i⁴ = 1",
              "konzert":"PARTITUR  ·  ANDANTE CANTABILE"}[key]
        content.append(line(267,659,328,659))
        content.append(text(297.5,710,foot,17 if key!="konzert" else 12,ink))
    else:
        content.append(f'<rect width="595" height="304" fill="{paper}"/>{artbody}')
    height=842 if is_cover else 304
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="595" height="{height}" viewBox="0 0 595 {height}">'+''.join(content)+'</svg>'


def png(svg_path, target, width):
    subprocess.run(["inkscape",str(svg_path),"--export-width",str(width),
                    "--export-filename",str(target)],check=True,capture_output=True,timeout=40)


def music_lua(spec):
    def voice(bar, total):
        pitches=spec["melody"][bar].split()
        if bar in (3,7,15):
            return [("h." if total==3 else "w",[pitches[-1]])]
        if bar in (2,6,9,13):
            return [("8",[pitches[0]]),("8",[pitches[1]]),("q",[pitches[2]])]+[
                ("q",[pitches[-1]]) for _ in range(total-2)]
        if bar in (4,8,12) and total==4:
            return [("h",[pitches[0]]),("q",[pitches[2]]),("q",[pitches[3]])]
        return [("q",[x]) for x in pitches]
    total=spec["time"][0]
    upper=[voice(i,total) for i in range(16)]
    lower=[[("q",[chord[0]]),("h" if total==3 else "h.",list(chord[1:]))] for chord in spec["chords"]]
    return '''
local upper,lower='''+lua(upper)+","+lua(lower)+'''
score:deleteMeasures(17,score.measureCount)
score.title='''+lua(spec["title"])+'''
score.subtitle='''+lua(spec["subtitle"])+'''
score.composer=""
score.tempo='''+str(spec["tempo"])+'''
score:setTime('''+str(total)+''',4)
score:setKey('''+str(spec["key"])+''')
if score.measureCount>16 then score:deleteMeasures(17,score.measureCount) end
assert(score.measureCount==16)
for i=1,16 do
  for s=1,2 do
    local m=score.staves[s].measures[i]
    m:clear()
    m:replace({layers={}})
    for _,pair in ipairs((s==1 and upper or lower)[i]) do m:append(pair[1],pair[2],1) end
  end
end
for i=#score.slurs,1,-1 do score.slurs[i]:delete() end
for i=1,16,4 do
  local m=score.staves[1].measures[i]
  local ending=score.staves[1].measures[i+3]:layer(1)
  score.slurs:add({start=m:layer(1)[1].id, ["end"]=ending[#ending].id})
  m.dynamics:add({marking=({ "p","mp","mf","pp" })[(i-1)//4+1],tick=0,above=false})
end
score:setBreaks({systems={5,9,13},pages={9}})
for s in eachstaff(score) do s.abbreviatedName="" end
'''


def package(engine):
    root=engine.root
    seed=prior_model("results/03/native.maestro")
    # Keep the instrument but remove inherited changes, slurs and layout from the new music.
    for k in ("keyChanges","timeChanges","layoutPlans","slurs","systemTexts","measureMarks"):
        seed.pop(k,None)
    dump(root/"seed.maestro",seed)
    summary={}
    color_cases={}
    sid=open_score(engine,"seed.maestro")
    for key,color in (("named","red"),("rgb",{"rgb":{"red":0.54,"green":0.13,"blue":0.20}})):
        candidate={"text":"Farbprobe","size":21,"font":"DejaVu Serif","x":60,"y":20,
                   "width":220,"runs":[{"length":9,"color":color,"size":21,"bold":True}]}
        color_cases[key]=engine.script(sid,"return score.pageTexts:add("+lua(candidate)+"):raw()",
                                       read_only=True,allow_error=True)
    for key,spec in STUDIES.items():
        folder=root/key
        folder.mkdir()
        sid=open_score(engine,"seed.maestro")
        run(engine,sid,music_lua(spec),True)
        music=render_all(engine,sid,folder/"music")
        baseline=snapshot(engine,sid)["entries"]
        assert len(baseline)>60
        cover=folder/"cover.svg"
        cover.write_text(art(spec,key),encoding="utf-8")
        cover_png=folder/"cover.png"
        png(cover,cover_png,1100)
        cover_id=uid(key+"-title")
        blank=dict(id=cover_id,beforeMeasure=0,name="Titelblatt",scope="score",showsRecurringTexts=False)
        images=[image_obj(cover_png,key+"-cover",0,0,595,blankPage=cover_id)]
        if key=="dornroeschen":
            for j,bar in enumerate([0,8]):
                asset=folder/f"chapter-{j}.svg"
                asset.write_text(art(spec,key,j),encoding="utf-8")
                bitmap=asset.with_suffix(".png")
                png(asset,bitmap,540)
                images.append(image_obj(bitmap,key+str(j),340,-131,110,
                              anchor=dict(staff=0,measure=bar,staffID=seed["staves"][0]["id"],
                                          fromSystemStart=True)))
        run(engine,sid,"score.blankPages:add("+lua(blank)+"); score:set('pageImages',"+lua(images)+")",True)
        fmt=dict(width=595,height=842,left=57,right=55,top=149 if key=="dornroeschen" else 94,
                 bottom=66,staffHeight=24)
        frames=[dict(text=spec["parts"][0],x=0,y=-36,size=14,font="DejaVu Serif",
                     width=240,bold=True,alignment="left",systemMeasure=0,systemSide="above")]
        if key=="drehung":
            frames.append(dict(text="Re z  →  Im z     /     i² = −1",x=0,y=-46,
                               size=12,italic=True,width=250,alignment="left",systemMeasure=8,systemSide="above"))
        if key=="konzert":
            frames[0]["text"]="Andante cantabile"
            frames[0]["italic"]=True
        run(engine,sid,"score.pageFormat="+lua(fmt)+"; for _,t in ipairs("+lua(frames)+") do score.pageTexts:add(t) end",True)
        assert snapshot(engine,sid)["entries"]==baseline
        native=f"{key}/score.maestro"
        model=save(engine,sid,native)
        reopen=open_score(engine,native)
        pages=render_all(engine,reopen,folder/"edition")
        records=svg_images(pages)
        texts=[{k:v for k,v in x.items() if k!="id"} for x in model.get("pageTexts",[])]
        summary[key]=dict(music_events=len(baseline),pages=len(pages),embedded_images=records,
                          blank_pages=model.get("blankPages"),editable_text=texts,
                          music_roundtrip=baseline==snapshot(engine,reopen)["entries"])
    return dict(status="PARTIAL",designs=summary,editable_color_probe=color_cases)
