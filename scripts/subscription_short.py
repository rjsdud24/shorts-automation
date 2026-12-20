import asyncio
import json
import pathlib
import subprocess
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path("inbox")
TMP = pathlib.Path("subscription-scenes")
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1920
scenes = [
    ("매달 빠져나가는 돈", "47만 원?!", "구독료의 1년 합계", "매달 조금씩 내는 구독료, 일 년에 사십칠만 원이 넘을 수도 있다고요?", "#FBE3E9", "#AD2853", "hook"),
    ("구독료 계산 예시", "9,900원", "구독 서비스 1개 / 월", "월 구천구백 원짜리 구독 서비스가 있다고 가정해 볼게요.", "#E4F4EB", "#216247", "one"),
    ("구독 서비스 4개", "39,600원", "9,900원 × 4 / 월", "네 개를 이용하면 한 달에 삼만 구천육백 원.", "#E6EAFE", "#4746A1", "four"),
    ("12개월 동안 결제하면", "475,200원", "39,600원 × 12 / 년", "일 년 동안 계속 결제하면 사십칠만 오천이백 원입니다.", "#FFF0CB", "#9A5B10", "year"),
    ("쓰지 않는 구독이 있다면", "118,800원", "9,900원 × 12 / 년", "쓰지 않는 구독 하나를 정리하면, 일 년에 십일만 팔천팔백 원을 아낄 수 있어요.", "#F3E6FA", "#713A96", "save"),
    ("내 구독료는 얼마?", "몇 개 구독 중?", "댓글에 개수만 남겨주세요", "여러분은 지금 구독 서비스를 몇 개 이용하고 있나요?", "#E3F3F1", "#17685F", "end"),
]

def run(*args):
    subprocess.run(args, check=True)

def center(d, y, txt, size, color, regular=False, max_width=870):
    while size > 30:
        f = ImageFont.truetype(REG if regular else FONT, size)
        if d.textlength(txt, font=f) <= max_width:
            break
        size -= 4
    d.text((540,y), txt, font=f, fill=color, anchor="mm")

def rounded(d, box, fill, outline=None, width=1, radius=30):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def card(d, x, y, color, label, dim=False):
    rounded(d, (x,y,x+280,y+148), "#FFFFFF", color, 4, 22)
    d.ellipse((x+22,y+30,x+80,y+88), fill=color)
    f = ImageFont.truetype(FONT,34)
    d.text((x+100,y+60),label,font=f,fill=color,anchor="lm")
    d.line((x+24,y+110,x+250,y+110),fill=color,width=5)
    if dim:
        d.line((x+12,y+8,x+270,y+140),fill="#B5485D",width=10)

def draw(i, scene):
    head, number, sub, narration, bg, ink, kind = scene
    img = Image.new("RGB",(W,H),bg)
    d = ImageDraw.Draw(img)
    rounded(d,(95,150,985,1600),"#FFFFFF",radius=60)
    center(d,230,"숫자로 보는 대한민국",42,ink)
    center(d,340,head,60,"#202535")
    if kind in ("hook","one","four","save"):
        if kind == "one":
            card(d,400,480,ink,"구독 1")
        else:
            for j in range(4):
                card(d,230+340*(j%2),460+175*(j//2),ink,"구독 "+str(j+1),kind=="save" and j==3)
    elif kind == "year":
        for j in range(12):
            x=215+165*(j%4); y=450+105*(j//4)
            rounded(d,(x,y,x+145,y+85),bg,ink,3,18)
            f=ImageFont.truetype(FONT,30)
            d.text((x+72,y+42),str(j+1)+"월",font=f,fill=ink,anchor="mm")
    else:
        rounded(d,(315,450,765,770),bg,ink,5,55)
        center(d,600,"?",190,ink)
    center(d,980,number,140,ink)
    center(d,1120,sub,54,"#303849")
    rounded(d,(145,1290,935,1490),bg,radius=36)
    caption = {
        "hook":["작은 결제도 1년이면 커집니다"],
        "one":["실제 상품 가격이 아닌 가정입니다"],
        "four":["매달 4개를 결제하는 경우"],
        "year":["가격 변동 없이 12개월 결제 가정"],
        "save":["해지 수수료가 없는 경우"],
        "end":["필요한 서비스는 유지해도 괜찮아요"],
    }[kind]
    center(d,1390,caption[0],43,ink,True,740)
    for j in range(len(scenes)):
        x=145+j*135
        rounded(d,(x,1665,x+112,1683),ink if j<=i else "#FFFFFF",radius=9)
    center(d,1740,f"{i+1:02d} / {len(scenes):02d}",34,ink)
    p=TMP/f"{i:02d}.png"
    img.save(p)
    return p

async def speech(text,path):
    try:
        import edge_tts
        await edge_tts.Communicate(text,"ko-KR-SunHiNeural",rate="+5%").save(str(path))
        if path.stat().st_size < 100:
            raise RuntimeError("empty audio")
    except Exception:
        from gtts import gTTS
        gTTS(text=text,lang="ko").save(str(path))

async def main():
    parts=[]
    for i,scene in enumerate(scenes):
        image=draw(i,scene)
        audio=TMP/f"{i:02d}.mp3"
        await speech(scene[3],audio)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())+0.35
        part=TMP/f"{i:02d}.mp4"
        run("ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","30","-i",str(image),"-i",str(audio),"-af","apad","-t",f"{duration:.3f}","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-movflags","+faststart",str(part))
        parts.append(part)
    listing=TMP/"concat.txt"
    listing.write_text("".join("file '"+p.name+"'\n" for p in parts),encoding="utf-8")
    run("ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(OUT/"video.mp4"))
    meta={"title":"월 9,900원 구독료의 반전! 1년이면 얼마? #Shorts","description":"월 9,900원 구독 4개를 12개월 이용한다고 가정한 산술 예시입니다. 9,900×4×12=475,200원. 하나를 해지할 경우 9,900×12=118,800원 (해지 비용 및 가격 변동 없음 가정). 실제 서비스 가격이나 소비 통계가 아닙니다. AI 한국어 내레이션 사용.","made_for_kids":False,"contains_synthetic_media":False}
    (OUT/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")

asyncio.run(main())
