# -*- coding: utf-8 -*-
"""v152 밸브 빠른 여닫기 판정(점검.py가 부른다 — 장면 이름이 '여닫기'로 시작, --only "여닫기")
사용자 2026-12-02(화면을 보며): "초류탱크가 거의 가득찰때갑자기 초류로가는 라인이 액이 없다가 … 갑자기 액이생기네 이런식으로 액이 배관에 갑자기생기거나하는건 절대있으면안되는건데"
v151까지의 Z16은 6 s 간격 여닫기에서 관마다 '그린 길이의 합'이 한 프레임에 25 % 넘게 바뀌는지만 봤다. 그래서 두 가지를 놓쳤다.
 ① 닫고 2.5 s 안에 다시 여는 경우(빠지는 도중 · 차는 도중에 누름) ② 길이의 합은 비슷한데 자리가 바뀌는 경우(한쪽이 지워지고 다른 쪽이 그려짐)
재는 법: 화면 프레임마다 관마다 '액이 그려진 구간들'을 읽어 앞 프레임과 견준다. 새로 그려진 부분과 지워진 부분을 이어진 구간으로 나누고,
 한 구간의 길이가 '그 관의 가장 빠른 표시 빠르기 × (프레임 간격 + 앞 프레임 간격) × 1.3 + 관 길이의 0.6 %'를 넘으면 뜀으로 센다.
 가장 빠른 표시 빠르기: 가벼움 · 도면 = 관 길이 ÷ 0.6 s, 새 디자인 = max(관 길이 ÷ 1.2 s, 0.7 u/s), 분배 줄기 · 받는 탱크 줄기 = 전체 길이 ÷ 0.6 s
 읽는 것: 가벼움 = 관 채움 상태에서 나오는 구간(흐르는 구간 ∪ 고인 구간 ∪ 끊겨 남은 조각) + 실제 덧관(보임 · 자르는 면)과의 대조, 받는 탱크 · 목관 끝 줄기
          도면 = 멈춘 액 선의 점선 구간 ∪ 흐름 점을 찍는 구간(밸브 기호가 덮는 자리는 뺀다), 음수가 든 점선 배열(브라우저가 버리고 관 전체를 실선으로 그린다)
          새 디자인 = 관 속 액 재질에 들어간 값(줄기 · 고인 액 · 조각) + 끝 고임 덧관 + 분배 줄기 + 받는 탱크 줄기, U자 액봉 액면 · 티 액면(관 지름 단위)
규칙(계산은 v151 그대로 — 아래는 모두 표시 규칙):
 W1 가벼움: 뜀 0 · 상태 ↔ 덧관 어긋남 0
 W2 도면: 뜀 0 · 음수가 든 점선 배열 0
 W3 새 디자인: 뜀 0 · U자 액봉 두 액면과 티 액면이 한 프레임에 관 지름의 20 % 넘게 움직이지 않는다(프레임이 35 ms보다 길면 그 비율만큼 넓힌다)
   v152b: 티 액면은 그 표시 빠르기로 두 프레임 간격에 갈 수 있는 거리의 1.3배까지도 허용 — 막힌 다리가 0.8 s에 차는 동안(관 지름 8배/s) 계산 프레임이 한 번 멈추면 그 몫이 다음 걸음에 한 번에 들어온다(화면은 이어져 있음, 1회차 W4)
 W4 새 디자인, U자 액봉이 차는 동안(환류 관의 줄기가 고인 액에 덮이지 않아 보이는 구간): 환류 밸브를 여닫을 때 뜀 0
 W5(v153) 새 디자인 · 모양: W3 장면에서 유출 · 초류 · 본류 관을 500칸으로 나눠 칸마다 모양(빔 · 흐르는 줄기 · 줄기 굵기 고인 액 · 가득 찬 단면)을 읽고,
   같은 모양에서 같은 모양으로 한 프레임에 바뀐 이어진 칸의 길이가 W3과 같은 허용 길이를 넘는 곳 0. W3은 자리만 견줘서 같은 자리에서 흐르는 줄기가
   고인 액으로 바뀌는 것(v141 ~ v152 — 밸브를 닫는 걸음에 밸브 앞 줄기가 한 프레임에 고인 액 색으로)을 못 봤다(사용자 12-04 "여기서 고쳐").
   읽는 것은 새 디자인이 그 프레임에 내보낸 관 상태(DSF.pr.liq: a 줄기 · g 조각 · bs 고인 구간과 굵기). 환류 관은 밸브 앞이 가로 관이라 닫으면 줄기 깊이 층이 그 자리에 멈추는 것이 맞아(v142) 넣지 않는다.
   v153c: 장면 끝에 '초류 · 유출 밸브를 6 s 닫아 고인 액이 관 시작까지 찬 뒤 0.3 s만 열고 다시 닫기'를 넣었다(v153 배포본 느린 화면 캡처에서 찾은 경우 — 그 전 장면에는 없었다).
 W6(v154) 새 디자인 · 유량 없는 관: 닫힌 밸브 앞에서 ① 앞 프레임에 없던 줄기가 들어오는 유량 없이(고임을 채우는 계산 유량 · 윗관에서 오는 유출 0.3 kg/h 이하) 앞 프레임에 액이 그려져 있지 않던 자리에 생긴 곳 0
   ② 고인 액 위에 그려진 줄기 · 조각이 없는데 고인 액 위 끝이 계산 고임이 는 것보다 더(관 길이의 0.03 % 넘게) 올라간 걸음 0
   ③ 이 장면에서 자리 뜀(W3 방법) · 모양 뜀(W5 방법) 0 — 초류 · 본류가 다 닫혀 유출 관 끝에 액이 고인 채 유출 밸브를 닫고 여는 걸음이 들어 있다
      (v153까지: 관 끝에 고인 액이 닫는 걸음에 밸브 위로 옮겨 그려졌다 — 가벼움 관 길이의 9.5 %, 새 디자인은 밸브 아래 줄기 67 % · 관 끝 고임 9.6 %가 한 프레임에 사라짐).
       갈 곳 없는 유출 관(유출 밸브 열림)은 닫힌 자리를 관 끝으로 보고 ① ②를 같이 세고, 유출 밸브를 닫은 동안은 밸브 아래 관 끝에 갇힌 액의 위 끝도 ②로 견준다.
       ①에는 유출이 0(0.05 kg/h 아래)인데 갈 곳 없는 유출 관의 흐름 표시가 켜지는 걸음도 센다(v109 ~ v153: 유출 밸브를 다시 열면 관 시작에서 새 줄기가 내려왔다).
    ④ 초류 · 본류가 닫혀 있고 유출이 0인 동안 유출 관 속 액(밸브 앞 고임 + 관 끝 고임 · 갇힌 액 + 풀려나 내려가는 덩어리)의 합이 한 프레임에 관 길이의 0.05 % 넘게 는 걸음 0
       (앞 프레임에 흐르는 줄기가 없을 때만 센다 — 줄기가 멎으며 그 액이 고임이 되는 걸음은 뺀다). 풀려난 덩어리가 내려가던 프레임이 10개 이상 있어야 한다(시험이 그 걸음을 만듦).
   W3 · W5는 한 프레임에 크게 바뀐 곳만 세어, 길이 0에서 조금씩 길어지는 줄기와 밸브에서부터 제 빠르기로 차오르는 고인 액을 못 본다. v153까지 두 가지가 있었다(사용자 12-08 "지금 고치기"):
   다시 연 뒤 흐름 표시가 켜지기 전에 다시 닫는 걸음에 그려진 줄기 · 들어오는 유량이 없으면 길이 0인 줄기가 관 시작에 놓여 고인 액에 닿을 때까지 길어졌고(본류 관 길이의 6.7 % · 유출 관 2.9 %),
   풀려난 고인 액을 계산보다 빨리 빼 그려, 다시 닫으면 계산에 남은 고임까지 유량 없이 다시 차올랐다(초류 관 길이의 18 % · 유출 관 14 %).
   장면 '여닫기 새디자인 유량 없는 관': 유출 밸브를 닫아 둔 채 본류 밸브를 0.15 · 0.3 · 0.3 · 0.3 s만 열었다 닫고, 초류 밸브 앞에 액을 모은 뒤 유출 밸브를 닫고 초류 밸브를 0.3 s씩 세 번,
   유출 밸브 닫음 → 1차 냉매 밸브 닫음 뒤 유출 밸브를 0.3 s씩 네 번 열었다 닫는다.
   읽는 것: 새 디자인의 닫힌 밸브 앞 줄기 상태(DSF.Ls[k].kf · kfF) · 그 프레임에 내보낸 관 상태(DSF.pr.liq — 고인 구간 위 끝 · 그 위 줄기 · 조각) · 고임을 채우는 계산 유량(FILL[k].plug.qin) · 유출 PR.Dkg.
   시험이 그 걸음을 만들었는지도 센다(남겨 둔 기록이 있고 그려진 줄기가 없이 다시 닫은 횟수 · 유량 없이 다시 닫은 걸음에 계산 고임이 남아 있던 횟수).
장면은 화면 조작(운전 패널 단추 · 밸브 줄 단추 · 스팀 게이지 · 화면 종류 고르기 · 빨리 감기)으로만 상태를 만들고 계산 상태는 읽기만 한다."""
import json
from 점검_막힌끝 import BOOTZ, _jump, _vb, _set

