# -*- coding: utf-8 -*-
"""v150 떨어지는 액 판정(점검.py가 부른다 — 장면 이름이 '낙하'로 시작, --only "낙하")
사용자 2026-12-02(화면을 보며): "리플러스 액차오를때 저기 가운데 점같이 물방울같은게 계속 위로올라가느게생기는데뭐지? 버그인가"
                              "정제기상부랑 컬럼하부배관 만나는지점에 액이 고정되어 저렇게 있는데 이것도 좀 이상해보이긴하네"
                              "액 많이떨어질때 좀 이상함 모양이 .. 어색함 너무 출렁거리기도하고"
                              "정재기로 물떨어지는거도 좀 물방울로 규칙적으로떨어지는것도 좀 이상하네" · "물줄기로떨어지지않나 실제로는? 리플럭스액" · "사실대로해주셈"
규칙(계산은 v149 그대로 — 모두 새 디자인 그림):
 N1 목관 끝 → 정제기, 기본 레시피 6 h(컬럼 아래 액 약 6 kg/h): 물길(= 분배 줄기 수 4 — 가정)마다 방울 잦기 (유량 ÷ 4) ÷ 방울 무게(Tate)가 15방울/s 이상이라 가는 줄기 네 가닥으로 떨어진다.
    맺힌 방울 · 떨어지는 방울은 없다. 줄기 자리 = 목관 끝 둘레(반지름 0.9 × 목관 반지름), 줄기 반지름 = 줄기 식(물길 하나 유량) × 화면 배율 ≤ 5 mm × 배율
 N2 유량이 적을 때(이상 상황 '환류 부족' — 컬럼 아래 액 약 2 kg/h, 잦기 12방울/s 아래): 방울로 떨어진다. 떠 있는 방울 수 = 초당 방울 수(유량 ÷ 방울 무게) × 낙하 시간 √(2h ÷ g)의 0.5 ~ 1.6배(다섯 번 읽은 평균),
    가장 빠른 방울 ≤ 1.1 × √(v0² + 2gh)이고 ≥ 0.4 × 그 값(중력으로 떨어진다 — 전: 액막 무늬 빠르기의 2.5배에서 멈추는 느린 그림), 방울 자리 = 목관 끝 둘레
 N3 유량이 아주 많을 때(스팀 100 % — 컬럼 아래 액 ≥ 43 kg/h): 관 끝 둘레의 막 레이놀즈수가 줄기 모드 기준(Hu · Jacobi 1996)을 넘어 줄기 수가 넷보다 많다
 N4 받는 탱크 줄기 굵기: 초류 탱크로 40 kg/h 넘게 들어올 때(수동 · 스팀 100 % · 환류와 유출 닫힘) 줄기 몸통 반지름 = 실제 관 안지름의 반(15A 17.5 mm → 8.75 mm) × 화면 배율 ± 2 %,
    흔들림 배율 < 1(= 4 mm × 배율 ÷ 반지름). 기본 6 h(초류 약 2 kg/h)에서는 전과 같은 줄기 식 반지름 · 흔들림 배율 1
 N5 떨어진 자리 물결: 세기 = min(0.5, 0.047 × √(유량 × 떨어지는 높이 ÷ 0.5)) ± 15 %(높이 약 11 mm × 세기 — 54 kg/h · 0.5 m에서 약 4 mm. 전: 8 kg/h부터 1.0)
 N6 환류 관이 차는 동안(U자 액봉 0.03 kg부터 14 s): 컬럼 쪽 다리(x = xRf ± 3 cm)에 그려진 방울 0개(프레임마다 방울 인스턴스 자리를 센다).
    새 디자인의 방울은 가벼움 점 계산의 액 점 버퍼를 그대로 그리므로 가벼움 그림도 같다
v151(2026-12-02, 사용자 "컬럼위 리플럭스 떨어지기시작하는부분도 양이많아지니. 뭔가 어색하네" · "환류가 60kg/h까지갓는데도 U자관 출구쪽은 가득안차네 원래 그런건가?"):
 N7 컬럼 위 분배 줄기(구멍 넷): 줄기 반지름 = min(줄기 식(환류 ÷ 4), 그린 내림관 반지름 5 mm) × 화면 배율. 환류가 많아도(스팀 100 %) 줄기 넷이 서로 닿지 않는다(지름 ≤ 구멍 간격의 0.8배)
 N8 U자 출구 가로 관의 넘침 층 깊이 = max(줄기 표시 바닥값, 임계 깊이). 임계 깊이는 원형 관 열린 수로의 Q² ÷ g = A³ ÷ T(여기서 따로 계산해 견준다 ± 3 %).
    가정: 가로 관 끝이 컬럼 안으로 열려 있다(분배관 구멍이 유량을 못 따라갈 만큼 작으면 가로 관이 가득 찬다 — 구멍 지름은 현장 확인 필요)
장면은 화면 조작(운전 패널 단추 · 밸브 줄 단추 · 이상 상황 창 · 스팀 게이지 · 빨리 감기)으로만 상태를 만들고 계산 상태는 읽기만 한다."""
from 점검_막힌끝 import BOOTZ, _jump, _jrel, _dl, _vb

