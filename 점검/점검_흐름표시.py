# -*- coding: utf-8 -*-
"""v154 둘째 묶음 — 흐름 표시(새 디자인): 레시피 ② → ③(환류 U자관이 가득 차면 초류) · 고배속에서 그림이 계산을 따라감 · 시간 막대 · 세로 줄기 굵기 · 1차 냉매 온도 상승.
 장면 이름이 '흐름표시'로 시작한다(--only "흐름표시").
 사용자 12-08: "리플럭스 U자관 가득차면 그때부터 초류라인열어서 받는걸로하자 그리고 아래 시간 막대가 자꾸 줄엇다가 늘엇다가하는게 신경쓰임"
              "초류받을때 초류라인은 아직가득안찻는데 초류탱크위쪽라인은 가득차버리네"
              "1차 냉매 온도상승에서도 액이 반대로 올라가는것도잇고 … 응축기에서 액은계속내려오는데 액이 응축기아래배관으론 이동도안되고"
 프레임마다(rAF) 한 줄씩 적는다 — 열 번호는 FS의 주석."""
import json
from 점검_막힌끝 import BOOTZ, _jump, _set

NM_U = "흐름표시 레시피 U자 가득 전환"
NM_HI = "흐름표시 레시피 고배속"
NM_C1 = "흐름표시 1차 냉매 온도 상승"

# 열: 0 t · 1 단계 · 2 계산 U자(kg) · 3 가득 양 · 4 그림 U자(kg) · 5 줄기 닿음 · 6 유출 밸브 · 7 초류 밸브 · 8 c1 · 9 환류 · 10 유출 · 11 2차 유입 · 12 증발 · 13 vpTop · 14 vpCond
#     15 액막 · 16 관 끝 줄기 · 17 시간 막대 % · 18 막대 끝 글 · 19 ~ 23 줄기 길이 비(C · P · F · FL · L2) · 24 ~ 28 무늬 위상(C · P · F · FL · L2) · 29 표시 시간 배율 · 30 구간 이름 · 31 꼭대기를 넘는 증기 몫
FS = r"""(()=>{const D=window.__dt,J=window.__FS={r:[],stop:0,err:null},q=(v)=>v==null||!isFinite(v)?null:+(+v).toFixed(4);
const aOf=(k)=>{const G=D.DSF,L=G&&G.L&&G.L[k];if(!L)return null;let s=0;for(const pt of L.parts){if(!pt.ms.visible)continue;const u=pt.mt.uniforms,a0=Math.max(0,u.uTail.value),a1=Math.min(pt.len,u.uHead.value);if(a1>a0+1e-9)s+=a1-a0}return q(s/L.len)};
const phOf=(k)=>{const G=D.DSF,L=G&&G.L&&G.L[k],u=L&&L.parts[0]?L.parts[0].mt.uniforms:null;return u?q(u.uPh.value):null};
const spOf=(k)=>{const G=D.DSF,L=G&&G.L&&G.L[k],u=L&&L.parts[0]?L.parts[0].mt.uniforms:null;return u&&u.uSpeed?q(u.uSpeed.value):null};const onOf=(k)=>{const G=D.DSF,M=G&&G.net;return M&&M[k]?1:0};
const f=()=>{if(J.stop)return;try{const P=D.PR,G=D.DSF,U=G&&G.sU,bar=document.getElementById('tlBar'),te=document.getElementById('tlEnd');
 J.r.push([q(P.t),P.rcp?P.rcp.st:null,q(P.sealM),D.CUR?q(D.CUR.holdC):null,U?q(U.mD):null,U&&U.arr?1:0,D.VLV.P===false?0:1,D.VLV.F===false?0:1,q(P.c1),q(P.Rkg),q(P.Dkg),q(P.m2kg),q(P.vdot),P.vpTop?1:0,P.vpCond?1:0,
  G&&G.tf?q(G.tf.cv):null,G&&G.ctOn?1:0,bar?(parseFloat(bar.style.getPropertyValue('--tlw'))||0):null,te?te.textContent:null,aOf('C'),aOf('P'),aOf('F'),aOf('FL'),aOf('L2'),phOf('C'),phOf('P'),phOf('F'),phOf('FL'),phOf('L2'),G?q(G.kHi):null,window.__evt||'',q(P.vpass),spOf('C'),spOf('P'),spOf('F'),spOf('FL'),spOf('L2'),onOf('C'),onOf('P'),onOf('F'),onOf('FL'),onOf('L2')])}catch(e){J.err=String(e&&e.stack||e)}
 requestAnimationFrame(f)};requestAnimationFrame(f);return 'fs on'})()"""

