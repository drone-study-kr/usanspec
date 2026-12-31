import re,sys
MARK='''      box = () => e[e.length - 1],
      mark = (P, c, B) => {
        let v = (Dd[o] ||= (() => { let b = nt("button", { tabindex: -1, type: "button" }); return (ee("#labels").append(b), { b }); })());
        o++;
        let T = B ? "lead" : "dot" + (c > 1 ? " cap" : "");
        v.k !== T && ((v.k = T), (v.b.className = T), (v.b.innerHTML = ""), (v.b.onclick = null), (v.w = v.b.offsetWidth), (v.h = v.b.offsetHeight));
        if (B) {
          let x = Math.max(B[0], Math.min(B[2], P[0])) - P[0], y = Math.max(B[1] + 3, Math.min(B[3] - 3, P[1])) - P[1];
          v.b.style.transform = `translate(${P[0].toFixed(1)}px,${P[1].toFixed(1)}px) rotate(${Math.atan2(y, x).toFixed(3)}rad) scaleX(${Math.hypot(x, y).toFixed(1)})`;
        } else v.b.style.transform = `translate(${(P[0] - v.w / 2).toFixed(1)}px,${(P[1] - v.h / 2).toFixed(1)}px)`;
        v.b.style.visibility = "visible";
        n.push(T);
      }'''
src,dem,out=sys.argv[1:4];s=open(src).read();s=s.replace('data:image/png;base64,X','data:image/png;base64,'+open(dem).read().strip())
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
def cut(a,e,b):
    global s
    i=s.index(a);j=s.index(e,i);s=s[:i]+b+s[j:]
