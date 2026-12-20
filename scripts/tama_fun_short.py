import asyncio, json, pathlib, subprocess, math
from PIL import Image, ImageDraw, ImageFont

out=pathlib.Path("inbox")
tmp=pathlib.Path("tama-scenes")
out.mkdir(exist_ok=True)
tmp.mkdir(exist_ok=True)
bold="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
regular="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
story={
    "title":"고양이를 역장으로 뽑았더니 벌어진 일ㅋㅋ #Shorts",
    "desc":"2007년 일본 와카야마현 기시역에서 삼색 고양이 타마가 역장으로 임명됐습니다. 관광객의 관심을 끌었고 2013년에는 철도회사 사장 대행 직함을 받았습니다. 역사적 실화이며 화면은 자체 제작한 캐릭터 재연입니다.",
    "links":["https://www.gov-online.go.jp/eng/publicity/book/hlj/html/202202/202202_07_en.html","https://visitwakayama.jp/en/attractions/detail_590.html"]
}
scenes=[
    ("2007년 일본","신임 역장 등장","station","일본의 한 기차역에 새로운 역장이 부임했는데요."),
    ("역장님 정체","고양이?","cat","출근한 역장이 사람이 아니라 고양이였습니다."),
    ("관광객 몰려듦","인기 폭발","crowd","그런데 타마라는 이 역장을 보려고 관광객들이 몰려들기 시작합니다."),
    ("2013년","사장 대행?!","boss","결국 이 고양이는 철도회사의 사장 대행이라는 직함까지 받습니다."),
    ("고양이의 승진 속도","이건 반칙 아닌가요?","end","고양이의 승진 속도, 이 정도면 반칙 아닌가요?")
]

def run(*cmd):
    subprocess.run(cmd,check=True)

def rr(d,b,fill,outline=None,w=5,r=30):
    d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=w)

def text(d,x,y,t,size,fill="#192D3A",maxw=840):
    while size>25:
        f=ImageFont.truetype(bold,size)
        if d.textlength(t,font=f)<=maxw: break
        size-=3
    d.text((x,y),t,font=f,fill=fill,anchor="mm")

def cat(d,x,y,s=1,hat=True,boss=False):
    def xy(a,b): return (int(x+a*s),int(y+b*s))
    def box(a,b,c,e): return (*xy(a,b),*xy(c,e))
    def poly(pts,fill): d.polygon([xy(a,b) for a,b in pts],fill=fill)
    ink="#29343A"; cream="#FFF6E4"; ginger="#E8A04C"
    # tail, body, paws
    d.arc(box(65,5,210,160),-45,235,fill=ink,width=max(1,int(27*s)))
    d.ellipse(box(-135,20,135,270),fill=cream,outline=ink,width=max(1,int(5*s)))
    d.ellipse(box(20,75,105,180),fill=ginger)
    d.ellipse(box(-110,220,-5,275),fill=cream,outline=ink,width=max(1,int(5*s)))
    d.ellipse(box(5,220,110,275),fill=cream,outline=ink,width=max(1,int(5*s)))
    poly([(-142,-47),(-137,-190),(-40,-120)],ink)
    poly([(40,-120),(137,-190),(142,-47)],ginger)
    poly([(-125,-90),(-120,-155),(-70,-105)],"#F4B7AC")
    poly([(70,-105),(120,-155),(125,-90)],"#F4B7AC")
    d.ellipse(box(-150,-135,150,105),fill=cream,outline=ink,width=max(1,int(5*s)))
    d.pieslice(box(-150,-135,150,105),180,272,fill=ink)
    d.pieslice(box(-150,-135,150,105),272,355,fill=ginger)
    for xx in (-58,58):
        d.ellipse(box(xx-14,-38,xx+14,-7),fill=ink)
        d.ellipse(box(xx-9,-32,xx-2,-25),fill="#FFFFFF")
    poly([(-11,9),(11,9),(0,21)],"#D97D80")
    d.arc(box(-33,9,0,38),0,160,fill=ink,width=max(1,int(3*s)))
    d.arc(box(0,9,33,38),20,180,fill=ink,width=max(1,int(3*s)))
    for sign in (-1,1):
        for k in (-1,1):
            d.line([xy(sign*72,13),xy(sign*124,13+k*15)],fill=ink,width=max(1,int(3*s)))
    if hat:
        d.rounded_rectangle(box(-115,-169,115,-104),radius=max(1,int(22*s)),fill="#204A61",outline=ink,width=max(1,int(4*s)))
        d.ellipse(box(-121,-124,121,-92),fill="#19333F")
        d.ellipse(box(-13,-156,13,-130),fill="#F9CB55")
    if boss:
        poly([(-35,96),(35,96),(0,125)],"#DB536B")
        poly([(0,125),(-20,175),(0,198),(20,175)],"#DB536B")