# ② → ③ 전환 · 시간 막대 · 지연
DUMP_R = r"""(()=>{const J=window.__FS;J.stop=1;let r=J.r;let m=0;for(let i=1;i<r.length;i++)if(r[i][0]<r[m][0])m=i;r=r.slice(m);const n=r.length;
let i2=-1,i3=-1;for(let i=0;i<n;i++){if(i2<0&&r[i][1]>=2)i2=i;if(r[i][1]>=3){i3=i;break}}
let dn=0,dnAt=null,w0=n?r[0][17]:null,w1=n?r[n-1][17]:null;for(let i=1;i<n;i++){const d=r[i-1][17]-r[i][17];if(d>dn){dn=d;dnAt=[r[i][0],r[i-1][17],r[i][17]]}}
const num=(s)=>{const z=String(s||'').replace('/',''),v=parseFloat(z);return isFinite(v)?v*(z.indexOf('시간')>=0?3600:60):null};let ed=0,edAt=null,e0=n?r[0][18]:null,e1=n?r[n-1][18]:null;
for(let i=1;i<n;i++){const a=num(r[i-1][18]),b=num(r[i][18]);if(a!=null&&b!=null&&a-b>ed+1e-9){ed=a-b;edAt=[r[i][0],r[i-1][18],r[i][18]]}}
let tQ=null,tT=null,tCd=null,tC=null,tS=null,tU=null,kh=0;for(let i=0;i<n;i++){const x=r[i];if(tQ==null&&(x[8]||0)*(x[31]||0)>=0.05)tQ=x[0];if(tT==null&&x[13])tT=x[0];if(tCd==null&&x[14])tCd=x[0];if(tC==null&&x[19]>0)tC=x[0];if(tS==null&&x[2]>1e-4)tS=x[0];if(tU==null&&x[4]>1e-4)tU=x[0];if(x[29]>kh)kh=x[29]}
let iV=-1;if(i3>=0)for(let i=i3;i<n;i++)if(r[i][6]===1&&r[i][7]===1){iV=i;break}let iF=-1;for(let i=0;i<n;i++)if(r[i][3]>1e-6&&r[i][2]>=r[i][3]-1e-4){iF=i;break}
const at=(i)=>i>=0&&i<n?{t:r[i][0],st:r[i][1],seal:r[i][2],hold:r[i][3],mD:r[i][4],arr:r[i][5],rk:r[i][9],vP:r[i][6],vF:r[i][7],aP:r[i][20],aF:r[i][21],aFL:r[i][22],dk:r[i][10]}:null;
let dts=[];for(let i=1;i<n;i++)dts.push(r[i][0]-r[i-1][0]);dts.sort((a,b)=>a-b);
return JSON.stringify({n,err:J.err,i2,i3,iF,nF:iF>=0&&i3>=0?i3-iF:null,dFu:iF>=0&&i3>=0?+(r[i3][0]-r[iF][0]).toFixed(2):null,iV,nV:iV>=0&&i3>=0?iV-i3:null,dV:iV>=0&&i3>=0?+(r[iV][0]-r[i3][0]).toFixed(2):null,v:at(iV),b:at(i3-1),a:at(i3),e:at(n-1),dn:+dn.toFixed(3),dnAt,w0,w1,ed,edAt,e0,e1,tQ,tT,tCd,tC,tS,tU,kh,t0:n?r[0][0]:null,t1:n?r[n-1][0]:null,dtMed:dts.length?+dts[dts.length>>1].toFixed(2):null,acc:(document.getElementById('accel')||{}).value})})()"""

