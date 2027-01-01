#!/usr/bin/env python3
"""우산스펙 공용 화면을 입히는 스크립트. 여러 번 실행해도 결과가 같다.

- index.html, guide/index.html, spec_review_due.json 은 새로 만든다.
- guide/*/index.html, cert/*/index.html 은 표시 주석 사이만 바꾸고 본문과 앱 코드는 건드리지 않는다.
  cert 페이지를 원본에서 다시 빌드해 덮어썼다면 이 스크립트를 한 번 더 실행하면 된다.
"""
import hashlib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec_data import BASE, CERT, CERTS, CYCLE, HERE, guides

ROOT = os.path.dirname(HERE)
G = guides()
BY = {c["id"]: [g for g in G if g["cert"] == c["id"]] for c in CERTS}
assert len(G) == 35 and all(len(v) == 5 for v in BY.values())
e = lambda s: html.escape(s, quote=True)
rd = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()


def wr(p, s):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def v(p):
    with open(os.path.join(ROOT, "assets", p), "rb") as f:
        return f"{BASE}assets/{p}?v={hashlib.sha256(f.read()).hexdigest()[:8]}"


kd = lambda d: "{}년 {}월 {}일".format(*map(int, d.split("-")))
t = lambda d: f'<time datetime="{d}">{kd(d)}</time>'
mark = lambda n, s: f"<!--us:{n}-->{s}<!--/us:{n}-->"

_teeth = "".join(f'<rect x="30.4" y="13.4" width="3.2" height="4.4" rx=".8" transform="rotate({a} 32 24)"/>' for a in range(0, 360, 45))
LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"><path d="M32 3v4"/><path d="M6 34.5A26 26 0 0 1 58 34.5q-4.3-4.6-8.7 0-4.3-4.6-8.6 0-4.4-4.6-8.7 0-4.3-4.6-8.7 0-4.3-4.6-8.6 0-4.4-4.6-8.7 0z"/><path d="M32 35v18a6 6 0 0 1-12 0v-1"/></g><g fill="#1D5FD1">'
        + _teeth + '<path fill-rule="evenodd" d="M32 16.4a7.6 7.6 0 1 0 0 15.2 7.6 7.6 0 0 0 0-15.2zm0 4.6a3 3 0 1 1 0 6 3 3 0 0 1 0-6z"/></g></svg>')
DOWN = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v11M5.5 10.5 10 15l4.5-4.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
HEAD_CSS = lambda: f'<link rel="stylesheet" href="{v("site.css")}">'
SCRIPTS = lambda: f'<script src="{v("site-config.js")}"></script><script src="{v("site.js")}"></script>'


def bar(tail=""):
    return (f'<header class="s-bar" lang="ko"><nav aria-label="우산스펙"><a class="s-logo" href="{BASE}">{LOGO}우산스펙</a>'
            f'<a href="{BASE}#certs">종목</a><a href="{BASE}guide/">요약 35편</a>{tail}</nav></header>')


def foot():
    c = "".join(f'<li><a href="{BASE}cert/{x["id"]}/">{x["name"]}</a></li>' for x in CERTS)
    return (f'<footer class="s-foot" lang="ko"><div><ul>{c}<li><a href="{BASE}guide/">요약 35편</a></li></ul>'
            '<ul class="s-fam"><li><a href="https://usannote.com/">Usan Note 제공</a></li><li><a href="https://usannote.com/contact.html">문의</a></li>'
            '<li><a href="https://usannote.com/privacy.html">개인정보처리방침</a></li><li><a href="https://usannote.com/terms.html">이용약관</a></li></ul></div></footer>')


def badge(checked, due, frm=None, until=None, law=False, tail=""):
    li = [f'<li><b>최종 확인일</b>{t(checked)}</li>']
    if law and frm:
        li.append(f'<li><b>시행 기준</b>{t(frm)} 시행본</li>')
    elif frm and until:
        li.append(f'<li><b>적용 기간</b>{t(frm)} ~ {t(until)}</li>')
    elif frm:
        li.append(f'<li><b>적용 시작</b>{t(frm)}</li>')
    elif until:
        li.append(f'<li><b>적용 종료</b>{t(until)}</li>')
    li.append(f'<li class="due"><b data-due-label>다음 확인 기한</b>{t(due)}</li>')
    return f'<ul class="s-badge" data-check-due="{due}">{"".join(li)}{tail}</ul>'


def srcs(ls):
    seen, out = set(), []
    for s in ls:
        if s["url"] not in seen:
            seen.add(s["url"])
            out.append(f'<a href="{e(s["url"])}" rel="noopener">{e(s["name"])}</a>')
    return ", ".join(out)


is_quiz = lambda u: "tab=quiz" in u or u.endswith("#x1")
sim = lambda c: f'{BASE}cert/{c}/'

