import re,os,subprocess
R='/home/claude/drone-study-kr.github.io/';U='/home/claude/usanspec/'
BASE={R:'8a737d0',U:'d5f4435'}
js=open('engine.min.js',encoding='utf-8').read().strip();css=open('hub.css',encoding='utf-8').read();add=open('lab.css.add',encoding='utf-8').read()
def go(p,js,css):
    # 항상 고정된 원본 커밋에서 시작한다(두 번 넣기 방지)
    d,f=os.path.split(p);root=R if p.startswith(R) else U
    s=subprocess.check_output(['git','-C',root,'show',BASE[root]+':'+p[len(root):]]).decode('utf-8')
    k0='<script>(()=>{var w0=Object.defineProperty;';assert s.count(k0)==1;i=s.index(k0);j=s.index('</script>',i);s=s[:i]+'<script>/*hub*/'+js+s[j:]
    st='<style id="hub-atlas">\n'+css+'</style>'
    if '<style id="hub-atlas">' in s:s=re.sub(r'<style id="hub-atlas">.*?</style>',lambda m:st,s,flags=re.S)
    else:k=s.index('</head>');s=s[:k]+st+'\n'+s[k:]
    s=s.replace("background:#25325A;","background:#0A1626;")
    open(p,'w',encoding='utf-8',newline='').write(s)
go(R+'korea-3d-hub.html',js,css)
# 우산스펙판 본문(연표·문제)은 우산스펙 쪽 문장을 유지
b=js
for x,y in (('1920년대 후반: 참의부·정의부·신민부','1920년대 중반: 참의부·정의부·신민부'),('독립군은 1923년부터 1925년 사이에','독립군은 1924년부터 1925년 사이에')):
    assert b.count(x)==1,x;b=b.replace(x,y)
go(U+'cert/history/index.html',b,css+add)
D=R+'assets/3d-lite/hub/'
os.makedirs(D,exist_ok=True)
