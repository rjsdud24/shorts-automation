# 추가 유료 API 없는 실사풍 쇼츠
이미지 생성 API 및 API 키를 사용하지 않습니다. ChatGPT에서 생성한 이미지 파일을 ZIP으로 제공하고 렌더러는 해당 파일만 읽습니다. 누락 시 중단합니다. 다른 주제 역시 이미지/대본을 별도로 준비해야 합니다.
1. ChatGPT에서 제공받은 photo-shorts-assets.zip을 저장소 루트에 업로드합니다. 공개 저장소이므로 공개해도 괜찮은 이미지 파일만 넣습니다. ZIP 내부 파일명은 gpu-01.jpg ~ gpu-07.jpg, space-01.jpg ~ space-07.jpg, china-01.jpg ~ china-07.jpg입니다.
2. Actions → Photo-style News Shorts (free assets preview) → Run workflow. 공개 저장소 표준 ubuntu-latest 러너만 허용합니다. 무료 artifact 저장 공간이 남아 있음을 확인한 경우에만 confirm_free_storage 체크. 추가 비용 가능성이 있으면 실행하지 않습니다.
3. 결과 artifact를 확인합니다. 기존 업로드 절차(README)를 통해 검토된 video.mp4 및 metadata.json을 inbox에 넣고 비공개 업로드할 수 있습니다. 자동 공개 게시하지 않습니다. 중복 업로드 여부 확인, 허용된 계정만 사용, 감독 계정 제한 우회 금지.
4. 로컬에서 동일하게 python scripts/photo_news_short.py gpu --assets photo-shorts-assets.zip --out previews/gpu 를 실행할 수 있습니다(FFmpeg, Noto CJK, Pillow, edge-tts/gTTS 필요). 무료 음성 서비스의 이용 가능성은 보장되지 않습니다. 유료 음성 서비스로 자동 전환하지 않습니다.
5. 출처 날짜와 영상의 이미지/자막/음성을 검토합니다. AI 생성 이미지는 실제 현장 사진이 아닙니다. 현재 소스는 자동 뉴스 수집이나 자동 사실 검증을 하지 않습니다.