PACKS = f'''<section class="packs" aria-labelledby="packs-h"><h2 id="packs-h">외웠던 엔진 구조를 직접 움직여 보세요.</h2>
<dl><div><dt>무료 체험</dt><dd class="won">0원</dd><dd>지금 쓰는 3D 실습과 모의고사는 그대로 무료입니다.</dd><dd><a class="s-btn" href="{{free}}" data-cta="pack_free">무료 실습 시작</a></dd></div>
<div><dt>실전팩</dt><dd class="won">19,900원</dd><dd>출시 준비 중입니다. 지금은 결제를 받지 않습니다.</dd><dd><a class="s-btn" href="https://usannote.com/contact.html" data-url="notifyUrl" data-cta="pack_19900_notify">출시 알림 신청</a></dd></div>
<div><dt>강사용 수업팩</dt><dd class="won">99,000원</dd><dd>학원과 학교 수업용입니다. 필요한 내용을 알려 주세요.</dd><dd><a class="s-btn" href="https://usannote.com/contact.html" data-url="classUrl" data-cta="pack_99000_inquiry">수업팩 문의</a></dd></div></dl>
<p data-contact-note>신청과 문의는 우산노트 문의 페이지에 있는 공식 채널 메시지로 받습니다.</p></section>'''


def hub(c):
    gs, cid = BY[c["id"]], c["id"]
    checked, due = min(g["last_checked"] for g in gs), min(g["check_due"] for g in gs)
    rows = "".join(f'<li><a href="{BASE}guide/{g["slug"]}/">{e(g["title"])}</a><a class="see" href="{BASE}{e(g["lab"])}" data-cta="hub_lab">{"문제로 확인" if is_quiz(g["lab"]) else "3D로 보기"}</a></li>' for g in gs)
    near = "".join(f'<a class="s-btn" href="{sim(n)}">{CERT[n]["name"]} 실습</a>' for n in c["near"])
    laws = [g for g in gs if g["category"] == "law"]
    basis = f'<p>기준: {e(laws[0]["basis"].split(" 제")[0].split(",")[0])}</p>' if laws else ""
    if laws and "고용노동부령" in laws[0]["basis"]:
        basis = f'<p>기준: {e(laws[0]["basis"].split(") ")[0] + ")")}</p>'
    packs = PACKS.replace("{free}", sim("automaster" if cid == "auto-4stroke" else "auto-4stroke")) if cid in ("automaster", "auto-4stroke") else ""
    return f'''<section class="hub" id="hub" lang="ko" aria-labelledby="hub-h">
<button class="peek" type="button" data-to-hub>{c["name"]} 요약 5편<span>출처와 확인일</span>{DOWN}</button>
<div class="in"><h2 id="hub-h">{c["name"]} 허브</h2><p class="lead">{c["exam"]}. 실습에서 본 원리를 글로 정리하고 문제로 확인하세요.</p>
<p class="go"><a class="s-btn on" href="{BASE}{c["quiz"]}" data-cta="hub_quiz">{c["quiz_label"]} 풀기</a>{near}</p>
<ul class="faq">{rows}</ul>
{packs}
<div class="src">{badge(checked, due)}<p>확인일은 위 요약 5편 기준입니다.</p>{basis}<p>출처: {srcs([s for g in gs for s in g["sources"]])}</p><p>법령과 시험 일정은 바뀔 수 있으니 응시 전에 공식 원문을 확인하세요.</p></div></div>
{foot()}</section>'''


# 실습 앱은 화면 맨 위를 기준으로 좌표를 잰다. 페이지를 내린 상태에서도 같은 값이 나오게 맞춘다.
PRE = '''<script>(()=>{const s=document.querySelector("#ui #stage");if(s)s.getBoundingClientRect=function(){const r=Element.prototype.getBoundingClientRect.call(this);return new DOMRect(r.x+scrollX,r.y+scrollY,r.width,r.height)};addEventListener("keydown",e=>{if(e.code==="Space"&&scrollY>innerHeight/2)e.stopImmediatePropagation()},true)})()</script>'''
HEAD = re.compile(r"<!--us:head-->.*?<!--/us:head-->", re.S)
# 실습 앱의 시작. 한능검은 tools/history-hub/inject.py 가 <script> 바로 뒤에 /*hub*/ 표시를 남긴다.
APP = re.compile(r"<script>(?:/\*[^*]*\*/)?\(\(\)=>\{")
strip = lambda s: re.sub(r"\n?<!--us:([a-z]+)-->.*?<!--/us:\1-->", "", s, flags=re.S)