mats=open('mats.js').read().split('export const MATS=')[1].rstrip().rstrip(';')
# 1) 장난감 모형 제거 → 구운 모형 로더
i=s.index('  var En = "#D8DCE2",');j=s.index('  var g1 = {\n    ext: [92, 161')
s=s[:i]+open('names.js').read()+'''
  const HB="/assets/3d-lite/hub/",HV="?v=20261231a",MT='''+mats+''';
  const img=async u=>{const m=new Image();m.src=HB+u+HV;await m.decode();return m};
  /* 모형 창고: 시대에 필요한 파일만 내려받아 한 번만 만든다 */
  const mdl={},mtx={},mmt={};let envT=null;
  function envMap(){if(envT)return envT;const c=document.createElement("canvas");c.width=256;c.height=128;const x=c.getContext("2d"),g=x.createLinearGradient(0,0,0,128);[[0,"#5d7395"],[.42,"#c3cede"],[.5,"#8d8a84"],[.56,"#2a2a2c"],[1,"#141619"]].forEach(a=>g.addColorStop(...a));x.fillStyle=g;x.fillRect(0,0,256,128);const q=x.createRadialGradient(80,30,2,80,30,34);q.addColorStop(0,"#fff6dd");q.addColorStop(1,"rgba(255,240,210,0)");x.fillStyle=q;x.fillRect(0,0,256,128);envT=new Ys(c);envT.mapping=lr;envT.colorSpace=Ke;return envT}
  const mTex=(n,c)=>mtx[n]??=img("tex/"+n+".webp").then(m=>{const t=new Ys(m);t.wrapS=t.wrapT=kr;t.anisotropy=4;if(c)t.colorSpace=Ke;return t});
  const mMat=n=>mmt[n]??=(async()=>{const[a,ro,me,co,k,e,ei]=MT[n],o={color:co,roughness:ro,metalness:me,vertexColors:!0,side:pn,envMap:envMap(),envMapIntensity:.85};if(a)[o.map,o.normalMap]=await Promise.all([mTex(a,1),mTex(a+"_n")]);if(/_g$|water/.test(n)){o.transparent=!0;o.depthWrite=!1}if(e){o.emissive=e;o.emissiveIntensity=ei}const m=new Gn(o);if(a)m.normalScale.set(k,k);return m})();
  const model=k=>mdl[k]??=(async()=>{const b=await(await fetch(HB+"models/"+k+".bin"+HV)).arrayBuffer(),n=new DataView(b).getUint32(0,!0),H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));let o=4+n;const take=(A,c)=>{const a=new A(b,o,c);o+=a.byteLength;return a},G=new Wt();G.setAttribute("position",new le(take(Int16Array,H.n*4),4,!0));G.setAttribute("normal",new le(take(Int8Array,H.n*4),4,!0));const q=take(Int16Array,H.n*2),u=new Float32Array(q.length);for(let i=0;i<u.length;i++)u[i]=q[i]/32767*H.us;G.setAttribute("uv",new le(u,2));G.setAttribute("color",new le(take(Uint8Array,H.n*4),4,!0));G.setIndex(new le(take(H.w===4?Uint32Array:Uint16Array,H.i),1));H.g.forEach(([m,a,c],i)=>G.addGroup(a,c,i));return{G,M:await Promise.all(H.g.map(g=>mMat(g[0]))),s:H.ps,top:H.top}})().catch(e=>{mdl[k]=null;throw e});
  const kindOf=v=>MO[v[1]]||MD[v[5]]||v[5];
'''+s[j:]
# 2) 색: 다크 아틀라스
pal={'#D9684C':'#6C3D35','#3AA58C':'#47523F','#43B99C':'#47523F','#D8A83C':'#84693A','#D2A748':'#7A6239','#6F93E0':'#3C4C61','#4FB3A6':'#6C5D3F','#7C8CA8':'#454A52','#44707F':'#45403A'}
k=s.index('Ua = {');e=s.index('Td = (',k);blk=s[k:e]
for a,b in pal.items():blk=blk.replace('"%s"'%a,'"%s"'%b)
s=s[:k]+blk+s[e:]
r('L7 = "#25325A"','L7 = "#0A1626"');r('Rd = "#0B172B"','Rd = "#0A1626"');r('Cd = 0.15','Cd = 0.045')
r('e.add(new tr("#CFE0FF", "#1A2740", 1.35))','e.add(new tr("#C9D6EE", "#1B1F28", 1.15))')
r('n = (this.key = new ms("#FFEFD0", 3.1))','n = (this.key = new ms("#FFEBC8", 3.2))')
# 3) 지형: 2112×2048 음영기복 + 실제 표고
r('t.src = Ri.dem), await t.decode());','t.src = Ri.dem), await t.decode());\n        let rlI = await img("hub-relief.webp").catch(() => { let [c, x] = Oa(4, 4); x.fillStyle = "#808080"; x.fillRect(0, 0, 4, 4); return c; });')
r('* Math.pow(u[V], 1.15) * N7 * 1.25;','* Math.pow(u[V], 1.15) * N7 * 1.1;')
cut('let T = (this.tw_ = Math.min(innerWidth','let w = (F) => {','''let ph = Math.min(innerWidth, innerHeight) < 600,
          T = 2048,
          b = Math.round((T * i3) / _1),
          x = T / 1320,
          [E, I] = Oa(T, b);
        ((this.tw_ = T), (this.th_ = b));
        sea(I, T, b);
        ((I.lineJoin = "round"), fr(I, s3, T, b, !0), shelf(I, x));
        ((I.fillStyle = "#34312B"), I.fill("evenodd"), (I.lineWidth = 1.3 * x), (I.strokeStyle = "rgba(214,196,150,.5)"), I.stroke());
        (this.rivers(I, "rgba(92,138,176,.38)", Ri.rivB, 1.1 * x), this.rivers(I, "rgba(110,160,200,.8)", Ri.rivA, 1.7 * x));
        ((T = this.tw_ = ph ? 1536 : 2048), (b = this.th_ = Math.round((T * i3) / _1)));
        ''')
