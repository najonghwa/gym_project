# -*- coding: utf-8 -*-
"""v149 막힌 끝 · 액면 기포 판정(점검.py가 부른다 — 장면 이름이 '막힌 끝'으로 시작, --only "막힌 끝")
사용자 2026-12-01: "초류 105.4kg에서 인터락되는데 액은계속떨어지는걸로표현되네 현실적으로 표현해야한다니까? 모든상황에서"
                  "액면에 보글거리는게 안느껴짐 스팀100%햇음에도"
규칙(계산은 v148 그대로): 받는 탱크는 닫힌 진공 용기라 가득 차면 더 받지 못한다. 그 탱크로 가는 관은 흐름 표시가 멈추고 관 속에 액이 가득 고여 있으며(끝 고임),
 받는 탱크로 떨어지는 줄기는 꺼진다. 못 들어간 액은 초류 → 2차 응축기 동체(다 차면 진공 라인 → 펌프 쪽), 본류 → 유출이 멈춰 환류로 간다.
 Z1 초류 탱크가 가득 찬 뒤(수동 · 스팀 100 % · 환류와 유출 닫힘 — 사용자 화면과 같은 조작): 2차 응축액 관(L2) · 탱크 입구 관(FL)의 흐름 표시 꺼짐 · 관 전체가 고인 액 · 떨어지는 줄기 꺼짐
    (가벼움 = 관 채움 FILL · 줄기, 새 디자인 = 관 속 액 재질의 흐르는 구간 · 고인 구간 · 줄기)
 Z2 같은 때 계산: 초류 탱크 무게 그대로(± 0.02 kg) · 2차 응축기 고임이 늘어난다(들어오는 유량 × 시간의 0.5 ~ 1.5배)
 Z3 같은 때 도면: L2 · FL 흐름 점 꺼짐 · 멈춘 액 색 선 보임
 Z4 가득 찬 뒤 유출 · 초류 밸브를 열어도(초류만 받는 상태): 유출 0 kg/h · 유출 관(P) · 초류 관(F)은 흐름 표시 없이 고인 액 · 줄기 꺼짐
 Z5 2차 응축기까지 다 차면(시험을 짧게 하려고 2차 응축기 부피 입력 5 L): 진공 라인이 액 모양 · 펌프 쪽 액 유량 > 0.5 kg/h · L2 · FL은 그대로 고인 액
 Z6 본류 탱크가 가득 찬 뒤(레시피 · 본류 탱크 용량 입력 10 L · LT HH가 닫은 본류 밸브를 운전원이 다시 엶): 유출 0 kg/h · 본류 관(M) · 유출 관(P) 흐름 표시 꺼짐 · 고인 액 · 줄기 꺼짐
 Z7 가득 차기 전(같은 장면의 앞 시각): L2 · FL은 흐르고 줄기가 떨어진다(가득 찼을 때만 멈추는지 — 늘 꺼 두는 고침이 아닌지)
 Z8 액면 기포(새 디자인, 보기용 기포 켬): 기본 레시피 6 h(증발 5 ~ 12 kg/h) 기포 40 ~ 110개 · 덮는 몫 ≤ 0.15, 스팀 100 %(증발 ≥ 50 kg/h) 기포 ≥ 130개 · 덮는 몫 ≥ 0.30 · 출렁임 ≥ 0.9
 Z9 보기용 기포를 끄면 액면 기포 ≤ 45개 · 출렁임 ≤ 0.4(v148까지의 규칙 그대로)
 Z10 가벼움: 기포 점 크기 = 3 + 2.5 × 세기(스팀 100 %에서 ≥ 5 px, 기본 6 h에서 ≤ 3.6 px)
 Z12 상태 줄 글: 가득 찬 탱크가 받는 쪽이면 '회수 중'이 아니라 '탱크 가득 참 · 유출 멈춤'(초류 = Z4의 상태, 본류 = Z6의 상태)
 Z11 받는 탱크 줄기 = 탱크 무게 증가(여러 상태): 초류 6 h · 본류 22 h에서 밸브(초류 · 유출 · 환류 · 본류 · 스팀 · 1차 냉매)를 닫고 열고, 이상 상황 넷(1차 N-Brine 온도 상승 · 진공 펌프 정지 · 스팀 개도 과다 · 냉매 유량 부족)을 켜고 끈 뒤
     상태마다 2.5 s 사이 두 번 읽는다. 줄기(또는 방울)가 떨어지는 표시면 그 탱크 무게가 늘고(> 0.06 kg/h), 표시가 없으면 무게가 늘지 않는다(< 0.5 kg/h). 어긋난 상태 0개
장면은 화면 조작(운전 패널 단추 · 밸브 줄 단추 · 입력칸 · 스팀 게이지 · 빨리 감기)으로만 상태를 만들고 계산 상태는 읽기만 한다."""
import json

