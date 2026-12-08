"""Generate PDF scores and human-readable before/after contact sheets."""
import argparse
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont


def convert(svg, target, width=None):
    command=["inkscape",str(svg),"--export-filename",str(target)]
    if width:
        command+=["--export-width",str(width)]
    subprocess.run(command,check=True,capture_output=True,timeout=40)


def sheet(cells,target,work,columns=2):
    width=380
    height=578
    rows=(len(cells)+columns-1)//columns
    image=Image.new("RGB",(columns*width,rows*height),"#e7e6e3")
    draw=ImageDraw.Draw(image)
    font=ImageFont.truetype("DejaVuSans.ttf",15)
    for i,(label,svg) in enumerate(cells):
        tmp=work/(target.stem+f"-{i}.png")
        convert(svg,tmp,348)
        x=i%columns*width+16
        y=i//columns*height
        draw.text((x,y+12),label,fill="#283139",font=font)
        with Image.open(tmp).convert("RGBA") as raster:
            raster.thumbnail((348,518))
            image.paste("white",(x,y+41,x+348,y+550))
            image.paste(raster,(x,y+41),raster)
        tmp.unlink()
    image.save(target,optimize=True)


def sheets(results, output):
    output.mkdir(parents=True,exist_ok=False)
    design=[]
    for key,title in (("dornroeschen","Dornröschen"),("drehung","Drehung um i"),("konzert","Di sera")):
        pages=sorted((results/"14"/key/"edition").glob("page*.svg"))
        parts=[]
        for i,page in enumerate(pages,1):
            leaf=output/(key+f"-{i}.pdf")
            convert(page,leaf)
            parts.append(leaf)
            design.append((title+f" · Seite {i}",page))
        subprocess.run(["pdfunite",*map(str,parts),str(output/(key+".pdf"))],
                       capture_output=True,check=True,timeout=40)
        for part in parts:
            part.unlink()
    sheet(design,output/"editionen.png",output,3)
    for case,groups,name in [
        ("13",["before","relayout"],"bildanker"),
        ("15",["before","after"],"layout"),
        ("17",["nested-A","nested-B"],"ntolen"),
        ("18",["piano-before","piano-after","satb-before","satb-after"],"revision"),
    ]:
        cells=[]
        for page_group in groups:
            group=sorted((results/case/page_group).glob("page*.svg"))
            for page in group:
                label={"before":"Vorher","after":"Nachher","relayout":"Nach Einfügung und Umbruch",
                       "nested-A":"MusicXML","nested-B":"Native Lua",
                       "piano-before":"Klavier vorher","piano-after":"Klavier nachher",
                       "satb-before":"SATB vorher","satb-after":"SATB nachher"}[page_group]
                cells.append((label+" · Seite "+str(int(page.stem[5:])),page))
        if case in ("15","18"):
            # Corresponding pages share a row.
            if case=="15":
                cells=[cells[k] for k in (0,2,1,3)]
            else:
                cells=[cells[k] for k in (0,2,1,3,4,5)]
        sheet(cells,output/(name+".png"),output)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("results",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    sheets(a.results.resolve(),a.output.resolve())