def cert_page(c):
    p = f'cert/{c["id"]}/index.html'
    s = rd(p)
    # 공용 CSS는 있던 자리에 그대로 둔다. 뒤에 오는 페이지 전용 <style>(한능검 #hub-atlas 등)이 이겨야 하므로 차례를 바꾸지 않는다.
    head, n = HEAD.subn(lambda m: "\0", s, count=1)
    s = strip(head)
    s = s.replace('<meta name="theme-color" content="#0B172B">', '<meta name="theme-color" content="#FFFFFF">', 1)
    if c["id"] == "automaster":
        s = s.replace("<title>AutoMaster Bible · 우산노트</title>", "<title>AutoMaster Bible · 우산스펙</title>", 1)
        s = s.replace('<b data-t="brand">우산노트</b>', '<b data-t="brand">우산스펙</b>', 1)
        s = s.replace('brand:["우산노트","USANNOTE","USANNOTE","USANNOTE","USANNOTE"]', 'brand:["우산스펙","USANSPEC","USANSPEC","USANSPEC","USANSPEC"]', 1)
    css = mark("head", HEAD_CSS() + f'<link rel="stylesheet" href="{v("lab.css")}">')
    if n:
        s = s.replace("\0", css, 1)
    else:
        i = s.index("</head>")
        s = s[:i].rstrip("\n") + "\n" + css + "\n" + s[i:]
    s, n = re.subn(r"<body[^>]*>", f'<body class="lab lab-{c["kind"]}" data-page="{c["id"]}">', s, count=1)
    assert n == 1
    b = s.index("<body")
    k = APP.search(s, b)
    assert k, f"{p}: 실습 앱의 첫 <script> 를 찾지 못함"
    k = k.start()
    top = bar('<button class="s-to" type="button" data-to-hub>요약·출처</button>')
    j = s.index(">", b) + 1
    s = s[:j] + mark("top", top) + s[j:k].rstrip("\n") + "\n" + mark("hub", hub(c) + PRE) + "\n" + s[k:]
    z = s.rindex("</body>")
    wr(p, s[:z].rstrip("\n") + "\n" + mark("js", SCRIPTS()) + "\n" + s[z:])


def guide_page(g):
    p, c = f'guide/{g["slug"]}/index.html', CERT[g["cert"]]
    s = rd(p)

    def sub(pat, rep, flags=re.S):
        nonlocal s
        s, n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
        assert n == 1, (p, pat)
    sub(r"<!--us:css-->.*?<!--/us:css-->|<style>.*?</style>", mark("css", HEAD_CSS()))
    s = s.replace('content="#0B172B"', 'content="#FFFFFF"')
    sub(r"<body[^>]*>", f'<body class="s-doc" data-page="guide/{g["slug"]}">')
    sub(r'<!--us:top-->.*?<!--/us:top-->|<header class="us-top">.*?</header>', mark("top", bar(f'<a class="s-here" href="{BASE}guide/#{c["id"]}">{c["name"]}</a>')))
    quiz_first = is_quiz(g["lab"])
    s = re.sub(r'(<a class="us-cta"[^>]*?)(?: data-cta="[^"]*")?>', r'\1 data-cta="guide_top">', s, count=1)
    sub(r'(?<=</span>)<i>.*?</i>(?=</span></a>)', "<i>무료 실습 시작</i>")
    main = f'<a class="s-btn on" href="{BASE}{e(g["lab"])}" data-cta="guide_lab">{"문제 풀고 확인하기" if quiz_first else "무료 실습 시작"}</a>'
    two = (f'<a class="s-btn" href="{sim(c["id"])}" data-cta="guide_sim">{c["name"]} 3D 실습 열기</a>' if quiz_first
           else f'<a class="s-btn" href="{BASE}{c["quiz"]}" data-cta="guide_quiz">{c["quiz_label"]} 풀기</a>')
    sub(r'<!--us:go-->.*?<!--/us:go-->|<p class="us-go">.*?</p>', mark("go", f'<p class="us-go">{main}{two}</p>'))
    b = badge(g["last_checked"], g["check_due"], g["effective_from"], g["effective_until"], g["category"] == "law")
    basis = f'<p>기준: {e(g["basis"])}</p>' if g["basis"] else ""
    sub(r'<!--us:src-->.*?<!--/us:src-->|<footer class="us-src">.*?</footer>', mark("src", f'<footer class="us-src">{b}{basis}<p>출처: {srcs(g["sources"])}</p><p>법령과 시험 일정은 바뀔 수 있으니 응시 전에 공식 원문을 확인하세요.</p></footer>'))
    s = strip_tail(s)
    z = s.rindex("</body>")
    wr(p, s[:z].rstrip("\n") + "\n" + mark("foot", foot() + SCRIPTS()) + "\n" + s[z:])


strip_tail = lambda s: re.sub(r"\n?<!--us:foot-->.*?<!--/us:foot-->", "", s, flags=re.S)


