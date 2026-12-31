# 한능검 3D 연표 허브 지도 제작 도구 (2026-12-31)
- 결과물: `cert/history/index.html`(우산스펙) · `korea-3d-hub.html`(우산노트 저장소)의 엔진, 우산노트 저장소 `assets/3d-lite/hub/`(모형 30종 · 질감 · 음영기복)
- 순서: extract.py(유물 20종 원본 추출) → tex.py(질감) → gen.mjs(모형 경량화·음영) → relief.py(지형) → build.sh(엔진 수정·축소·삽입)
- 지명·강·5개국어 이름과 사건별 모형 연결은 `names.js`, 재질은 `mats.js`, 지도 글자 모양은 `hub.css`
- patch.py 의 입력은 우산노트 8a737d0 의 korea-3d-hub.html 스크립트를 prettier 3(babel, 너비 160)로 편 것. 경로는 실행 환경에 맞게 바꿔 쓴다