NK = r"""(()=>{const D=window.__dt,F=D.DSF,P=D.PR,q=F.q,r=(v,n)=>v==null||!isFinite(v)?null:+(+v).toFixed(n==null?3:n),pr=D.dsfProbe(),nf=(pr.liq||{}).neckF||{};let n=0,vmx=0,rmn=1e9,rmx=0;
for(const d of (F.cdr||[])){if(d.y1===q.colBase)continue;n++;vmx=Math.max(vmx,d.v);const rr=Math.hypot(d.x-F.xc,d.z);rmn=Math.min(rmn,rr);rmx=Math.max(rmx,rr)}
const vs=(F.nk||[]).filter(s=>s.ms.visible),rs=vs.map(s=>Math.hypot(s.ms.position.x-F.xc,s.ms.position.z));
return JSON.stringify({t:r(P.t/3600,3),Lkg:r(P.Lkg,3),on:!!F.nkOn,jet:!!nf.jet,sites:nf.sites,fS:nf.fS,rate:nf.rate,Re:nf.Re,Re1:nf.Re1,Re2:nf.Re2,rD:nf.rD,rj:nf.rj,grow:nf.grow,h:nf.h,v0:nf.v0,pend:F.pdr?F.pdr.length:0,nDrop:n,vmax:r(vmx,3),
rim:r(0.9*F.rn,4),rmin:n?r(rmn,4):null,rmax:n?r(rmx,4):null,streams:vs.length,srmin:rs.length?r(Math.min.apply(null,rs),4):null,srmax:rs.length?r(Math.max.apply(null,rs),4):null,wb:vs.length?r(vs[0].mt.uniforms.uWb.value,3):null,kS:r(F.kS,3),u:F.u})})()"""
FS = r"""(()=>{const D=window.__dt,F=D.DSF,P=D.PR,r=(v,n)=>v==null||!isFinite(v)?null:+(+v).toFixed(n==null?3:n),pr=D.dsfProbe(),lq=pr.liq||{},st=D.VES.foreStream,us=st&&st.userData,V=D.DS.ves.fore,top=us&&us.top!=null?us.top:null,bot=V&&V.on?V.level:(us&&us.bot!=null?us.bot:null);
return JSON.stringify({t:r(P.t/3600,3),fore:lq.foreStream||null,kS:r(F.kS,3),h:top!=null&&bot!=null?r(top-bot,3):null,QFL:r((D.FLOWQ||{}).FL||0,2),Dp:(D.CUR||{}).DpipeP||null,u:F.u})})()"""
RDS = r"""(()=>{const D=window.__dt,F=D.DSF,P=D.PR,r=(v,n)=>v==null||!isFinite(v)?null:+(+v).toFixed(n==null?4:n),lq=(D.dsfProbe().liq)||{},s=lq.seal||{},g=s.geo||{};
return JSON.stringify({t:r(P.t/3600,3),R:r(P.Rkg,3),RD:lq.RD||null,kS:r(F.kS,3),u:F.u,seal:{ho:s.ho,hS:s.hS,yc:s.yc,Ri:g.Ri,Dr:g.Dr,rho:s.rho,ov:!!s.ovOn,full:!!s.full}})})()"""
def _ycrit(q, Dmm, rho):   # 원형 관 열린 수로의 임계 깊이 비 y ÷ D(Q² ÷ g = A³ ÷ T) — 시뮬레이터 값과 따로 계산해 견준다
    import math
    D = max(0.002, Dmm / 1000); Q = max(0.0, q) / 3600 / max(1.0, rho); tgt = Q * Q / 9.81
    if tgt <= 0: return 0.0
    def F(yr):
        th = 2 * math.acos(1 - 2 * yr); A = D * D / 8 * (th - math.sin(th)); T = D * math.sin(th / 2); return A ** 3 / max(1e-15, T)
    lo, hi = 1e-4, 0.999
    if F(hi) <= tgt: return 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if F(m) < tgt: lo = m
        else: hi = m
    return (lo + hi) / 2