SAMP = r"""(()=>{const D=window.__dt;window.__evt='start';const J=window.__J={hits:[],mx:{},n:0,dts:[],mis:[],nmis:0,err:null,stop:0,sc:{},shits:[],lj:[],lmx:{},accel:(document.getElementById('accel')||{}).value,look:(D.DS&&D.DS.on)?'design':('lite/'+D.STYLE)};
const norm=(ivs,L)=>{const a=ivs.filter(v=>v[1]>v[0]+1e-9).map(v=>[v[0]/L,v[1]/L]).sort((x,y)=>x[0]-y[0]),o=[];for(const v of a){const l=o[o.length-1];if(l&&v[0]<=l[1]+1e-4)l[1]=Math.max(l[1],v[1]);else o.push([v[0],v[1]])}return o};
const sub=(A,B)=>{const o=[];for(const a of A){let s=a[0];for(const b of B){if(b[1]<=s)continue;if(b[0]>=a[1])break;if(b[0]>s)o.push([s,Math.min(a[1],b[0])]);s=Math.max(s,b[1]);if(s>=a[1])break}if(s<a[1])o.push([s,a[1]])}return o};
const r4=(ivs)=>ivs.map(v=>[+v[0].toFixed(4),+v[1].toFixed(4)]);
const oldIv=(f)=>{const ivs=[],fl0=!f.want&&f.dr?Math.max(f.tail,f.dr.t||0):f.tail,fh=f.want&&f.fv!=null?Math.min(f.head,f.fv):f.head;if(fh>fl0+1e-6)ivs.push([fl0,fh]);for(const p of f.pls||[])ivs.push([p[0],p[1]]);return ivs};
const mesh=(k,f,ivs)=>{ /* 가벼움: 토막마다 상태에서 나와야 할 구간들과 실제 덧관(보임 · 자르는 면 사이 길이)을 견준다 */
  for(let si=0;si<f.segs.length;si++){const s=f.segs[si],sa=s.s0,sb=s.s0+s.L,ex=[];for(const iv of ivs){const lo=Math.max(sa,iv[0]),hi=Math.min(sb,iv[1]);if(hi>lo+1e-6)ex.push([lo-sa,hi-sa])}
    const ovs=[{ov:s.ov,pl:s.om.clippingPlanes}].concat((s.x||[]).filter(x=>x).map(x=>({ov:x.ov,pl:x.pl}))).filter(o=>o.ov.visible);
    let bad=null;if(ovs.length!==Math.min(ex.length,6))bad='n '+ovs.length+'≠'+ex.length;
    else for(let i=0;i<ovs.length&&i<5;i++){const e=ex[i],hf=e[1]>=s.L-1e-6?s.L+s.r*1.5:e[1],tf=e[0]<=1e-6?-s.r*1.5:e[0],len=ovs[i].pl[0].constant+ovs[i].pl[1].constant;if(Math.abs(len-(hf-tf))>2e-4){bad='len '+i+' '+len.toFixed(4)+'≠'+(hf-tf).toFixed(4);break}}
    if(bad){J.nmis++;if(J.mis.length<12)J.mis.push([window.__evt,k,si,bad])}}};
const strm=(st)=>{const u=st&&st.userData;return u&&u.top!=null?[Math.max(u.b||0,u.jb||0),u.ja==null?(u.a||0):Math.min(u.a||0,u.ja)]:null};
const snap=()=>{const o={},g={},sc={},F=D.FILL||{},des=!!(D.DS&&D.DS.on);
 for(const k in F){const f=F[k];if(!f||!(f.Ltot>0))continue;const ivs=D.fillAllIvs?D.fillAllIvs(f):oldIv(f);o['L.'+k]=norm(ivs,f.Ltot);g['L.'+k]=1/0.6;if(D.fillAllIvs&&!des&&D.STYLE!=='iso')mesh(k,f,ivs)}
 /* 떨어지는 줄기(받는 탱크 · 목관 끝): 위에서부터의 비율 [꼬리, 앞머리], 0.6 s에 전체 길이 */
 const V=D.VES;if(V&&!des&&D.STYLE!=='iso')for(const [nm,key] of [['sF','foreStream'],['sM','mainStream'],['sC','colStream']]){const st=V[key],ab=strm(st);if(!ab)continue;o['L.'+nm]=st.visible&&ab[1]>ab[0]?[[ab[0],ab[1]]]:[];g['L.'+nm]=1/0.6}
 /* 도면: 멈춘 액 선(점선 배열에서 읽은 구간) ∪ 흐름 점을 찍는 구간(흐름이 켜진 관 — 관 채움의 흐르는 구간). 음수가 든 점선 배열은 브라우저가 버리고 관 전체를 실선으로 그리므로 따로 센다(J.nneg) */
 const neg=(e)=>{const t=(e.style&&e.style.strokeDasharray)||e.getAttribute('stroke-dasharray')||'';return !!t&&t.split(/[ ,]+/).some(x=>parseFloat(x)<0)};
 const Q=D.PID2;if(Q&&Q.hold&&Q.root&&!Q.root.hidden){for(const k in Q.hold){const Hh=Q.hold[k],ivs=[];let raw=false;for(const pt of Hh.parts){const fe=pt.fe;if(fe&&neg(fe.el))J.nneg=(J.nneg||0)+1;if(fe&&fe.on){if(Array.isArray(fe.clip)){for(const c of fe.clip)ivs.push([pt.off+c[0],pt.off+c[1]])}else raw=true}
   if(pt.el.getAttribute('display')==='none')continue;if(neg(pt.el))J.nneg=(J.nneg||0)+1;const da=(pt.el.getAttribute('stroke-dasharray')||'').split(/[ ,]+/).map(Number);let pos=0;for(let i=1;i+1<da.length;i+=2){pos+=da[i];ivs.push([pt.off+pos,pt.off+pos+da[i+1]]);pos+=da[i+1]}}
   /* 환류 관의 U자 구간은 멈춘 액 선에서 빼고 U자 액봉 선(따로 그림)이 그린다 → 그 선의 구간을 환류 관 길이로 옮겨 더한다 */
   const us=Q.dyn&&Q.dyn.useal;if(k==='R'&&Hh.seal&&Q.ug&&us&&us.classList.contains('on')){if(neg(us))J.nneg=(J.nneg||0)+1;const da=(us.getAttribute('stroke-dasharray')||'').split(/[ ,]+/).map(Number),sc=(Hh.seal[1]-Hh.seal[0])/Math.max(1e-9,Q.ug.s1);let pos=0;for(let i=1;i+1<da.length;i+=2){pos+=da[i];ivs.push([Hh.seal[0]+pos*sc,Hh.seal[0]+(pos+da[i+1])*sc]);pos+=da[i+1]}}
   if(raw){o['P.'+k]=null;continue}
   let gl=null;if(Hh.vc!=null){const cr=Hh.cor,ic=cr.indexOf(Hh.vc);if(ic>0&&ic+1<cr.length){const hw=Math.min(34,0.45*(cr[ic]-cr[ic-1]),0.45*(cr[ic+1]-cr[ic]));gl=[(Hh.vc-hw)/Hh.L,(Hh.vc+hw)/Hh.L]}}
   /* 도면: 밸브 기호(나비넥타이, 관을 ±34 덮음)가 멈춘 액 선 위에 그려진다 → 기호 밑 구간은 보이지 않으므로 견주기에서 뺀다 */
   o['P.'+k]=gl?sub(norm(ivs,Hh.L),[gl]):norm(ivs,Hh.L);g['P.'+k]=1/0.6}}
 if(des&&D.DSF&&D.DSF.L){const G=D.DSF,u0=G.u||1,pl=(G.pr&&G.pr.liq)||{},se=G.sU&&G.sU.on?pl.seal:null;
  for(const k in G.L){if(k==='T2')continue;const L=G.L[k],ivs=[];for(const pt of L.parts){if(!pt.ms.visible)continue;const u=pt.mt.uniforms,a0=Math.max(0,u.uTail.value),a1=Math.min(pt.len,u.uHead.value);if(a1>a0+1e-6)ivs.push([pt.off+a0,pt.off+a1]);const b0=Math.max(0,u.uH0.value),b1=Math.min(pt.len,u.uH1.value);if(b1>b0+1e-6)ivs.push([pt.off+b0,pt.off+b1]);if(u.uH3){const e0=Math.max(0,u.uH2.value),e1=Math.min(pt.len,u.uH3.value);if(e1>e0+1e-6)ivs.push([pt.off+e0,pt.off+e1])}
    if(u.uG){const v=u.uG.value;for(let i=0;i<4;i++){const c0=Math.max(0,v[2*i]),c1=Math.min(pt.len,v[2*i+1]);if(c1>c0+1e-6)ivs.push([pt.off+c0,pt.off+c1])}}}
   const T=G.eb&&G.eb.t[k];if(T&&T.pc&&T.side&&G.eb.s[T.side].Y!=null&&T.ms[0].m.visible){const Y=G.eb.s[T.side].Y,c=T.c==null?T.s0:T.c;for(const p of T.pc){if(p.sb<=c)continue;const l=D.ebLen(p,Y);if(l>1e-6)ivs.push((p.st?p.yb>p.ya:p.fd>0)?[Math.max(c,p.sa),p.sa+l]:[Math.max(c,p.sb-l),p.sb])}}
   if(k==='R'&&se&&se.geo){ /* U자 액봉이 있는 환류 관: 고인 층이 줄기를 덮으면(줄기를 그리지 않음) 견주지 않는다. 닫힌 조절 밸브 앞에 남은 층은 관 시작 ~ 밸브 구간으로 센다 */
     if(se.Yin>=se.geo.invIn+0.98*se.hS){o['D.R']=null;continue}
     if(se.yup!=null&&se.yup>se.geo.invIn+1e-6&&se.geo.sV!=null)ivs.push([0,se.geo.sV])}
   o['D.'+k]=norm(ivs,L.len);g['D.'+k]=Math.max(1/1.2,0.7*u0/L.len)}
  if(pl.RD){const r=pl.RD,ivs=[],hd=r.h!=null?r.h:r.a;if(r.on&&hd>r.b)ivs.push([r.b,hd]);if(r.rm)ivs.push([r.rm[0],r.rm[1]]);for(const x of r.rms||[])ivs.push([x[0],x[1]]);o['D.RD']=norm(ivs,1);g['D.RD']=1/0.6}
  const V2=D.VES;if(V2)for(const [nm,key] of [['sF','foreStream'],['sM','mainStream']]){const ab=strm(V2[key]),p=pl[key];if(!ab||!p)continue;o['D.'+nm]=p.on&&ab[1]>ab[0]?[[ab[0],ab[1]]]:[];g['D.'+nm]=1/0.6}
  if(pl.neck)o['D.sC']=pl.neck.on?[[0,1]]:[],g['D.sC']=null;
  if(G.nk&&pl.neckF&&pl.neckF.h>0){const tf=Math.sqrt(2*pl.neckF.h/9.81);G.nk.forEach((s,i)=>{const a=s.ja!=null?s.ja:(G.njA||0),b=s.jb||0;o['D.nk'+i]=s.ms.visible&&a>b?[[b,a]]:[];g['D.nk'+i]=1/Math.max(0.02,tf)})}
  if(se&&se.geo){const d=2*se.geo.Ri,xr=Math.max(1e-6,se.geo.xo-se.geo.xe);sc['S.Yin']=[se.Yin/d,0.2];sc['S.Yout']=[se.Yout/d,0.2];sc['S.yT']=[se.yT>-1e8?se.yT/d:null,0.2,null,Math.max(4*se.geo.Ri,se.geo.yVp!=null?1.25*Math.abs(se.geo.invIn-se.geo.yVp)/0.8:0)/d];sc['S.pl']=[se.pl,null];sc['S.xh']=[(se.geo.xo-se.xh)/xr,null,se.ho/se.geo.Ri];sc['S.m']=[se.m/Math.max(1e-9,se.geo.mFull),null]}}
 /* v153 W5: 새 디자인 유출 · 초류 · 본류 관을 500칸으로 — 칸마다 모양(0 빔 · 1 흐르는 줄기 · 2 줄기 굵기 고인 액 · 3 가득 찬 단면, 겹치면 큰 수) */
 const lk={};if(des&&D.DSF&&D.DSF.pr&&D.DSF.pr.liq){const NL=500;for(const k of ['P','F','M']){const d=D.DSF.pr.liq[k];if(!d)continue;const v=new Uint8Array(NL),put=(x0,x1,c)=>{const i0=Math.max(0,Math.round(x0*NL)),i1=Math.min(NL,Math.round(x1*NL));for(let i=i0;i<i1;i++)if(c>v[i])v[i]=c};
   const a=d.a||[0,0];if(a[1]>a[0])put(a[0],a[1],1);for(const x of d.g||[])if(x[1]>x[0])put(x[0],x[1],1);for(const x of d.bs||[])if(x[1]>x[0])put(x[0],x[1],x[2]>=0.9?3:x[2]<0?2:3);lk[k]=v}}
 /* v154 W6: 새 디자인 유출 · 초류 · 본류 관의 닫힌 밸브 앞 — 고인 액 위 줄기(S.kf) · 들어오는 유량 표시(S.kfF) · 남겨 둔 기록 · 고인 액 위 끝(가득 찬 구간 가운데 밸브에 붙은 것의 시작) · 그 위에 그려진 줄기/조각이 있는가 · 들어오는 계산 유량이 있는가 */
 const gh={};if(des&&D.DSF&&D.DSF.Ls){const G=D.DSF,pq=(G.pr&&G.pr.liq)||{},dk=(D.PR&&D.PR.Dkg)||0,nn=D.VLV.F===false&&D.VLV.M===false;for(const k of ['P','F','M']){const S=G.Ls[k],L=G.L[k],d=pq[k];if(!S||!L||!d)continue;
   const dead=k==='P'&&D.VLV.P!==false&&nn,c=D.VLV[k]===false||dead,vv=G.vS&&G.vS[k]!=null?G.vS[k]/L.len:null,vn=dead?1:(D.VLV[k]===false?vv:null),kf=S.kf&&S.rm&&S.rm.indexOf(S.kf)>=0&&S.kf[1]>S.kf[0]+1e-9?[S.kf[0]/L.len,S.kf[1]/L.len]:null;let tp=null,ab=false,t2=null,ab2=false,m8=null;
   if(vn!=null){tp=vn;for(const x of d.bs||[])if(x[2]>=0&&x[1]>x[0]+1e-9&&x[1]>=vn-3e-3&&x[0]<tp)tp=x[0];
     const a=d.a||[0,0];if(a[1]>a[0]+1e-6&&a[0]<tp-1e-4)ab=true;for(const x of d.g||[])if(x[1]>x[0]+1e-6&&x[0]<tp-1e-4)ab=true;for(const x of d.bs||[])if(x[1]>x[0]+1e-6&&x[1]<tp-1e-4)ab=true;/* v154e: 본류 밸브 위 데드 레그는 유출 관 줄기가 분기에 닿아 있는 동안 찬다(v142 표시 규칙) — 윗관에서 들어오는 액 */if(k==='M'&&D.VLV.P!==false&&D.VLV.F!==false&&pq.P){const aP=pq.P.a||[0,0];if(aP[1]>aP[0]+1e-6&&aP[1]>=1-3e-3)ab=true;for(const x of pq.P.g||[])if(x[1]>x[0]+1e-6&&x[1]>=1-3e-3)ab=true}}
   const F9=D.FILL&&D.FILL[k],qin=F9&&F9.plug?(F9.plug.qin||0):0,sn=F9&&F9.sV>0&&F9.Ltot>0?F9.sV/F9.Ltot:null,kb=sn!=null&&vv!=null?(1-vv)/(1-sn):1;
    /* v154 r3: 갈 곳 없는 유출 관의 밸브를 닫은 동안 — 밸브 아래 관 끝에 갇힌 액의 위 끝(t2), 밸브와 그 위 끝 사이에 그려진 줄기 · 조각이 있는가(ab2) */
    if(k==='P'&&D.VLV.P===false&&nn&&vv!=null){t2=1;for(const x of d.bs||[])if(x[2]>=0&&x[1]>x[0]+1e-9&&x[1]>=1-3e-3&&x[0]>=vv-1e-4&&x[0]<t2)t2=x[0];
      const a=d.a||[0,0];if(a[1]>a[0]+1e-6&&a[1]>vv+1e-4&&a[0]<t2-1e-4)ab2=true;for(const x of d.g||[])if(x[1]>x[0]+1e-6&&x[1]>vv+1e-4&&x[0]<t2-1e-4)ab2=true}
    /* v154 r3: 모델(관 채움)의 유출 관 속 액 — 밸브 앞 고임 + 관 끝 고임 · 갇힌 액 + 풀려나 내려가는 덩어리(가득 찬 단면), 흐르는 줄기 길이 · 흐름 표시 */
    if(k==='P'&&F9&&F9.Ltot>0){let sl=0,th=0;for(const r of F9.rm||[]){if(r[4])sl+=Math.max(0,r[1]-r[0]);else th+=Math.max(0,r[1]-r[0])}const st=Math.max(0,F9.head-Math.max(F9.tail,F9.dr?F9.dr.t||0:0));
      m8={tot:((F9.plug?F9.plug.L:0)+(F9.dz?F9.dz.L:0)+sl)/F9.Ltot,sl:sl/F9.Ltot,th:th/F9.Ltot,st:st/F9.Ltot,nn:nn,dk:dk,w:F9.want?1:0,po:D.VLV.P!==false}}
   gh[k]={c:c,kf:kf,fed:!!S.kfF,rec:S.kUv!=null&&(S.kgn||0)>0,tp:tp,ab:ab,src:qin>0.3||((k==='P'||D.VLV.P!==false)&&dk>0.3),pl:F9&&F9.plug&&F9.Ltot>0?F9.plug.L/F9.Ltot:0,kk:dead?kb:(sn!=null&&vn!=null?vn/sn:1),t2:t2,ab2:ab2,dz:F9&&F9.dz&&F9.Ltot>0?F9.dz.L/F9.Ltot:0,k2:kb,m8:m8}}}
 return [o,g,sc,lk,gh]};
let last=performance.now(),prev=null,psc=null;const tick=()=>{const now=performance.now(),dt=(now-last)/1000;last=now;try{const [cur,g,sc,lk,gh]=snap();J.n++;if(J.dts.length<20000)J.dts.push(+dt.toFixed(4));
  if(prev&&dt>0&&dt<0.25){for(const k in cur){const A=prev[k],B=cur[k];if(!A||!B||g[k]==null)continue;const lim=1.3*g[k]*(dt+(J.pdt||0))+0.006;
    for(const [kind,S] of [['+',sub(B,A)],['-',sub(A,B)]])for(const c of S){const len=c[1]-c[0];if(!J.mx[k]||len>J.mx[k][0])J.mx[k]=[+len.toFixed(4),+dt.toFixed(4),window.__evt,kind];
      if(len>lim&&J.hits.length<600)J.hits.push([+(now/1000).toFixed(3),+dt.toFixed(4),window.__evt,k,kind,r4([c])[0],+len.toFixed(4),+lim.toFixed(4),r4(A),r4(B),+(D.PR.t/3600).toFixed(4),k[1]==='.'&&k[0]!=='L'&&cur['L.'+k.slice(2)]?r4(cur['L.'+k.slice(2)]):null])}}
   /* 값 하나짜리(액면 높이 등): 한 프레임에 바뀐 크기의 최댓값을 적고, 한계가 있는 것만 뜀으로 센다 */
   if(psc)for(const k in sc){const a=psc[k],b=sc[k];if(!a||!b||a[0]==null||b[0]==null)continue;const dv=Math.abs(b[0]-a[0]);if(!J.sc[k]||dv>J.sc[k][0])J.sc[k]=[+dv.toFixed(4),+dt.toFixed(4),window.__evt,+a[0].toFixed(4),+b[0].toFixed(4),a[2]!=null?+a[2].toFixed(3):null];
     if(b[1]!=null&&dv>Math.max(b[1],b[1]*(dt+(J.pdt||0))/0.07,b[3]!=null?1.3*b[3]*(dt+(J.pdt||0)):0)&&J.shits.length<200)J.shits.push([window.__evt,k,+a[0].toFixed(4),+b[0].toFixed(4),+dt.toFixed(4)])}}
  /* v153 W5: 같은 모양에서 같은 모양으로 바뀐 이어진 칸 — 길이가 W3과 같은 허용 길이를 넘으면 센다 */
  if(J.plk&&dt>0&&dt<0.25)for(const k in lk){const A=J.plk[k],B=lk[k],gk=g['D.'+k];if(!A||!B||gk==null)continue;const NL=B.length,lim=1.3*gk*(dt+(J.pdt||0))+0.006;let j=0;
    while(j<NL){if(A[j]!==B[j]){const p0=A[j],p1=B[j],j0=j;while(j<NL&&A[j]===p0&&B[j]===p1)j++;const len=(j-j0)/NL;if(!J.lmx[k]||len>J.lmx[k][0])J.lmx[k]=[+len.toFixed(4),+dt.toFixed(4),window.__evt,p0+'>'+p1];
      if(len>lim&&J.lj.length<300)J.lj.push([window.__evt,k,p0+'>'+p1,+(j0/NL).toFixed(3),+len.toFixed(4),+lim.toFixed(4),+dt.toFixed(4)])}else j++}}
  J.plk=lk;
  /* v154 W6 ①: 닫힌 밸브 앞에서 들어오는 유량 없이 새로 생긴 줄기(앞 프레임에 줄기가 없었고, 새 줄기 자리에 앞 프레임에 그려진 액이 없음) — 그 줄기가 사라질 때까지 가장 긴 길이와 프레임 수도 적는다.
     ②: 닫힌 밸브 앞 고인 액 위 끝이 올라갔는데 들어오는 유량이 없고 앞 프레임 · 이 프레임 모두 그 위에 그려진 줄기 · 조각이 없음 — 이어진 걸음을 한 묶음으로 가장 크게 오른 길이를 적는다 */
  if(J.pgh&&prev&&dt>0&&dt<0.25)for(const k in gh){const A=J.pgh[k],B=gh[k];if(!A||!B)continue;
    if(B.c&&!A.c&&A.rec&&!A.kf&&!B.fed){J.g6c=(J.g6c||0)+1;if((J.g6e=J.g6e||[]).length<12)J.g6e.push(window.__evt)}   /* 시험이 그 걸음을 만들었다: 다시 연 뒤 흐름 표시가 켜지기 전 · 그려진 줄기 · 들어오는 유량 없이 다시 닫음 */
    if(B.c&&B.kf&&!B.fed&&!A.kf){const len=B.kf[1]-B.kf[0],fr=sub([B.kf],prev['D.'+k]||[]).reduce((t,v)=>t+v[1]-v[0],0);
      if(fr>=len-1e-7){J.g6n=(J.g6n||0)+1;(J.g6l=J.g6l||{})[k]=1;if((J.g6=J.g6||[]).length<40)J.g6.push([window.__evt,k,[+B.kf[0].toFixed(5),+B.kf[1].toFixed(5)],+dt.toFixed(4)])}}
    if(J.g6l&&J.g6l[k]){if(B.kf&&!B.fed){const len=B.kf[1]-B.kf[0];if(!(J.g6x>=len))J.g6x=+len.toFixed(5);J.g6f=(J.g6f||0)+1}else J.g6l[k]=0}
    const P7=J.g7p||(J.g7p={});if(B.c&&!A.c)P7[k]=3;if(P7[k]>0){if(!B.c)P7[k]=0;else if(!B.src&&B.pl>1e-3){J.g7c=(J.g7c||0)+1;P7[k]=0}else P7[k]--}   /* 시험이 그 걸음을 만들었다: 유량 없이 다시 닫은 걸음에 계산 고임이 남아 있음 */
    const Q7=J.g7q||(J.g7q={});if(A.c&&B.c&&A.tp!=null&&B.tp!=null&&!A.ab&&!B.ab&&B.tp<=A.tp+1e-6){const q=Q7[k]||(Q7[k]={r:0,g:0,h:0});q.r+=A.tp-B.tp;q.g+=Math.max(0,(B.pl-A.pl)*(B.kk||1));const un=q.r-q.g;   /* 닫혀 있고 위에 줄기 · 조각이 없는 동안: 고인 액 위 끝이 올라간 길이(q.r)와 계산 고임이 는 길이(q.g · 새 디자인 길이로)를 모아 견준다 */
      if(B.tp<A.tp-1e-5&&un>3e-4){J.g7n=(J.g7n||0)+1;if(!(J.g7x>=un))J.g7x=+un.toFixed(5);if(!q.h&&(J.g7=J.g7||[]).length<40)J.g7.push([window.__evt,k,+A.tp.toFixed(5),+B.tp.toFixed(5),+dt.toFixed(4),+q.g.toFixed(5)]);q.h=1}}else Q7[k]=null;
    /* v154 r3 ② 관 끝에 갇힌 액(유출 밸브 닫힘 · 초류 · 본류 닫힘): 밸브 아래에 그려진 줄기 · 조각이 없는데 그 위 끝이 계산(f.dz)이 는 것보다 더 올라간 걸음 */
    const Q9=J.g9q||(J.g9q={});if(A.t2!=null&&B.t2!=null&&!A.ab2&&!B.ab2&&B.t2<=A.t2+1e-6){const q=Q9[k]||(Q9[k]={r:0,g:0,h:0});q.r+=A.t2-B.t2;q.g+=Math.max(0,(B.dz-A.dz)*(B.k2||1));const un=q.r-q.g;
      if(B.t2<A.t2-1e-5&&un>3e-4){J.g7n=(J.g7n||0)+1;if(!(J.g7x>=un))J.g7x=+un.toFixed(5);if(!q.h&&(J.g7=J.g7||[]).length<40)J.g7.push([window.__evt,k+' 관 끝',+A.t2.toFixed(5),+B.t2.toFixed(5),+dt.toFixed(4),+q.g.toFixed(5)]);q.h=1}}else Q9[k]=null;
    /* v154 r4 ⑤ 풀려난 고인 액(가득 찬 단면 덩어리)은 내려가며 줄기만 한다 — 그 길이가 한 걸음에 늘었는데 고임이 그만큼 줄지 않았으면(합도 같이 늚) 유량 없이 생긴 액이다(끊겨 남은 가는 줄기가 덩어리에 합쳐져 가득 찬 액이 됨). 시험이 그 걸음을 만들었는지: 풀려난 덩어리와 끊겨 남은 가는 줄기가 같이 있던 프레임 수 */
    if(A.m8&&B.m8){if(B.m8.sl>1e-4&&B.m8.th>1e-4)J.g10c=(J.g10c||0)+1;const s8=B.m8.sl-A.m8.sl,d9=B.m8.tot-A.m8.tot;if(s8>5e-4&&d9>5e-4){J.g10n=(J.g10n||0)+1;if(!(J.g10x>=s8))J.g10x=+s8.toFixed(5);if((J.g10=J.g10||[]).length<40)J.g10.push([window.__evt,+A.m8.sl.toFixed(5),+B.m8.sl.toFixed(5),+dt.toFixed(4)])}}
    if(A.m8&&B.m8&&A.m8.nn&&B.m8.nn&&A.m8.dk<0.05&&B.m8.dk<0.05){
      /* ① 유출이 0인데 갈 곳 없는 유출 관의 흐름 표시가 켜진 걸음 = 유량 없이 생긴 줄기(v109 ~ v153: 유출 밸브를 다시 열면 관 시작에서 새 줄기가 내려왔다) */
      if(B.m8.po&&!A.m8.w&&B.m8.w){J.g6n=(J.g6n||0)+1;if((J.g6=J.g6||[]).length<40)J.g6.push([window.__evt,k+' 흐름 표시 켜짐',[+B.m8.st.toFixed(5),+B.m8.dk.toFixed(3)],+dt.toFixed(4)])}
      /* ④ 유출 관 속 액의 합이 유량 없이 는 걸음(앞 프레임에 흐르는 줄기가 없을 때만 — 줄기가 멎으며 고임이 되는 걸음은 뺀다). 시험이 그 걸음을 만들었는지: 풀려난 덩어리가 내려가던 프레임 수 */
      if(A.m8.st<1e-4){J.g8f=(J.g8f||0)+1;if(B.m8.sl>1e-4)J.g8c=(J.g8c||0)+1;const d8=B.m8.tot-A.m8.tot;if(!(J.g8x>=d8))J.g8x=+d8.toFixed(5);
        if(d8>5e-4){J.g8n=(J.g8n||0)+1;if((J.g8=J.g8||[]).length<40)J.g8.push([window.__evt,+A.m8.tot.toFixed(5),+B.m8.tot.toFixed(5),+dt.toFixed(4)])}}}}
  J.pgh=gh;
  prev=cur;psc=sc;J.pdt=dt}catch(e){J.err=String(e&&e.stack||e)}if(!J.stop)requestAnimationFrame(tick)};requestAnimationFrame(tick);return 'sampler on'})()"""
