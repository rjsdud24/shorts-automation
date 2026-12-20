import argparse, json, os, pathlib, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

p = argparse.ArgumentParser()
p.add_argument("--approved", action="store_true")
a = p.parse_args()
if not a.approved:
    sys.exit("영상, 출처, 권리, 표시 여부 검토 후 --approved를 사용하세요.")
video = pathlib.Path("inbox/video.mp4")
meta = pathlib.Path("inbox/metadata.json")
if not video.is_file() or not video.stat().st_size or not meta.is_file():
    sys.exit("영상 또는 메타데이터가 없습니다.")
m = json.loads(meta.read_text(encoding="utf-8"))
if not (0 < len(m["title"]) <= 100 and len(m["description"].encode("utf-8")) <= 5000):
    sys.exit("제목 또는 설명 길이를 확인하세요.")
for k in ("made_for_kids", "contains_synthetic_media"):
    if type(m.get(k)) is not bool:
        sys.exit(f"{k}를 true/false로 명시하세요.")
raw = os.environ.get("YOUTUBE_TOKEN_JSON")
if not raw:
    token = pathlib.Path("youtube_token.json")
    if os.environ.get("GITHUB_ACTIONS") or not token.is_file():
        sys.exit("YouTube 인증정보가 설정되지 않았습니다.")
    raw = token.read_text(encoding="utf-8")
c = Credentials.from_authorized_user_info(json.loads(raw), ["https://www.googleapis.com/auth/youtube.upload"])
y = build("youtube", "v3", credentials=c, cache_discovery=False)
req = y.videos().insert(part="snippet,status", body={"snippet":{"title":m["title"],"description":m["description"],"categoryId":"27","defaultLanguage":"ko"},"status":{"privacyStatus":"private","selfDeclaredMadeForKids":m["made_for_kids"],"containsSyntheticMedia":m["contains_synthetic_media"]}}, media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True, chunksize=8*1024*1024))
result = None
while result is None:
    _, result = req.next_chunk()
print("비공개 업로드 완료: https://studio.youtube.com/video/"+result["id"]+"/edit")