def _set(i, v): return ["eval", "(()=>{const e=document.getElementById(%s);if(!e)return 'no';e.value=%s;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return e.value})()" % (json.dumps(i), json.dumps(str(v)))]
def _jump(h, settle=3000):
    return [["eval", f"window.__dt.startJump('at',{h});1"], ["until", f"(()=>{{const D=window.__dt,P=D.PR;return !!(P&&!D.TURBO&&(P.t>={h}*3600-120||P.stopped))}})()", 1500000], ["wait", settle]]
def _jrel(dh, settle=3000):
    return [["eval", "window.__zjt=window.__dt.PR.t/3600+" + str(dh) + ";window.__dt.startJump('at',window.__zjt);1"], ["until", "(()=>{const D=window.__dt,P=D.PR;return !!(P&&!D.TURBO&&(P.t>=window.__zjt*3600-120||P.stopped))})()", 900000], ["wait", settle]]
def _dl(sec): return ["eval", "window.__zdl=performance.now()+" + str(int(sec * 1000)) + ";1"]
def _vb(k, want):   # 밸브 줄 단추를 눌러 원하는 상태로(이미 그 상태면 그대로)
    return ["eval", "(()=>{const D=window.__dt;if(!!D.VLV[%s]===%s)return 'same';const b=document.querySelector('#valves button[data-v=\"%s\"]');if(!b)return 'no button';b.click();return 'click'})()" % (json.dumps(k), "true" if want else "false", k)]