DUMP = ("(()=>{const J=window.__J;J.stop=1;const d=J.dts.slice().sort((a,b)=>a-b);return JSON.stringify({n:J.n,nh:J.hits.length,hits:J.hits.slice(0,8).map(h=>[h[2],h[3],h[4],h[5],h[6],h[7],h[1]]),mx:J.mx,nmis:J.nmis,mis:J.mis.slice(0,6),"
        "sc:J.sc,nsh:J.shits.length,nneg:J.nneg||0,shits:J.shits.slice(0,8),lj:(J.lj||[]).length,ljs:(J.lj||[]).slice(0,8),lmx:J.lmx||{},g6n:J.g6n||0,g6:(J.g6||[]).slice(0,6),g6c:J.g6c||0,g6e:J.g6e||[],g6x:J.g6x||0,g6f:J.g6f||0,g7n:J.g7n||0,g7:(J.g7||[]).slice(0,6),g7c:J.g7c||0,g7x:J.g7x||0,g8n:J.g8n||0,g8:(J.g8||[]).slice(0,6),g8c:J.g8c||0,g8x:J.g8x||0,g8f:J.g8f||0,g10n:J.g10n||0,g10:(J.g10||[]).slice(0,6),g10c:J.g10c||0,g10x:J.g10x||0,err:J.err,accel:J.accel,look:J.look,dtm:d.length?d[d.length>>1]:null,dtx:d.length?d[d.length-1]:null})})()")