SEAL = "(()=>{const s=(window.__dt.dsfProbe().liq||{}).seal;return !!(s&&s.m>=%s)||performance.now()>window.__zdl})()"
REC = ("(()=>{const D=window.__dt,F=D.DSF,q=F.q,s0=(D.dsfProbe().liq||{}).seal||{};window.__nleg={n:0,drop:0,rfx:0,m0:s0.m||0,m1:s0.m||0,ymax:null};const t0=performance.now();const step=()=>{const now=performance.now();if(now-t0>14000)return;"
       "const M=F.dropM,R=window.__nleg;let k=0;if(M&&M.visible){const n=M.count,A=M.instanceMatrix.array;for(let i=0;i<n;i++){const x=A[i*16+12],y=A[i*16+13];if(Math.abs(x-q.xRf)<0.03&&y>q.yU-0.02&&y<q.ySpl+0.1){k++;R.ymax=R.ymax==null?y:Math.max(R.ymax,y)}}}"
       "R.n++;if(k)R.drop++;if(D.PR.rfx&&D.PR.rfx.on)R.rfx++;const s=(D.dsfProbe().liq||{}).seal||{};R.m1=s.m||R.m1;requestAnimationFrame(step)};requestAnimationFrame(step);return 'rec'})()")
DUMP = "(()=>{const R=window.__nleg||{},r=(v)=>v==null?null:+(+v).toFixed(3);return JSON.stringify({n:R.n||0,drop:R.drop||0,rfx:R.rfx||0,m0:r(R.m0),m1:r(R.m1),ymax:r(R.ymax),t:r(window.__dt.PR.t/60)})})()"
FREE = ["eval", "(()=>{const b=document.querySelector('button[data-op=\"free\"]');if(b){b.click();return 'free click'}window.__dt.opSetMode('free');return 'free call'})()"]

def _neck(tag):
    a = list(BOOTZ) + [["eval", "window.__dt.opSetMode('recipe');1"], ["wait", 1500]] + _jump(6, 7000) + [tag("n_6h", NK), tag("n_f6", FS), tag("n_rd6", RDS)]
    a += [["eval", "String(window.__dt.ab('rlow'))"], ["wait", 30000]] + [x for i in range(5) for x in (tag(f"n_low{i}", NK), ["wait", 500])] + [["eval", "String(window.__dt.ab('rlow'))"], ["wait", 12000]]
    a += [["eval", "window.__dt.steamSet(100,true);1"], ["wait", 800]] + _jrel(0.4, 7000) + [tag("n_hi", NK), tag("n_rdhi", RDS)]
    return a
def _recv(tag):
    a = list(BOOTZ) + [FREE, ["wait", 1200], ["eval", "window.__dt.steamSet(100,true);1"], ["wait", 800], _vb("R", False), ["wait", 500], _vb("P", False), ["wait", 800]]
    a += _jump(0.8, 6000) + [tag("n_fore", FS), ["wait", 3000], tag("n_fore2", FS)]
    return a
def _leg(tag):
    a = list(BOOTZ) + [["eval", "window.__dt.opSetMode('recipe');1"], ["wait", 1500]] + _jump(0.5, 2500)
    a += [_dl(170), ["until", SEAL % "0.03", 180000], ["eval", REC], ["wait", 14600], tag("n_leg", DUMP)]
    return a