def guide_index():
    p = "guide/index.html"
    s = rd(p)
    s = re.sub(r"<!--us:css-->.*?<!--/us:css-->|<style>.*?</style>", lambda m: mark("css", HEAD_CSS()), s, count=1, flags=re.S)
    s = s.replace('content="#0B172B"', 'content="#FFFFFF"')
    sec = "".join(f'\n<h2 id="{c["id"]}">{c["name"]}</h2><ul>' + "".join(f'<li><a href="{g["slug"]}/">{e(g["title"])}</a></li>' for g in BY[c["id"]])
                  + f'</ul><p class="us-more"><a href="{sim(c["id"])}" data-cta="index_lab">{c["name"]} 무료 실습 시작</a><a href="{BASE}{c["quiz"]}" data-cta="index_quiz">{c["quiz_label"]} 풀기</a></p>' for c in CERTS)
    h1 = "자격증 핵심 요약 35편: 공식·기준·시험 정보"
    body = (f'<body class="s-doc" data-page="guide">\n{bar()}\n<main><section class="us-faq us-hub"><h1>{h1}</h1>'
            f'<p class="us-ans">종목마다 5편씩, 자주 찾는 질문을 표와 예제로 정리했습니다. 글을 읽고 바로 3D 실습과 문제로 이어 가세요.</p>{sec}\n</section></main>\n{foot()}{SCRIPTS()}\n</body>\n</html>\n')
    wr(p, s[:s.index("<body")] + body)


CHAPTERS = [
    ("1장", "인적 요인", "05:04", "ch01", "드론지도조종자_01장_인적요인_핵심강의"),
    ("2장", "비행 공역", "06:05", "ch02", "드론지도조종자_02장_비행공역_핵심강의"),
    ("3장", "안전관리 및 사고사례", "04:24", "ch03", "드론지도조종자_03장_안전관리_핵심강의"),
    ("4장", "무인비행장치 시스템 및 기체운용", "04:42", "ch04", "드론지도조종자_04장_시스템기체운용_핵심강의"),
    ("5장", "항공안전법 및 운영세칙", "06:22", "ch05", "드론지도조종자_05장_항공안전법_핵심강의"),
    ("6장", "항공사업법", "05:24", "ch06", "드론지도조종자_06장_항공사업법_핵심강의"),
    ("7장", "비행교수법", "04:12", "ch07", "드론지도조종자_07장_비행교수법_핵심강의"),
    ("8장", "드론 산업 및 기술동향", "04:47", "ch08", "드론지도조종자_08장_산업기술동향_핵심강의"),
]