FREE = ["eval", "(()=>{const b=document.querySelector('button[data-op=\"free\"]');if(b){b.click();return 'free click'}window.__dt.opSetMode('free');return 'free call'})()"]
SEALW = "(async()=>{const D=window.__dt;for(let i=0;i<9000;i++){const m=(D.PR.sealM||0)/Math.max(1e-9,D.CUR.holdC||0);if(m>%s)break;await new Promise(r=>setTimeout(r,50))}return 'seal '+((D.PR.sealM||0)/Math.max(1e-9,D.CUR.holdC||0)).toFixed(3)+' t '+(D.PR.t/3600).toFixed(3)})()"

def _ev(name): return ["eval", "window.__evt=%s;1" % json.dumps(name, ensure_ascii=False)]
def _tv(k, want, w): return [_ev(("%s 열림 %d" if want else "%s 닫힘 %d") % (k, w)), _vb(k, want), ["wait", w]]
def _start():
    return list(BOOTZ) + [FREE, ["wait", 1200], ["eval", "window.__dt.steamSet(100,true);1"], ["wait", 800], _vb("R", True), ["wait", 300], _vb("P", True), ["wait", 300], _vb("F", True), ["wait", 300], _vb("M", False), ["wait", 800]]
def _seq(tag, iso=False):
    """수동 · 스팀 100 % · 초류로 받는 상태(1.2 h)에서 밸브를 느리게(8 s · 6 s) · 빠르게(0.3 ~ 2.5 s) · 연달아(0.2 s) 닫고 연다. 초류 ↔ 본류 전환과 받는 탱크 밸브가 둘 다 닫힌 경우도 넣는다"""
    a = _start() + _jump(1.2, 6000)
    if iso: a += [_set("style3d", "iso"), ["wait", 1500]]
    a += [["eval", SAMP], ["wait", 2500]]
    for k in ("F", "P", "R"):
        a += _tv(k, False, 8000) + _tv(k, True, 6000)
        for w in (300, 600, 1000, 1600, 2500): a += _tv(k, False, w) + _tv(k, True, w)
        a += [["wait", 4000]]
        for i in range(3): a += _tv(k, False, 200) + _tv(k, True, 200)
        a += [["wait", 5000]]
    a += _tv("M", True, 2500) + _tv("F", False, 900) + _tv("F", True, 900) + _tv("M", False, 2500) + _tv("M", True, 600) + _tv("M", False, 4000)
    a += _tv("F", False, 5000) + _tv("F", True, 700) + _tv("F", False, 700) + _tv("F", True, 5000)
    a += _tv("M", True, 400) + _tv("F", False, 3000) + _tv("F", True, 400) + _tv("M", False, 4000)
    # v153c: 오래 닫아 고인 액이 관 시작까지 찬 뒤 0.3 s만 열고 다시 닫는다(흐름 표시가 켜지기 전 — 줄기가 고인 액에 다 잠겨 남은 줄기가 없음).
    #  v153 12-05 00:54 빌드(배포 전)의 느린 화면 연속 캡처에서 찾음: 다시 닫는 걸음에 초류 관 시작 ~ 고인 액 위 끝(관 길이의 25 %)이 한 번에 줄기로 생겼다
    for k in ("F", "P"): a += _tv(k, False, 6000) + _tv(k, True, 300) + _tv(k, False, 2000) + _tv(k, True, 4000)
    a += [_ev("끝"), ["wait", 600], tag("w_res", DUMP)]
    return a