r('    a3 = class {\n','''    sea = (x, w, h) => {
      let g = x.createLinearGradient(0, 0, w * 0.4, h);
      (g.addColorStop(0, "#12304A"), g.addColorStop(0.55, "#0F2A42"), g.addColorStop(1, "#0C2238"), (x.fillStyle = g), x.fillRect(0, 0, w, h));
    },
    shelf = (x, k) => {
      for (let i = 0; i < 9; i++) ((x.lineWidth = (64 - i * 7) * k), (x.strokeStyle = "rgba(40,72,96,.028)"), x.stroke());
      ((x.lineWidth = 5 * k), (x.strokeStyle = "rgba(4,10,18,.45)"), x.stroke());
    },
    a3 = class {
''')
i=s.index('let [gc, gx] = Oa(a + 1, o + 1);');j=s.index('this.u = {\n',i);s=s[:i]+s[j:]
r('uG: { value: new Ys(gc) },\n          uR: { value: new j(0, 0) },','uRl: { value: (() => { let F = new Ys(rlI); F.anisotropy = 8; return F; })() },')
r('new Gn({ map: w(E), roughness: 0.82, metalness: 0.02 })','new Gn({ map: w(E), roughness: 0.94, metalness: 0 })')
i=s.index('float mA=lf(uv)/${Cd');j=s.index('if(uW>.5)objectNormal',i)
s=s[:i]+'vec3 nD=normal/max(normal.y,.2);vec2 gL=vec2(lf(uv-vec2(e.x,0.))-lf(uv+vec2(e.x,0.)),lf(uv+vec2(0.,e.y))-lf(uv-vec2(0.,e.y)))*${((0.5 * a) / _1).toFixed(3)};vec3 objectNormal=normalize(vec3(nD.xz+gL,1.).xzy);'+s[j:]
r('"vec3 transformed=position;transformed.y=mix(aF.x,position.y,mA)+lf(uv);if(uW>.5)transformed.y*=edg(uv);vU=uv;"','"vec3 transformed=position;vHt=position.y;transformed.y=position.y+lf(uv);if(uW>.5)transformed.y*=edg(uv);vU=uv;"')
r('"attribute vec3 aF;varying vec2 vU;float la','"attribute vec3 aF;varying vec2 vU;varying float vHt;float la')
r('uniform sampler2D uG;uniform vec2 uR;uniform vec3 uBg;','uniform sampler2D uRl;varying float vHt;uniform vec3 uBg;')
i=s.index('vec4 tc=mix(texture2D(uA,vU),texture2D(uB,vU),uT);diffuseColor');j=s.index('if(uW>.5){vec2 g=`',i)
s=s[:i]+'''vec4 tc=mix(texture2D(uA,vU),texture2D(uB,vU),uT);float rl=texture2D(uRl,vU).r-.5,hi=smoothstep(.06,.34,vHt);vec3 b0=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.5,1.34,1.1),hi);float lk=mix(1.55,1.,tc.a),sd=max(.22,rl>0.?1.+rl*3.*lk:1.+rl*1.9*lk);vec3 tq=mix(vec3(dot(tc.rgb,vec3(.3,.59,.11))),tc.rgb,.66)*.9;diffuseColor.rgb=(b0*(1.-tc.a)+tq*mix(1.,1.16,hi))*sd;'''+s[j:]
i=s.index('                .replace(\n                  "#include <emissivemap_fragment>"');j=s.index('                .replace(\n                  "#include <dithering_fragment>"',i);s=s[:i]+s[j:]
# 넓은 배경(에이프런)도 같은 음영
r('''((l.fillStyle = "#12284A"), l.fillRect(0, 0, r, a), (l.lineJoin = "round"), l.beginPath());''','''(sea(l, r, a), (l.lineJoin = "round"), l.beginPath());''')
i=s.index('for (let [_, m] of [\n          [54, 0.16]');j=s.index('l.beginPath();',i);s=s[:i]+'(shelf(l, c), (l.fillStyle = "#34312B"), l.fill("evenodd"));\n        '+s[j:]
r('((l.lineWidth = 1.2), (l.strokeStyle = "rgba(170,190,214,.3)"), l.stroke());\n        let f = new Ys(o);','''((l.lineWidth = 1.2), (l.strokeStyle = "rgba(214,196,150,.4)"), l.stroke());
        let f = new Ys(o);
        {
          let q = new Image();
          ((q.src = "/assets/3d-lite/relief/korea.aadd4894.webp"),
            q.decode().then(() => {
              let X = (v) => ((v - t) / (e - t)) * r, Y = (v) => ((i - v) / (i - n)) * a;
              ((l.globalCompositeOperation = "hard-light"), l.drawImage(q, X(108), Y(54), X(150) - X(108), Y(24) - Y(54)), (l.globalCompositeOperation = "source-over"), (f.needsUpdate = !0), (this.dirty = !0));
            }).catch(() => {}));
        }''')
