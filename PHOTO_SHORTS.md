# 실사풍 뉴스 쇼츠 (재사용 가능)
기존 업로드 워크플로는 변경하지 않습니다. 새 워크플로는 영상과 메타데이터를 검토용으로만 제작합니다. 공개 게시하지 않습니다.

- content/nvidia-photo-shorts.json: 출처, 제목, 문장별 내레이션, 큰 제목/강조 단어, 이미지 프롬프트.
- scripts/photo_news_short.py: 장면당 별개 실사풍 AI 이미지, 한국어 자막 합성, 첫 장면 3초 이내, TTS +20%, 장면 간 약 0.08초 여유, 줌/전환 공백 없음, 원본 합성 배경음, 720×1280 MP4.
- Actions → Photo-style News Shorts (preview) → Run workflow. 주제 선택, 이미지 API 비용 확인 체크. 기존의 허용된 API 키가 GitHub Actions Secret OPENAI_API_KEY로 설정되어 있어야 합니다. API 이용료는 ChatGPT 구독과 별도입니다. API 모델 기본값 gpt-image-1; 접근 가능 모델에 맞춰 OPENAI_IMAGE_MODEL 환경변수를 수정할 수 있습니다.
- 각 주제 7장, all은 21장. 실행 전 출처 및 시점 재검토. 완료 후 artifact를 확인하고 기존 검토 후 비공개 업로드 절차를 따릅니다. 감독 계정 등에서 업로드 제한이 있으면 우회하지 않습니다.
- 새 주제는 같은 JSON 스키마로 입력하고 --content 옵션으로 렌더링합니다. 자동 뉴스 수집/사실 검증은 구현하지 않았습니다.
- API 응답 및 TTS/FFmpeg 종단간 실동작은 실제 실행에서 확인해야 합니다. 실패 시 허위 영상이나 대체 이미지로 게시하지 않습니다.