def _seal(tag):
    """U자 액봉이 차는 동안(기본 배속으로 계산 액봉이 가득 찬 양의 2 %를 넘을 때까지 간 뒤 1배속): 환류 관의 줄기가 보이는 구간에서 환류 밸브를 여닫는다"""
    a = _start() + [["eval", SEALW % "0.02"], _set("accel", "1"), ["wait", 600], ["eval", SAMP], ["wait", 1500]]
    for w in (2500, 300, 600, 1000, 1600, 200, 200): a += _tv("R", False, w) + _tv("R", True, w)
    a += [["wait", 3000]] + _tv("P", False, 600) + _tv("P", True, 600) + _tv("R", False, 400) + _tv("R", True, 3000)
    a += [_ev("끝"), ["wait", 600], tag("w_res", DUMP), tag("w_seal", "(()=>{const D=window.__dt;return JSON.stringify({m:+((D.PR.sealM||0)/Math.max(1e-9,D.CUR.holdC||0)).toFixed(3),t:+(D.PR.t/3600).toFixed(3)})})()")]
    return a
FX = r"""(()=>{const D=window.__dt;window.__fx=(k,ms)=>{const b=document.querySelector('#valves button[data-v="'+k+'"]');let i=0,t0=0;window.__fxDone=0;
 const f=()=>{if(i===0){window.__evt=k+' 잠깐 열림 '+ms;t0=performance.now();if(D.VLV[k]===false)b.click()}else if(performance.now()-t0>=ms){window.__evt=k+' 다시 닫힘 '+ms;if(D.VLV[k]!==false)b.click();window.__fxDone=1;return}i++;requestAnimationFrame(f)};requestAnimationFrame(f);return 1};return 'fx on'})()"""