r('new Gn({ map: f, roughness: 0.82, metalness: 0.02,','new Gn({ map: f, roughness: 0.94, metalness: 0,')
# 영역 채색: 어두운 안쪽 띠 + 금빛 경계
r('(n.fillStyle = Ua[l][0]), n.fill());','(n.fillStyle = Ua[l][0]), (n.globalAlpha = l === "penin" ? 0.55 : 0.86), n.fill(), (n.globalAlpha = 1));')
r('(n.lineWidth = 9 * o),\n            (n.strokeStyle = "rgba(11,23,43,.28)"),','(n.lineWidth = 10 * o),\n            (n.strokeStyle = "rgba(10,12,16,.26)"),')
r('(n.lineWidth = 3 * o),\n            (n.strokeStyle = l === "penin" ? "rgba(196,226,226,.5)" : "rgba(255,248,228,.9)"),','(n.lineWidth = 2.6 * o),\n            (n.strokeStyle = l === "penin" ? "rgba(224,196,128,.55)" : "rgba(236,208,144,.92)"),')
r('this.rivers(n, "rgba(38,78,128,.62)", Ri.rivA, 1.7 * o),\n          this.rivers(n, "rgba(38,78,128,.4)", Ri.rivB, 1.3 * o),','this.rivers(n, "rgba(134,178,212,.8)", Ri.rivA, 1.7 * o),\n          this.rivers(n, "rgba(120,164,198,.34)", Ri.rivB, 1.1 * o),')
r('(n.lineWidth = 3 * o),\n          (n.strokeStyle = e.includes("penin") ? "rgba(196,226,226,.4)" : "rgba(255,248,228,.85)"),','(n.lineWidth = 2.4 * o),\n          (n.strokeStyle = "rgba(232,206,146,.7)"),')
r('          this.u.uR.value.set(e ? +t.lands.includes("penin") : this.rim || 0, (this.rim = +t.lands.includes("penin"))),\n','')
r('y: Math.max(0.03, c ? l.y : l.yf) + (c ? Cd : 0)','y: Math.max(0.03, l.y) + (c ? Cd : 0)')
r('p = Math.max(0.03, f ? u.y : u.yf) + (f ? Cd : 0)','p = Math.max(0.03, u.y) + (f ? Cd : 0)')
# 4) 표식
r('i = (this.sc = 0.4 + n * 0.018)','i = (this.sc = 0.5 + n * 0.0255)')
r('_ = new ye(h0(o.v[5]), this.mat);','_ = new ye(new Wt(), this.mat),\n            pin = { g: c, m: _, top: new C(o.x, p + i * 0.8, o.z), base: c.position, b: 1, k: 1, h: 0.8 };\n          model(kindOf(o.v)).then((q) => {\n            ((_.geometry = q.G), (_.material = q.M), (pin.k = q.s), (pin.h = q.top), _.scale.setScalar(Fa ? i * q.s : i * q.s * 0.2), (this.dirty = !0));\n          }).catch((e) => console.warn("모형을 불러오지 못했습니다", kindOf(o.v), e));')
r('(_.rotation.y = 0.25),','(_.rotation.y = 0.25), (_.frustumCulled = !1),')
r('return (this.mk.add(c), { g: c, m: _, top: new C(o.x, p + i * 0.95, o.z), base: c.position.clone(), b: 1 });','return (this.mk.add(c), (pin.base = c.position.clone()), pin);')
r('((n.m.material = i === t ? this.matS : this.mat), (n.b = i === t ? 1.25 : 1));','n.b = i === t ? 1.22 : 1;')
r('a.s = this.sc * i * a.b;','a.s = this.sc * i * a.b * a.k;')
r('((a.top.y = a.base.y + o * 0.95),','((a.top.y = a.base.y + (o / a.k) * a.h),')
r('(a.top.y = a.base.y + a.m.scale.x * 0.95)','(a.top.y = a.base.y + (a.m.scale.x / a.k) * a.h)')
r('Math.abs(l) > 0.002 &&','Math.abs(l) > 0.002 * a.k &&')
r('n.shadow.radius = 3','n.shadow.radius = 2.5')
r('y = Math.max(9, (g[1] - m[1]) * 0.5);','y = Math.max(9, Math.abs(s.project(i.set(_.base.x + (_.m.scale.x / _.k) * 0.46, _.base.y, _.base.z))[0] - g[0]));')
r('[_[0] - g * 0.8, _[1] + 4, _[0] + g * 0.8, m[1]]','[_[0] - g * 0.86, _[1] + 5, _[0] + g * 0.86, m[1] + g * 0.2]')
r('''      h(
        "pin" + (_ === s.sel''','''      let ok = h(
        "pin" + (_ === s.sel''')
