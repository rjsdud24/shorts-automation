"""Reusable, source-backed photo-style Shorts renderer (preview only)."""
import argparse, asyncio, base64, hashlib, json, math, os, pathlib, subprocess, urllib.request, wave
from PIL import Image, ImageDraw, ImageFont, ImageOps

W,H=720,1280
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def run(*args):
    subprocess.run(args, check=True)
def ff(*args):
    run("ffmpeg","-hide_banner","-loglevel","error","-y",*args)
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)],text=True))
def seconds(path):
    return float(probe(path)["format"]["duration"])
def fit(draw,text,limit,size,font=FONT):
    while size>=20:
        f=ImageFont.truetype(font,size,index=1)
        if draw.textlength(text,font=f)<=limit:return f
        size-=2
    raise ValueError("Text is too long: "+text)
def centered(draw,text,y,size,color,limit=600,stroke=0):
    f=fit(draw,text,limit,size)
    draw.text((345,y),text,font=f,fill=color,anchor="mm",stroke_width=stroke,stroke_fill="#080D14")
def image_for(scene,cache,key,model,quality):
    prompt=("Photorealistic editorial concept illustration, vertical portrait, dramatic realistic lighting, "
            "clean crisp detail, dark blue and subtle green accents. Subject in middle and lower-middle, "
            "top quarter dark and uncluttered for headline. No text, typography, prices, charts with data, "
            "logos or watermark. Not a documentary photo of an actual event. "+scene["visual"])
    name=hashlib.sha256((model+quality+prompt).encode()).hexdigest()[:24]+".png"
    path=cache/name
    if not path.exists():
        if not key:raise RuntimeError("OPENAI_API_KEY is required for uncached images; no substitute image will be used")
        body=json.dumps({"model":model,"prompt":prompt,"size":"1024x1536","quality":quality,"n":1}).encode()
        req=urllib.request.Request("https://api.openai.com/v1/images/generations",data=body,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=240) as response:
            result=json.load(response)
        raw=base64.b64decode(result["data"][0]["b64_json"])
        temp=path.with_suffix(".tmp")
        temp.write_bytes(raw)
        with Image.open(temp) as img:img.verify()
        temp.replace(path)
    return Image.open(path).convert("RGB")

def frame(photo,scene,i,n,source,path):
    photo=ImageOps.fit(photo,(W,H),method=Image.Resampling.LANCZOS,centering=(.5,.5))
    shade=Image.new("RGBA",(W,H))
    d=ImageDraw.Draw(shade)
    for y in range(H):
        a=max(0,int(205*(1-y/430)),int(190*(y-750)/530))
        d.line((0,y,W,y),fill=(4,9,16,min(220,a)))
    img=Image.alpha_composite(photo.convert("RGBA"),shade).convert("RGB")
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((42,46,248,88),radius=12,fill="#101B27")
    d.text((56,66),"AI · 기술 뉴스",font=ImageFont.truetype(FONT,21,index=1),fill="#EAF5FF",anchor="lm")
    centered(d,scene["headline"],155,80 if i==0 else 64,"#FFFFFF",stroke=3)
    f=fit(d,scene["highlight"],580,94 if i==0 else 77)
    tw=d.textlength(scene["highlight"],font=f)
    x=345-tw/2
    d.polygon([(x-22,211),(x+tw+28,200),(x+tw+16,315),(x-33,326)],fill="#C5FF16")
    d.text((345,260),scene["highlight"],font=f,fill="#10151A",anchor="mm")
    # Caption-safe zone: leave space for Shorts right-side UI and bottom controls.
    narr=scene["narration"]
    words=narr.split()
    lines=[];line=""
    sf=ImageFont.truetype(FONT,34,index=1)
    for word in words:
        candidate=(line+" "+word).strip()
        if line and d.textlength(candidate,font=sf)>575:lines.append(line);line=word
        else:line=candidate
    if line:lines.append(line)
    if len(lines)>3:raise ValueError("Split long narration into separate scenes")
    top=1010-55*len(lines)
    d.rounded_rectangle((34,top-25,656,1033),radius=18,fill="#10151A")
    for j,line in enumerate(lines):centered(d,line,top+j*55+15,34,"#FFFFFF",limit=575)
    centered(d,"AI 생성 설명 이미지 · "+source,1070,20,"#E2E8F0",limit=610)
    d.rectangle((42,1110,650,1116),fill="#46505A")
    d.rectangle((42,1110,42+int(608*(i+1)/n),1116),fill="#C5FF16")
    img.save(path)

