import asyncio, json, math, pathlib, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT=pathlib.Path("china-ai-scenes")
OUT=pathlib.Path("inbox")
OUT.mkdir(exist_ok=True)
W,H=720,1280
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SOURCE="출처: 차이나텔레콤 발표, Epoch AI 2026년 9월 추정"
scenes=[
(3,"chip",["엔비디아 없이?","중국의 AI 도전"],["중국이 엔비디아 없이","AI를 만들었다?"],"중국이 엔비디아 없이 에이아이를 만들었다?", "hook"),
(5,"route",["미국 → 중국","첨단 AI 칩 수출 제한"],["미국은 중국에 최첨단","AI 반도체 수출을 제한하고 있죠."],"미국은 중국에 최첨단 에이아이 반도체 수출을 제한하고 있죠.","route"),
(7,"servers",["화웨이 칩 8,192개","Ascend 910C"],["차이나텔레콤은 화웨이 칩 8,192개로","AI를 사전학습했다고 발표했습니다."],"그런데 차이나텔레콤은 화웨이 칩 팔천백구십이 개로 에이아이를 사전 학습했다고 발표했습니다.","servers"),
(4,"compute",["따라잡았을까?","아직은 아니다"],["그럼 따라잡은 걸까요?","아직 아닙니다."],"그럼 따라잡은 걸까요? 아직 아닙니다.","pause"),
(9,"compute",["2026년 생산 연산능력","화웨이 vs 엔비디아"],["에포크 AI는 올해 화웨이 AI 칩의 총 생산","연산능력이 엔비디아의 4% 미만이라고 추정했어요."],"에포크 에이아이는 올해 화웨이 에이아이 칩의 총 생산 연산능력이 엔비디아의 사 퍼센트 미만이라고 추정했어요.","chart"),
(5,"hbm",["핵심 병목","HBM 확보"],["큰 걸림돌 중 하나가","HBM 확보입니다."],"큰 걸림돌 중 하나가 에이치비엠 확보입니다.","memory"),
(5,"hbm",["고대역폭 메모리","삼성전자 · SK하이닉스"],["삼성과 SK하이닉스가 강한","바로 그 메모리죠."],"삼성과 에스케이하이닉스가 강한 바로 그 메모리죠.","korea"),
(7,"final",["만들 순 있다, 하지만…","격차는 아직 크다"],["만들 수는 있지만, 대등한 경쟁은 아직 멉니다.","몇 년 안에 따라잡을까요? 댓글로 알려주세요!"],"만들 수는 있지만 대등한 경쟁은 아직 멉니다. 몇 년 안에 따라잡을까요? 댓글로 알려주세요!","end")
]
def run(*cmd): subprocess.run(cmd,check=True)
def duration(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(p)],text=True).strip())
def text(d,x,y,t,size,fill="#FFFFFF",maxw=630,bold=True,anchor="mm"):
    f=ImageFont.truetype(FONT if bold else REG,size,index=1)
    while d.textlength(t,font=f)>maxw and size>17:
        size-=1;f=ImageFont.truetype(FONT if bold else REG,size,index=1)
    d.text((x,y),t,font=f,fill=fill,anchor=anchor,stroke_width=1 if size>38 else 0,stroke_fill="#14212B")
def rr(d,b,fill,r=17,outline=None,width=1): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=width)
def frame(i,scene):
    sec,visual,head,subs,narr,kind=scene
    image=Image.open(ROOT/(visual+".png")).convert("RGB").resize((W,H),Image.Resampling.LANCZOS)
    arr=np.asarray(image,dtype=np.float32)
    yy=np.arange(H)[:,None,None]
    shade=np.maximum(np.clip((355-yy)/355,0,1)*.65,np.clip((yy-720)/560,0,1)*.91)
    image=Image.fromarray(np.uint8(np.clip(arr*(1-shade)+np.array([6,12,22])*shade,0,255)))
    d=ImageDraw.Draw(image)
    rr(d,(35,45,230,94),"#142A3D",r=20)
    text(d,132,69,"AI 반도체 뉴스",23,"#A7DAFF",maxw=175)
    text(d,360,158,head[0],52,"#FFFFFF")
    text(d,360,225,head[1],61,"#FFDA71" if kind in ["hook","servers","chart","end"] else "#A7DAFF")
    if kind=="hook":
        d.line((262,400,458,596),fill="#FF414B",width=22)
        d.line((458,400,262,596),fill="#FF414B",width=22)
        rr(d,(218,630,502,685),"#16252F",r=15)
        text(d,360,656,"NVIDIA",39,"#D7F596")
    if kind=="route":
        rr(d,(72,350,648,425),"#12202E",r=16)
        text(d,169,387,"미국",40,"#A7DAFF")
        text(d,548,387,"중국",40,"#FF7C73")
        d.line((230,387,484,387),fill="#9CB7CB",width=7)
        d.polygon([(484,387),(465,374),(465,400)],fill="#9CB7CB")
        d.line((344,358,376,416),fill="#FF414B",width=10)
        d.line((376,358,344,416),fill="#FF414B",width=10)
    if kind=="chart":
        rr(d,(47,335,673,760),"#0C1925",r=24,outline="#55718A",width=2)
        text(d,75,380,"엔비디아",32,anchor="lm")
        text(d,644,380,"100%",38,"#A9F47D",anchor="rm")
        rr(d,(76,417,644,480),"#243545",r=10)
        rr(d,(76,417,644,480),"#75C653",r=10)
        text(d,75,532,"화웨이",32,anchor="lm")
        text(d,644,532,"4% 미만",40,"#FFD166",anchor="rm")
        rr(d,(76,570,644,633),"#243545",r=10)
        d.rectangle((76,570,99,633),outline="#FFD166",width=4)
        text(d,360,675,"테두리: 추정치의 4% 상한",22,"#B6C8D6")
        text(d,360,716,"생산량 기준 · H100 환산 연산능력",23,"#B6C8D6")
    if kind=="memory":
        rr(d,(78,670,642,730),"#172B3B",r=15)
        text(d,360,700,"여러 층의 DRAM을 쌓은 메모리",29,"#B9E5FF")
    if kind=="korea":
        rr(d,(70,668,650,743),"#142739",r=17)
        text(d,360,706,"HBM 주요 공급 기업",32,"#B9E5FF")
    if kind=="end":
        rr(d,(122,670,598,746),"#152B42",r=19)
        text(d,360,708,"중국은 언제 따라잡을까?",33,"#FFD166")
    rr(d,(34,842,686,1007),"#08131F",r=24)
    text(d,360,890,subs[0],35,"#FFFFFF",maxw=620)
    text(d,360,952,subs[1],35,"#FFFFFF",maxw=620)
    text(d,360,1045,SOURCE,20,"#DDE7F0",maxw=648,bold=False)
    text(d,360,1080,"설명용 3D 재구성 · 실제 제품 사진 아님",19,"#A8B9CA",maxw=645,bold=False)
    d.rectangle((42,1128,678,1135),fill="#33475A")
    d.rectangle((42,1128,42+int(636*sum(x[0] for x in scenes[:i+1])/45),1135),fill="#FFCF65")
    p=ROOT/f"frame-{i:02d}.png";image.save(p);return p