# 세로 구간 줄기 굵기: 관 조각마다 채움 비 · 가로 정도(aH 평균) → 그려지는 줄기 반지름 ÷ 관 안 반지름 = √f × mix(mix(0.62, 1, f²), 1, aH)
DUMP_V = r"""(()=>{const D=window.__dt,G=D.DSF,o={dk:+(D.PR.Dkg||0).toFixed(3),parts:[],sh:null};if(!G||!G.L)return JSON.stringify(o);
for(const k of ['P','F','FL','M','L2']){const L=G.L[k];if(!L)continue;for(let i=0;i<L.parts.length;i++){const pt=L.parts[i],u=pt.mt.uniforms,at=pt.ms.geometry.attributes.aH;let s=0,c=0;if(at){for(let j=0;j<at.count;j++){s+=at.array[j];c++}}
  const f=Math.max(0,Math.min(1,u.uFill.value)),aH=c?s/c:null,a0=Math.max(0,u.uTail.value),a1=Math.min(pt.len,u.uHead.value),on=pt.ms.visible&&a1>a0+1e-9;
  const mix=(a,b,t)=>a+(b-a)*t,rr=aH==null?null:Math.sqrt(f)*mix(mix(0.62,1,f*f),1,aH);
  if(o.sh==null)o.sh=pt.mt.vertexShader.indexOf('mix(mix(0.62,1.0,ff*ff),1.0,aH)')>=0?1:0;
  o.parts.push([k,i,+f.toFixed(4),aH==null?null:+aH.toFixed(3),rr==null?null:+rr.toFixed(4),on?1:0,+(pt.len/L.len).toFixed(3)])}}
return JSON.stringify(o)})()"""

