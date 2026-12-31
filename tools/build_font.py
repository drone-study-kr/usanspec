#!/usr/bin/env python3
"""화면에 쓰는 글자만 담은 Pretendard 부분 글꼴을 만든다. 인자: Pretendard 정적 otf 폴더.
필요: pip install fonttools brotli"""
import glob, os, re, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
txt = "".join(re.sub(r"base64,[A-Za-z0-9+/=]+", "", open(f, encoding="utf-8").read()) for f in
              [os.path.join(R, "index.html"), *glob.glob(R + "/guide/**/*.html", recursive=True), *glob.glob(R + "/cert/*/index.html"), os.path.join(R, "assets/site.js")])
ch = {c for c in txt if "가" <= c <= "힣" or 0x20 <= ord(c) < 0x2E80 or 0x3000 <= ord(c) < 0x3130}
open("/tmp/ko-ui.txt", "w", encoding="utf-8").write("".join(sorted(ch)))
for name, w in (("Regular", 400), ("Bold", 700)):
    subprocess.run(["pyftsubset", os.path.join(sys.argv[1], f"Pretendard-{name}.otf"), "--text-file=/tmp/ko-ui.txt", "--flavor=woff2", "--layout-features=kern,liga,tnum,calt",
                    f"--output-file={R}/assets/fonts/ko-ui-{w}.woff2"], check=True)
print(f"{len(ch):,}자")