r('''        _,
      );
    }
    let p = (_, m)''','''        _,
      );
      if (ok) {
        let B = box(), Q = [m[0], (m[1] + g[1]) / 2], gx = Math.max(B[0] - Q[0], 0, Q[0] - B[2]) - y, gy = Math.max(B[1] - g[1], 0, m[1] - B[3]);
        (gx > 14 || gy > 14) && mark(Q, 0, B);
      }
    }
    let p = (_, m)''')
r('M = d.ev[_];\n      let ok','M = d.ev[_];\n      if (out([(m[0] + g[0]) / 2, (m[1] + g[1]) / 2], 1)) continue;\n      let ok')
r('Math.min(1, Math.max(0.42, this.cam.position.distanceTo(this.o.target) / (this.D0 || 10)))','Math.min(1, Math.max(0.42, Math.pow(this.cam.position.distanceTo(this.o.target) / (this.D0 || 10), 0.42)))')
r('[0.5, 1, 0, -54],\n        ],','[0.5, 1, 0, -54],\n          [0, 0.5, y + 10, -52],\n          [1, 0.5, -y - 10, -52],\n          [0, 0.5, y + 10, 54],\n          [1, 0.5, -y - 10, 54],\n          [0, 0.5, y + 70, 0],\n          [1, 0.5, -y - 70, 0],\n          [0.5, 0, 0, g[1] - m[1] + 60],\n          ...[-86, -112, 86, 112].flatMap((q) => [[0.5, 0.5, 0, q], [0, 0.5, y, q], [1, 0.5, -y, q], [0, 0.5, y + 50, q], [1, 0.5, -y - 50, q]]),\n          ...[-40, 0, 40, -70, 70, 100, -100].flatMap((q) => [[0, 0.5, y + 100, q], [1, 0.5, -y - 100, q], [0, 0.5, y + 140, q], [1, 0.5, -y - 140, q]]),\n        ],')
# 5) 이름: 도읍 → 나라 → 주요 강 → 도시 → 나머지
a=s.index('let p = (_, m) => s.project(i.set(Pi(_), 0.2, Di(m)));');b=s.index('for (let [_, m, g, y] of d.labels)',a)
s=s[:a]+'''let p = (_, m) => s.project(i.set(Pi(_), 0.2, Di(m))),
      near = [[0, 0.5, 9, 0], [1, 0.5, -9, 0], [0.5, 1, 0, -8], [0.5, 0, 0, 8], [0, 1, 6, -5], [1, 1, -6, -5], [0, 0, 6, 5], [1, 0, -6, 5]],
      far = [[0, 0.5, 26, 0], [1, 0.5, -26, 0], [0.5, 0, 0, 24], [0.5, 1, 0, -24], [0, 0, 20, 14], [1, 0, -20, 14], [0, 1, 20, -14], [1, 1, -20, -14], [0, 0.5, 40, 0], [1, 0.5, -40, 0], [0, 0, 34, 20], [1, 0.5, -50, 4], [0, 0.5, 50, 0], [1, 0.5, -58, -8], [1, 0.5, -58, 14], [0, 0.5, 60, 10], [0.5, 0, 0, 38], [0.5, 1, 0, -40], [1, 0.5, -70, 0], [0, 0.5, 70, 0], [1, 0.5, -84, 4], [1, 0.5, -84, 22], [1, 0.5, -84, -20], [1, 0.5, -100, 0], [0, 0.5, 88, 0]],
      town = (q) => {
        let [n1, n2, x, y, c = 0] = q, P = p(x, y);
        if (!P[2] || out(P)) return;
        let D = [P[0] - 4, P[1] - 4, P[0] + 4, P[1] + 4];
        /* 도읍·주요 도시는 점을 늘 제자리에 찍고, 이름이 밀리면 선으로 잇는다. 나머지는 점과 이름이 함께 들어갈 때만 */
        if (!c && e.some((N) => a(D, N))) return;
        if (!h("city" + (c > 1 ? " cap" : ""), o3(trn(n1)) + (n2 ? "<s>" + o3(trn(n2)) + "</s>" : ""), P, c ? near.concat(far) : near)) return;
        let B = box(), gx = Math.max(B[0] - P[0], 0, P[0] - B[2]), gy = Math.max(B[1] - P[1], 0, P[1] - B[3]);
        Math.hypot(gx, gy) > 13 && mark(P, c, B);
        (mark(P, c), e.push(D));
      },
      river = (q) => {
        for (let k = 2; k < q.length; k += 2) if (h("riv", o3(trn(q[0] === "청천강" && tt.era === 6 ? "청천강(살수)" : q[0])), p(q[k], q[k + 1]), [[0.5, 0.5, 0, 0], [0.5, 0.5, 0, 14], [0.5, 0.5, 0, -14], ...(q[1] ? [[0.5, 0.5, 24, 0], [0.5, 0.5, -24, 0], [0.5, 0.5, 26, 12], [0.5, 0.5, -26, 12], [0.5, 0.5, 26, -12], [0.5, 0.5, -26, -12]] : [])])) break;
      },
      C0 = CT[tt.era] || [];
    ee("#labels").lang = ["ko", "en", "ja", "zh-Hant", "zh-Hans"][LG];
    C0.filter((_) => _[4] > 1).forEach(town);
    '''+s[b:]