# 1차 냉매 온도 상승: 응축이 멎은 뒤 액막 · 줄기가 남는 시간 · 2차 쪽 관이 그려지기까지 · 무늬 위상이 줄어든 프레임
DUMP_C = r"""(()=>{const J=window.__FS;J.stop=1;const r=J.r,n=r.length;let i0=-1;for(let i=0;i<n;i++)if(r[i][30]==='c1hot'&&r[i][8]!=null&&r[i][8]<0.05){i0=i;break}
if(i0<0)return JSON.stringify({n,err:J.err,none:1});const t0=r[i0][0];let tFilm=null,tCt=null;for(let i=i0;i<n;i++){if(tFilm==null&&(r[i][15]||0)<=1e-4)tFilm=r[i][0];if(tCt==null&&!r[i][16])tCt=r[i][0]}
const lin={C:0,P:0,F:0},last={C:null,P:null,F:null};for(let i=i0+1;i<n;i++){const dt=r[i][0]-r[i-1][0],qC=(r[i][9]||0)+(r[i][10]||0),qD=r[i][10]||0;
 if(qC<=0.05&&r[i][19]>0){lin.C+=dt;last.C=r[i][0]}if(qD<=0.05&&r[i][20]>0){lin.P+=dt;last.P=r[i][0]}if(qD<=0.05&&r[i][21]>0){lin.F+=dt;last.F=r[i][0]}}
for(const k in lin)lin[k]=+lin[k].toFixed(1);
let tM=null,tL=null;for(let i=i0;i<n;i++){if(tM==null&&(r[i][11]||0)>=1)tM=r[i][0];if(tL==null&&r[i][23]>0)tL=r[i][0]}
const back={},join={},neg={},bkAt=[];for(const z of [['C',24,19,32,37],['P',25,20,33,38],['F',26,21,34,39],['FL',27,22,35,40],['L2',28,23,36,41]]){let b=0,j=0,g=0;for(let i=i0+1;i<n;i++){const x=r[i],y=r[i-1];if(!(x[z[2]]>0))continue;if(x[z[3]]!=null&&x[z[3]]<-1e-9)g++;if(y[z[2]]>0&&x[z[1]]!=null&&y[z[1]]!=null&&x[z[1]]<y[z[1]]-1e-6){const sw=x[z[4]]!==y[z[4]];if(sw)j++;else b++;if(bkAt.length<8)bkAt.push([z[0],x[0],y[z[1]],x[z[1]],y[z[4]],x[z[4]],y[z[3]],x[z[3]],y[z[2]],x[z[2]]])}}back[z[0]]=b;join[z[0]]=j;neg[z[0]]=g}
let tR0=null;for(let i=i0;i<n;i++)if((r[i][9]||0)+(r[i][10]||0)<0.05){tR0=r[i][0];break}
const e=r[n-1],b0=r[Math.max(0,i0-1)];let dts=[];for(let i=i0+1;i<n;i++)dts.push(r[i][0]-r[i-1][0]);dts.sort((a,b)=>a-b);
return JSON.stringify({n,err:J.err,t0,dFilm:tFilm==null?null:+(tFilm-t0).toFixed(1),dCt:tCt==null?null:+(tCt-t0).toFixed(1),dR0:tR0==null?null:+(tR0-t0).toFixed(1),lin,last,tM,tL,dL2:tM!=null&&tL!=null?+(tL-tM).toFixed(1):null,back,join,neg,bkAt,
 pre:{rk:b0[9],dk:b0[10],cv:b0[15],aC:b0[19],aP:b0[20]},end:{t:e[0],c1:e[8],rk:e[9],dk:e[10],m2:e[11],cv:e[15],ct:e[16],aC:e[19],aP:e[20],aF:e[21],aFL:e[22],aL2:e[23],seal:e[2],hold:e[3],mD:e[4]},span:+(e[0]-t0).toFixed(0),dtMed:dts.length?+dts[dts.length>>1].toFixed(2):null})})()"""

RCP = ["eval", "window.__dt.opSetMode('recipe');1"]
def _ev(name): return ["eval", "window.__evt=%s;1" % json.dumps(name, ensure_ascii=False)]

def scenarios(scen, tag):
    S = []
    # ① 기본 배속(×30): ② 전환류가 끝나기 전(0.78 h)으로 건너뛴 뒤 그대로 흘려 ③이 시작되는 프레임을 잡는다. ③ 뒤 6 s(공정 3분)는 초류 줄기가 탱크에 닿는 시간
    a = list(BOOTZ) + [RCP, ["wait", 1000]] + _jump(0.78, 2500) + [["eval", FS], ["until", "(()=>{const P=window.__dt.PR;return !!(P.rcp&&P.rcp.st>=3)||!!P.stopped})()", 180000], ["wait", 6000], tag("fs_v", DUMP_V), tag("fs_rcp", DUMP_R)]
    s = scen(NM_U, a, 1440, 900); s["look"] = "design"; S.append(s)
    # ② 고배속: 처음부터 ×504(끓기 전) → ×210(② 시작까지) → ×138(③ 시작까지). 발표 영상 녹화와 같은 배속(12-08)
    a = list(BOOTZ) + [RCP, ["wait", 1000], ["eval", "(()=>{document.getElementById('btnRestart').click();return 1})()"], _set("accel", "504"), ["wait", 300], ["eval", FS],
                       ["until", "window.__dt.PR.vdot>0.05", 240000], _set("accel", "210"), ["until", "(()=>{const P=window.__dt.PR;return !!(P.rcp&&P.rcp.st>=2)})()", 240000], _set("accel", "138"),
                       ["until", "(()=>{const P=window.__dt.PR;return !!(P.rcp&&P.rcp.st>=3)||!!P.stopped})()", 300000], ["wait", 2500], tag("fs_rcp", DUMP_R)]
    s = scen(NM_HI, a, 1440, 900); s["look"] = "design"; S.append(s)
    # ③ 1차 냉매 온도 상승(N-Brine 95 ℃): 초류 2 h, ×60 → 이상 상황 → ×180으로 14 s(공정 42분)
    a = list(BOOTZ) + [RCP, ["wait", 1000]] + _jump(2.0, 2500) + [_set("accel", "60"), _ev("정상"), ["eval", FS], ["wait", 1500], ["eval", "window.__evt='c1hot';window.__dt.ab('c1hot');1"], _set("accel", "180"), ["wait", 14000], tag("fs_c1", DUMP_C)]
    s = scen(NM_C1, a, 1440, 900); s["look"] = "design"; S.append(s)
    return S