BOOTZ = [["wait", 2000], ["until", "!!window.__dt&&!!window.__dt.M&&!!window.__dt.PR", 120000], ["wait", 4000]]
# 읽기: 계산 + 가벼움 관 채움 + 새 디자인 관 속 액 + 도면
SMP = r"""(()=>{const D=window.__dt,P=D.PR,r=(v,n)=>v==null||!isFinite(v)?null:+(+v).toFixed(n==null?3:n);
const mk=(k)=>{const v=P.ves[k],m=v.A+v.B,rho=m>0?1/((v.A/m)/P.pA.rho+(v.B/m)/P.pB.rho):0,capL=k==='fore'?(D.CUR.capF>0?D.CUR.capF:400*P.V0):(D.CUR.capM>0?D.CUR.capM:1000*P.V0);return {m:r(m,3),cap:r(capL/1000*rho,3)}};
const F=D.FILL||{},fk=(k)=>{const f=F[k];return f?{w:!!f.want,h:r(f.head/f.Ltot,3),tl:r(f.tail/f.Ltot,3),e:f.eb?[r(f.eb[0]/f.Ltot,3),r(f.eb[1]/f.Ltot,3)]:null}:null};
const VES=D.VES||{},st=(k)=>{const s=VES[k+'Stream'],u=s&&s.userData;return s?{vis:!!s.visible,on:!!(u&&u.on),a:r(u?u.a:0,3),b:r(u?u.b:0,3)}:null};
const ds=!!(D.DS&&D.DS.on),pr=ds&&D.dsfProbe?D.dsfProbe():{},lq=pr.liq||{},dk=(k)=>{const x=lq[k];return x?{w:!!x.want,a:x.a,b:x.b,q:x.q}:null};
const Q=D.PID2,p2={};if(Q&&Q.flows&&Q.root&&!Q.root.hidden){for(const k of ['L2','FL','F','P','M','S','T2']){const fl=Q.flows.filter(f=>f.k===k),H=Q.hold&&Q.hold[k];p2[k]={on:fl.some(f=>!!f.on),hold:!!(H&&H.parts.some(p=>p.el.getAttribute('display')!=='none')),kind:fl.length?fl[0].kind:null}}}
const o={t:r(P.t/3600,4),look:ds?'design':'lite',style:D.STYLE,V:Object.keys(D.VLV).filter(k=>D.VLV[k]).join(','),fore:mk('fore'),main:mk('main'),fullF:P.full?P.full.fore:null,fullM:P.full?P.full.main:null,lahF:P.lah?P.lah.fore:null,lahM:P.lah?P.lah.main:null,
 vdot:r(P.vdot,2),D:r(P.Dkg,3),R:r(P.Rkg,3),ov:r(P.ovKg||0,2),m2H:r(P.m2H||0,3),c2Wet:r(P.c2Wet||0,4),pump:r(P.pumpLiqKg||0,2),mC1:r(P.mC1||0,3),
 q2:r(Math.max((P.vdot||0)*(P.fr?P.fr.n2||0:0),P.ovKg||0),2),QFL:r((D.FLOWQ||{}).FL||0,2),on:(()=>{const n=(D.ISOFLOW||{}).on||{},x={};for(const k of ['L2','FL','F','P','M','S','T2','C','R'])x[k]=!!n[k];return x})(),
 fill:{L2:fk('L2'),FL:fk('FL'),F:fk('F'),P:fk('P'),M:fk('M'),S:fk('S')},stF:st('fore'),stM:st('main'),
 ds:ds?{L2:dk('L2'),FL:dk('FL'),F:dk('F'),P:dk('P'),M:dk('M'),S:dk('S'),stF:lq.foreStream||null,stM:lq.mainStream||null,c2:(pr.s4||{}).c2||null,boil:pr.boil||null}:null,p2,
 ph:((document.getElementById('phase')||{}).textContent||'').replace(/\s+/g,' ').slice(0,90),
 bubPx:(()=>{try{return r(D.FXP?(window.__bubSize?window.__bubSize():null):null,2)}catch(e){return null}})(),disp:!!(document.getElementById('tBubDisp')||{}).checked};
return JSON.stringify(o)})()"""
V_2D = ["eval", "(()=>{const e=document.getElementById('style3d');e.value='iso';e.dispatchEvent(new Event('change',{bubbles:true}));return e.value})()"]
V_3D = ["eval", "(()=>{const e=document.getElementById('style3d');e.value='hmi';e.dispatchEvent(new Event('change',{bubbles:true}));return e.value})()"]
NEAR = "(()=>{const D=window.__dt,P=D.PR;if(D.TURBO)return false;const k='%s',v=P.ves[k],m=v.A+v.B,rho=m>0?1/((v.A/m)/P.pA.rho+(v.B/m)/P.pB.rho):1500,capL=k==='fore'?(D.CUR.capF>0?D.CUR.capF:400*P.V0):(D.CUR.capM>0?D.CUR.capM:1000*P.V0),left=%s*capL/1000*rho-m;if(left<=0||P.stopped||performance.now()>window.__zdl)return true;const q=Math.max(%s,((D.FLOWQ||{}).FL||0)+(P.Dkg||0));D.startJump('at',P.t/3600+Math.min(1,Math.max(0.01,0.6*left/q)));return false})()"
FULL = "(()=>{const D=window.__dt,P=D.PR;if(D.TURBO)return false;if((P.full&&P.full.%s!=null)||P.stopped||performance.now()>window.__zdl)return true;D.startJump('at',P.t/3600+0.004);return false})()"

def _fore(tag, look):
    """사용자 화면과 같은 조작: 수동 · 스팀 100 % · 환류와 유출 닫힘 → 응축액이 1차 응축기 옆 노즐로 넘어 2차 응축기 → L2 → 초류 탱크"""
    a = list(BOOTZ) + [["eval", "(()=>{const b=document.querySelector('button[data-op=\"free\"]');if(b){b.click();return 'free click'}window.__dt.opSetMode('free');return 'free call'})()"], ["wait", 1200],
                       _set("V2c", 5), ["wait", 800], ["eval", "window.__dt.steamSet(100,true);1"], ["wait", 800], _vb("R", False), ["wait", 500], _vb("P", False), ["wait", 800]]
    a += _jump(0.6, 3000) + [_dl(900), ["until", NEAR % ("fore", "0.93", "5"), 960000], ["wait", 5000], tag("z_before", SMP)]   # 가득 차기 전(93 % 부근): 흐르고 떨어진다
    a += [_dl(600), ["until", FULL % "fore", 620000], ["wait", 6000], tag("z_full", SMP), ["wait", 4000], tag("z_full2", SMP)]
    a += [V_2D, ["wait", 3500], tag("z_full_2d", SMP), V_3D, ["wait", 2500]]
    a += [_vb("P", True), ["wait", 600], _vb("F", True), ["wait", 1500], _vb("F", True), ["wait", 7000], tag("z_reopen", SMP), _vb("F", False), ["wait", 600], _vb("P", False), ["wait", 1500]]   # 유출 · 초류 밸브를 열어도 가득 찬 탱크로는 못 들어간다. 초류 밸브는 처음 열면 LT HH Interlock(97 % 넘음)이 곧바로 닫으므로 운전원처럼 한 번 더 연다
    a += [_dl(600), ["until", "(()=>{const D=window.__dt,P=D.PR;if(D.TURBO)return false;if(((P.pumpLiqKg||0)>1&&(P.c2Wet||0)>=0.999)||P.stopped||performance.now()>window.__zdl)return true;D.startJump('at',P.t/3600+0.05);return false})()", 620000], ["wait", 6000], tag("z_pump", SMP)]
    return a