HOME_CSS = r'''
*{box-sizing:border-box}body{margin:0;background:#fff;color:var(--s-text);font:16px/1.65 var(--s-font);word-break:keep-all;overflow-wrap:break-word;-webkit-text-size-adjust:100%}
html:not([lang=ko]){--s-font:system-ui,"Hiragino Sans","PingFang TC","PingFang SC","Noto Sans CJK JP","Microsoft YaHei",sans-serif}html[lang=ja] body,html[lang^=zh] body{word-break:normal}
html:not([lang=ko]) [data-ko]{display:none}
h1,h2,h3,p,ul,ol{margin:0;padding:0}ul,ol{list-style:none}
#langs{display:flex;margin-left:auto}#langs button{min-width:40px;justify-content:center;padding:0 7px;font-size:14px;color:var(--s-mute)}#langs [aria-pressed=true]{color:var(--s-blue);font-weight:700}
.dh-tabs{background:var(--s-tint);border-bottom:1px solid var(--s-line)}
.dh-tabs>div{max-width:1160px;margin:0 auto;padding:10px 20px;display:flex;gap:10px;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}
.dh-tabs>div::-webkit-scrollbar{display:none}
.dh-tabs a{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border-radius:999px;border:1px solid var(--s-line);background:#fff;color:var(--s-text);text-decoration:none;font:700 15.5px/1.3 var(--s-font);white-space:nowrap}
.dh-tabs a:hover{border-color:var(--s-blue);color:var(--s-blue)}
.dh-tabs a[aria-current=true]{background:var(--s-navy);border-color:var(--s-navy);color:#fff}
#drone-hub{max-width:1160px;margin:0 auto;padding:28px 20px 6px;scroll-margin-top:10px}
.dh-hero{border-radius:16px;background:linear-gradient(135deg,#0F2747 0%,#173E74 62%,#1D5FD1 100%);color:#fff;padding:34px 36px 30px}
.dh-hero .kick{margin:0 0 10px;font-size:15px;color:#C3D6F3;letter-spacing:.01em}
.dh-hero h1{font-size:42px;line-height:1.22;letter-spacing:-.03em;color:#fff;white-space:pre-line;text-wrap:balance}
.dh-hero .lead{margin:14px 0 22px;font-size:17px;line-height:1.6;max-width:36em;color:#E6EFFC}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.facts li{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:10px;padding:12px 14px}
.facts b{display:block;font-size:13.5px;font-weight:400;color:#C3D6F3;margin-bottom:3px}
.facts span{display:block;font-size:17px;font-weight:700;line-height:1.35}
.dh-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px;margin:36px 0 0}
.dh-head h2{font-size:28px;line-height:1.35;letter-spacing:-.025em;color:var(--s-navy)}
.dh-head p{font-size:15px;color:var(--s-mute)}
.dh-cards{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:18px;align-items:start}
.dh-card{border:1px solid var(--s-line);border-radius:14px;padding:22px 24px 24px;background:#fff;display:flex;flex-direction:column}
.dh-t{display:flex;gap:12px;align-items:flex-start}
.dh-t .ico{font-size:26px;line-height:1.2;flex:0 0 auto}
.dh-card h3{font-size:21px;line-height:1.35;letter-spacing:-.02em;color:var(--s-navy)}
.dh-card .sub{margin-top:3px;font-size:14.5px;color:var(--s-blue);font-weight:700;line-height:1.45}
.dh-card .desc{margin:12px 0 16px;font-size:15.5px;line-height:1.65}
.dh-card .ac{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
.dh-card .s-btn{min-height:44px;padding:8px 16px;font-size:15px}
.dh-lec{margin:4px 0 2px;border-top:1px solid var(--s-line)}
.dh-lec li{border-bottom:1px solid var(--s-line)}
.dh-lec summary{display:flex;align-items:center;gap:8px;min-height:46px;cursor:pointer;list-style:none;font-size:15px;line-height:1.4}
.dh-lec summary::-webkit-details-marker{display:none}
.dh-lec .ch{flex:0 0 auto;min-width:2.1em;font-weight:700;color:var(--s-navy)}
.dh-lec .lt{flex:1 1 auto}
.dh-lec .ls{flex:0 0 auto;color:var(--s-mute);font-size:13.5px;font-variant-numeric:tabular-nums}
.dh-lec .pl{flex:0 0 auto;color:var(--s-blue);font-weight:700;font-size:14px;white-space:nowrap}
.dh-lec details[open] .pl{color:var(--s-mute);font-weight:400}
.dh-lec audio{display:block;width:100%;height:40px;margin:0 0 8px}
.dh-lec .dl{display:inline-flex;align-items:center;min-height:40px;margin-bottom:6px;color:var(--s-blue);font-weight:700;font-size:14px;text-decoration:none}
.dh-lec .dl:hover{text-decoration:underline;text-underline-offset:3px}
.dh-more{margin:24px 0 6px;padding-top:18px;border-top:1px solid var(--s-line);display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;font-size:15px}
.dh-more b{color:var(--s-navy)}
.dh-more a{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border:1px solid var(--s-blue);border-radius:999px;color:var(--s-blue);text-decoration:none;font-weight:700;font-size:14.5px}
.dh-more a:hover{background:var(--s-tint)}
#certs{max-width:1160px;margin:0 auto;padding:40px 20px 64px;scroll-margin-top:10px}
#certs h2{font-size:28px;line-height:1.35;letter-spacing:-.025em;color:var(--s-navy);margin-bottom:22px}
#list{display:grid;grid-template-columns:1fr 1fr;gap:0 48px}#list>li{border-top:1px solid var(--s-line);padding:26px 0 28px;display:grid;grid-template-columns:168px minmax(0,1fr);gap:22px;scroll-margin-top:12px}
#list>li:first-child{grid-column:1/-1;grid-template-columns:minmax(0,440px) minmax(0,1fr);gap:36px}
.pic{background:radial-gradient(70% 70% at 50% 48%,#1C3E6C 0,#14294A 70%);border-radius:10px;overflow:hidden;aspect-ratio:3/2;align-self:start}.pic img{display:block;width:100%;height:100%;object-fit:cover}.pic img.tall{object-fit:contain;padding:8px}
.ex{font-size:14.5px;color:var(--s-mute)}#list h3{font-size:21px;line-height:1.4;letter-spacing:-.02em;color:var(--s-navy)}#list>li:first-child h3{font-size:28px}.de{margin-top:4px}
#list .ac{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 8px}#list .s-btn{min-height:44px;padding:8px 16px;font-size:15px}
.fq a{display:inline-flex;align-items:center;min-height:36px;font-size:15px;line-height:1.45;color:var(--s-text);text-underline-offset:4px;text-decoration-color:#A9BBD3}.fq a:hover{color:var(--s-blue)}.fq .all{color:var(--s-blue)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #7FB0FF;outline-offset:2px}
@media (max-width:960px){#list{grid-template-columns:minmax(0,1fr)}.dh-cards{grid-template-columns:minmax(0,1fr)}}
@media (max-width:760px){.s-bar nav{gap:0 14px}.s-bar a:not(.s-logo){display:none}#langs{margin-right:-6px}#langs button{min-width:36px;padding:0 5px;font-size:13.5px}
.dh-tabs>div{padding:8px 16px;gap:8px}.dh-tabs a{padding:8px 14px;font-size:14.5px}
#drone-hub{padding:18px 16px 4px}.dh-hero{padding:24px 18px 20px;border-radius:14px}.dh-hero h1{font-size:29px}.dh-hero .kick{font-size:13.5px}.dh-hero .lead{font-size:15.5px;margin:12px 0 18px}
.facts{grid-template-columns:1fr 1fr}.facts li{padding:10px 12px}.facts span{font-size:15.5px}
.dh-head{margin-top:28px}.dh-head h2,#certs h2{font-size:24px}.dh-cards{gap:14px;margin-top:14px}.dh-card{padding:18px 18px 20px}.dh-card h3{font-size:19px}
#certs{padding:30px 16px 44px}#list>li,#list>li:first-child{grid-template-columns:minmax(0,1fr);gap:14px;padding:22px 0 24px}#list>li:first-child h3{font-size:23px}#list .s-btn{flex:1 1 auto;min-height:48px}.fq a{min-height:44px}}
'''


