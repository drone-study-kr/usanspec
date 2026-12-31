#!/usr/bin/env python3
"""확인 기한이 지난(또는 곧 닥치는) 항목만 출력한다.

  python3 tools/review_due.py                   오늘 기준 기한 경과
  python3 tools/review_due.py --days 30         30일 안에 닥치는 항목까지
  python3 tools/review_due.py --date 2027-04-01 기준일 지정
"""
import argparse, json, os
from datetime import date, datetime, timedelta, timezone

p = argparse.ArgumentParser()
p.add_argument("--date")
p.add_argument("--days", type=int, default=0)
a = p.parse_args()
base = date.fromisoformat(a.date) if a.date else datetime.now(timezone(timedelta(hours=9))).date()
limit = (base + timedelta(days=a.days)).isoformat()
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec_review_due.json"), encoding="utf-8") as f:
    items = json.load(f)["items"]
hit = [i for i in items if (i["check_due"] < base.isoformat() if a.days == 0 else i["check_due"] <= limit)]
for i in hit:
    print(i["check_due"], i["type"], i["id"], i["title"], sep="\t")
print(f"{len(hit):,}건 / 전체 {len(items):,}건 (기준일 {base})")