def _main(tag):
    """레시피 · 초류 컷 2 kg · 본류 탱크 용량 10 L: LT HH(97 %)가 본류 밸브를 닫으면 운전원이 다시 열어 가득 채운다"""
    a = list(BOOTZ) + [["eval", "window.__dt.opSetMode('recipe');1"], ["wait", 1500], _set("rcpForeKg", 2), ["wait", 600], _set("capM", 10), ["wait", 1200]]
    a += _jump(1.5, 3000) + [_dl(1200), ["until", "(()=>{const D=window.__dt,P=D.PR;if(D.TURBO)return false;if(P.lah.main!=null||(P.full&&P.full.main!=null)||P.stopped||performance.now()>window.__zdl)return true;const v=P.ves.main,m=v.A+v.B;D.startJump('at',P.t/3600+(m>10?0.03:0.25));return false})()", 1260000], ["wait", 3000], tag("z_mlah", SMP)]
    a += [_vb("M", True), ["wait", 1500], _dl(600), ["until", FULL % "main", 620000], ["wait", 7000], tag("z_mfull", SMP), ["wait", 4000], tag("z_mfull2", SMP), V_2D, ["wait", 3500], tag("z_mfull_2d", SMP), V_3D, ["wait", 1500]]
    return a
def _boil(tag):
    a = list(BOOTZ) + [["eval", "window.__dt.opSetMode('recipe');1"], ["wait", 1500]] + _jump(6, 6000) + [tag("z_b6", SMP)]
    a += [["eval", "window.__dt.steamSet(100,true);1"], ["wait", 800]] + _jrel(0.4, 7000) + [tag("z_b100", SMP)]
    a += [["eval", "(()=>{const e=document.getElementById('tBubDisp');if(e.checked)e.click();return e.checked})()"], ["wait", 5000], tag("z_boff", SMP),
          ["eval", "(()=>{const e=document.getElementById('tBubDisp');if(!e.checked)e.click();return e.checked})()"], ["wait", 1000]]
    return a
MSTATES = [("base", [], 1500), ("Fc", [("F", False)], 9000), ("Fo", [("F", True)], 9000), ("Pc", [("P", False)], 9000), ("Po", [("P", True)], 9000), ("Rc", [("R", False)], 9000), ("Ro", [("R", True)], 9000),
           ("Jc", [("J", False)], 15000), ("Jo", [("J", True)], 15000), ("C1c", [("C1", False)], 15000), ("C1o", [("C1", True)], 15000)]
MAB = ["c1hot", "pstop", "steam", "cwlow"]
def _match(tag):
    """여러 상태에서 줄기 표시와 탱크 무게 증가를 견준다(레시피 초류 6 h · 본류 22 h)"""
    a = list(BOOTZ) + [["eval", "window.__dt.opSetMode('recipe');1"], ["wait", 1500]] + _jump(6, 7000)
    for nm, ops, w in MSTATES:
        a += [_vb(k, v) for k, v in ops] + [["wait", w], tag(f"z_f_{nm}a", SMP), ["wait", 2500], tag(f"z_f_{nm}b", SMP)]
    for k in MAB:
        a += [["eval", f"String(window.__dt.ab('{k}'))"], ["wait", 15000], tag(f"z_f_ab_{k}a", SMP), ["wait", 2500], tag(f"z_f_ab_{k}b", SMP), ["eval", f"String(window.__dt.ab('{k}'))"], ["wait", 12000]]
    a += _jump(22, 8000)
    for nm, ops, w in (("base", [], 1500), ("Mc", [("M", False)], 9000), ("Mo", [("M", True)], 9000), ("Pc", [("P", False)], 9000), ("Po", [("P", True)], 9000)):
        a += [_vb(k, v) for k, v in ops] + [["wait", w], tag(f"z_m_{nm}a", SMP), ["wait", 2500], tag(f"z_m_{nm}b", SMP)]
    return a