RK_MIN = 0.05     # 줄기를 그리는 계산 유량 하한(kg/h) — U자관이 가득 찬 걸음의 계산 환류는 넘침이 막 시작된 값이라 이보다 작을 수 있다(12-08 최종 빌드 0.0116 kg/h)
LAG_MAX = 300.0   # 계산 응축 시작 → 그림 응축액 관: 공정 시간 300 s 안(v153 잰 값 493 s · v154 186 s — ×138 ~ ×210, 30 fps)
FILM_MAX = 150.0  # 응축이 멎은 뒤 액막 · 관 끝 줄기가 사라지기까지: 공정 시간 150 s 안(체류 시정수 25 s의 6배. v153: 1시간 넘게 남음)
LIN_MAX = 90.0    # 계산 유량 ≤ 0.05 kg/h인데 줄기를 그린 시간: 공정 시간 90 s 안(v153: 유출 · 초류 관 288 s)
JOIN_MAX = 2      # 멈춰 있던 관이 흐르는 줄기에 다시 이어지는 프레임(무늬 자리를 흐르는 쪽에 맞춤 — v143)의 수: 장면 하나에 2 프레임까지
FULL_FR = 3       # 계산 U자관이 처음 가득 찬 프레임부터 ③이 시작된 프레임까지: 3 프레임 안(레시피는 가득 찬 다음 계산 걸음에 단계를 바꾼다)
VLV_FR = 3        # ③이 시작된 프레임부터 유출 · 초류 밸브가 열린 프레임까지: 3 프레임 안(레시피는 단계가 바뀐 다음 계산 걸음에 밸브를 연다)
L2_MAX = 120.0    # 2차 유입 ≥ 1 kg/h → 2차 응축액 관이 그려지기까지: 공정 시간 120 s 안(v153: 약 270 s)