async def speech(text,path):
    import edge_tts
    try:
        await asyncio.wait_for(edge_tts.Communicate(text,"ko-KR-InJoonNeural",rate="+20%").save(str(path)),timeout=60)
        if path.stat().st_size<100:raise RuntimeError("empty narration")
    except Exception:
        from gtts import gTTS
        await asyncio.to_thread(gTTS(text=text,lang="ko",timeout=30).save,str(path))
    if path.stat().st_size<100:raise RuntimeError("empty narration")

def music(path,duration):
    sr=24000
    data=bytearray()
    for i in range(int(sr*duration)):
        t=i/sr
        env=min(1,t/.3,max(0,(duration-t)/.5))
        v=.012*(math.sin(2*math.pi*55*t)+.5*math.sin(2*math.pi*82.41*t))
        v+=.008*math.sin(2*math.pi*110*t)*(.5+.5*math.sin(2*math.pi*2*t))**8
        data.extend(int(v*env*32767).to_bytes(2,"little",signed=True))
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(data)

async def render(story,out,cache,model,quality):
    out.mkdir(parents=True,exist_ok=True);cache.mkdir(parents=True,exist_ok=True)
    work=out/"work";work.mkdir(exist_ok=True)
    key=os.getenv("OPENAI_API_KEY","")
    parts=[]
    for i,s in enumerate(story["scenes"]):
        audio=work/f"{i:02}.mp3"; still=work/f"{i:02}.png"; part=work/f"{i:02}.mp4"
        await speech(s["narration"],audio)
        d=seconds(audio)
        target= min(2.9,max(2.0,d+.06)) if i==0 else max(2.4,d+.08)
        factor=max(1,d/max(.1,target-.06))
        if factor>1.4 or target>6.0:raise ValueError("Narration too long; split or shorten scene "+str(i+1))
        photo=image_for(s,cache,key,model,quality)
        frame(photo,s,i,len(story["scenes"]),story["source"],still)
        ff("-loop","1","-framerate","30","-i",str(still),"-i",str(audio),"-af",f"atempo={factor:.5f},apad","-t",f"{target:.3f}","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2",str(part))
        parts.append(part)
    listing=work/"concat.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in parts),encoding="utf-8")
    joined=work/"joined.mp4"; ff("-f","concat","-safe","0","-i",str(listing),"-c","copy",str(joined))
    duration=seconds(joined); bg=work/"original.wav";music(bg,duration)
    video=out/"video.mp4"
    ff("-i",str(joined),"-i",str(bg),"-filter_complex","[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-movflags","+faststart",str(video))
    info=probe(video); v=next(s for s in info["streams"] if s["codec_type"]=="video")
    if (v["width"],v["height"])!=(W,H) or not any(s["codec_type"]=="audio" for s in info["streams"]) or not 15<=seconds(video)<=45:
        raise RuntimeError("Video validation failed")
    meta={"title":story["title"],"description":"\n".join(s["narration"] for s in story["scenes"])+"\n\n출처:\n"+"\n".join(story["links"])+"\nAI 생성 설명 이미지 (실제 보도 사진 아님), 합성 한국어 음성, 자체 제작 배경음.","made_for_kids":False,"contains_synthetic_media":True}
    (out/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Validated preview: {seconds(video):.2f}s, {video}")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("story");p.add_argument("--content",default="content/nvidia-photo-shorts.json");p.add_argument("--out",default="inbox");p.add_argument("--cache",default="photo-cache")
    p.add_argument("--validate-only",action="store_true")
    args=p.parse_args()
    stories=json.loads(pathlib.Path(args.content).read_text(encoding="utf-8"))
    story=stories[args.story]
    assert 6<=len(story["scenes"])<=10 and story["links"] and all(x.startswith("https://") for x in story["links"])
    for scene in story["scenes"]:
        assert all(isinstance(scene[k],str) and scene[k].strip() for k in ("headline","highlight","narration","visual"))
    if args.validate_only:
        print("Content schema OK");return
    asyncio.run(render(story,pathlib.Path(args.out),pathlib.Path(args.cache),os.getenv("OPENAI_IMAGE_MODEL","gpt-image-1"),"medium"))
if __name__=="__main__":main()