MKEYS = [f"z_f_{n}" for n, _, _ in MSTATES] + [f"z_f_ab_{k}" for k in MAB] + [f"z_m_{n}" for n in ("base", "Mc", "Mo", "Pc", "Po")]
def scenarios(scen, tag):
    S = []
    s = scen("막힌 끝 초류 탱크 가득 참", _fore(tag, "lite"), 1440, 900); s["look"] = "lite"; S.append(s)
    s = scen("막힌 끝 새디자인 초류 탱크 가득 참", _fore(tag, "design"), 1440, 900); s["look"] = "design"; S.append(s)
    s = scen("막힌 끝 본류 탱크 가득 참", _main(tag), 1440, 900); s["look"] = "lite"; S.append(s)
    s = scen("막힌 끝 새디자인 본류 탱크 가득 참", _main(tag), 1440, 900); s["look"] = "design"; S.append(s)
    s = scen("막힌 끝 새디자인 액면 기포", _boil(tag), 1440, 900); s["look"] = "design"; S.append(s)
    s = scen("막힌 끝 액면 기포 가벼움", _boil(tag), 1440, 900); s["look"] = "lite"; S.append(s)
    s = scen("막힌 끝 줄기와 무게", _match(tag), 1440, 900); s["look"] = "lite"; S.append(s)
    s = scen("막힌 끝 새디자인 줄기와 무게", _match(tag), 1440, 900); s["look"] = "design"; S.append(s)
    return S

def _still(x, lite):   # 관 하나: 흐름 표시 꺼짐 · 관 전체가 고인 액
    if x is None: return False
    if lite: return (not x["w"]) and x.get("e") is not None and x["e"][0] <= 0.001 and x["e"][1] >= 0.999
    b = x.get("b") or [0, 0]; return (not x["w"]) and b[0] <= 0.005 and b[1] >= 0.995
def _flow(x, lite):    # 관 하나: 흐름 표시 켜짐
    if x is None: return False
    if lite: return bool(x["w"]) and x["h"] >= 0.98
    a = x.get("a") or [0, 0]; return bool(x["w"]) and a[1] - a[0] >= 0.9 and (x.get("q") or 0) > 0.3
def _stoff(o, key, lite):
    if lite: s = o.get("st" + key); return s is not None and not s["vis"] and not s["on"]
    s = (o.get("ds") or {}).get("st" + key); return s is not None and not s["on"]
def _ston(o, key, lite):
    if lite: s = o.get("st" + key); return s is not None and (s["on"] or s["vis"])
    s = (o.get("ds") or {}).get("st" + key); return s is not None and bool(s["on"])