def home():
    i18n = json.load(open(os.path.join(HERE, "home_i18n.json"), encoding="utf-8"))
    i18n.pop("ko", None)
    A = lambda u, cls, key, txt, cta: f'<a class="s-btn {cls}" href="{u}" data-lang-link data-cta="{cta}" data-i="{key}">{txt}</a>'
    cards = ""
    for c in CERTS:
        cid = c["id"]
        img = f'<img src="assets/card-{c["card"]}.webp" width="720" height="480" loading="lazy" alt="">' if c["card"] else '<img class="tall" src="assets/engine-4stroke.webp" width="860" height="1320" loading="lazy" alt="">'
        cards += f'''
<li id="{cid}"><div class="pic">{img}</div><div class="tx"><p class="ex" data-i="cert.{cid}.f">{c["exam"]}</p><h3 data-i="cert.{cid}.n">{c["name"]}</h3><p class="de" data-i="cert.{cid}.d">{c["desc"]}</p>
<p class="ac">{A(f"cert/{cid}/", "on", "cta", "무료 실습 시작", "home_lab_" + cid)}{A(c["quiz"], "", f"cert.{cid}.q", c["quiz_label"], "home_quiz_" + cid)}</p>
<ul class="fq" data-ko>{"".join(f'<li><a href="guide/{g["slug"]}/">{e(g["title"])}</a></li>' for g in BY[cid][:2])}<li><a class="all" href="guide/#{cid}">{c["name"]} 요약 5편 모두 보기</a></li></ul></div></li>'''
    ld = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "우산스펙 종목별 허브", "numberOfItems": len(CERTS),
                     "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c["name"], "url": sim(c["id"])} for i, c in enumerate(CERTS)]}, ensure_ascii=False)
    title, desc = "우산스펙 · 드론 지도조종자 시험 자료와 3D 자격증 실습", ("드론 지도조종자 핵심 요약 12p, 실전 모의고사 CBT 200제, 인쇄용 문제지 PDF 32p, 1~8장 오디오 강의 8편. "
                                                        "자동차정비, 4행정 엔진, 전기공학, 산업안전기사, 한능검, 4대 역학을 3D 실습과 기출형 문제, 요약 35편으로 정리한 무료 자격증 학습 도구.")
    ROOTU = "https://usannote.com/"
    guide_pdf, cbt_url, mock_pdf, aud = ROOTU + "drone-study-guide-12p.pdf", ROOTU + "cbt.html", ROOTU + "mock-exam-200.pdf", ROOTU + "audio/"
    chapters = "".join(
        f'<li><details><summary><span class="ch">{ch}</span><span class="lt">{nm}</span><span class="ls">{du}</span><span class="pl">▶ 바로 듣기</span></summary>'
        f'<audio controls preload="none" src="{aud}{src}.mp3" aria-label="{ch} {nm} 오디오 강의"></audio>'
        f'<a class="dl" href="{aud}{src}.mp3" download="{dl}.mp3" data-cta="dh_mp3_{n}">⬇ MP3 다운로드</a></details></li>'
        for n, (ch, nm, du, src, dl) in enumerate(CHAPTERS, 1))
    head = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<!-- fonts: subset of Pretendard (SIL OFL 1.1) -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}">
<meta name="theme-color" content="#FFFFFF">
<meta property="og:type" content="website"><meta property="og:site_name" content="우산스펙"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{BASE}"><meta property="og:image" content="{BASE}assets/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<script type="application/ld+json">{ld}</script>
{HEAD_CSS()}
<style>{HOME_CSS}</style>
</head>
'''
    nav = (f'<header class="s-bar"><nav aria-label="우산스펙"><a class="s-logo" href="./">{LOGO}<span data-i="brand">우산스펙</span></a>'
           f'<a href="#certs" data-i="navC">종목</a><a href="guide/" data-i="navG">요약 35편</a>'
           '<div id="langs" role="group" aria-label="언어"><button type="button" lang="ko" data-l="ko" aria-pressed="true">한국어</button><button type="button" lang="en" data-l="en" aria-pressed="false">EN</button><button type="button" lang="ja" data-l="ja" aria-pressed="false">日本語</button><button type="button" lang="zh-tw" data-l="zh-tw" aria-pressed="false">繁體</button><button type="button" lang="zh-cn" data-l="zh-cn" aria-pressed="false">简体</button></div></nav></header>')
    tabs = ('<nav class="dh-tabs" aria-label="자격증 분류"><div>'
            '<a href="#drone-hub" data-i="tabDrone" data-tab aria-current="true">✈️ 항공·드론</a>'
            '<a href="#certs" data-i="tabAuto" data-tab>🚗 자동차·기계</a>'
            '<a href="#history" data-i="tabHis" data-tab>📚 한국사·교양</a>'
            '</div></nav>')
    drone_hub = f'''<section id="drone-hub" aria-labelledby="dh-h">
