import asyncio
import json
import pathlib
import subprocess
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path("inbox")
TMP = pathlib.Path("news-grant-scenes")
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1920
scenes = [
    ("12월 17일 지급 소식", "평균 49만 원", "2026년 상반기 근로장려금", "지난 십이월 십칠일, 근로장려금이 가구당 평균 사십구만 원 지급됐습니다.", "#E5F2FF", "#205C98", "money"),
    ("이번 지급 대상", "110만 가구", "전국 지급 대상 규모", "이번 지급 대상은 전국 백십만 가구였습니다.", "#E8F5EC", "#216247", "people"),
    ("전체 지급 규모", "5,382억 원", "2026년 상반기분", "전체 지급 금액은 오천삼백팔십이억 원으로 집계됐습니다.", "#FFF0CE", "#91530E", "total"),
    ("지급 일정", "12월 17일", "법정기한 12월 30일", "법정 지급 기한인 십이월 삼십일보다 약 이 주 앞당겨 지급했습니다.", "#E9E5FF", "#51429C", "date"),
    ("누가 받을 수 있을까?", "소득·재산 요건", "근로장려금 심사 결과에 따라", "이번 반기 지급은 구월에 신청한 근로소득 가구 중 요건을 충족한 가구가 대상입니다.", "#FBE5EE", "#A32956", "check"),
    ("내 지급 결과 확인", "홈택스", "공식 홈페이지에서 조회", "신청했다면 홈택스에서 지급 결과를 확인해 보세요. 평균 금액과 실제 지급액은 다를 수 있습니다.", "#E2F4F0", "#17685F", "search"),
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
    if kind in ("money","total"):
        for j in range(3):
            x=275+j*75
            y=490+j*55
            rounded(d,(x,y,x+390,y+175),bg,ink,5,24)
            d.ellipse((x+145,y+40,x+245,y+140),outline=ink,width=5)
            f=ImageFont.truetype(FONT,55)
            d.text((x+195,y+90),"₩",font=f,fill=ink,anchor="mm")
    elif kind == "people":
        for j in range(8):
            x=265+180*(j%4); y=455+145*(j//4)
            d.ellipse((x,y,x+62,y+62),fill=ink)
            rounded(d,(x-12,y+70,x+74,y+126),ink,radius=25)
    elif kind == "date":
        for j,label in enumerate(["17일","30일"]):
            x=210+j*365
            rounded(d,(x,470,x+300,755),bg,ink,5,30)
            rounded(d,(x,470,x+300,545),ink,radius=22)
            f=ImageFont.truetype(FONT,80)
            d.text((x+150,650),label,font=f,fill=ink,anchor="mm")
        d.line((520,620,565,620),fill=ink,width=10)
    elif kind == "check":
        for j,label in enumerate(["소득","재산","신청"]):
            y=460+j*100
            rounded(d,(275,y,805,y+80),bg,ink,3,20)
            d.text((315,y+40),"✓",font=ImageFont.truetype(FONT,40),fill=ink,anchor="lm")
            d.text((420,y+40),label,font=ImageFont.truetype(FONT,42),fill=ink,anchor="lm")
    else:
        rounded(d,(290,450,790,755),bg,ink,5,35)
        d.ellipse((420,500,580,660),outline=ink,width=16)
        d.line((560,635,645,715),fill=ink,width=20)
    center(d,980,number,140,ink)
    center(d,1120,sub,54,"#303849")
    rounded(d,(145,1290,935,1490),bg,radius=36)
    caption = {
        "money": ["모든 가구가 받는 돈은 아닙니다"],
        "people": ["9월 신청 후 요건을 충족한 가구"],
        "total": ["가구별 실제 지급액은 다릅니다"],
        "date": ["2026년 기준"],
        "check": ["개인별 수급 여부는 홈택스 확인"],
        "search": ["출처: 연합뉴스·뉴시스 12월 17일"],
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
    meta=json.loads("{\"title\":\"근로장려금 평균 49만 원, 110만 가구에 지급! 누가 대상일까? #Shorts\",\"description\":\"2026년 12월 17일 상반기분 근로장려금 지급 소식입니다. 110만 가구에 총 5,382억 원, 가구당 평균 49만 원을 지급했습니다. 개인별 지급액과 수급 여부는 요건 및 심사 결과에 따라 다릅니다. 공식 확인: https://www.hometax.go.kr/\\n출처 (2026.12.17): 연합뉴스 https://www.yna.co.kr/view/AKR20261217063100002\\n뉴시스 https://www.newsis.com/view/NISX20261217_0003912624\\n머니투데이 https://www.mt.co.kr/economy/2026/12/17/2026121713400450155\\nAI 한국어 내레이션 및 직접 제작 인포그래픽.\",\"made_for_kids\":false,\"contains_synthetic_media\":false}")
    (OUT/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")

asyncio.run(main())