def _hm(t): return "-" if t is None else "%d:%02d:%02d" % (t // 3600, t % 3600 // 60, t % 60)

def _tr(r, add, i, nm, hi):
    a, b = r.get("a"), r.get("b"); i3 = r.get("i3", -1)
    if not a or not b or i3 <= 0:
        add(i, f"{nm} — ③ 초류가 시작되는 프레임을 잡음", False, f"③ 시작 프레임 번호 {i3} · 프레임 {r.get('n')} · 오류 {r.get('err')}", "③ 시작 프레임과 그 앞 프레임이 기록에 있음"); return
    hold = a.get("hold") or 0; seal = a.get("seal") or 0; mD = a.get("mD") or 0
    ok = (not r.get("err")) and hold > 1e-6 and b.get("st") == 2 and b.get("vP") == 0 and seal >= hold - 1e-4 and mD >= 0.97 * hold and (a.get("arr") == 1 or (a.get("rk") is not None and a.get("rk") <= RK_MIN)) and r.get("nV") is not None and 0 <= r.get("nV") <= VLV_FR and r.get("nF") is not None and 0 <= r.get("nF") <= FULL_FR
    if hi:
        tQ, tC = r.get("tQ"), r.get("tC"); lag = None if tQ is None or tC is None else tC - tQ
        ok = ok and lag is not None and lag <= LAG_MAX and (r.get("kh") or 0) > 1.5
        add(i, f"{nm} — 고배속(×504 → ×210 → ×138)에서도 ③ 초류가 시작되는 프레임에 계산 · 그림의 환류 U자관이 같이 가득이고, 그림의 응축액이 계산보다 크게 늦지 않는다(증기 앞머리 · 관 채움의 표시 시간을 배속에 맞춰 줄임)", bool(ok),
            f"③ 시작 {_hm(a['t'])} · 계산 U자관 {seal:.3f} / {hold:.3f} kg(처음 가득 찬 프레임에서 {'-' if r.get('nF') is None else '%d 프레임 · 공정 %.2f s 뒤' % (r.get('nF'), r.get('dFu') or 0)}) · 그림 U자관 {mD:.3f} kg · 줄기 닿음 {a.get('arr')}(계산 환류 {a.get('rk')} kg/h) · 앞 프레임 단계 {b.get('st')} 유출 밸브 {'닫힘' if b.get('vP') == 0 else '열림'} → 유출 · 초류 밸브 열림 {'-' if r.get('nV') is None else '%d 프레임 뒤(공정 %.2f s)' % (r.get('nV'), r.get('dV') or 0)} · "
            f"계산 응축 시작 {_hm(tQ)} → 그림 응축액 관 {_hm(tC)}({'-' if lag is None else '%.0f' % lag} s) · 그림 U자관 처음 {_hm(r.get('tU'))} · 표시 시간 배율 최대 {r.get('kh')} · 프레임 {r.get('n')}(한 프레임 공정 {r.get('dtMed')} s)",
            f"계산 U자관 = 가득(처음 가득 찬 프레임부터 {FULL_FR} 프레임 안에 ③) · 그림 U자관 ≥ 가득의 97 % · 줄기가 고인 액에 닿음(그 프레임 계산 환류 > {RK_MIN} kg/h일 때 — 그 아래면 줄기를 그리지 않는 규칙) · 앞 프레임까지 ② · 유출 밸브 닫힘 · ③ 프레임부터 {VLV_FR} 프레임 안에 유출 · 초류 밸브 열림 · 계산 응축 → 그림 응축액 ≤ {LAG_MAX:.0f} s · 표시 시간 배율 > 1.5")
    else:
        add(i, f"{nm} — 레시피 ② 전환류는 환류 U자관이 가득 차는 걸음에 끝나고 바로 다음 계산 걸음에 유출 · 초류 밸브가 열린다. 그림의 U자관도 같은 프레임에 가득이다(기본 배속)", bool(ok),
            f"③ 시작 {_hm(a['t'])}({a['t'] / 3600:.3f} h) · 계산 U자관 {seal:.3f} / {hold:.3f} kg(처음 가득 찬 프레임에서 {'-' if r.get('nF') is None else '%d 프레임 · 공정 %.2f s 뒤' % (r.get('nF'), r.get('dFu') or 0)}) · 그림 U자관 {mD:.3f} kg · 줄기 닿음 {a.get('arr')}(계산 환류 {a.get('rk')} kg/h) · 앞 프레임 단계 {b.get('st')} 유출 밸브 {'닫힘' if b.get('vP') == 0 else '열림'} → 유출 · 초류 밸브 열림 {'-' if r.get('nV') is None else '%d 프레임 뒤(공정 %.2f s)' % (r.get('nV'), r.get('dV') or 0)} · 프레임 {r.get('n')}",
            f"계산 U자관 = 가득(처음 가득 찬 프레임부터 {FULL_FR} 프레임 안에 ③ — v153의 안정 판정이면 9 ~ 12분 뒤) · 그림 U자관 ≥ 가득의 97 % · 줄기가 고인 액에 닿음(그 프레임 계산 환류 > {RK_MIN} kg/h일 때 — 그 아래면 줄기를 그리지 않는 규칙) · 앞 프레임까지 ② · 유출 밸브 닫힘 · ③ 프레임부터 {VLV_FR} 프레임 안에 유출 · 초류 밸브 열림(레시피는 단계가 바뀐 다음 계산 걸음에 밸브를 연다)")

def judge(g, add):
    r = g(NM_U, "fs_rcp")
    if r: _tr(r, add, "H1", "흐름표시 ② → ③", False)
    r = g(NM_HI, "fs_rcp")
    if r:
        _tr(r, add, "H2", "흐름표시 고배속", True)
        dn = r.get("dn") or 0; ed = r.get("ed") or 0; w0, w1 = r.get("w0"), r.get("w1")
        ok = (not r.get("err")) and dn <= 0.05 and ed <= 1e-9 and w0 is not None and w1 is not None and w1 > w0 + 5 and (r.get("n") or 0) >= 60
        add("H3", "흐름표시 시간 막대 — 처음부터 ③까지 고배속으로 가는 동안 채워진 막대 길이와 막대 끝 시간이 줄지 않는다(눈금 축이 시간에 따라 이어서 늘어남)", bool(ok),
            f"막대 {w0} → {w1} % · 한 프레임에 가장 크게 준 양 {dn} %p{'' if not r.get('dnAt') else ' (' + _hm(r['dnAt'][0]) + ' ' + str(r['dnAt'][1]) + ' → ' + str(r['dnAt'][2]) + ')'} · 막대 끝 글 '{r.get('e0')}' → '{r.get('e1')}' · 끝 시간이 준 양 {ed} s{'' if not r.get('edAt') else ' (' + _hm(r['edAt'][0]) + ' ' + str(r['edAt'][1]) + ' → ' + str(r['edAt'][2]) + ')'} · 프레임 {r.get('n')}",
            "한 프레임에 준 양 ≤ 0.05 %p · 막대 끝 시간이 준 프레임 0 · 막대가 5 %p 넘게 늘어남 · 프레임 ≥ 60")
    v = g(NM_U, "fs_v")
    if v:
        P = v.get("parts") or []; ver = [p for p in P if p[3] is not None and p[3] <= 0.2 and p[5] == 1]; hor = [p for p in P if p[3] is not None and p[3] >= 0.8 and p[5] == 1]
        fl = [p for p in ver if p[0] == "FL"]; mxv = max([p[4] for p in ver], default=None); mxh = max([p[4] for p in hor], default=None)
        ok = v.get("sh") == 1 and bool(fl) and mxv is not None and mxv <= 0.45 and (v.get("dk") or 0) <= 2.5 and (v.get("dk") or 0) >= 0.3
        add("H4", "흐름표시 세로 줄기 굵기 — 초류 2 kg/h로 받는 동안 세로 구간(초류 탱크 위쪽 관 포함)의 줄기가 가로 구간의 액층과 같은 두께 식으로 그려져, 가는 줄기가 흐르는 세로 관이 가득 찬 것처럼 보이지 않는다", bool(ok),
            f"유출 {v.get('dk')} kg/h · 줄기가 그려진 세로 조각 {len(ver)}개(초류 탱크 입구 관 {len(fl)}개) 줄기 반지름 ÷ 관 안 반지름 최대 {mxv} · 가로 조각 {len(hor)}개 최대 {mxh} · 셰이더에 세로 굵기 식 {'있음' if v.get('sh') == 1 else '없음'} · "
            + " · ".join(f"{p[0]}{p[1]} 채움 {p[2]} 가로 정도 {p[3]} 반지름 비 {p[4]}" for p in ver[:6]),
            "세로 조각의 줄기 반지름 ÷ 관 안 반지름 ≤ 0.45(v153: 0.574 = 관 지름의 57 %) · 초류 탱크 입구 관의 세로 조각에 줄기가 그려짐 · 셰이더 식 있음 · 유출 0.3 ~ 2.5 kg/h")
    c = g(NM_C1, "fs_c1")
    if c:
        if c.get("none"):
            add("H5", "흐름표시 1차 냉매 온도 상승 — 응축이 멎는 프레임을 잡음", False, f"프레임 {c.get('n')} · 오류 {c.get('err')}", "응축 몫 < 0.05인 프레임이 기록에 있음"); return
        lin = c.get("lin") or {}; back = c.get("back") or {}; e = c.get("end") or {}; pre = c.get("pre") or {}; join = c.get("join") or {}; neg = c.get("neg") or {}; nneg = sum(neg.values()) if neg else None; njn = sum(join.values()) if join else 0
        dF, dC, dL = c.get("dFilm"), c.get("dCt"), c.get("dL2"); nb = sum(back.values()) if back else None
        ok = (not c.get("err")) and dF is not None and dF <= FILM_MAX and dC is not None and dC <= FILM_MAX and all((lin.get(k) or 0) <= LIN_MAX for k in ("C", "P", "F")) and dL is not None and dL <= L2_MAX and nb == 0 and nneg == 0 and njn <= JOIN_MAX \
            and (e.get("aC") or 0) <= 1e-6 and (e.get("aP") or 0) <= 1e-6 and (e.get("aF") or 0) <= 1e-6 and (e.get("aL2") or 0) > 0.5 and (e.get("hold") or 0) > 0 and (e.get("mD") or 0) >= 0.97 * (e.get("hold") or 0) \
            and (pre.get("aC") or 0) > 0 and (pre.get("cv") or 0) > 0 and (c.get("span") or 0) >= 900
        add("H5", "흐름표시 1차 냉매 온도 상승(N-Brine 95 ℃) — 응축이 멎으면 응축기 액막 · 관 끝 줄기와 응축액 · 유출 · 초류 관의 줄기가 계산(체류 시정수 25 s)대로 빠져 남지 않고, 2차 응축기로 넘어간 양은 곧 2차 응축액 관에 그려지며, 무늬가 거꾸로 가지 않는다. 환류 U자관에 고인 액은 그대로 남는다", bool(ok),
            f"응축 멎음 {_hm(c.get('t0'))} · 계산 환류 + 유출 < 0.05 kg/h까지 {c.get('dR0')} s · 액막 사라짐 {dF} s · 관 끝 줄기 꺼짐 {dC} s · 계산 유량 ≤ 0.05인데 줄기를 그린 시간 C {lin.get('C')} · P {lin.get('P')} · F {lin.get('F')} s · "
            f"2차 유입 ≥ 1 kg/h {_hm(c.get('tM'))} → 2차 응축액 관 {_hm(c.get('tL'))}({dL} s) · 무늬 빠르기가 음수인 프레임 {nneg} · 같은 방식에서 무늬 위상이 준 프레임 {nb} · 흐르는 줄기에 다시 이어지며 무늬 자리를 맞춘 프레임 {njn}{'' if not c.get('bkAt') else ' (' + ', '.join('%s %s' % (b[0], _hm(b[1])) for b in c['bkAt'][:4]) + ')'} · 끝({c.get('span')} s 뒤): 환류 {e.get('rk')} 유출 {e.get('dk')} 2차 {e.get('m2')} kg/h · 줄기 C {e.get('aC')} P {e.get('aP')} F {e.get('aF')} L2 {e.get('aL2')} · U자관 계산 {e.get('seal')} / {e.get('hold')} 그림 {e.get('mD')} kg · 프레임 {c.get('n')}(한 프레임 공정 {c.get('dtMed')} s)",
            f"액막 · 관 끝 줄기 ≤ {FILM_MAX:.0f} s · 유량 없는 줄기 ≤ {LIN_MAX:.0f} s · 2차 응축액 관 ≤ {L2_MAX:.0f} s · 무늬 빠르기 음수 0 · 같은 방식에서 무늬 위상이 준 프레임 0 · 무늬 자리 맞춤 ≤ {JOIN_MAX} 프레임 · 끝에 C · P · F 줄기 없음 · 2차 응축액 관 흐름 · 그림 U자관 ≥ 가득의 97 % · 본 시간 ≥ 900 s")