<div class="dh-hero">
<p class="kick" data-i="dhKick">초경량비행장치 조종교육교관과정 · 드론 지도조종자</p>
<h1 id="dh-h" data-i="dhH1">드론 지도조종자
시험 학습 자료 4종</h1>
<p class="lead" data-i="dhLead">핵심 요약 12p · 실전 모의고사 CBT 200제 · 인쇄용 문제지 PDF · 오디오 강의 8편을 한곳에서. 전부 무료 학습용 참고자료예요.</p>
<ul class="facts">
<li><b data-i="fExam">시험일</b><span data-i="fExamV">2027-01-26 (화)</span></li>
<li><b data-i="fTest">학과시험</b><span data-i="fTestV">40문항 · 50분 · 70점</span></li>
<li><b data-i="fGoal">목표 점수</b><span data-i="fGoalV">80점+</span></li>
<li><b data-i="fCheck">검증 기준일</b><span data-i="fCheckV">2026-12-26</span></li>
</ul>
</div>
<div class="dh-head"><h2 id="dh-list-h" data-i="dhSec">드론 지도조종자 시험 자료</h2><p data-i="dhSub">핵심 요약 12p · CBT 200제 · PDF 32p · MP3 8편</p></div>
<ul class="dh-cards" aria-labelledby="dh-list-h">
<li class="dh-card">
<div class="dh-t"><span class="ico" aria-hidden="true">📘</span><div><h3 data-i="c1t">핵심 요약본</h3><p class="sub" data-i="c1s">12p · 형광펜판 · 3중 교차검증</p></div></div>
<p class="desc" data-i="c1d">2026 공식 교재 × 요약본 × 현행 법령을 3중 대조한 12페이지. 시험 직전 3분 퀵카드·헷갈리는 구분 18쌍·숫자만 암기표 포함.</p>
<p class="ac"><a class="s-btn on" href="{guide_pdf}" data-cta="dh_guide_view" data-i="c1v">바로 보기</a><a class="s-btn" href="{guide_pdf}" download data-cta="dh_guide_dl" data-i="c1dl">⬇ PDF 다운로드</a></p>
</li>
<li class="dh-card">
<div class="dh-t"><span class="ico" aria-hidden="true">🎯</span><div><h3 data-i="c2t">실전 모의고사 CBT</h3><p class="sub" data-i="c2s">200제 · 5회분 · 무료 · 설치 없음</p></div></div>
<p class="desc" data-i="c2d">40문항 × 5회분(실전 50분 타이머). 시험일·목표 점수 설정 → D-day·권장 진도 자동 계산, 문제별 정답률·오답노트, 오답만 출력(HTML/인쇄).</p>
<p class="ac"><a class="s-btn on" href="{cbt_url}" data-cta="dh_cbt" data-i="c2go">바로 풀기 →</a></p>
</li>
<li class="dh-card">
<div class="dh-t"><span class="ico" aria-hidden="true">📝</span><div><h3 data-i="c3t">인쇄용 모의고사 문제지 + 해설집</h3><p class="sub" data-i="c3s">PDF 32p · 5회분 · OMR 제거 깔끔판</p></div></div>
<p class="desc" data-i="c3d">A4 32p · 40문항 × 5회분 200제 + 문항별 정답·해설. 합격선 70점(28문항)·1문항 2.5점·40문항 50분. 종이 인쇄·필기 풀이에 최적.</p>
<p class="ac"><a class="s-btn on" href="{mock_pdf}" data-cta="dh_mock_view" data-i="c1v">바로 보기</a><a class="s-btn" href="{mock_pdf}" download data-cta="dh_mock_dl" data-i="c1dl">⬇ PDF 다운로드</a></p>
</li>
<li class="dh-card">
<div class="dh-t"><span class="ico" aria-hidden="true">🎧</span><div><h3 data-i="c4t">오디오 강의 1~8장</h3><p class="sub" data-i="c4s">MP3 8편 · 총 41분</p></div></div>
<p class="desc" data-i="c4d">1~8장 핵심 강의 MP3 8편. 5~6장 항공안전법·항공사업법은 모의고사 200제 중 75문항(37.5%)으로 가장 중요합니다.</p>
<ol class="dh-lec" aria-label="1~8장 MP3 오디오 강의">{chapters}</ol>
</li>
</ul>
<p class="dh-more"><b data-i="dhMore">3D로 더 공부하기</b><a data-lang-link href="cert/drone/" data-cta="dh_3d" data-i="dhSim">드론 3D 시뮬레이터</a><a data-lang-link href="cert/drone/?tab=quiz" data-cta="dh_quiz" data-i="dhQuiz">기출형 20제</a><a data-lang-link href="guide/#drone" data-cta="dh_guide5" data-i="dhGuide5">드론 요약 5편</a></p>
</section>'''
    script = '''<script>(()=>{const T=__I18N__,K="usanspec_lang_v1",$=s=>[...document.querySelectorAll(s)],ko=new Map;
$("[data-i]").forEach(n=>ko.set(n,n.textContent));const kt=document.title,im=document.querySelector("[data-alt]"),ka=im?im.alt:"";
const get=(o,k)=>k.split(".").reduce((a,b)=>a&&a[b],o);
function set(l,save){const o=T[l];document.documentElement.lang=o?l:"ko";document.title=o?o.title:kt;if(im)im.alt=o?o.alt:ka;
$("[data-i]").forEach(n=>{n.textContent=o&&get(o,n.dataset.i)||ko.get(n)});
$("[data-lang-link]").forEach(a=>{const u=new URL(a.getAttribute("href"),location.href);u.searchParams.set("lang",o?l:"ko");a.href=u.href});
$("#langs button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.l===(o?l:"ko"))));
if(save)try{localStorage.setItem(K,l)}catch{}}
$("#langs button").forEach(b=>{b.onclick=()=>set(b.dataset.l,true)});
$("[data-tab]").forEach(a=>a.addEventListener("click",()=>$("[data-tab]").forEach(b=>b.setAttribute("aria-current",String(b===a)))));
let l=new URLSearchParams(location.search).get("lang"),p=null;try{p=localStorage.getItem(K)}catch{}
if(l&&(T[l]||l==="ko"))set(l,true);else set(p||"ko",false)})()</script>'''.replace("__I18N__", json.dumps(i18n, ensure_ascii=False, separators=(",", ":")))
    wr("index.html", head + f'''<body data-page="home">
{nav}
{tabs}
<main>
{drone_hub}
<section id="certs"><h2 data-i="sec">종목별로 바로 시작하기</h2><ul id="list">{cards}
</ul></section>
</main>
{foot()}
{script}
{SCRIPTS()}
</body>
</html>
''')

def review():
    items = []
    for c in CERTS:
        gs = BY[c["id"]]
        seen = {s["url"]: s for g in gs for s in g["sources"]}
        fr = [g["effective_from"] for g in gs if g["effective_from"]]
        items.append(dict(id=c["id"], type="cert", title=c["name"], url=sim(c["id"]), category="hub", last_checked=min(g["last_checked"] for g in gs), effective_from=max(fr) if fr else None, effective_until=None,
                          check_due=min(g["check_due"] for g in gs), basis="연결된 요약 5편 기준", sources=list(seen.values()), note=None))
    for g in G:
        items.append(dict(id=g["slug"], type="guide", title=g["title"], url=f'{BASE}guide/{g["slug"]}/', category=g["category"], last_checked=g["last_checked"], effective_from=g["effective_from"], effective_until=g["effective_until"],
                          check_due=g["check_due"], basis=g["basis"] or None, sources=g["sources"], note=g["note"]))
    items.sort(key=lambda i: (i["check_due"], i["type"], i["id"]))
    wr("spec_review_due.json", json.dumps(dict(
        about="확인 기한 관리표. check_due가 오늘보다 앞서면 기한 경과. python3 tools/review_due.py 로 경과 항목만 볼 수 있다. effective_from이 null이면 시행일 개념이 없는 원리·공식이거나 시작일 미확인(note 참고).",
        cycle_days=CYCLE, count=len(items), items=items), ensure_ascii=False, indent=1) + "\n")


def check_ga():
    """방문 측정이 빠진 페이지가 있으면 빌드를 실패시킨다. 측정 ID는 assets/site-config.js 한 곳에만 있다."""
    m = re.search(r'^\s*ga4: "(G-[A-Z0-9]+)"', rd("assets/site-config.js"), re.M)
    assert m, "assets/site-config.js 에 GA4 측정 ID가 없음"
    pages = ["index.html", "guide/index.html"] + [f'cert/{c["id"]}/index.html' for c in CERTS] + [f'guide/{g["slug"]}/index.html' for g in G]
    bad = [p for p in pages if any(rd(p).count(f'<script src="{v(j)}"></script>') != 1 for j in ("site-config.js", "site.js"))]
    assert not bad, f"측정 스크립트가 없거나 겹친 페이지: {bad}"
    return m.group(1)


if __name__ == "__main__":
    for c in CERTS:
        cert_page(c)
    for g in G:
        guide_page(g)
    guide_index(); home(); review()
    print(f"GA4 {check_ga()} · cert {len(CERTS):,} · guide {len(G):,} · home 1 · index 1 · review {len(CERTS) + len(G):,}")