def judge(g, add):
    for sn, lite, nm in (("막힌 끝 초류 탱크 가득 참", True, "가벼움"), ("막힌 끝 새디자인 초류 탱크 가득 참", False, "새 디자인")):
        zb, zf, zf2, z2d, zr, zp = (g(sn, k) for k in ("z_before", "z_full", "z_full2", "z_full_2d", "z_reopen", "z_pump"))
        if zf is None: continue   # 그 장면을 돌리지 않은 묶음에서는 조용히 넘어간다
        pp = (lambda o, k: (o["fill"] if lite else (o.get("ds") or {})).get(k))
        okL = zf.get("look") == ("lite" if lite else "design")
        full = zf["fullF"] is not None and zf["fore"]["m"] >= zf["fore"]["cap"] * 0.9998
        a1 = full and okL and _still(pp(zf, "L2"), lite) and _still(pp(zf, "FL"), lite) and _stoff(zf, "F", lite) and not zf["on"]["L2"] and not zf["on"]["FL"] and (zf.get("QFL") or 0) < 0.01
        add("Z1", f"막힌 끝({nm}): 초류 탱크가 가득 찬 뒤 2차 응축액 관 · 탱크 입구 관은 흐름 표시 없이 고인 액, 떨어지는 줄기 꺼짐",
            bool(a1), f"초류 {zf['fore']['m']} ÷ {zf['fore']['cap']} kg · 들어오려는 유량 {zf['q2']} kg/h · L2 {json.dumps(pp(zf, 'L2'))} · FL {json.dumps(pp(zf, 'FL'))} · 줄기 {json.dumps(zf.get('stF') if lite else (zf.get('ds') or {}).get('stF'))} · 표현 {zf.get('look')}",
            "흐름 표시 꺼짐 · 고인 구간 = 관 전체 · 줄기 꺼짐 · 탱크로 들어가는 유량 표시 0")
        if zf2 is not None:
            dt = (zf2["t"] - zf["t"]) * 3600; dm = zf2["fore"]["m"] - zf["fore"]["m"]; d2 = zf2["m2H"] - zf["m2H"]; exp = (zf["q2"] + zf2["q2"]) / 2 * dt / 3600
            c2full = zf2["c2Wet"] >= 0.999
            add("Z2", f"막힌 끝({nm}) 계산: 가득 찬 뒤 초류 탱크 무게 그대로 · 2차 응축기 고임이 들어오는 유량만큼 늘어난다",
                abs(dm) <= 0.02 and (c2full or (exp > 0 and 0.5 <= d2 / exp <= 1.5)), f"{dt:.0f} s 동안 초류 {dm:+.3f} kg · 2차 응축기 고임 {d2:+.3f} kg(들어오는 유량 × 시간 {exp:.3f} kg) · 잠김 {zf2['c2Wet']}", "초류 ± 0.02 kg · 고임 증가 = 유량 × 시간의 0.5 ~ 1.5배(2차 응축기가 이미 다 찼으면 넘어감)")
        if z2d is not None and lite:
            p2 = z2d.get("p2") or {}
            add("Z3", "막힌 끝(도면): 초류 탱크가 가득 찬 뒤 L2 · FL 흐름 점 꺼짐 · 멈춘 액 색 선 보임",
                bool(p2) and all((not p2[k]["on"]) and p2[k]["hold"] for k in ("L2", "FL")), json.dumps({k: p2.get(k) for k in ("L2", "FL")}, ensure_ascii=False) + f" · 표현 {z2d.get('style')}", "흐름 점 꺼짐 · 멈춘 액 선 보임")
        if zr is not None:
            vv = zr["V"].split(","); opened = "P" in vv and "F" in vv
            a4 = opened and abs(zr["D"] or 0) < 0.01 and _still(pp(zr, "P"), lite) and _still(pp(zr, "F"), lite) and _stoff(zr, "F", lite) and abs(zr["fore"]["m"] - zf["fore"]["m"]) <= 0.02
            add("Z4", f"막힌 끝({nm}): 가득 찬 뒤 유출 · 초류 밸브를 열어도 유출 0 · 유출 관 · 초류 관은 고인 액 · 줄기 꺼짐",
                bool(a4), f"열린 밸브 {zr['V']} · 유출 {zr['D']} kg/h · P {json.dumps(pp(zr, 'P'))} · F {json.dumps(pp(zr, 'F'))} · 초류 {zr['fore']['m']} kg", "유출 0 kg/h · 흐름 표시 꺼짐 · 고인 구간 = 관 전체 · 초류 무게 그대로")
        if zp is not None:
            sS = pp(zp, "S"); liqS = bool(zp["on"]["S"]) and (zp["pump"] or 0) > 0.5 and (sS is not None and bool(sS["w"]))
            add("Z5", f"막힌 끝({nm}): 2차 응축기까지 다 차면 진공 라인으로 액이 넘어가고(펌프 쪽), L2 · FL은 그대로 고인 액",
                bool(liqS and zp["c2Wet"] >= 0.999 and _still(pp(zp, "L2"), lite) and _still(pp(zp, "FL"), lite) and _stoff(zp, "F", lite)), f"잠김 {zp['c2Wet']} · 펌프 쪽 액 {zp['pump']} kg/h · S {json.dumps(sS)} · L2 {json.dumps(pp(zp, 'L2'))}", "잠김 1 · 펌프 쪽 액 > 0.5 kg/h · 진공 라인 흐름 표시 · L2 · FL 고인 액")
        if zb is not None:
            notfull = zb["fullF"] is None and zb["fore"]["m"] < zb["fore"]["cap"] * 0.999
            add("Z7", f"막힌 끝({nm}): 가득 차기 전에는 2차 응축액 관 · 탱크 입구 관이 흐르고 줄기가 떨어진다",
                bool(notfull and _flow(pp(zb, "L2"), lite) and _flow(pp(zb, "FL"), lite) and (_ston(zb, "F", lite) or zb["fore"]["m"] > 0.9 * zb["fore"]["cap"]) and (zb.get("QFL") or 0) > 1), f"초류 {zb['fore']['m']} ÷ {zb['fore']['cap']} kg · 유량 표시 {zb.get('QFL')} kg/h · L2 {json.dumps(pp(zb, 'L2'))} · FL {json.dumps(pp(zb, 'FL'))} · 줄기 {json.dumps(zb.get('stF') if lite else (zb.get('ds') or {}).get('stF'))}", "흐름 표시 켜짐 · 탱크로 들어가는 유량 표시 > 1 kg/h")
    for sn, lite, nm in (("막힌 끝 본류 탱크 가득 참", True, "가벼움"), ("막힌 끝 새디자인 본류 탱크 가득 참", False, "새 디자인")):
        zl, zf, zf2, z2d = (g(sn, k) for k in ("z_mlah", "z_mfull", "z_mfull2", "z_mfull_2d"))
        if zf is None: continue
        pp = (lambda o, k: (o["fill"] if lite else (o.get("ds") or {})).get(k))
        full = zf["fullM"] is not None and zf["main"]["m"] >= zf["main"]["cap"] * 0.9998; vv = zf["V"].split(",")
        a6 = full and "M" in vv and "P" in vv and abs(zf["D"] or 0) < 0.01 and _still(pp(zf, "M"), lite) and _still(pp(zf, "P"), lite) and _stoff(zf, "M", lite) and (zf2 is None or abs(zf2["main"]["m"] - zf["main"]["m"]) <= 0.02)
        add("Z6", f"막힌 끝({nm}): 본류 탱크가 가득 찬 뒤 유출 0 · 본류 관 · 유출 관은 흐름 표시 없이 고인 액 · 줄기 꺼짐",
            bool(a6), f"본류 {zf['main']['m']} ÷ {zf['main']['cap']} kg · 열린 밸브 {zf['V']} · 유출 {zf['D']} · 환류 {zf['R']} kg/h · M {json.dumps(pp(zf, 'M'))} · P {json.dumps(pp(zf, 'P'))} · 줄기 {json.dumps(zf.get('stM') if lite else (zf.get('ds') or {}).get('stM'))}",
            "유출 0 kg/h · 흐름 표시 꺼짐 · 고인 구간 = 관 전체 · 줄기 꺼짐 · 본류 무게 그대로")
        if z2d is not None and lite:
            p2 = z2d.get("p2") or {}
            add("Z6b", "막힌 끝(도면): 본류 탱크가 가득 찬 뒤 M · P 흐름 점 꺼짐 · 멈춘 액 색 선 보임",
                bool(p2) and all((not p2[k]["on"]) and p2[k]["hold"] for k in ("M", "P")), json.dumps({k: p2.get(k) for k in ("M", "P")}, ensure_ascii=False), "흐름 점 꺼짐 · 멈춘 액 선 보임")
    for nm, sn, tg, key in (("초류", "막힌 끝 새디자인 초류 탱크 가득 참", "z_reopen", "초류 탱크 가득 참"), ("본류", "막힌 끝 새디자인 본류 탱크 가득 참", "z_mfull", "본류 탱크 가득 참")):
        o = g(sn, tg)
        if o is None: continue
        ph = o.get("ph") or ""
        add("Z12", f"상태 줄 글({nm}): 가득 찬 탱크가 받는 쪽이면 '회수 중' 대신 '탱크 가득 참 · 유출 멈춤'", (key in ph) and ("유출 멈춤" in ph) and ("회수 중" not in ph), ph[:80], f"'{key} · 유출 멈춤' 있음 · '회수 중' 없음")
    b6, b100, boff = (g("막힌 끝 새디자인 액면 기포", k) for k in ("z_b6", "z_b100", "z_boff"))
    if b6 is not None and b100 is not None:
        x6, x1 = (b6.get("ds") or {}).get("boil") or {}, (b100.get("ds") or {}).get("boil") or {}
        ok6 = 5 <= (b6["vdot"] or 0) <= 12 and 40 <= x6.get("n", 0) <= 110 and x6.get("cov", 1) <= 0.15
        ok1 = (b100["vdot"] or 0) >= 50 and x1.get("n", 0) >= 130 and x1.get("cov", 0) >= 0.30 and x1.get("uBoil", 0) >= 0.9
        add("Z8", "액면 기포(새 디자인 · 보기용 켬): 기본 6 h는 잔잔하게, 스팀 100 %는 액면의 3할 넘게 덮는다(수 · 크기 ∝ 증발량 — 표시 규칙)",
            bool(ok6 and ok1), f"6 h 증발 {b6['vdot']} kg/h → 기포 {x6.get('n')}개(목표 {x6.get('nT')}) · 덮는 몫 {x6.get('cov')} · 출렁임 {x6.get('uBoil')} / 스팀 100 % 증발 {b100['vdot']} kg/h → {x1.get('n')}개(목표 {x1.get('nT')}) · 덮는 몫 {x1.get('cov')} · 출렁임 {x1.get('uBoil')}",
            "6 h: 40 ~ 110개 · 덮는 몫 ≤ 0.15 / 스팀 100 %(증발 ≥ 50 kg/h): ≥ 130개 · 덮는 몫 ≥ 0.30 · 출렁임 ≥ 0.9")
    if boff is not None:
        xo = (boff.get("ds") or {}).get("boil") or {}
        add("Z9", "액면 기포: 보기용 기포를 끄면 전(v148) 규칙 그대로", (not boff.get("disp")) and xo.get("n", 99) <= 45 and xo.get("uBoil", 9) <= 0.4 + 1e-6, f"증발 {boff['vdot']} kg/h → 기포 {xo.get('n')}개 · 출렁임 {xo.get('uBoil')} · 보기용 {boff.get('disp')}", "≤ 45개 · 출렁임 ≤ 0.4")
    l6, l100 = (g("막힌 끝 액면 기포 가벼움", k) for k in ("z_b6", "z_b100"))
    if l6 is not None and l100 is not None:
        add("Z10", "액면 기포(가벼움): 기포 점 크기가 증발량에 따라 커진다(3 + 2.5 × 세기 px)", l6.get("bubPx") is not None and l100.get("bubPx") is not None and l6["bubPx"] <= 3.6 and l100["bubPx"] >= 5.0,
            f"6 h 증발 {l6['vdot']} kg/h → {l6.get('bubPx')} px / 스팀 100 % 증발 {l100['vdot']} kg/h → {l100.get('bubPx')} px", "6 h ≤ 3.6 px · 스팀 100 % ≥ 5 px")
    for sn, nm in (("막힌 끝 줄기와 무게", "가벼움"), ("막힌 끝 새디자인 줄기와 무게", "새 디자인")):
        if g(sn, MKEYS[0] + "a") is None: continue
        bad, seen, mixed, lack = [], 0, 0, 0
        for k in MKEYS:
            a, b = g(sn, k + "a"), g(sn, k + "b")
            if a is None or b is None: lack += 1; continue
            dt = (b["t"] - a["t"]) * 3600
            if not (dt > 5): lack += 1; continue
            for key, sk in (("fore", "stF"), ("main", "stM")):
                sa, sb = a.get(sk) or {}, b.get(sk) or {}; rate = (b[key]["m"] - a[key]["m"]) / dt * 3600
                on = bool(sa.get("on")) and bool(sb.get("on")); off = not sa.get("on") and not sb.get("on") and not sa.get("vis") and not sb.get("vis")
                if not on and not off: mixed += 1; continue
                seen += 1
                if (on and rate <= 0.06) or (off and rate >= 0.5): bad.append(f"{k[2:]} {key}: 줄기 {'켜짐' if on else '꺼짐'} · 무게 {rate:+.2f} kg/h")
        add("Z11", f"받는 탱크 줄기 = 탱크 무게 증가({nm} · 초류 6 h와 본류 22 h의 밸브 조작 · 이상 상황 {len(MKEYS)}상태)", lack == 0 and not bad and seen >= 2 * len(MKEYS) - 6,
            ("어긋남 " + " / ".join(bad[:6])) if bad else f"본 것 {seen}쌍(바뀌는 중 {mixed} · 빠짐 {lack}) · 어긋남 0", "줄기 켜짐이면 무게 증가 > 0.06 kg/h · 꺼짐이면 < 0.5 kg/h · 어긋난 상태 0개")
