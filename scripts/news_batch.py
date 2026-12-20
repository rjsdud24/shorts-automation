import argparse, asyncio, json, pathlib, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

p=argparse.ArgumentParser()
p.add_argument("story", choices=["grant","coffee","thai","chips"])
args=p.parse_args()
story=json.loads(pathlib.Path("content/news-2026-12-20.json").read_text(encoding="utf-8"))[args.story]
scenes=story["scenes"]
out=pathlib.Path("inbox")
tmp=pathlib.Path("news-scenes")
out.mkdir(exist_ok=True)
tmp.mkdir(exist_ok=True)
bold="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
regular="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
palettes=[("#E5F2FF","#205C98"),("#E8F5EC","#216247"),("#FFF0CE","#91530E"),("#E9E5FF","#51429C"),("#FBE5EE","#A32956")]

def run(*cmd):
    subprocess.run(cmd,check=True)

def center(d,y,text,size,color,max_width=850,reg=False):
    while size>24:
        font=ImageFont.truetype(regular if reg else bold,size)
        if d.textlength(text,font=font)<=max_width:
            break
        size-=2
    d.text((540,y),text,font=font,fill=color,anchor="mm")

def rect(d,box,fill,ink=None,r=30,width=4):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=ink,width=width)

def draw(i,scene):
    head,num,sub,narration,kind=scene
    bg,ink=palettes[i%len(palettes)]
    img=Image.new("RGB",(1080,1920),bg)
    d=ImageDraw.Draw(img)
    rect(d,(75,130,1005,1580),"#FFFFFF",r=55)
    center(d,210,"숫자로 보는 대한민국",32,ink)
    if i==0:
        rect(d,(120,430,960,790),bg,r=55)
        center(d,610,num,190,ink,max_width=790)
        center(d,950,head,76,"#202535")
        center(d,1080,sub,45,"#303849",reg=True)
    else:
        center(d,320,head,58,"#202535")
    if i==0:
        pass
    elif kind=="money":
        for j in range(3):
            x=255+j*80;y=450+j*65
            rect(d,(x,y,x+400,y+190),bg,ink,r=25)
            d.ellipse((x+150,y+45,x+250,y+145),outline=ink,width=6)
            d.text((x+200,y+95),"₩",font=ImageFont.truetype(bold,60),fill=ink,anchor="mm")
    elif kind=="people":
        for j in range(8):
            x=235+180*(j%4);y=430+155*(j//4)
            d.ellipse((x,y,x+72,y+72),fill=ink)
            rect(d,(x-12,y+80,x+84,y+140),ink,r=25)
    elif kind=="coffee":
        rect(d,(350,450,700,750),bg,ink,r=48,width=8)
        d.arc((660,495,830,670),-90,90,fill=ink,width=12)
        for x in (440,540,640):
            d.arc((x-30,365,x+35,470),80,280,fill=ink,width=7)
        d.line((290,780,790,780),fill=ink,width=12)
    elif kind=="bars":
        if args.story=="coffee":
            values=[927,240]; labels=["2014","2026"]; display=["927","약 240"]
        else:
            values=[3.0,3.5]; labels=["기존","수정"]; display=["3.0%","3.5%"]
        for j,v in enumerate(values):
            h=round(v/max(values)*300);x=300+j*280
            rect(d,(x,780-h,x+200,780),ink if j==0 else bg,ink,r=22)
            f=ImageFont.truetype(bold,43)
            d.text((x+100,760-h),display[j],font=f,fill=ink,anchor="ms")
            d.text((x+100,815),labels[j],font=f,fill=ink,anchor="mm")
    elif kind=="ticket":
        rect(d,(230,465,850,755),bg,ink,r=35,width=6)
        for y in range(485,745,34):
            d.line((700,y,700,y+17),fill=ink,width=4)
        center(d,600,"100 ฿" if args.story=="thai" else "TICKET",105,ink,max_width=450)
    elif kind=="chip":
        rect(d,(365,450,715,800),bg,ink,r=45,width=8)
        rect(d,(440,525,640,725),ink,r=25)
        for j in range(6):
            x=390+j*55;y=475+j*55
            d.line((x,405,x,450),fill=ink,width=9)
            d.line((x,800,x,845),fill=ink,width=9)
            d.line((320,y,365,y),fill=ink,width=9)
            d.line((715,y,760,y),fill=ink,width=9)
        center(d,625,"AI",80,"#FFFFFF")
    elif kind=="date":
        rect(d,(340,450,740,785),bg,ink,r=30,width=6)
        rect(d,(340,450,740,540),ink,r=20)
        center(d,665,"22년",100,ink)
    elif kind=="search":
        d.ellipse((330,420,640,730),outline=ink,width=22)
        d.line((595,685,775,850),fill=ink,width=30)
    elif kind=="question":
        center(d,625,"?",250,ink)
    else:
        rect(d,(335,435,745,805),bg,ink,r=55,width=6)
        d.line((420,625,500,705,660,535),fill=ink,width=25,joint="curve")
    if i!=0:
        center(d,965,num,142,ink)
        center(d,1100,sub,44,"#303849")
    center(d,1450,"출처: "+story["source"],29,"#50596A",reg=True)
    for j in range(len(scenes)):
        x=140+j*(800//len(scenes))
        rect(d,(x,1640,x+(800//len(scenes))-16,1660),ink if j<=i else "#FFFFFF",r=10)
    file=tmp/f"{i:02d}.png"
    img.save(file)
    return file

async def speech(text,file):
    try:
        import edge_tts
        await asyncio.wait_for(edge_tts.Communicate(text,"ko-KR-SunHiNeural",rate="+5%").save(str(file)),timeout=45)
        if file.stat().st_size<100: raise RuntimeError("empty audio")
    except Exception:
        from gtts import gTTS
        gTTS(text=text,lang="ko",timeout=30).save(str(file))

async def main():
    parts=[]
    for i,s in enumerate(scenes):
        image=draw(i,s)
        audio=tmp/f"{i:02d}.mp3"
        await speech(s[3],audio)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())+0.35
        part=tmp/f"{i:02d}.mp4"
        run("ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","30","-i",str(image),"-i",str(audio),"-af","apad","-t",f"{duration:.3f}","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-movflags","+faststart",str(part))
        parts.append(part)
    listing=tmp/"concat.txt"
    listing.write_text("".join("file '"+part.name+"'\n" for part in parts),encoding="utf-8")
    run("ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(out/"video.mp4"))
    meta={"title":story["title"],"description":story["desc"]+"\n\n출처:\n"+"\n".join(story["links"])+"\nAI 한국어 내레이션, 자체 제작 인포그래픽.","made_for_kids":False,"contains_synthetic_media":False}
    (out/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
asyncio.run(main())
