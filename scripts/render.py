import argparse, json, pathlib, shutil, subprocess, uuid

p = argparse.ArgumentParser()
p.add_argument("--mpt", required=True)
p.add_argument("--job", default="job.json")
a = p.parse_args()
root = pathlib.Path(a.mpt).resolve()
j = json.loads(pathlib.Path(a.job).read_text(encoding="utf-8"))
for k in ("title", "script", "terms", "sources"):
    if not j.get(k):
        raise SystemExit(f"필수 항목: {k}")
if not isinstance(j["sources"], list) or not all(isinstance(x, str) and x.startswith("https://") for x in j["sources"]):
    raise SystemExit("실제 출처 URL 목록이 필요합니다.")
if not (root/"cli.py").is_file() or not (root/"config.toml").is_file():
    raise SystemExit("MoneyPrinterTurbo 설치 및 설정을 확인하세요.")
uid = str(uuid.uuid4())
out = pathlib.Path("inbox")
out.mkdir(exist_ok=True)
if (out/"video.mp4").exists() or (out/"metadata.json").exists():
    raise SystemExit("기존 inbox 결과를 먼저 옮기세요.")
cmd = ["uv", "run", "python", "cli.py", "--task-id", uid, "--video-subject", j["title"], "--video-script", j["script"], "--video-terms", ",".join(j["terms"]), "--video-aspect", "9:16", "--video-source", "pexels", "--voice-name", "ko-KR-InJoonNeural", "--image-motion", "static", "--video-transition-mode", "none", "--match-materials-to-script", "--subtitle-enabled", "--bgm-type", "none", "--stop-at", "video"]
if j.get("font_name"):
    cmd += ["--font-name", j["font_name"]]
subprocess.run(cmd, cwd=root, check=True)
video = root/"storage"/"tasks"/uid/"final-1.mp4"
if not video.is_file() or not video.stat().st_size:
    raise SystemExit("영상 결과 파일을 확인하세요.")
shutil.copy2(video, out/"video.mp4")
meta = {"title": j["title"], "description": j.get("description", "")+"\n\n출처:\n"+"\n".join(j["sources"])+"\n#Shorts", "made_for_kids": j["made_for_kids"], "contains_synthetic_media": j["contains_synthetic_media"]}
(out/"metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print("제작 완료. 영상과 근거를 검토하세요.")