def draw(i,scene):
    head,cap,kind,narration=scene
    colors=[("#EAF6FF","#1D5067"),("#FFF2CB","#935118"),("#E5F6E9","#255E48"),("#FCE3ED","#9D3159"),("#E8E7FF","#493F96")]
    bg,accent=colors[i]
    img=Image.new("RGB",(1080,1920),bg)
    d=ImageDraw.Draw(img)
    # broad, uncluttered comic panel
    rr(d,(75,115,1005,1450),"#FFFFFF",r=56)
    text(d,540,235,head,65,accent)
    if kind=="station":
        d.rectangle((150,950,930,1110),fill="#B9D6DE")
        rr(d,(185,530,895,985),"#E8C6A0","#31424C",w=8,r=20)
        d.polygon([(130,550),(540,310),(950,550)],fill="#41677A")
        rr(d,(340,600,740,710),"#FFFFFF",r=15)
        text(d,540,655,"KISHI",67,"#31556C")
        rr(d,(420,755,660,985),"#55768A",r=18)
        d.line((540,755,540,985),fill="#FFFFFF",width=8)
        d.ellipse((485,815,595,925),fill="#233744")
        text(d,540,870,"?",82,"#FFFFFF")
        for yy in (1010,1080): d.line((135,yy,945,yy),fill="#526A76",width=10)
    elif kind=="cat":
        d.ellipse((220,960,860,1070),fill="#E8D5B2")
        cat(d,540,600,1.55)
        for xx,yy in [(220,440),(845,470),(260,830)]:
            text(d,xx,yy,"!",100,accent)
    elif kind=="crowd":
        for j in range(7):
            x=205+(j%4)*220;y=445+(j//4)*205
            shirt=["#74A9CF","#E6A772","#D989A2","#78B8A4"][j%4]
            d.ellipse((x-43,y-48,x+43,y+38),fill="#D4A381")
            rr(d,(x-65,y+42,x+65,y+150),shirt,r=30)
            rr(d,(x+15,y+24,x+70,y+100),"#304B5C",r=10)
            d.ellipse((x+29,y+39,x+56,y+66),fill="#AEE5FA")
        rr(d,(165,925,915,1090),"#CBA27B",r=30)
        cat(d,540,770,1.10)
    elif kind=="boss":
        rr(d,(300,450,780,1010),"#9A667D",r=65)
        cat(d,540,650,1.4,boss=True)
        rr(d,(150,955,930,1110),"#D7A575",r=25)
        rr(d,(385,970,695,1080),"#203A49",r=14)
        text(d,540,1025,"사장 대행",48,"#F7D57A",maxw=270)
        for xx,yy in [(200,480),(870,390),(870,790)]:
            text(d,xx,yy,"✦",100,"#D9A33E")
    else:
        cat(d,540,650,1.4,boss=True)
        for xx,yy in [(220,410),(850,520),(230,940)]:
            text(d,xx,yy,"✦",95,accent)
    rr(d,(112,1180,968,1370),accent,r=45)
    text(d,540,1275,cap,95,"#FFFFFF",maxw=800)
    text(d,540,1520,"실화 바탕 · 캐릭터 재연",33,"#536373")
    if i==len(scenes)-1:
        text(d,540,1605,"출처: 일본 정부 홍보 자료",30,"#536373")
    p=tmp/f"{i:02d}.png"
    img.save(p)
    return p

async def speech(text,file):
    try:
        import edge_tts
        await asyncio.wait_for(edge_tts.Communicate(text,"ko-KR-SunHiNeural",rate="+12%").save(str(file)),timeout=45)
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
    meta={"title":story["title"],"description":story["desc"]+"\n\n출처:\n"+"\n".join(story["links"])+"\nAI 한국어 내레이션, 자체 제작 캐릭터 일러스트.","made_for_kids":False,"contains_synthetic_media":False}
    (out/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
asyncio.run(main())