NF_NM = "여닫기 새디자인 유량 없는 관"
def _nofl(tag):
    """v154 W6: 초류로 받는 상태(1.2 h)에서 ① 유출 밸브를 닫아 본류 관으로 들어오는 유량을 끊고 본류 밸브를 0.15 · 0.3 · 0.3 · 0.3 s만 열었다 닫는다
    ② 유출 밸브를 다시 열고 초류 밸브를 3 s 닫아 밸브 앞에 액을 모은 뒤(초류 · 본류가 다 닫혀 유출 관 끝에도 액이 고인다) 유출 밸브를 닫아 들어오는 유량을 끊고(6 s) 초류 밸브를 0.3 s씩 세 번 열었다 닫는다
       → 갈 곳 없는 채로 유출 밸브를 2.5 s 열었다 닫는다
       → 초류로 다시 받다가 초류 밸브 닫음 → 0.4 s 뒤 유출 밸브 닫음(줄어드는 유출이 밸브 앞을 채운다) → 유출 밸브를 0.3 s · 2.5 s 열었다 닫는다
       → 초류로 다시 받다가 유출 밸브 닫음 → 초류 밸브 닫음(관 끝은 빔) → 갈 곳 없는 채로 유출 밸브를 3 s 열었다 닫는다
       → 초류로 다시 받다가 초류 밸브 닫음(유출 밸브는 열림 — 관 끝에 액이 고인다) → 본류 밸브를 0.15 · 0.3 · 0.3 · 0.3 s 열었다 닫는다(사이 2.6 ~ 4.2 s — 줄어드는 유출의 줄기가 빠지는 중에 다시 연다)
    ③ 초류 · 유출 밸브를 열었다가 유출 밸브를 닫고 1차 냉매 밸브를 닫아 응축액을 멈춘 뒤(9 s) 유출 밸브를 0.3 s씩 네 번 열었다 닫는다.
    한 프레임에 열고 그 시간이 지난 첫 프레임에 닫는다(밸브 줄 단추를 페이지 안에서 누름) — 다시 연 뒤 흐름 표시가 켜지기 전(0.5 s 안)에 다시 닫는 걸음"""
    a = _start() + _jump(1.2, 6000) + [["eval", SAMP], ["eval", FX], ["wait", 2500]]
    a += _tv("P", False, 3000)
    for ms in (150, 300, 300, 300): a += [["eval", "window.__fx(%s,%d)" % (json.dumps("M"), ms)], ["until", "window.__fxDone===1", 60000], ["wait", 2500]]
    a += _tv("P", True, 4000) + _tv("F", False, 3000) + _tv("P", False, 6000)
    for ms in (300, 300, 300): a += [["eval", "window.__fx(%s,%d)" % (json.dumps("F"), ms)], ["until", "window.__fxDone===1", 60000], ["wait", 2500]]
    a += _tv("P", True, 2500) + _tv("P", False, 2500)   # 갈 곳 없는 채로(초류 · 본류 닫힘) 유출 밸브를 열었다 닫는다 — 밸브 앞 고임은 풀려 내려가고 관 끝에 갇힌 액은 그 자리에
    fx = lambda k, ms: [["eval", "window.__fx(%s,%d)" % (json.dumps(k), ms)], ["until", "window.__fxDone===1", 60000], ["wait", 2500]]
    # v154 r3 ㉮: 유출이 흐르는 중에 초류 밸브를 닫고(갈 곳 없음) 0.4 s 뒤 유출 밸브도 닫는다 — 줄어드는 유출이 유출 밸브 앞을 채운다. 유출이 0이 된 뒤 0.3 s만 열었다 닫고(풀려난 액은 밸브 아래로 내려가 관 끝에 갇힌다), 2.5 s 열었다 닫는다(새 줄기 없음 · 관 끝 액은 그 자리에)
    a += _tv("F", True, 3000) + _tv("P", True, 4000) + _tv("F", False, 400) + _tv("P", False, 5000) + fx("P", 300) + _tv("P", True, 2500) + _tv("P", False, 2000)
    # v154 r3 ㉯: 초류로 다시 받다가 유출 밸브를 먼저 닫아 밸브 앞을 채우고 초류 밸브를 닫는다(관 끝은 빔). 갈 곳 없는 채로 유출 밸브를 열면 밸브 앞 액이 빈 관 끝으로 내려가 고인다
    a += _tv("F", True, 3000) + _tv("P", True, 4000) + _tv("P", False, 3000) + _tv("F", False, 3000) + _tv("P", True, 3000) + _tv("P", False, 2000)
    # v154 r4 ㉰: 초류 밸브를 닫아 갈 곳 없게 하고(유출 밸브는 열림 — 관 끝에 액이 고인다) 본류 밸브를 잠깐씩 열었다 닫는다. 앞 여닫기 뒤 줄어드는 유출의 줄기가 빠지는 중에 다시 열면 그 나머지(가는 줄기)와 풀려난 관 끝 고임(가득 찬 단면)이 같이 내려간다 — 둘이 한 덩어리가 되어, 다시 닫을 때 가는 줄기 길이까지 고임이 되면 안 된다
    a += _tv("F", True, 3000) + _tv("P", True, 4000) + _tv("F", False, 6000)
    for ms, wt in ((150, 3400), (300, 4200), (300, 2600), (300, 3800)): a += [["eval", "window.__fx(%s,%d)" % (json.dumps("M"), ms)], ["until", "window.__fxDone===1", 60000], ["wait", wt]]
    a += _tv("F", True, 3000) + _tv("P", True, 4000) + _tv("P", False, 3000) + [_ev("1차 냉매 닫힘"), _vb("C1", False), ["wait", 9000]]
    for ms in (300, 300, 300, 300): a += [["eval", "window.__fx(%s,%d)" % (json.dumps("P"), ms)], ["until", "window.__fxDone===1", 60000], ["wait", 2500]]
    a += [_ev("끝"), ["wait", 600], tag("w_res", DUMP)]
    return a
SCN = (("W1", "여닫기 가벼움", "가벼움", "lite", ("L.F", "L.P", "L.R", "L.M", "L.RD")),
       ("W2", "여닫기 도면", "도면", "lite", ("P.F", "P.P", "P.R", "P.M")),
       ("W3", "여닫기 새디자인", "새 디자인", "design", ("D.F", "D.P", "D.M", "D.RD")),
       ("W4", "여닫기 새디자인 U자 액봉 차는 중", "새 디자인 · U자 액봉이 차는 동안", "design", ("D.R",)))
