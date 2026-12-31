"""우산스펙 종목·요약 메타 데이터. 확인일이나 기한을 바꾸면 tools/build.py를 다시 실행한다."""
import json, os

BASE = "https://usannote.com/usanspec/"
HERE = os.path.dirname(os.path.abspath(__file__))

# 화면 순서 = 종목 허브 순서
CERTS = [
    dict(id="automaster", name="자동차정비", exam="자동차정비기능사 · 산업기사", lab="AutoMaster Bible 3D", quiz="cert/automaster/#x1", quiz_label="모의고사 50문제", kind="auto", card="automaster",
         desc="엔진, 섀시, 전기, 친환경차, 고장진단을 3D로 익히고 모의고사 50문제로 확인합니다.", near=["auto-4stroke", "mech4"]),
    dict(id="auto-4stroke", name="4행정 엔진", exam="자동차정비기능사 · 산업기사", lab="4행정 가솔린 엔진 3D", quiz="cert/automaster/#x1", quiz_label="모의고사 50문제", kind="engine", card=None,
         desc="크랭크를 720° 돌리며 흡기, 압축, 폭발, 배기와 밸브가 여닫히는 때를 확인합니다.", near=["automaster", "mech4"]),
    dict(id="electric", name="전기공학", exam="전기기사 · 전기산업기사", lab="전기공학 3D 실험실", quiz="cert/electric/?tab=quiz", quiz_label="기출형 20제", kind="std", card="electric",
         desc="RLC 공진, 3상 회전자계, 변압기를 3D 실험으로 익히고 공식 카드와 기출형 20제로 확인합니다.", near=["mech4", "safety"]),
    dict(id="safety", name="산업안전기사", exam="산업안전기사 필기", lab="산업안전 핵심 원리 3D", quiz="cert/safety/?tab=quiz", quiz_label="빈출 20제", kind="std", card="safety",
         desc="추락 방지, 밀폐공간, 누전차단기를 3D로 시험해 보고 빈출 20제로 확인합니다.", near=["electric", "mech4"]),
    dict(id="drone", name="드론", exam="초경량비행장치 지도조종자", lab="드론 3D 시뮬레이터", quiz="cert/drone/?tab=quiz", quiz_label="기출형 20제", kind="std", card="drone",
         desc="4축 조종과 양력, 공역, 돌풍 대응을 3D로 익히고 기출형 20제로 확인합니다.", near=["safety", "electric"]),
    dict(id="history", name="한능검", exam="한국사능력검정시험 심화", lab="한능검 3D 연표", quiz="cert/history/?tab=quiz", quiz_label="CBT 30제", kind="history", card="history",
         desc="시대 19개와 사건 130개를 3D 지도로 보고 암기카드 30장과 기출 유형 30제로 확인합니다.", near=["drone", "safety"]),
    dict(id="mech4", name="4대 역학", exam="기계 분야 기사", lab="4대 역학 3D 실험실", quiz="cert/mech4/?tab=quiz", quiz_label="기출형 20제", kind="std", card="mech4",
         desc="열역학, 유체역학, 재료역학, 동역학을 3D 실험으로 익히고 공식 카드와 기출형 20제로 확인합니다.", near=["auto-4stroke", "electric"]),
]
CERT = {c["id"]: c for c in CERTS}

# 확인 주기: 법령·시험 90일, 원리·공식·한국사 사실 365일. 일정이 먼저 닥치는 항목은 따로 적는다.
CYCLE = {"law": 90, "exam": 90, "principle": 365}

SAFETY = dict(category="law", effective_from="2026-12-31")
DRONE = dict(category="law", effective_from="2026-11-13")
RULES = {
    "guardrail-90cm-standard": SAFETY, "confined-space-oxygen-18": SAFETY, "rcd-30ma-003s": SAFETY, "scaffold-platform-40cm": SAFETY,
    "drone-instructor-requirements": DRONE, "no-fly-zone-penalty-2026": DRONE, "flight-approval-150m-25kg": DRONE, "drone-license-class-1-2-3-4": DRONE,
    "industrial-safety-exam-2027": dict(category="exam", effective_from="2027-01-01"),
    "electrical-engineer-exam-2027": dict(category="exam", effective_from="2027-01-01", effective_until="2029-12-31"),
    "auto-maintenance-exam-guide-2027": dict(category="exam", effective_until="2027-12-31", note="적용 시작일은 큐넷 원문에서 확인 후 기입"),
    "korean-history-exam-grade-2027": dict(category="exam", effective_from="2027-01-01", check_due="2027-01-11", note="제82회 정기접수 시작(2027-01-12) 전에 일정 재확인"),
}


def guides():
    from datetime import date, timedelta
    with open(os.path.join(HERE, "guides.json"), encoding="utf-8") as f:
        items = json.load(f)
    for g in items:
        r = RULES.get(g["slug"], dict(category="principle"))
        g["category"] = r["category"]
        g["effective_from"] = r.get("effective_from")
        g["effective_until"] = r.get("effective_until")
        g["note"] = r.get("note")
        g["check_due"] = r.get("check_due") or (date.fromisoformat(g["last_checked"]) + timedelta(days=CYCLE[r["category"]])).isoformat()
    return items