r('let f = s.pins.map((_, m) => m).sort(','for (let _ of CT[tt.era] || []) if (_[4]) { let m = s.project(i.set(Pi(_[2]), 0.2, Di(_[3]))); u.some(({ t: q, b: g, w: y }) => Math.abs(m[0] - q[0]) < y && m[1] > q[1] && m[1] < g[1] + y * 0.2) || e.push([m[0] - 3, m[1] - 2, m[0] + 3, m[1] + 2]); }\n    let'+MARK+',\n      out = (P, c) => P[0] < t.left || P[0] > t.right || P[1] < t.top || P[1] > t.bottom || (!c && e.slice(0, 3).some((N) => N[2] > N[0] && N[2] - N[0] < 260 && P[0] > N[0] && P[0] < N[2] && P[1] > N[1] && P[1] < N[3]));\n    let f = s.pins.map((_, m) => m).sort(')
r('h("land " + y, o3(_), p(m, g), [','h("land " + y, o3(trn(_)), p(m, g), [')
r('for (let [_, m, g] of G7)','C0.filter((_) => _[4] === 1).forEach(town);\n    RV.filter((_) => _[1]).forEach(river);\n    C0.filter((_) => !_[4]).forEach(town);\n    for (let [_, m, g] of G7)')
r('h("land soft", _, p(m, g), [','h("land soft isl", o3(trn(_)), p(m, g), [')
r('for (let [_, m, g] of k7)\n      h("sea", _,','RV.filter((_) => !_[1]).forEach(river);\n    for (let [_, m, g] of k7)\n      h("sea", o3(trn(_)),')
r('표식이 겹치면 벌려 놓고 선으로 실제 위치를 이었습니다."','표식이 겹치면 벌려 놓고 선으로 실제 위치를 이었습니다. 작은 글씨는 지금 지명이며, 선사 시대의 도시 이름은 모두 지금 지명입니다."')
open(out,'w').write(s)