def scenarios(scen, tag):
    S = []
    for nm, acts in (("낙하 새디자인 목관 끝", _neck(tag)), ("낙하 새디자인 받는 탱크 줄기", _recv(tag)), ("낙하 새디자인 환류 관", _leg(tag))):
        s = scen(nm, acts, 1440, 900); s["look"] = "design"; S.append(s)
    return S

def judge(g, add):
    G = 9.81
    a = g("낙하 새디자인 목관 끝", "n_6h")
    if a:
        rim = a.get("rim") or 0; kS = a.get("kS") or 1; u = a.get("u") or 1
        ok = (a.get("on") and a.get("jet") and a.get("sites") == 4 and a.get("streams") == 4 and (a.get("fS") or 0) >= 15 and (a.get("grow") or 0) >= 0.99 and a.get("pend") == 0 and a.get("nDrop") == 0
              and rim > 0 and abs((a.get("srmin") or 0) - rim) <= 0.03 * rim and abs((a.get("srmax") or 0) - rim) <= 0.03 * rim and 0 < (a.get("rj") or 0) <= 5 * kS * 1.01 and (a.get("Re") or 99) < (a.get("Re1") or 0))
        add("N1", "새 디자인: 목관 끝 → 정제기(사용자 12-02 '물줄기로떨어지지않나 실제로는? 리플럭스액' · '사실대로해주셈') — 기본 레시피 6 h에는 물길 넷이 가는 줄기로 떨어진다(물길 하나의 방울 잦기 = (유량 ÷ 4) ÷ 방울 무게 ≥ 15방울/s). 둘레에 맺혀 있는 방울 · 느리게 떨어지는 방울은 없다",
            bool(ok), f"컬럼 아래 액 {a.get('Lkg')} kg/h · 물길 {a.get('sites')} · 잦기 {a.get('fS')}방울/s(모두 {a.get('rate')}방울/s) · 줄기 {a.get('streams')}가닥 · 자란 몫 {a.get('grow')} · 줄기 반지름 {a.get('rj')} mm(배율 {kS}) · 자리 {a.get('srmin')} ~ {a.get('srmax')} m(둘레 {rim}) · 맺힌 방울 {a.get('pend')} · 떨어지는 방울 {a.get('nDrop')} · 막 레이놀즈수 {a.get('Re')}(줄기 모드 기준 {a.get('Re1')} ~ {a.get('Re2')})",
            "줄기 = 물길 = 4 · 잦기 ≥ 15 · 다 자람 · 방울 0 · 자리 = 둘레 ± 3 % · 반지름 ≤ 5 mm × 배율 · 레이놀즈수 < 기준")
    L = [g("낙하 새디자인 목관 끝", f"n_low{i}") for i in range(5)]; L = [x for x in L if x]
    if L:
        b = L[-1]; h = b.get("h") or 0; v0 = b.get("v0") or 0; rate = sum((x.get("rate") or 0) for x in L) / len(L); nd = sum((x.get("nDrop") or 0) for x in L) / len(L)
        tf = (2 * h / G) ** 0.5 if h > 0 else 0; exp = rate * tf; vend = (v0 * v0 + 2 * G * h) ** 0.5; vmax = max((x.get("vmax") or 0) for x in L); rim = b.get("rim") or 0
        rmn = min((x.get("rmin") if x.get("rmin") is not None else 9) for x in L); rmx = max((x.get("rmax") or 0) for x in L)
        ok = (all((not x.get("jet")) and x.get("streams") == 0 and x.get("on") for x in L) and (b.get("fS") or 99) < 15 and b.get("pend") == b.get("sites") == 4 and exp > 0 and 0.5 * exp <= nd <= 1.6 * exp
              and vmax <= 1.1 * vend and vmax >= 0.4 * vend and rim > 0 and abs(rmn - rim) <= 0.03 * rim and abs(rmx - rim) <= 0.03 * rim)
        add("N2", "새 디자인: 목관 끝 → 정제기, 유량이 적을 때(이상 상황 '환류 부족') — 방울로 떨어진다. 초당 방울 수 = 유량 ÷ 방울 무게(Tate), 중력으로 떨어진다(전: 자리마다 0.12 × 유량(회/s) · 액막 무늬 빠르기의 2.5배에서 멈추는 느린 그림)",
            bool(ok), f"컬럼 아래 액 {b.get('Lkg')} kg/h · 물길 {b.get('sites')} · 잦기 {b.get('fS')}방울/s · 모두 {rate:.1f}방울/s × 낙하 {tf:.3f} s(높이 {h} m) = 떠 있을 방울 {exp:.1f}개 · 읽은 평균 {nd:.1f}개({[x.get('nDrop') for x in L]}) · 가장 빠른 방울 {vmax} m/s(자유 낙하 끝 {vend:.2f}) · 방울 반지름 {b.get('rD')} mm · 자리 {rmn} ~ {rmx} m(둘레 {rim}) · 맺힌 방울 {b.get('pend')}",
            "줄기 0 · 잦기 < 15 · 맺힌 방울 = 물길 = 4 · 떠 있는 방울 = 초당 수 × 낙하 시간의 0.5 ~ 1.6배 · 가장 빠른 방울 0.4 ~ 1.1 × 자유 낙하 끝 빠르기 · 자리 = 둘레 ± 3 %")
    c = g("낙하 새디자인 목관 끝", "n_hi")
    if c:
        ok = (c.get("Lkg") or 0) >= 43 and c.get("jet") and (c.get("sites") or 0) > 4 and c.get("streams") == c.get("sites") and (c.get("Re") or 0) >= (c.get("Re1") or 99) and c.get("nDrop") == 0
        add("N3", "새 디자인: 목관 끝 → 정제기, 유량이 아주 많을 때(스팀 100 %) — 관 끝 둘레의 막 레이놀즈수가 줄기 모드 기준(Hu · Jacobi 1996, 계수는 문헌 값)을 넘으면 줄기 수가 넷보다 많아진다(둘레 전체에서 줄기)",
            bool(ok), f"컬럼 아래 액 {c.get('Lkg')} kg/h · 막 레이놀즈수 {c.get('Re')}(기준 {c.get('Re1')} ~ {c.get('Re2')}) · 물길 {c.get('sites')} · 줄기 {c.get('streams')}가닥 · 줄기 반지름 {c.get('rj')} mm · 흔들림 배율 {c.get('wb')} · 떨어지는 방울 {c.get('nDrop')}",
            "컬럼 아래 액 ≥ 43 kg/h · 레이놀즈수 ≥ 기준 · 줄기 = 물길 > 4 · 방울 0")
    f1, f2, f6 = g("낙하 새디자인 받는 탱크 줄기", "n_fore"), g("낙하 새디자인 받는 탱크 줄기", "n_fore2"), g("낙하 새디자인 목관 끝", "n_f6")
    if f1 and f2:
        def one(x):
            s = x.get("fore") or {}; kS = x.get("kS") or 1; u = x.get("u") or 1; rb = (x.get("Dp") or 17.5) / 2 * kS
            return s, kS, rb
        s1, kS1, rb1 = one(f1); s2, kS2, rb2 = one(f2)
        okh = all(s.get("on") and (s.get("q") or 0) >= 40 and abs((s.get("r") or 0) - rb) <= 0.02 * rb and (s.get("wb") or 9) < 1 and abs((s.get("wb") or 0) - 4 * kS / max(1e-9, s.get("r") or 1)) <= 0.02 for s, kS, rb in ((s1, kS1, rb1), (s2, kS2, rb2)))
        s6 = (f6 or {}).get("fore") or {}; k6 = (f6 or {}).get("kS") or 1; q6 = s6.get("q") or 0; r6 = 2.585 * (q6 ** 0.5) * k6
        ok6 = bool(f6) and s6.get("on") and 0.3 <= q6 <= 9 and abs((s6.get("r") or 0) - max(1.1 * k6, r6)) <= 0.03 * max(1.1 * k6, r6) and abs((s6.get("wb") or 0) - min(1, 4 * k6 / max(1e-9, s6.get("r") or 1))) <= 0.02
        add("N4", "새 디자인: 받는 탱크 줄기 굵기(사용자 12-02 '액 많이떨어질때 좀 이상함 모양이 .. 어색함') — 유량이 많아도 줄기 몸통은 실제 관 안지름(15A 17.5 mm)을 넘지 않고, 굵은 줄기는 흔들림을 줄인다. 기본 운전(초류 약 2 kg/h)은 전과 같은 줄기 식",
            bool(okh and ok6), f"초류 {s1.get('q')} kg/h: 줄기 반지름 {s1.get('r')} mm(관 안지름의 반 × 배율 {rb1:.2f}) · 흔들림 배율 {s1.get('wb')} / 3 s 뒤 {s2.get('q')} kg/h · {s2.get('r')} mm · {s2.get('wb')} / 기본 6 h 초류 {q6} kg/h: {s6.get('r')} mm(줄기 식 {max(1.1 * k6, r6):.2f}) · 흔들림 배율 {s6.get('wb')}",
            "40 kg/h 넘을 때 반지름 = 관 안지름의 반 × 배율 ± 2 % · 흔들림 배율 = 4 mm × 배율 ÷ 반지름 < 1 / 기본 6 h 반지름 = 줄기 식 ± 3 % · 흔들림 배율 = min(1, 4 mm × 배율 ÷ 반지름)")
        def src(x):
            s = x.get("fore") or {}; h = x.get("h") or 0; q = s.get("q") or 0; return s.get("src"), min(0.5, 0.047 * ((max(0, q) * h / 0.5) ** 0.5))
        (a1, e1), (a2, e2) = src(f1), src(f2); a6, e6 = src(f6) if f6 else (None, 0)
        oks = a1 is not None and abs(a1 - e1) <= 0.15 * e1 + 0.005 and a2 is not None and abs(a2 - e2) <= 0.15 * e2 + 0.005 and a1 <= 0.5 and (a6 is None or a6 <= 0.2)
        add("N5", "새 디자인: 떨어진 자리 물결(사용자 12-02 '너무 출렁거리기도하고') — 세기 = min(0.5, 0.047 × √(유량 × 떨어지는 높이 ÷ 0.5 m)). 줄기 운동 에너지의 1할이 물결로 간다고 본 어림(표시 규칙)이고 물결 높이는 약 11 mm × 세기다(전: 8 kg/h부터 세기 1.0)",
            bool(oks), f"초류 {s1.get('q')} kg/h · 높이 {f1.get('h')} m: 세기 {a1}(식 {e1:.3f} → 물결 약 {11.4 * (a1 or 0):.1f} mm) / 3 s 뒤 {a2}(식 {e2:.3f}) / 기본 6 h: {a6}(식 {e6:.3f})", "식 ± 15 % · ≤ 0.5 · 기본 6 h ≤ 0.2")
    r6, rh = g("낙하 새디자인 목관 끝", "n_rd6"), g("낙하 새디자인 목관 끝", "n_rdhi")
    if r6 and rh:
        def rd(x):
            d = x.get("RD") or {}; kS = x.get("kS") or 1; q = max(0.0, x.get("R") or 0) / 4; f = max(1.1, 2.585 * (q ** 0.5)); return d, kS, min(f, 5.0 * (x.get("u") or 1)) * kS, f * kS
        d6, k6, e6, f6 = rd(r6); dh, kh, eh, fh = rd(rh)
        ok7 = (d6.get("on") and dh.get("on") and abs((d6.get("r") or 0) - e6) <= 0.03 * e6 + 0.02 and (rh.get("R") or 0) >= 40 and abs((dh.get("r") or 0) - eh) <= 0.03 * eh + 0.02
               and (dh.get("r") or 9e9) <= (dh.get("rB") or 0) * 1.01 and 2 * (dh.get("r") or 9e9) <= 0.8 * (dh.get("gap") or 0) and fh > eh * 1.3)
        add("N7", "새 디자인: 컬럼 위 분배 줄기 굵기(사용자 12-02 '컬럼위 리플럭스 떨어지기시작하는부분도 양이많아지니. 뭔가 어색하네') — 구멍에서 나온 줄기는 그린 내림관(반지름 5 mm)보다 굵지 않고, 환류가 많아도 줄기 넷이 서로 닿지 않는다",
            bool(ok7), f"기본 6 h 환류 {r6.get('R')} kg/h: 줄기 반지름 {d6.get('r')} mm(식 {e6:.2f}) / 스팀 100 % 환류 {rh.get('R')} kg/h: {dh.get('r')} mm(상한 {dh.get('rB')} · 상한이 없을 때의 줄기 식 {fh:.2f}) · 구멍 간격 {dh.get('gap')} mm · 배율 {kh}",
            "6 h 반지름 = 줄기 식 ± 3 % / 스팀 100 %(환류 ≥ 40 kg/h): 반지름 = 5 mm × 배율 ± 3 % · 지름 ≤ 구멍 간격의 0.8배 · 상한 없는 줄기 식의 2/3 아래")
        def lay(x):
            s = x.get("seal") or {}; Ri = s.get("Ri") or 0; yc = _ycrit(x.get("R") or 0, s.get("Dr") or 25, s.get("rho") or 1500); fl = (s.get("hS") or 0) * min(1.0, (x.get("R") or 0) / 0.3); exp = max(fl, 2 * Ri * yc)
            return s, Ri, yc, exp
        s6, Ri6, y6, x6 = lay(r6); sh, Rih, yh, xh = lay(rh)
        ok8 = (s6.get("ov") and sh.get("ov") and Ri6 > 0 and Rih > 0 and abs((s6.get("ho") or 0) - x6) <= 0.03 * x6 and abs((sh.get("ho") or 0) - xh) <= 0.03 * xh
               and abs((sh.get("yc") or 0) - yh) <= 0.01 and abs((s6.get("yc") or 0) - y6) <= 0.01 and 0.25 <= yh <= 0.6 and (sh.get("ho") or 0) < 2 * Rih)
        add("N8", "새 디자인: U자 출구 가로 관의 넘침 층 깊이(사용자 12-02 'U자관 출구쪽은 가득안차네 원래 그런건가?') — 층 깊이 = max(줄기 표시 바닥값, 임계 깊이). 임계 깊이 = 원형 관 열린 수로의 Q² ÷ g = A³ ÷ T(가정: 가로 관 끝이 컬럼 안으로 열려 있다)",
            bool(ok8), f"기본 6 h 환류 {r6.get('R')} kg/h: 층 {(s6.get('ho') or 0) / max(1e-9, 2 * Ri6):.3f} × 지름(임계 깊이 비 {y6:.3f} · 시뮬레이터 {s6.get('yc')}) / 스팀 100 % 환류 {rh.get('R')} kg/h: 층 {(sh.get('ho') or 0) / max(1e-9, 2 * Rih):.3f} × 지름(임계 깊이 비 {yh:.3f} · 시뮬레이터 {sh.get('yc')}) · 관 안지름 {sh.get('Dr')} mm · 밀도 {sh.get('rho')}",
            "층 깊이 = max(표시 바닥값, 지름 × 임계 깊이 비) ± 3 % · 임계 깊이 비가 따로 계산한 값과 ± 0.01 · 스팀 100 %에서 0.25 ~ 0.6(가득 차지 않는다)")
    d = g("낙하 새디자인 환류 관", "n_leg")
    if d:
        ok = (d.get("n") or 0) >= 150 and (d.get("m1") or 0) - (d.get("m0") or 0) >= 0.15 and d.get("drop") == 0
        add("N6", "새 디자인 · 가벼움: 환류 관이 차는 동안 컬럼 쪽 다리에 떠 보이는 방울이 없다(사용자 12-02 '가운데 점같이 물방울같은게 계속 위로올라가느게생기는데뭐지? 버그인가' — 빈 환류 관 응축 방울 표시를 뺌. 새 디자인의 방울은 가벼움 액 점 버퍼를 그대로 그린다)",
            bool(ok), f"U자 액봉 {d.get('m0')} → {d.get('m1')} kg으로 차는 14 s 동안 {d.get('n')}프레임 · 컬럼 쪽 다리에 방울이 그려진 프레임 {d.get('drop')}(가장 높은 자리 {d.get('ymax')}) · 빈 환류 관 계산이 켜져 있던 프레임 {d.get('rfx')} · 공정 {d.get('t')}분",
            "프레임 ≥ 150 · 액봉이 0.15 kg 넘게 참 · 방울이 그려진 프레임 0")