def scenarios(scen, tag):
    S = []
    for i, nm, _v, look, _need in SCN:
        acts = _seal(tag) if i == "W4" else _seq(tag, iso=(i == "W2"))
        s = scen(nm, acts, 1440, 900); s["look"] = look; S.append(s)
    s = scen(NF_NM, _nofl(tag), 1440, 900); s["look"] = "design"; S.append(s)   # v154 W6
    return S

def judge(g, add):
    for i, nm, view, look, need in SCN:
        r = g(nm, "w_res")
        if not r: continue
        mx = r.get("mx") or {}; hits = r.get("hits") or []; sh = r.get("shits") or []; sc = r.get("sc") or {}; n = r.get("n") or 0
        seen = [k for k in need if k in mx]; top = sorted(mx.items(), key=lambda kv: -kv[1][0])[:4]
        want_look = {"W1": "lite/hmi", "W2": "lite/iso"}.get(i, "design")
        ok = (r.get("err") is None and r.get("look") == want_look and n >= (600 if i == "W4" else 2500) and (r.get("nh") or 0) == 0 and (r.get("nmis") or 0) == 0 and (r.get("nsh") or 0) == 0 and (r.get("nneg") or 0) == 0 and len(seen) == len(need))
        val = (f"프레임 {n}개(간격 중앙값 {r.get('dtm')} s · 가장 긴 간격 {r.get('dtx')} s · 배속 {r.get('accel')} · 화면 {r.get('look')}) · 뜀 {r.get('nh')}곳"
               + (f"(첫 곳: {hits[0][0]} · {hits[0][1]} {hits[0][2]} 구간 {hits[0][3]} 길이 {hits[0][4]} > 허용 {hits[0][5]})" if hits else "")
               + " · 한 프레임에 가장 길게 바뀐 구간(관 길이 대비): " + (", ".join(f"{k} {v[0]}({v[2]})" for k, v in top) if top else "없음")
               + (f" · 음수가 든 점선 배열 {r.get('nneg') or 0}번" if i == "W2" else "")
               + (f" · 상태 ↔ 덧관 어긋남 {r.get('nmis')}곳" + (f"({r.get('mis')[0]})" if r.get("mis") else "") if i == "W1" else "")
               + (" · 액면이 한 프레임에 가장 크게 움직인 양(관 지름 대비): " + ", ".join(f"{k[2:]} {v[0]}" for k, v in sorted(sc.items()) if k in ("S.Yin", "S.Yout", "S.yT")) + f" · 액면 뜀 {r.get('nsh')}곳" + (f"({sh[0]})" if sh else "") if look == "design" else "")
               + f" · 바뀐 것이 읽힌 관 {seen}" + (f" · 오류 {r.get('err')}" if r.get("err") else ""))
        if i == "W4":
            m = g(nm, "w_seal") or {}; val += f" · 끝난 때 계산 액봉 {m.get('m')}(가득 = 1) · {m.get('t')} h"
        what = {"W1": "관 채움(흐르는 구간 ∪ 고인 구간 ∪ 끊겨 남은 조각)과 받는 탱크 · 목관 끝 줄기, 상태에서 나와야 할 구간 = 실제 덧관(보임 · 자르는 면)",
                "W2": "멈춘 액 선의 점선 구간 ∪ 흐름 점을 찍는 구간(밸브 기호가 덮는 자리는 뺌) · 음수가 든 점선 배열(브라우저가 버리고 관 전체를 실선으로 그림)",
                "W3": "관 속 액(줄기 · 고인 액 · 조각) · 끝 고임 · 분배 줄기 · 받는 탱크 줄기, U자 액봉 두 액면 · 티 액면",
                "W4": "환류 관의 줄기(고인 액에 덮이지 않은 구간) · 조각 · 닫힌 밸브 앞에 남은 층, U자 액봉 두 액면 · 티 액면"}[i]
        add(i, f"여닫기({view}): " + ("환류 · 유출 밸브를 0.2 ~ 3 s 간격으로" if i == "W4" else "초류 · 유출 · 환류 · 본류 밸브를 0.2 ~ 8 s 간격으로") + " 닫고 열 때 관 속 액이 한 프레임에 생기거나 사라지지 않는다(사용자 12-02 '액이 배관에 갑자기생기거나하는건 절대있으면안되는건데') — 프레임마다 그려진 구간을 앞 프레임과 견줘, 새로 그려지거나 지워진 한 구간이 그 관의 가장 빠른 표시 빠르기로 갈 수 있는 길이를 넘는 곳 0. 읽는 것: " + what,
            bool(ok), val,
            "한 구간 길이 ≤ 1.3 × 빠르기 × (프레임 간격 + 앞 프레임 간격) + 관 길이의 0.6 %(가벼움 · 도면 = 관 길이 ÷ 0.6 s, 새 디자인 = max(관 길이 ÷ 1.2 s, 0.7 u/s), 줄기 = 전체 ÷ 0.6 s)"
            + (" · 상태 ↔ 덧관 어긋남 0" if i == "W1" else "") + (" · 음수가 든 점선 배열 0" if i == "W2" else "") + (" · 액면 움직임 ≤ 관 지름의 20 %(프레임이 35 ms보다 길면 비례해 넓힘) · 티 액면은 그 표시 빠르기(관 지름 1배 0.5 s, 막힌 다리가 차고 빠질 때 다리 길이 ÷ 0.8 s의 1.25배)로 두 프레임 간격에 갈 수 있는 거리의 1.3배까지도 허용" if look == "design" else "")
            + f" · 관 {list(need)}에서 바뀐 것이 읽힘(시험이 실제로 여닫음) · 프레임 ≥ {600 if i == 'W4' else 2500} · 화면 = {want_look}")
    # v153 W5: 새 디자인 · 모양(W3 장면의 표본)
    r = g("여닫기 새디자인", "w_res")
    if r:
        NM = {"0": "빔", "1": "흐르는 줄기", "2": "줄기 굵기 고인 액", "3": "가득 찬 단면"}
        pr = lambda t: " → ".join(NM.get(c, c) for c in str(t).split(">"))
        lmx = r.get("lmx") or {}; lj = r.get("ljs") or []; n = r.get("n") or 0
        seen = [k for k in ("P", "F", "M") if k in lmx]
        ok = r.get("err") is None and r.get("look") == "design" and n >= 2500 and r.get("lj") == 0 and len(seen) == 3
        val = (f"프레임 {n}개 · 모양이 한 프레임에 크게 바뀐 곳 {r.get('lj')}곳"
               + (f"(첫 곳: {lj[0][0]} · {lj[0][1]} {pr(lj[0][2])} 자리 {lj[0][3]} 길이 {lj[0][4]} > 허용 {lj[0][5]})" if lj else "")
               + " · 관마다 한 프레임에 가장 길게 바뀐 이어진 칸(관 길이 대비): " + (", ".join(f"{k} {v[0]}({v[2]} · {pr(v[3])})" for k, v in sorted(lmx.items())) if lmx else "없음")
               + f" · 바뀐 것이 읽힌 관 {seen}" + (f" · 오류 {r.get('err')}" if r.get("err") else ""))
        add("W5", "여닫기(새 디자인 · 모양): 초류 · 유출 · 본류 밸브를 0.2 ~ 8 s 간격으로 닫고 열 때 관 속 액의 모양(흐르는 줄기 · 줄기 굵기 고인 액 · 가득 찬 단면)이 한 프레임에 바뀌지 않는다 — "
            "밸브를 닫으면 밸브 앞 액은 닫힌 밸브에서부터 가득 찬 단면으로 차오르고, 다시 열면 위 끝부터 준다(사용자 12-02 '액이 배관에 갑자기생기거나하는건 절대있으면안되는건데' · 12-04 '여기서 고쳐'). "
            "관을 500칸으로 나눠 칸마다 모양을 읽고 앞 프레임과 견줘, 같은 모양에서 같은 모양으로 바뀐 이어진 칸의 길이가 허용 길이를 넘는 곳 0. 읽는 것: 새 디자인이 그 프레임에 내보낸 관 상태(줄기 · 조각 · 고인 구간과 굵기)",
            bool(ok), val,
            "이어진 칸 길이 ≤ 1.3 × max(관 길이 ÷ 1.2 s, 0.7 u/s) × (프레임 간격 + 앞 프레임 간격) + 관 길이의 0.6 %(W3과 같다) · 유출 · 초류 · 본류 관에서 모양이 바뀐 것이 읽힘 · 프레임 ≥ 2500 · 화면 = design")
    # v154 W6: 새 디자인 · 유량 없는 관(장면 '여닫기 새디자인 유량 없는 관' + W3 장면의 같은 셈)
    r = g(NF_NM, "w_res")
    if r:
        n = r.get("n") or 0; g6 = r.get("g6") or []; g7 = r.get("g7") or []; g8 = r.get("g8") or []; r3 = g("여닫기 새디자인", "w_res") or {}
        ok = (r.get("err") is None and r.get("look") == "design" and n >= 900 and (r.get("g6n") or 0) == 0 and (r.get("g7n") or 0) == 0 and (r.get("g6c") or 0) >= 2 and (r.get("g7c") or 0) >= 2
              and (r.get("nh") or 0) == 0 and (r.get("lj") or 0) == 0 and (r.get("nsh") or 0) == 0 and (r3.get("g6n") or 0) == 0 and (r3.get("g7n") or 0) == 0
              and (r.get("g8n") or 0) == 0 and (r.get("g8c") or 0) >= 10 and (r.get("g10n") or 0) == 0 and (r.get("g10c") or 0) >= 1)
        val = (f"프레임 {n}개(간격 중앙값 {r.get('dtm')} s · 배속 {r.get('accel')} · 화면 {r.get('look')}) · 유량 없이 생긴 줄기 {r.get('g6n')}곳"
               + (f"(첫 곳: {g6[0][0]} · {g6[0][1]} 관 {g6[0][2]} · 가장 긴 길이 관 길이의 {round(100 * (r.get('g6x') or 0), 2)} % · {r.get('g6f')} 프레임)" if g6 else "")
               + f" · 위 줄기 없이 고인 액이 계산 고임보다 더 차오른 걸음 {r.get('g7n')}번"
               + (f"(첫 곳: {g7[0][0]} · {g7[0][1]} 관 위 끝 {g7[0][2]} → {g7[0][3]} · 계산보다 더 오른 길이 가장 큰 값 관 길이의 {round(100 * (r.get('g7x') or 0), 2)} %)" if g7 else "")
               + f" · 유출 0 · 갈 곳 없는 동안 유출 관 속 액의 합이 는 걸음 {r.get('g8n')}번"
               + (f"(첫 곳: {g8[0][0]} · 관 길이 대비 {g8[0][1]} → {g8[0][2]})" if g8 else "")
               + f"(견준 프레임 {r.get('g8f')}개 · 그 가운데 풀려난 덩어리가 내려가던 프레임 {r.get('g8c')}개 · 한 프레임에 가장 크게 는 값 관 길이의 {round(100 * max(0, r.get('g8x') or 0), 3)} %)"
               + f" · 풀려난 고인 액(가득 찬 단면 덩어리)이 유량 없이 늘어난 걸음 {r.get('g10n')}번"
               + (f"(첫 곳: {(r.get('g10') or [[None]])[0][0]} · 관 길이 대비 {r['g10'][0][1]} → {r['g10'][0][2]} · 가장 큰 값 관 길이의 {round(100 * (r.get('g10x') or 0), 2)} %)" if r.get("g10") else "")
               + f"(풀려난 덩어리와 끊겨 남은 가는 줄기가 같이 있던 프레임 {r.get('g10c')}개)"
               + f" · 시험이 만든 걸음: 남겨 둔 기록 · 그려진 줄기 없이 다시 닫음 {r.get('g6c')}번 · 유량 없이 다시 닫은 걸음에 계산 고임이 남아 있음 {r.get('g7c')}번"
               + f" · 이 장면의 자리 뜀 {r.get('nh')} · 모양 뜀 {r.get('lj')} · 액면 뜀 {r.get('nsh')}"
               + f" · W3 장면(유량이 있는 여닫기)의 같은 셈: 유량 없이 생긴 줄기 {r3.get('g6n')} · 위 줄기 없이 계산 고임보다 더 차오른 걸음 {r3.get('g7n')}(가장 큰 값 관 길이의 {round(100 * (r3.get('g7x') or 0), 2)} %)"
               + (f" · 오류 {r.get('err')}" if r.get("err") else ""))
        add("W6", "여닫기(새 디자인 · 유량 없는 관): 들어오는 유량이 없는 관의 밸브를 0.15 ~ 0.3 s만 열었다 닫을 때 관 속에 액이 새로 생기지 않는다 — 닫힌 밸브 앞에서 ① 유량 없이 새로 생긴 줄기 0 "
            "(유출이 0인데 갈 곳 없는 유출 관의 흐름 표시가 켜지는 걸음 포함) ② 위에 그려진 줄기 · 조각이 없는데 고인 액(닫힌 밸브 앞 · 갈 곳 없는 관 끝 · 밸브 아래 갇힌 액)이 계산 고임이 는 것보다 더 차오른 걸음 0(본류 밸브 앞 막힌 다리는 유출 관 줄기가 갈림 티에 닿아 있는 동안 위 관에서 액이 들어오는 것으로 본다 — v142 표시 규칙) ③ 유출이 갈 곳 없는 상태(초류 · 본류 닫힘)에서 유출 밸브를 닫고 여는 걸음까지 자리 뜀 · 모양 뜀 0 ④ 유출이 0이고 갈 곳 없는 동안 유출 관 속 액(밸브 앞 고임 + 관 끝 고임 + 내려가는 덩어리)의 합이 는 걸음 0 ⑤ 풀려난 고인 액(가득 찬 단면 덩어리)이 유량 없이 늘어난 걸음 0 — 끊겨 남은 가는 줄기와 합쳐져 가득 찬 액이 되지 않는다(사용자 12-02 '액이 배관에 갑자기생기거나하는건 절대있으면안되는건데' · 12-08 '지금 고치기'). "
            "장면: 초류로 받는 상태에서 유출 밸브를 닫아 둔 채 본류 밸브를 0.15 · 0.3 · 0.3 · 0.3 s, 초류 밸브를 닫아 그 앞과 유출 관 끝에 액을 모은 뒤 유출 밸브를 닫고 초류 밸브를 0.3 s씩 세 번, 갈 곳 없는 채로 유출 밸브를 2.5 s 열었다 닫기, 유출이 흐르는 중에 초류 → 유출 밸브를 닫아 밸브 앞을 채운 뒤 유출 밸브를 0.3 s · 2.5 s 열었다 닫기, 유출 → 초류 밸브 차례로 닫아 관 끝이 빈 채 유출 밸브를 3 s 열었다 닫기, 초류 밸브만 닫아 갈 곳 없는 채로 본류 밸브를 0.15 · 0.3 · 0.3 · 0.3 s 열었다 닫기(줄어드는 유출의 줄기가 빠지는 중에 다시 엶), "
            "유출 밸브 닫음 → 1차 냉매 밸브 닫음 뒤 유출 밸브를 0.3 s씩 네 번 열었다 닫는다(한 프레임에 열고 그 시간이 지난 첫 프레임에 닫음). "
            "읽는 것: 새 디자인의 닫힌 밸브 앞 줄기 상태 · 그 프레임에 내보낸 관 상태(고인 구간 위 끝 · 그 위 줄기 · 조각) · 고임을 채우는 계산 유량 · 유출 · 관 채움 상태(밸브 앞 고임 · 관 끝 고임 · 갇힌 액 · 덩어리 · 흐름 표시)",
            bool(ok), val,
            "유량 없이 생긴 줄기 0(이 장면 · W3 장면) · 위 줄기 없이 계산 고임보다 관 길이의 0.03 % 넘게 더 차오른 걸음 0(이 장면 · W3 장면) · 자리 뜀 · 모양 뜀 · 액면 뜀 0 · 유출 0 · 갈 곳 없는 동안 유출 관 속 액의 합이 한 프레임에 관 길이의 0.05 % 넘게 는 걸음 0(풀려난 덩어리가 내려가던 프레임 ≥ 10) · 풀려난 고인 액의 길이와 유출 관 속 액의 합이 한 프레임에 같이 관 길이의 0.05 % 넘게 는 걸음 0(풀려난 덩어리와 끊겨 남은 가는 줄기가 같이 있던 프레임 ≥ 1) · 남겨 둔 기록 · 그려진 줄기 없이 다시 닫은 걸음 ≥ 2 · 유량 없이 다시 닫은 걸음에 계산 고임이 남아 있음 ≥ 2(시험이 실제로 그 걸음을 만듦) · 들어오는 유량 기준 0.3 kg/h(흐름 표시와 같다) · 프레임 ≥ 900 · 화면 = design")
