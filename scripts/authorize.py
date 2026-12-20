import pathlib
from google_auth_oauthlib.flow import InstalledAppFlow

p = pathlib.Path("youtube_token.json")
if p.exists():
    raise SystemExit("기존 토큰 파일이 있습니다. 덮어쓰지 않습니다.")
flow = InstalledAppFlow.from_client_secrets_file("client_secrets.json", ["https://www.googleapis.com/auth/youtube.upload"])
c = flow.run_local_server(port=0, prompt="consent", access_type="offline")
if not c.refresh_token:
    raise SystemExit("오프라인 토큰을 받지 못했습니다.")
p.write_text(c.to_json(), encoding="utf-8")
p.chmod(0o600)
print("토큰 생성 완료. 공개 저장소에 올리지 마세요.")