async def speech(t,p):
    try:
        import edge_tts
        await asyncio.wait_for(edge_tts.Communicate(t,"ko-KR-InJoonNeural",rate="+10%").save(str(p)),timeout=45)
        if p.stat().st_size<100:raise RuntimeError("Empty narration")
    except Exception:
        from gtts import gTTS
        await asyncio.to_thread(gTTS(text=t,lang="ko",timeout=30).save,str(p))
    if p.stat().st_size<100:raise RuntimeError("Empty narration")
def music():
    sr=48000;t=np.arange(sr*45)/sr
    # Original low-level synthetic atmosphere, no external music.
    notes=[55,82.4069,110,164.8138]
    signal=sum(np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*.08*t)) for f in notes)*.007
    pulse=(.5+.5*np.sin(2*np.pi*2*t))**8
    signal+=.014*np.sin(2*np.pi*55*t)*pulse
    signal*=np.minimum(1,np.minimum(t/.6,(45-t)/.9))
    with wave.open(str(ROOT/"original-ambient.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((signal*32767).astype("<i2").tobytes())
async def main():
    assert sum(x[0] for x in scenes)==45
    parts=[]
    for i,s in enumerate(scenes):
        image=frame(i,s); audio=ROOT/f"voice-{i:02d}.mp3"
        await speech(s[4],audio)
        sec=s[0];d=duration(audio);factor=max(1,d/(sec-.12))
        if factor>1.5:raise RuntimeError(f"Speech too fast for scene {i}: {factor}")
        part=ROOT/f"part-{i:02d}.mp4"
        run("ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","30","-i",str(image),"-i",str(audio),"-vf","format=yuv420p","-af",f"atempo={factor:.5f},apad","-t",str(sec),"-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","-ar","48000","-ac","2",str(part))
        parts.append(part)
    listing=ROOT/"concat.txt";listing.write_text("".join("file '"+p.name+"'\n" for p in parts),encoding="utf-8")
    music()
    video=OUT/"video.mp4"
    run("ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-i",str(ROOT/"original-ambient.wav"),"-filter_complex","[0:a]volume=1.0[a];[1:a]volume=0.55[b];[a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[m]","-map","0:v","-map","[m]","-c:v","copy","-c:a","aac","-b:a","192k","-t","45","-movflags","+faststart",str(video))
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],text=True))
    v=next(x for x in probe["streams"] if x["codec_type"]=="video")
    assert v["width"]==720 and v["height"]==1280 and abs(float(probe["format"]["duration"])-45)<.25
    assert any(x["codec_type"]=="audio" for x in probe["streams"])
    meta={"title":"중국, 엔비디아 없이 AI 만들 수 있을까? #Shorts","description":"차이나텔레콤은 Xing4.1-Preview 사전학습에 화웨이 Ascend 910C 8,192개를 사용했다고 밝혔습니다. Epoch AI의 4% 미만은 2026년 화웨이의 생산 AI 연산능력 추정치(엔비디아 대비 H100 환산)로, 개별 칩 성능이나 AI 모델의 성능 점수가 아닙니다.\n\n출처:\n차이나텔레콤 기술 보고서 https://arxiv.org/abs/2611.22115\nEpoch AI 2026년 9월(9월 24일 업데이트) https://epoch.ai/publications/huaweis-roadmap-to-2031\nReuters 2026-12-18 https://www.reuters.com/world/china/huawei-targets-over-2-million-ai-chips-2027-memory-shortage-threatens-goal-2026-12-18/\n\n설명용 자체 제작 3D 이미지, 합성 한국어 내레이션, 자체 제작 배경음. 실제 칩 사진이나 실제 현장 영상이 아닙니다.","made_for_kids":False,"contains_synthetic_media":True}
    (OUT/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Validated 45 second vertical video and metadata")
asyncio.run(main())
