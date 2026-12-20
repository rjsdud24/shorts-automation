# 숫자로 보는 대한민국 — 쇼츠 자동화

한국어 대본 → MoneyPrinterTurbo로 영상 제작 → 직접 검토 → YouTube 비공개 업로드.

## 1. 영상 제작
PC에 [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)를 공식 안내대로 설치하고 Pexels API 및 한국어 폰트를 설정합니다. upstream 자동 게시 기능은 끕니다. 이 저장소의 job.json에 대본, 검색어, 실제 근거 URL을 입력합니다.

`python scripts/render.py --mpt /path/to/MoneyPrinterTurbo`

결과는 inbox/video.mp4, inbox/metadata.json에 저장됩니다. 영상, 사실관계, 저작권, 아동용 설정, AI 생성 콘텐츠 표시 여부를 직접 검토합니다.

## 2. 최초 인증
[Google Cloud Console](https://console.cloud.google.com/)에서 YouTube Data API v3를 활성화하고 데스크톱 OAuth 클라이언트를 생성합니다. 본인에게 허용된 계정만 사용하고 감독 계정 등에서 업로드가 제한되면 우회하지 않습니다. 내려받은 파일을 client_secrets.json으로 저장합니다.

```sh
pip install -r requirements.txt
python scripts/authorize.py
```

생성된 youtube_token.json은 비밀 파일입니다. 공개 저장소, 채팅, 로그에 넣지 않습니다. GitHub Settings → Secrets and variables → Actions에 YOUTUBE_TOKEN_JSON이라는 Secret으로 등록할 수 있습니다. OAuth 테스트 모드에서는 재인증이 필요할 수 있습니다.

## 3. 업로드
**공개 저장소이므로 영상이나 메타데이터를 커밋하면 누구나 볼 수 있습니다.** 공개 전 영상은 PC에 보관하고 로컬 실행을 권장합니다.

`python scripts/upload.py --approved`

GitHub Actions를 쓰려면 공개되어도 괜찮은 검토 완료 영상과 metadata.json만 inbox에 강제로 추가하고 커밋한 다음 Actions → Upload reviewed Short (private) → Run workflow에서 승인합니다. GitHub의 일반 파일 크기 제한(100 MiB)이 적용됩니다. YouTube에 올라가는 영상은 항상 비공개입니다. 중복 업로드 방지는 아직 구현되지 않았으므로 재실행 전 YouTube Studio를 확인합니다.

## 구현 범위 및 검증
대본 입력, 세로 영상 및 자막 제작 연동, OAuth, 검토 후 비공개 업로드 코드입니다. 뉴스 수집, 사실검증, 정확한 문장별 장면 매칭, 숫자 애니메이션, 자동 예약 실행은 아직 구현하지 않았습니다. 예시 지폐 두께는 가정이며 원문 근거로 교체해야 합니다. 실제 렌더링과 API 업로드는 환경 설정과 계정 인증 후 테스트가 필요합니다.
