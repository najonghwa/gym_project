# -*- coding: utf-8 -*-
"""정제 시뮬레이터 구간별 공식(v148) — 구간마다 핵심 식을 구하는 값 → 용도 → 식 → 지금 값 순으로 정리하고 예상 질문을 붙인 HTML을 만든다.

실행:  python 구간별공식.py
- 읽는 것: 값_v148.json(v148 시뮬레이터를 CpHf 조건 · 레시피 운전으로 돌려 0.5 · 2.5 · 6 · 30 · 58 h와 배치 끝에서 읽은 값),
           DB값.json(있으면 — 현장 DB 6배치 범위. 공개 저장소에는 두지 않으므로 없으면 그 칸을 '—'로 둔다)
- 내는 것: 두 판. 공개 판 ../정제_구간별_공식.html(깃에 올림 — 현장 DB 원자료 숫자 · 현장값 비교표를 뺀다)과
           현장 비교 판 ../정제_구간별_공식_현장비교.html(정제탱크 폴더에만 — 깃에 올리지 않는다). 아티팩트용 구간별공식_아티팩트.html은 공개 판 본문(문서 틀 없이)이다.
- 현장 원자료 숫자(DB 범위 · TIH074 범위 등)가 든 글은 fd(현장 비교 판 글, 공개 판 글)로 나눈다. 공개 판에는 맞춘 결과(상수 · 배율)만 남긴다(2026-12-01 부모 세션 요청 · 사용자 규칙).
  그런 문장은 이 소스(깃에 올라감)에 두지 않고 현장_문장_구간별공식.json(정제탱크 폴더에만)에서 읽는다. 그 파일이 없으면 현장 비교 판도 공개 판 문장을 쓴다.
- 숫자는 손으로 옮겨 적지 않는다. 실행 기록에서 읽어 문장에 넣는다. 시험 기록(v146 스팀 100 % · 민감도)처럼 이번 실행에 없는 숫자는 출처를 붙인 상수로 둔다.
- 식은 코드(distill-main.js v148)와 대조한 것만 쓴다(대조 기록: scratchpad v148/공식_대조_v148.md).
- 문체: 한다체, 제목은 명사형, 현업 표준 용어. 사용자 요구(2026-12-01): "너가 계산한 구간별공식 정리해서 깃에 올려줘 … 쉽게 설명해쥬셈".
"""
import html, io, json, math, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
V = json.loads((HERE / "값_v148.json").read_text(encoding="utf-8"))
S = V["snap"]; E = V.get("end") or {}; HI = V.get("hist") or {}; CP = V.get("comp") or {}
_dbf = HERE / "DB값.json"
DBV = json.loads(_dbf.read_text(encoding="utf-8")) if _dbf.exists() else None
_fsf = HERE / "현장_문장_구간별공식.json"   # 현장 원자료 숫자가 든 문장(현장 비교 판에만, 깃에 올리지 않는다)
FS = json.loads(_fsf.read_text(encoding="utf-8")) if _fsf.exists() else {}
MISS = []


def N(x, d=1):
    if x is None or (isinstance(x, float) and not math.isfinite(x)): MISS.append("값 없음"); return "—"
    return f"{x:,.{d}f}".replace("-", "−")


def P(t, k):
    v = S[t]["PR"].get(k)
    if v is None: MISS.append(f"PR {t} {k}")
    return v


def X(t, k):
    v = (S[t].get("x") or {}).get(k)
    if v is None: MISS.append(f"x {t} {k}")
    return v


def C(t, k):
    v = S[t]["CUR"].get(k)
    if v is None: MISS.append(f"CUR {t} {k}")
    return v


def rng(a, d=1):
    if not a: return "—"
    lo, hi = min(a), max(a)
    return N(lo, d) if abs(hi - lo) < 0.5 * 10 ** -d else f"{N(lo, d)} ~ {N(hi, d)}"


def kw(w): return None if w is None else w / 1000.0


# ---------------------------------------------------------------- 계산에서 바로 쓰는 값
VER = V.get("ver") or "v148"
R_ = C("6", "valveR"); M100 = C("6", "mSteamMax")
steam = lambda mv: M100 * R_ ** (mv / 100.0 - 1.0)
A_ = X("30", "antA"); B_ = X("30", "antB")
psat = lambda T: 10 ** (A_ - B_ / (T + 273.15))
tsat = lambda Pt: B_ / (A_ - math.log10(Pt)) - 273.15
mix = S["30"]["mix"]; lamk = P("30", "lam") / 1000.0          # 증발열 kJ/kg
cpL = mix["cp"]; Cmet = X("0.5", "Cmetal")
m05 = P("0.5", "m"); Q05 = P("0.5", "Q"); L05 = P("0.5", "Qloss")
rate05 = (Q05 - L05) / (m05 * cpL + Cmet * 1000.0) * 3600.0
ju05 = P("0.5", "ju") or {}; ju30 = P("30", "ju") or {}   # 값 보충(scratchpad v148/mk_values_ju.py): U = 상관식 U, boilU = 끓는 동안 핵비등을 더한 U, fit = 현장 맞춤 배율
Ub05 = ju05.get("boilU") if ju05.get("boilU") is not None else ju05.get("U"); Ub30 = ju30.get("boilU") if ju30.get("boilU") is not None else ju30.get("U")
Ueff05 = P("0.5", "Ueff"); Ueff30 = P("30", "Ueff")
stg = {int(s): t for s, t in (E.get("stages") or [])}
t_tr = stg.get(3) - stg.get(2) if stg.get(3) is not None and stg.get(2) is not None else None
t_fore = stg.get(4) - stg.get(3) if stg.get(4) is not None and stg.get(3) is not None else None
t_main = E.get("t") - stg.get(4) if E.get("t") is not None and stg.get(4) is not None else None
pur = CP["mainB"] / (CP["mainA"] + CP["mainB"]) * 100 if CP.get("mainB") else None
lightFore = CP["foreA"] / (CP["foreA"] + CP["foreB"]) * 100 if CP.get("foreA") is not None and (CP.get("foreA", 0) + CP.get("foreB", 0)) > 0 else None
lightMain = CP["mainA"] / (CP["mainA"] + CP["mainB"]) * 100 if CP.get("mainA") is not None and CP.get("mainB") else None
capFkg = X("30", "capF") / 1000.0 * mix["rho"] if X("30", "capF") else None
capMkg = X("30", "capM") / 1000.0 * mix["rho"] if X("30", "capM") else None
UA1 = X("30", "UA1"); UA2 = X("30", "UA2")
ev6 = P("6", "vdot") * lamk / 3600.0; rest6 = (P("6", "Q") - P("6", "Qloss")) / 1000.0 - ev6        # 증발에 쓰인 열 · 남은 열(kW)
ev30 = P("30", "vdot") * lamk / 3600.0; rest30 = (P("30", "Q") - P("30", "Qloss")) / 1000.0 - ev30
rest_m = E["m0"] - E["fore"] - E["main"] - E["m"] if all(E.get(k) is not None for k in ("m0", "fore", "main", "m")) else None   # 배치 끝 물질 수지의 나머지(kg)
wA0 = C("30", "wA"); wA_pct = (wA0 * 100 if wA0 < 1 else wA0) if wA0 is not None else None   # 원료 저비점(%)


def c1L(t):   # 1차 응축기 부하율(%) — 시뮬레이터 c1Load()와 같은 식: 100 × 올라온 증기의 응축 열 ÷ 응축 능력
    x = S[t].get("x") or {}
    if x.get("c1Load") is not None: return x["c1Load"]
    return 100.0 * X(t, "Qv1") / X(t, "cap1") if X(t, "Qv1") is not None and X(t, "cap1") else None

# 이번 실행에 없는 시험 기록(출처를 붙여 쓴다) — v146 임원 시연 자료의 시험(초류 2 h에서 스팀 24.5 → 100 %, 1 h 뒤)과 민감도 시험(초류 6 h)
T100 = dict(load=(34, 129), cond2=(0, 16.5), P=(0.88, 10.3), T=(95.7, 130.2), flood=(0.22, 0.84))
SENS = dict(pipeL2=0.6, pipeD08=2.1, pipeD08v=-19, vac=(0.1, 0.2))

# ---------------------------------------------------------------- 내용
# 카드: t 제목 · nm 통용 명칭 · chg 바뀐 판(v130 교과서 이후) · gets 구하는 값 · calc/plant 용도 · eq 식 · val 지금 값 · note 비고
PUB = False


def fd(full, pub=""):
    return pub if PUB else full


def content():
    SEC = []

    SEC.append(dict(id="s1", no=1, name="자켓 · 스팀", gist=(
        "스팀 밸브 개도가 스팀 유량을 정하고, 자켓에서 응축된 스팀의 열이 벽을 지나 액으로 간다. "
        f"레시피 개도는 승온 {N(X('6', 'in_rcpHeatMV') and float(X('6', 'in_rcpHeatMV')), 0)} % → 내부 {N(float(X('6', 'in_rcpHeatEndT')), 0)} ℃ 뒤 전환류 {N(float(X('6', 'in_rcpTRMV')), 0)} % → 초류 {N(float(X('6', 'in_rcpForeMV')), 1)} % → 본류 {N(float(X('6', 'in_rcpMainMV')), 0)} %다(현장 기록의 계단식 개도)."),
        cards=[
            dict(t="스팀 밸브 유량", nm="등비 특성 · 임계 흐름", chg="v139",
                 gets="개도별 스팀 유량(kg/h)",
                 calc="이 유량에 응축 잠열을 곱한 것이 자켓에 들어갈 수 있는 열이다(다음 식).",
                 plant="개도(TICH071 MV)를 공급 열량으로 바꿔 본다.",
                 eq=f"스팀 유량 = {N(M100, 0)} kg/h × {N(R_, 0)}<sup>(개도 − 1)</sup>",
                 val=(f"개도가 10 %p 커질 때마다 유량이 약 {N(R_ ** 0.1, 1)}배가 된다. 승온 70 %에서 {N(steam(70), 1)} kg/h, 전환류 · 본류 26 %에서 {N(steam(26), 2)} kg/h, 초류 24.5 %에서 {N(steam(24.5), 2)} kg/h다."),
                 note=(f"{N(M100, 0)} kg/h · {N(R_, 0)}은 밸브 사양값이 아니라 현장 승온 · 운전 기록에 맞춘 겉보기 값이다. 자켓이 약 115 ℃ 아래면 밸브 앞뒤 압력 차가 커서 유량이 개도만으로 정해진다(임계 흐름). "
                       "운전 중에는 늘 임계 흐름이라, 들어가는 열은 개도가 정하고 자켓 전열(U·A)은 자켓 온도만 바꾼다.")),
            dict(t="전달 열량과 자켓 온도", nm="에너지 수지식", chg="v139",
                 gets="액으로 들어가는 열(kW)과 자켓 온도(℃)",
                 calc="승온 구간에서는 액 온도를 올리고, 끓는 동안에는 증발량을 정한다.",
                 plant="자켓 온도 TIH074와 내부 온도 TICH071의 차로 전열 상태를 본다. 같은 열에 온도 차가 커지면 U·A가 줄었다는 뜻이다(교반 저하 · 오염 · 액위 저하).",
                 eq="스팀 유량 × (잠열 + 응축수 현열) = U × A × (T<sub>자켓</sub> − T<sub>액</sub>) → 두 쪽이 같아지는 자켓 온도",
                 val=(f"초류 6 h: 자켓 {N(P('6', 'TjEff'))} ℃ · 액 {N(P('6', 'Tmean'))} ℃ · {N(kw(P('6', 'Q')), 2)} kW. "
                      f"본류 30 h: 자켓 {N(P('30', 'TjEff'))} ℃ · 액 {N(P('30', 'Tmean'))} ℃ · {N(kw(P('30', 'Q')), 2)} kW. A는 액이 닿은 자켓 넓이(350 kg에서 1.54 m²)다.")),
            dict(t="자켓 전열계수", nm="교반 막 계수 상관식 × 현장 맞춤 배율", chg="v145",
                 gets="총괄 전열계수 U(W/m²·K)",
                 calc="위 식의 U다. 자켓 온도를 정한다.",
                 plant=fd(FS.get("jk_plant", "자켓 온도 TIH074가 현장 기록과 맞는지 본다."), "자켓 온도 TIH074가 현장 기록과 맞는지 본다."),
                 eq="U = 상관식 U × 배율, 배율은 액 37.5 ℃ 이하 0.83 → 95 ℃ 이상 4.0(사이는 열저항이 곧게 줄어든다)",
                 val=(f"승온 0.5 h(액 {N(P('0.5', 'Tmean'), 0)} ℃): 상관식 {N(Ub05, 0)} × 배율 {N(ju05.get('fit'), 2)} = {N(Ueff05, 0)} W/m²·K. "
                      f"본류 30 h(액 {N(P('30', 'Tmean'), 0)} ℃): {N(Ub30, 0)} × {N(ju30.get('fit'), 2)} = {N(Ueff30, 0)} W/m²·K."),
                 note=("상관식만으로는 승온 중 · 운전 중 자켓 온도를 함께 맞추지 못해 현장 기록에 맞춘 배율을 곱했다(겉보기 값). 원인(액 점도, 벽 쪽 끓음, TIH074 위치)은 확인 중이다. "
                       f"끓는 동안 핵비등이 더하는 몫은 이 조건에서 {N(max(0.0, (ju05.get('boilU') or 0) - (ju05.get('U') or 0)), 1)} W/m²·K 정도라 따로 적지 않았다.")),
            dict(t="승온 속도", nm="에너지 수지식", chg="v139",
                 gets="승온 속도(℃/h)와 끓는점에 닿는 시각",
                 calc="끓기 시작하는 시각을 정한다. 그 뒤로는 남는 열이 모두 증발에 쓰인다.",
                 plant="현장 승온 곡선(TICH071)의 기울기와 견준다.",
                 eq="(액 질량 × 비열 + 금속 열용량) × 승온 속도 = 전달 열량 − 열손실",
                 val=(f"0.5 h: ({N(m05, 0)} kg × {N(cpL / 1000, 2)} kJ/kg·K + {N(Cmet, 0)} kJ/K) × 승온 속도 = {N(kw(Q05), 2)} − {N(kw(L05), 2)} kW → 시간당 약 {N(rate05, 0)} ℃. "
                      f"처음 액 {N(float(X('0.5', 'in_T0')), 0)} ℃에서 내부 90 ℃까지 {N(HI.get('t90'), 2)} h" + fd(f"(현장 DB {rng(DBV['승온_90도_h']) if DBV else '—'} h).", ".")),
                 note=f"금속 열용량 {N(Cmet, 0)} kJ/K는 정제기 몸체 · 자켓 · 교반기를 합친 값으로, 현장 승온 기록의 회귀(절편)에서 구했다. 열손실은 보온 100 mm라 운전 열의 수 % 정도다."),
        ],
        qa=[
            ("운전 개도 26 %에서 스팀 유량이 1 kg/h 남짓으로 아주 작은 이유는?",
             f"등비 특성(범위비 {N(R_, 0)})이라 개도가 낮으면 유량이 급격히 준다. 26 %면 100 %의 약 {N(steam(26) / M100 * 100, 1)} %다. 이 값은 현장 증발량(환류 + 유출)의 열수지에 맞춘 것이다. "
             f"본류에서 증발에 드는 열은 {N(kw(P('30', 'Q')), 2)} kW 정도이고, 스팀 1 kg/h가 응축하면 약 0.6 kW가 나온다. 현장 유량계(FIH071)의 저유량 지시값과 맞지 않는 부분은 계기 범위 · 스팀 트랩 확인을 기다린다."),
            ("자켓 전열계수를 바꾸면 증발량도 바뀌나?",
             "거의 바뀌지 않는다. 운전 중 스팀 밸브는 임계 흐름이라 들어가는 열은 개도가 정하고, U·A는 자켓 온도만 바꾼다. 그래서 현장 맞춤 배율은 자켓 온도를 맞추는 데만 쓰였다."),
            ("승온 시간은 무엇으로 정해지나?",
             f"승온 개도(70 %)의 스팀 열과 액 + 금속 열용량이다. 350 kg 액의 열용량 {N(m05 * cpL / 1000, 0)} kJ/K에 금속 {N(Cmet, 0)} kJ/K가 더해져, 금속이 승온 시간의 절반 가까이를 차지한다."),
        ]))

    SEC.append(dict(id="s2", no=2, name="정제기 내부", gist=(
        "정제기 압력에서 액의 끓는점이 정해지고, 끓는 동안 들어온 열은 증발에 쓰인다. 정제기 압력은 펌프가 아니라 증기 배관의 압력 강하가 정한다(4절)."),
        cards=[
            dict(t="CpHf 증기압", nm="Antoine 식", chg="v139",
                 gets="온도별 CpHf 증기압(torr)",
                 calc="끓는점(다음 식)과 진공 비등 평형에 쓴다.",
                 plant="정제기 압력과 내부 온도(TICH071)의 관계를 본다.",
                 eq=f"log<sub>10</sub> P[torr] = {N(A_, 2)} − {N(B_, 0)} ÷ (T[℃] + 273.15)",
                 val=f"90 ℃ {N(psat(90), 2)} torr · 100 ℃ {N(psat(100), 2)} torr · 110 ℃ {N(psat(110), 2)} torr. 0.1 torr에서 끓는점 {N(tsat(0.1))} ℃. 10 ℃ 오를 때마다 증기압이 약 {N(psat(105) / psat(95), 1)}배가 된다.",
                 note=fd(f"상수 A {N(A_, 2)}는 현장 DB 6배치 본류의 내부 온도 · 증발량 관계에 맞춘 값이다(전 11.87, B {N(B_, 0)}는 그대로). 물성 자료(SDS)의 점과는 차이가 있어 확인 중이다.",
                         f"상수 A {N(A_, 2)}는 현장 운전 기록의 본류 내부 온도 · 증발량 관계에 맞춘 값이다(전 11.87, B {N(B_, 0)}는 그대로). 물성 자료(SDS)의 점과는 차이가 있어 확인 중이다.")),
            dict(t="끓는점", nm="Raoult의 법칙", chg="",
                 gets="정제기 압력에서 액이 끓는 온도(℃)",
                 calc="액 온도의 상한이 된다. 끓는 동안 액 온도 = 끓는점이다.",
                 plant="내부 온도가 열안정 한계(120 ℃)를 넘지 않는지 본다. 압력이 오르면 끓는점이 오른다.",
                 eq=f"Σ (몰분율 × 성분 증기압) = 정제기 압력. 저비점 TDMAHf 증기압 = CpHf × {N(X('30', 'aA'), 1)}(상대휘발도)",
                 val=f"초류 6 h: 정제기 {N(P('6', 'Pstill'), 2)} torr → 끓는점 {N(P('6', 'Tbub'))} ℃. 본류 30 h: {N(P('30', 'Pstill'), 2)} torr → {N(P('30', 'Tbub'))} ℃."),
            dict(t="증발량", nm="에너지 수지식", chg="",
                 gets="시간당 증발량(kg/h)",
                 calc="컬럼 · 증기 배관 · 응축기 부하의 출발점이다. 증발량 = 환류 + 유출(+ 2차로 가는 몫).",
                 plant="환류(FICH073) + 유출(FICH072)의 합과 견준다.",
                 eq=f"증발량 = (전달 열량 − 열손실 − 액을 데우는 열) ÷ 증발열({N(lamk, 1)} kJ/kg)",
                 val=(f"1 kW마다 약 {N(3600 / lamk, 1)} kg/h. 초류 6 h: 전달 {N(kw(P('6', 'Q')), 2)} − 열손실 {N(kw(P('6', 'Qloss')), 2)} kW 가운데 {N(ev6, 2)} kW가 증발 {N(P('6', 'vdot'), 2)} kg/h가 되고, "
                      f"남은 {N(rest6, 2)} kW는 정제기 액을 데운다(끓는점이 오르는 만큼 · 식어서 돌아오는 환류를 끓는점까지). 본류 30 h: 증발 {N(P('30', 'vdot'), 2)} kg/h({N(ev30, 2)} kW), 남은 몫 {N(rest30, 2)} kW."),
                 note="스팀 개도가 같으면 증발량도 거의 같다. 증발량을 바꾸는 손잡이는 스팀 개도다."),
        ],
        qa=[
            ("진공을 0.1 torr로 당기는데 정제기는 왜 1 torr 가까이 되나?",
             f"증기 배관에서 압력이 크게 떨어지기 때문이다. 본류 30 h에 응축기 {N(P('30', 'Pcond'), 3)} → 배관 출구 {N(P('30', 'Pexit'), 3)} → 컬럼 위 {N(P('30', 'Ptop'), 3)} → 정제기 {N(P('30', 'Pstill'), 3)} torr로 올라간다. 이 압력에서 끓는점이 약 {N(P('30', 'Tbub'), 0)} ℃다."),
            ("증기압 상수 A를 왜 바꿨나?",
             fd(FS["qa_A"].format(A=N(A_, 2)) if "qa_A" in FS else f"전 상수(11.87)로는 본류 내부 온도가 현장 기록보다 높게 나왔다. 현장 기록에서 증발량 ÷ 증기압이 거의 일정하게 나와(배관 초킹) 그 관계로 A를 {N(A_, 2)}로 맞췄다.",
            f"전 상수(11.87)로는 본류 내부 온도가 현장 기록보다 높게 나왔다. 현장 기록에서 증발량 ÷ 증기압이 거의 일정하게 나와(배관 초킹) 그 관계로 A를 {N(A_, 2)}로 맞췄다.")),
            ("증발량을 늘리려면?",
             "스팀 개도를 올린다. 다만 열이 늘면 배관 압력 강하가 커져 정제기 압력과 끓는점도 같이 오른다(아래 4절). 끓는점이 120 ℃를 넘지 않는지 함께 봐야 한다."),
        ]))

    SEC.append(dict(id="s3", no=3, name="충전 컬럼", gist=(
        f"C-H071, 내경 {N(C('30', 'Dcol') * 1000, 1)} mm · 1인치 폴 링 {N(C('30', 'Hpack') * 1000, 0)} mm. 충전층이 짧아 분리 능력은 이론단 1단 정도이고, 범람 · 압력 손실이 함께 계산된다."),
        cards=[
            dict(t="이론단수", nm="HETP 법", chg="",
                 gets="충전층의 이론단수",
                 calc="컬럼 상부 조성(다음 식)의 단수다.",
                 plant="초류 컷에서 저비점 불순물이 얼마나 빠지는지 가늠한다.",
                 eq="이론단수 = 충전 높이 ÷ HETP (카탈로그 HETP 0.45 m × 벽 효과 1.11 = 0.50 m)",
                 val=f"0.3 m ÷ 0.50 m = 0.6단 → 하한 1단을 쓴다. 지금 계산의 유효 단수 {N(P('30', 'Neff'), 2)}.",
                 note="분리의 대부분은 증발 자체(상대휘발도 1.5)와 환류가 한다."),
            dict(t="컬럼 상부 조성", nm="McCabe–Thiele 법", chg="",
                 gets="컬럼 꼭대기 증기의 저비점 몰분율",
                 calc="유출액 · 환류액의 조성이 되어 초류 · 본류 순도를 정한다.",
                 plant="초류 · 본류 분석값과 견준다.",
                 eq="평형선 y = α·x ÷ (1 + (α − 1)·x) 와 조작선 y = R/(R + 1)·x + x<sub>D</sub>/(R + 1) 사이를 단수만큼 계단으로 오른다",
                 val=(f"초류 6 h: 컬럼 환류비 {N(P('6', 'Rcol'), 2)} · 상부 저비점 몰분율 {N(P('6', 'xD'), 4)}. 본류 30 h: {N(P('30', 'Rcol'), 2)} · {N(P('30', 'xD'), 5)}. "
                      f"컬럼 환류비는 컬럼 안을 내려오는 액 ÷ 유출이라, 식어서 돌아온 환류가 증기를 더 응축시킨 몫(약 {N(P('30', 'subR') * 100, 0)} %)과 컬럼 벽 응축이 더해져 환류 ÷ 유출(본류 30 h {N(P('30', 'Rkg') / P('30', 'Dkg'), 2)})보다 크다.")),
            dict(t="범람비", nm="Eckert 일반화 상관", chg="",
                 gets="충전층이 범람에 얼마나 가까운지(1이면 범람)",
                 calc="1을 넘으면 충전층에 액이 쌓이고 압력 손실이 커진다. 0.85를 넘으면 분리 효율을 깎는다.",
                 plant="스팀 개도의 상한을 정할 때 본다(컬럼 테두리 경고).",
                 eq="범람비 = 증기 F-인자(증기 속도 × √증기 밀도) ÷ 범람 F-인자(충전물 · 액/증기 비로 정해짐)",
                 val=f"초류 6 h {N(P('6', 'flood'), 2)} · 본류 30 h {N(P('30', 'flood'), 2)}.",
                 note=f"스팀 100 %에서도 {N(T100['flood'][1], 2)}에 그친다(v146 시험). 1차 응축기가 먼저 넘쳐 압력이 오르면 증기가 무거워지고 느려지기 때문이다."),
            dict(t="컬럼 예열", nm="에너지 수지식", chg="",
                 gets="끓기 시작한 뒤 증기가 꼭대기를 넘는 시각",
                 calc="꼭대기를 넘기 전까지 증기는 차가운 충전물 · 동체를 데우며 응축해 정제기로 돌아간다.",
                 plant="탑 온도(TIH075)가 오르기 시작하는 시각과 견준다.",
                 eq="예열 열량 = 컬럼 열용량 × (증기 온도 − 컬럼 온도)",
                 val=f"컬럼 열용량 {N(C('30', 'Ccol') / 1000, 1)} kJ/K라 예열은 몇 분이면 끝난다. 탑 온도 70 ℃ 도달 {N(HI.get('top70'), 2)} h" + fd(f"(현장 DB {rng(DBV['탑_70도_h']) if DBV else '—'} h).", ".")),
        ],
        qa=[
            ("컬럼이 분리를 얼마나 하나?",
             "충전층 300 mm라 이론단 약 1단이다. 저비점 불순물은 증발할 때 먼저 빠지는 성질(상대휘발도 1.5)과 환류로 걸러지고, 충전층이 더하는 몫은 작다."),
            ("스팀을 많이 주면 컬럼이 범람하나?",
             f"이 설비에서는 범람보다 응축기가 먼저 막힌다. 초류 2 h에 스팀을 24.5 → 100 %로 올리면 1시간 뒤 1차 응축기 부하 {T100['load'][0]} → {T100['load'][1]} %, "
             f"정제기 압력 {N(T100['P'][0], 2)} → {N(T100['P'][1], 1)} torr, 정제기 내부 {N(T100['T'][0])} → {N(T100['T'][1])} ℃, 범람비 {N(T100['flood'][0], 2)} → {N(T100['flood'][1], 2)}였다(v146 시험). "
             "압력이 오르면 증기가 무거워져 같은 양이라도 느리게 지나가므로 범람비가 1에 닿지 않는다. 대신 정제기 내부 온도가 열안정 한계(120 ℃)를 넘는다."),
            ("환류비를 올리면 본류가 깨끗해지나?",
             "이론단이 1단 정도라 본류 환류비를 올려도 본류의 저비점 불순물은 거의 줄지 않고 시간만 길어진다(v130 환류비별 계산). 저비점을 줄이는 데는 환류비보다 초류 컷이 직접적이지만, 이 계산에서는 그 효과도 작다(8절 질문)."),
        ]))

    SEC.append(dict(id="s4", no=4, name="증기 배관", gist=(
        "컬럼 꼭대기에서 1차 응축기까지 80A · 직관 4.7 m · 엘보 2개. 진공이라 증기가 빨라 압력 강하가 크고, 증기가 많으면 음속에 닿아(초킹) 출구 압력이 더 내려가지 않는다. 이 압력 강하가 정제기 압력, 곧 끓는점을 정한다."),
        cards=[
            dict(t="배관 압력 강하", nm="압축성 유동식(등온)", chg="",
                 gets="배관 입구(컬럼 꼭대기) 압력",
                 calc="입구 압력 + 컬럼 압력 손실 = 정제기 압력 → 끓는점(2절).",
                 plant="탑 온도(TIH075)와 내부 온도의 차로 배관 압력 강하를 가늠한다.",
                 eq="P<sub>입구</sub><sup>2</sup> = P<sub>출구</sub><sup>2</sup> + K·W<sup>2</sup>·(f·L/D + 2·ln(P<sub>입구</sub>/P<sub>출구</sub>)) — 출구 압력이 작으면 입구 압력은 증기량 W에 거의 비례",
                 val=f"본류 30 h: 출구 {N(P('30', 'Pexit'), 3)} → 입구 {N(P('30', 'Ptop'), 3)} torr. 상당 길이 = 직관 4.7 m + 엘보 · 티 {N(C('30', 'Lpipe') - 4.7, 2)} m = {N(C('30', 'Lpipe'), 2)} m."),
            dict(t="음속 한계", nm="초킹(choked flow)", chg="",
                 gets="배관 출구에서 가질 수 있는 가장 낮은 압력",
                 calc="출구 압력이 이 값 아래로 내려가지 않는다. 펌프를 더 세게 당겨도 정제기 압력이 그대로인 이유다.",
                 plant=fd(FS.get("choke_plant", "현장 기록에서 증발량 ÷ 증기압이 거의 일정했다 — 초킹의 표시로 보고 증기압 상수를 맞췄다."), "현장 기록에서 증발량 ÷ 증기압이 거의 일정했다 — 초킹의 표시로 보고 증기압 상수를 맞췄다."),
                 eq="P<sub>출구</sub> ≥ 증기량 ÷ (0.95 × 음속 × 관 단면) × R·T ÷ M",
                 val=(f"본류 30 h: 응축기 {N(P('30', 'Pcond'), 3)} torr인데 배관 출구는 {N(P('30', 'Pexit'), 3)} torr{'로 초킹 상태' if P('30', 'choked') else ''}다. 배관 속 마하수 {N(P('30', 'Mach'), 2)}."),
                 note=f"진공 설정을 {SENS['vac'][0]} → {SENS['vac'][1]} torr로 바꿔도 정제기는 그대로였다(v146 민감도 시험)."),
        ],
        qa=[
            ("초킹이 무엇인가?",
             "증기 속도가 음속에 닿아 관 출구 압력이 더 내려가지 않는 상태다. 이때는 펌프 쪽 진공을 더 깊게 해도 정제기 압력이 내려가지 않는다. 정제기 압력을 낮추려면 배관을 굵고 짧게 해야 한다."),
            ("배관을 바꾸면 얼마나 달라지나?",
             f"v146 민감도 시험(초류 6 h): 배관 길이 2배면 끓는점 +{SENS['pipeL2']} ℃, 지름 0.8배면 +{SENS['pipeD08']} ℃(증발 {SENS['pipeD08v']} %)였다. 지름이 길이보다 훨씬 크게 듣는다."),
        ]))

    SEC.append(dict(id="s5", no=5, name="1차 응축기", gist=(
        f"E-H071, 21.71 m², 관 쪽이 공정(진공), 동체 쪽이 N-Brine {N(X('30', 'Tcw'), 0)} ℃. 응축 능력은 P&ID 설계 열량으로 정하고, 넘치는 증기는 2차 응축기로 간다."),
        cards=[
            dict(t="응축 능력", nm="ε–NTU 법", chg="v138",
                 gets="1차 응축기가 받아낼 수 있는 열(kW)과 부하율(%)",
                 calc="들어온 증기 열이 능력보다 크면 남는 증기가 2차 응축기로 간다.",
                 plant="부하율로 스팀을 더 올릴 여유를 본다. 하부 온도 TICH071D와 견준다.",
                 eq=f"능력 = (1 − e<sup>−UA/Cw</sup>) × Cw × (응축 온도 − 냉매 온도), UA = 설계 열량 2,050 kcal/h ÷ (86 − 50 ℃) = {N(UA1, 1)} W/K",
                 val=f"본류 30 h: 능력 {N(kw(X('30', 'cap1')), 2)} kW · 들어온 증기 열 {N(kw(X('30', 'Qv1')), 2)} kW → 부하 {N(c1L('30'), 0)} %. 초류 6 h 부하 {N(c1L('6'), 0)} %."),
            dict(t="2차로 넘어가는 몫", nm="응축률", chg="v138",
                 gets="1차에서 응축되지 않고 2차로 가는 증기 몫",
                 calc="2차 응축기 부하가 되고, 그 응축액은 분리 없이 초류 탱크로 간다.",
                 plant=fd(FS.get("f2_plant", "본류 중 초류 탱크가 조금씩 느는 것과 견준다."), "본류 중 초류 탱크가 조금씩 느는 것과 견준다."),
                 eq=f"2차로 = 늘 {N(X('30', 'f2') * 100, 1)} % + 능력을 넘는 몫",
                 val=f"본류 30 h 응축률 {N(P('30', 'c1') * 100, 2)} %."),
        ],
        qa=[
            ("1차 응축기 용량은 충분한가?",
             f"기본 운전 부하는 {N(c1L('30'), 0)} %다. 스팀 개도를 50 %까지 올려도 부하 73 %로 버티고, 개도 60 %부터 넘친다(부하 143 %, v146 시험). 그래서 초류 구간 스팀 개도는 50 % 이하가 안전하다."),
            ("1차가 못 잡은 증기는 어디로 가나?",
             "2차 응축기(L-Brine)에서 응축돼 초류 탱크로 간다. 분리를 거치지 않은 액이라, 1차가 넘치면 초류 탱크가 빨리 찬다."),
        ]))

    SEC.append(dict(id="s6", no=6, name="환류 · 유출", gist=(
        "응축액은 유출을 FICH072 설정만큼 받고 나머지를 환류로 돌린다. 스팀 개도가 레시피로 정해져 증발량이 정해지므로, 환류와 유출을 둘 다 설정값으로 둘 수는 없다."),
        cards=[
            dict(t="환류 · 유출 분배", nm="유출 고정 · 나머지 환류", chg="v142",
                 gets="환류(kg/h) · 유출(kg/h) · 환류비",
                 calc="유출 = 받는 탱크가 차는 속도. 환류 = 컬럼으로 돌아가는 액.",
                 plant="FICH072(유출) · FICH073(환류) 지시값과 견준다.",
                 eq="유출 = min(FICH072 설정, 응축액, 관 배출 능력) · 환류 = 응축액 − 유출",
                 val=(f"유출 설정: 초류 {N(float(X('6', 'in_rcpForeD')), 0)} · 본류 {N(float(X('6', 'in_rcpMainD')), 0)} · 늦은 본류 {N(float(X('6', 'in_rcpLateD')), 0)} kg/h(정제기 {N(float(X('6', 'in_rcpLateKg')), 0)} kg 아래). "
                      f"초류 6 h 환류 {N(P('6', 'Rkg'), 2)} · 유출 {N(P('6', 'Dkg'), 2)} kg/h. 본류 30 h 환류 {N(P('30', 'Rkg'), 2)} · 유출 {N(P('30', 'Dkg'), 2)} kg/h(환류비 {N(P('30', 'Rkg') / P('30', 'Dkg'), 2)}).")),
            dict(t="레시피 단계", nm="운전 순서", chg="v139",
                 gets="단계가 바뀌는 시각",
                 calc="단계마다 스팀 개도 · 유출 설정이 바뀐다.",
                 plant="현장 배치의 전환류 · 초류 · 본류 시간과 견준다.",
                 eq=(f"① 승온 70 % → 내부 {N(float(X('6', 'in_rcpHeatEndT')), 0)} ℃ → ② 전환류 26 %(환류 변동 ±10 %가 3분 이어지면, 최대 120분) → ③ 초류 24.5 %, 초류 {N(float(X('6', 'in_rcpForeKg')), 0)} kg → ④ 본류 26 % → 끝: 본류 = 투입 − 초류 − 후류 {N(float(X('6', 'in_rcpTailKg')), 0)} kg"),
                 val=(f"전환류 시작 {N(stg.get(2), 2)} h · 초류 {N(stg.get(3), 2)} h · 본류 {N(stg.get(4), 2)} h · 배치 끝 {N(E.get('t'), 1)} h. 초류 {N(E.get('fore'), 1)} kg · 본류 {N(E.get('main'), 1)} kg · 정제기에 남은 액 {N(E.get('m'), 1)} kg.")),
            dict(t="U자 액봉", nm="환류관 실 루프", chg="",
                 gets="환류관 U자에 고이는 액(kg)",
                 calc=f"U자가 {N(C('30', 'holdC'), 2)} kg 찰 때까지는 환류가 컬럼에 닿지 않는다(바닥이 막히면 증기가 환류관으로 못 들어간다).",
                 plant="전환류 초반 환류 유량계(FICH073)가 늦게 오르는 것과 견준다.",
                 eq=f"U자 액량 = 15A 관 약 1.5 m × 단면 × 액 밀도 = {N(C('30', 'holdC'), 2)} kg",
                 val="배치가 끝나도 이 액은 관에 남는다."),
        ],
        qa=[
            ("환류 유량은 무엇으로 정해지나?",
             "증발량에서 유출(FICH072 설정)을 뺀 나머지다. 증발량은 스팀 개도가 정하므로, 환류를 늘리려면 개도를 올리거나 유출을 줄인다."),
            ("전환류는 언제 끝나나?",
             "환류 유량의 변동이 ±10 % 안에서 3분 이어지면 초류로 넘어간다. 오래 걸려도 120분이면 넘어간다."),
        ]))

    SEC.append(dict(id="s7", no=7, name="2차 응축기 · 진공펌프", gist=(
        f"E-H072(2.0 m², L-Brine {N(X('30', 'Tcw2'), 1)} ℃)는 1차를 지난 증기를 잡는 안전 트랩이다. 진공펌프 쪽 압력이 압력 계산의 출발점이다."),
        cards=[
            dict(t="2차 응축 능력", nm="ε–NTU 법", chg="v138",
                 gets="2차 응축기가 받아낼 수 있는 열(kW)",
                 calc="1차를 지난 증기를 응축해 초류 탱크로 보낸다. 2차에서도 응축되지 못한 증기는 진공 손실이 된다.",
                 plant="2차 부하가 오르면 1차가 넘친다는 뜻이다.",
                 eq=f"UA = 설계 열량 700 kcal/h ÷ (86 + 20 ℃) = {N(UA2, 1)} W/K, 능력 식은 1차와 같다",
                 val=f"본류 30 h 능력 {N(kw(X('30', 'cap2')), 2)} kW · 부하 {N(X('30', 'c2Load'), 1)} %."),
            dict(t="2차 응축기 고임", nm="닫힌 받는 탱크", chg="v148",
                 gets="2차 응축기 동체에 고인 액(kg)",
                 calc="초류 탱크가 가득 차면 들어가지 못한 액이 여기 고인다. 고인 만큼 응축 면적이 줄고, 다 차면 진공 라인으로 넘어 펌프 쪽으로 간다.",
                 plant="초류 탱크가 가득 찬 뒤 펌프 쪽으로 액이 넘어가는 이상 상황을 본다.",
                 eq=f"잠긴 몫 = 고인 액 ÷ (동체 부피 {N(X('30', 'V2c') * 1000, 0)} L × 액 밀도) → 응축 능력 × (1 − 잠긴 몫)",
                 val=f"동체 부피 {N(X('30', 'V2c') * 1000, 0)} L는 명판 E-H072 VOLUME 0.1 m³다. 기본 운전 배치 끝 고임 {N(CP.get('m2H'), 1)} kg · 펌프 쪽 {N(CP.get('pumpLiq'), 1)} kg — 초류 탱크가 차지 않는다."),
            dict(t="진공 압력", nm="배기 속도 · 누설", chg="",
                 gets="펌프 쪽(응축기) 압력(torr)",
                 calc="압력 계산의 출발점이다. 응축기 → 배관 → 컬럼 → 정제기 순으로 압력이 정해진다.",
                 plant="PICH071 · PIH093과 견준다.",
                 eq="도달 압력 = 펌프 설정 + 누설 × (기체 공간 부피 ÷ 배기 속도) + 응축되지 않은 증기 몫",
                 val=f"설정 {N(C('30', 'P'), 1)} torr · 누설 {N(C('30', 'leak'), 2)} mmHg/min. 본류 30 h 응축기 {N(P('30', 'Pcond'), 3)} torr."),
        ],
        qa=[
            ("2차 응축기는 왜 필요한가?",
             f"1차를 지난 증기(늘 {N(X('30', 'f2') * 100, 1)} %, 넘칠 때 그 이상)를 {N(X('30', 'Tcw2'), 1)} ℃ 브라인으로 잡아 진공펌프로 가지 않게 한다. 스팀 100 % 시험에서는 2차에서 {T100['cond2'][1]} kg/h가 응축돼 초류 탱크로 갔다(v146)."),
            ("받는 탱크가 가득 차면 어떻게 되나?",
             f"받는 탱크는 닫힌 진공 용기라 밖으로 넘치지 않는다. 유출이 더 들어가지 못하고, 초류 쪽 액은 2차 응축기 동체({N(X('30', 'V2c') * 1000, 0)} L)에 고였다가 다 차면 진공 라인을 따라 펌프 쪽으로 간다. 본류 쪽은 1차 응축기에 고인다(v148)."),
        ]))

    SEC.append(dict(id="s8", no=8, name="회수 탱크 · 순도", gist=(
        f"초류 T-H072 {N(X('30', 'capF'), 0)} L · 본류 T-H073 {N(X('30', 'capM'), 0)} L. 97 %에서 LT HH Interlock이 받는 밸브를 닫는다."),
        cards=[
            dict(t="LT HH Interlock", nm="97 % 받는 밸브 닫힘", chg="v145",
                 gets="받는 밸브가 닫히는 시각",
                 calc="닫히면 받는 곳이 없어 전량 환류가 된다. 레시피는 닫힌 밸브를 다시 열지 않는다(운전원이 연다).",
                 plant="LT HH 경보와 받는 밸브 상태를 본다.",
                 eq="탱크 무게 ≥ 0.97 × 용량 × 액 밀도 → 받는 밸브 닫음",
                 val=f"초류 약 {N(0.97 * capFkg if capFkg else None, 0)} kg · 본류 약 {N(0.97 * capMkg if capMkg else None, 0)} kg에서 걸린다. 기본 운전(초류 {N(E.get('fore'), 0)} kg · 본류 {N(E.get('main'), 0)} kg)에서는 닿지 않는다."),
            dict(t="물질 수지", nm="질량 보존", chg="v148",
                 gets="정제기에서 줄어든 양이 어디로 갔는지",
                 calc="계산이 액을 잃거나 만들지 않는지 확인한다(회귀 시험 t107).",
                 plant="투입 − 초류 − 본류 − 남은 액을 현장 무게(WIH071 · WIH072 · WIH073)와 견준다.",
                 eq="투입 = 초류 + 본류 + 정제기에 남은 액 + 홀드업(컬럼 · 응축기 · 환류관 U자) + 2차 응축기 고임 + 진공 손실",
                 val=(f"배치 끝: 투입 {N(E.get('m0'), 0)} kg = 초류 {N(E.get('fore'), 2)} + 본류 {N(E.get('main'), 2)} + 정제기 {N(E.get('m'), 2)} + 나머지 {N(rest_m, 2)} kg. "
                      f"나머지는 환류관 U자에 남은 액({N(C('30', 'holdC'), 2)} kg)이다. 컬럼 · 응축기 홀드업은 배치 끝에 정제기로 흘러내리고, 2차 응축기 고임 {N(CP.get('m2H'), 1)} kg · 진공 손실 {N(CP.get('lost'), 3)} kg이다.")),
            dict(t="순도", nm="성분 수지", chg="",
                 gets="초류 · 본류의 저비점(TDMAHf) 함량",
                 calc="초류 컷이 저비점을 얼마나 빼냈는지 보여 준다.",
                 plant="초류 · 본류 분석값과 견준다.",
                 eq="본류 순도 = 본류 탱크 CpHf ÷ 본류 탱크 전체",
                 val=f"원료 저비점 {N(C('30', 'wA') * 100 if C('30', 'wA') is not None and C('30', 'wA') < 1 else C('30', 'wA'), 1)} %. 배치 끝 초류의 저비점 {N(lightFore, 2)} % · 본류의 저비점 {N(lightMain, 3)} %(본류 CpHf {N(pur, 2)} %).",
                 note="고비점 불순물(잔류분)은 증기압 0으로 두어 정제기에 남는다고 본다. 고비점 쪽 순도는 이 계산으로 정하지 못한다."),
        ],
        qa=[
            ("초류를 더 많이 빼면 본류 순도가 얼마나 좋아지나?",
             f"이 계산에서는 효과가 작다. 초류의 저비점은 {N(lightFore, 2)} %로 원료({N(wA_pct, 1)} %)의 약 {N(lightFore / wA_pct if lightFore and wA_pct else None, 1)}배로 몰리지만, 본류는 {N(lightMain, 3)} %로 원료와 거의 같다. "
             "저비점 TDMAHf와 CpHf의 상대휘발도가 1.5(가정값)로 작고 충전층이 이론단 1단 정도라 초류로 잘 몰리지 않기 때문이다. 초류를 늘리면 그만큼 본류 수율이 준다. 초류량은 레시피 입력(초류 kg)으로 바꿔 시뮬레이터에서 비교할 수 있다."),
        ]))

    # 현장값과 견줌(현장 DB 6배치 범위 · 배치 이름 없이)
    def dbr(path, d=1):
        if not DBV: return "—"
        v = DBV
        for k in path: v = v.get(k) if isinstance(v, dict) else None
        return rng(v, d) if isinstance(v, list) else "—"
    FIELD = [
        ("내부 90 ℃ 도달", "h", dbr(["승온_90도_h"], 1), N(HI.get("t90"), 2)),
        ("탑 온도 70 ℃ 도달", "h", dbr(["탑_70도_h"], 1), N(HI.get("top70"), 2)),
        ("전환류 시간", "h", dbr(["전환류_h"], 1), N(t_tr, 2)),
        ("초류 시간", "h", dbr(["초류_h"], 1), N(t_fore, 1)),
        ("본류 시간", "h", dbr(["본류_h"], 1), N(t_main, 1)),
        ("배치 전체", "h", dbr(["전체_h"], 1), N(E.get("t"), 1)),
        ("본류 내부 온도(TICH071)", "℃", dbr(["본류", "T"], 1), N(E.get("Tmain"), 1)),
        ("본류 탑 온도(TIH075)", "℃", dbr(["본류", "Ttop"], 1), N(E.get("ThMain"), 1)),
        ("본류 환류(FICH073)", "kg/h", dbr(["본류", "R"], 1), N(E.get("Rmain"), 2)),
        ("본류 유출(FICH072)", "kg/h", dbr(["본류", "D"], 1), N(E.get("Dmain"), 2)),
    ]
    FIELD_NOTE = FS.get("field_note", "탑 온도는 계산이 현장보다 높다(온도계 위치로 추정). 배치 시간은 현장 배치마다 투입량 · 컷이 달라 범위가 넓다(시뮬레이터는 투입 350 kg · 초류 30 kg · 후류 30 kg 한 경우).")

    CHANGES = [
        ("스팀 밸브", "등비 · 범위비 50 · 100 % 45 kg/h", f"범위비 {N(R_, 0)} · 100 % {N(M100, 0)} kg/h(현장 기록 맞춤), 임계 흐름", "v139"),
        ("자켓 온도", "헤더 온도와 열 한도 중 작은 값", "밸브 열 = U·A·ΔT를 푼 값", "v139"),
        ("자켓 전열계수", "상관식", "상관식 × 현장 맞춤 배율 0.83 → 4.0", "v145"),
        ("승온 열수지", "액만", f"액 + 금속 열용량 {N(Cmet, 0)} kJ/K, 처음 액 35 ℃", "v139 · v146"),
        ("증기압 상수 A", "11.87", f"{N(A_, 2)}" + fd("(DB 6배치 맞춤)", "(현장 기록 맞춤)"), "v139"),
        ("스팀 운전", "응축량 맞춤 PI 제어", "레시피 개도 70 → 26 → 24.5 → 26 %", "v139"),
        ("환류 · 유출 분배", "환류 고정 · 나머지 유출", "유출 고정(FICH072) · 나머지 환류", "v142"),
        ("응축기 UA", "면적 × 전열계수", f"P&ID 설계 열량(1차 {N(UA1, 0)} · 2차 {N(UA2, 1)} W/K), 1차 통과 0.1 %", "v138"),
        ("받는 탱크", "넘치면 밖으로", "LT HH Interlock 유지 · 가득 차면 2차 응축기에 고였다가 펌프 쪽", "v145 · v148"),
        ("빈 환류관", "—", "전환류 초반 빈 환류관으로 들어가는 증기 · 관 벽 응축", "v135"),
    ]

    QA_ALL = [
        ("시뮬레이터 결과를 얼마나 믿을 수 있나?",
         fd("현장 DB 6배치와 견준 표(위)에서 승온 시각 · 본류 내부 온도 · 유출은 현장 범위에 든다. 탑 온도는 온도계 위치 때문에 계산이 높다. 현장 기록에 맞춘 값은 스팀 밸브 식, 자켓 배율, 금속 열용량, 증기압 상수 A, 1차 통과분 0.1 %이고, 나머지는 도면 · 명판 · 물성 자료 값이다.",
        "현장 기록에 맞춘 값은 스팀 밸브 식, 자켓 배율, 금속 열용량, 증기압 상수 A, 1차 통과분 0.1 %이고, 나머지는 도면 · 명판 · 물성 자료 값이다. 탑 온도는 온도계 위치(증기 배관 출구 쪽으로 추정) 때문에 계산이 현장보다 높게 나온다.")),
        ("가정한 값은 무엇인가?",
         "충전물 HETP(카탈로그 값), 상대휘발도 1.5(TDMAHf ÷ CpHf 증기압), 잔류분 증기압 0, 보온 열전도도, 누설 0.05 mmHg/min이다. 시뮬레이터 입력칸의 '가정' 표시와 '?' 설명에 근거를 적어 두었다."),
        ("스팀을 올리면 어디가 먼저 문제가 되나?",
         f"1차 응축기다. 부하가 100 %를 넘으면 남는 증기가 2차로 가고 압력이 올라 끓는점 · 정제기 내부 온도가 오른다. 스팀 100 %에서 정제기 내부가 {N(T100['T'][1], 0)} ℃로 열안정 한계 120 ℃를 넘었다(v146 시험)."),
        ("현장에 쓰려면 무엇이 더 필요한가?",
         "배치별 시계열(스팀 유량 FIH071 · 자켓 TIH074 · 탑 TIH075 · 무게), 탑 온도계 위치, 초류 · 본류 성분 분석값이다. 이 값이 오면 밸브 식 · 자켓 배율 · 분리 계산을 현장값으로 다시 맞춘다."),
    ]

    TERMS = [
        ("전환류", "유출 없이 응축액을 모두 컬럼으로 돌리는 운전. 컬럼 조성을 안정시키는 단계다."),
        ("초류 · 본류 · 후류", "처음 받는 저비점이 많은 액(초류), 제품(본류), 정제기에 남기는 액(후류)."),
        ("범람비", "증기가 충전층의 내려오는 액을 막는 정도. 1이면 액이 쌓이기 시작한다."),
        ("초킹", "배관 속 증기 속도가 음속에 닿아 출구 압력이 더 내려가지 않는 상태."),
        ("이론단 · HETP", "평형 증류 한 번에 해당하는 분리 능력 · 그 능력을 내는 충전 높이."),
        ("부하율", "들어온 열 ÷ 응축기가 받아낼 수 있는 열. 100 %를 넘으면 남는 증기가 다음 응축기로 간다."),
        ("핵비등", "가열면에서 기포가 생기며 끓는 상태. 기포가 액을 휘저어 끓지 않을 때보다 전열이 커진다."),
        ("임계 흐름", "밸브 앞뒤 압력 차가 충분히 커서 유량이 개도만으로 정해지는 상태."),
        ("LT HH Interlock", "탱크 액위가 97 %에 닿으면 받는 밸브를 닫는 연동."),
    ]

    return SEC, FIELD, FIELD_NOTE, CHANGES, QA_ALL, TERMS


# ---------------------------------------------------------------- 쪽 만들기
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500&family=STIX+Two+Text:ital,wght@0,500;1,500&display=swap">')
CSS = """
/* 한 줄 읽기 문서: 위에서 아래로 구간 1 → 8, 구간마다 공식 카드와 예상 질문. 색은 발표자료 · 교과서(틀.py)와 같은 토큰 */
:root { --bg:#f1f3f6; --panel:#ffffff; --ink:#17202b; --sub:#556272; --line:#d2d9e2; --soft:#e8ecf1;
  --heat:#c2410c; --heat-soft:#fde6d8; --liq:#1b64c4; --liq-soft:#cfe2fb; --acc:#0f6e66; --acc-soft:#d6efec; --chg:#8a5d00; --chg-soft:#fbedc2;
  --f-body:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif; --f-mono:"IBM Plex Mono",ui-monospace,Consolas,monospace;
  --f-math:"STIX Two Text","Cambria Math","Times New Roman","IBM Plex Sans KR","Malgun Gothic",serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#0e1319; --panel:#171f29; --ink:#e8eef5; --sub:#9aa8b9; --line:#2a3542; --soft:#1e2733;
  --heat:#ff9160; --heat-soft:#40210f; --liq:#66a9ff; --liq-soft:#17355c; --acc:#45c9ba; --acc-soft:#11322f; --chg:#f1c453; --chg-soft:#3a2e0f; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#0e1319; --panel:#171f29; --ink:#e8eef5; --sub:#9aa8b9; --line:#2a3542; --soft:#1e2733;
  --heat:#ff9160; --heat-soft:#40210f; --liq:#66a9ff; --liq-soft:#17355c; --acc:#45c9ba; --acc-soft:#11322f; --chg:#f1c453; --chg-soft:#3a2e0f; color-scheme:dark }
body { background:var(--bg); color:var(--ink); font-family:var(--f-body); font-size:15px; line-height:1.65; margin:0 }
.wrap { max-width:880px; margin:0 auto; padding-block:28px 64px; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); display:flex; flex-direction:column; gap:28px }
h1 { font-size:26px; line-height:1.3; margin:0; text-wrap:balance; letter-spacing:-.01em }
h2 { font-size:20px; margin:0; display:flex; align-items:baseline; gap:10px; text-wrap:balance }
h2 .no { font-family:var(--f-mono); font-size:14px; color:var(--acc); border:1px solid var(--acc); border-radius:6px; padding:0 7px; line-height:1.6 }
h3 { font-size:16px; margin:0 }
p { margin:0 }
.meta { color:var(--sub); font-size:13.5px; margin-top:6px }
.lead { display:flex; flex-direction:column; gap:10px }
.chain { display:flex; flex-wrap:wrap; gap:6px; align-items:center; font-size:13.5px }
.chain span { background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:2px 8px; white-space:nowrap }
.chain i { color:var(--sub); font-style:normal }
.chain .pr span { border-color:var(--liq); color:var(--liq) }
.toc { display:flex; flex-wrap:wrap; gap:6px 14px; font-size:14px }
.toc a { color:var(--acc); text-decoration:none } .toc a:hover, .toc a:focus-visible { text-decoration:underline }
section { display:flex; flex-direction:column; gap:14px; scroll-margin-top:12px }
.gist { color:var(--sub) }
.cards { display:flex; flex-direction:column; gap:12px }
.card { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; display:flex; flex-direction:column; gap:8px; min-width:0 }
.card header { display:flex; flex-wrap:wrap; gap:6px 10px; align-items:baseline }
.card .nm { color:var(--sub); font-size:13px }
.chg { font-size:12px; color:var(--chg); background:var(--chg-soft); border-radius:5px; padding:0 6px; letter-spacing:.02em }
dl { margin:0; display:grid; grid-template-columns:5.2em 1fr; gap:6px 12px }
dt { color:var(--sub); font-size:13px; padding-top:2px }
dd { margin:0; min-width:0 }
dd.eq { font-family:var(--f-math); font-size:16px; background:var(--soft); border-radius:6px; padding:4px 10px; overflow-x:auto }
dd.val { font-variant-numeric:tabular-nums }
dd .k { font-weight:600; color:var(--sub); font-size:12.5px; margin-right:6px }
sub, sup { font-size:.72em; line-height:0 }
.qa { display:flex; flex-direction:column; gap:10px; border-left:3px solid var(--acc); padding-left:14px }
.qa h3 { color:var(--acc); font-size:14px; letter-spacing:.04em }
.q { font-weight:600 }
.a { color:var(--ink) }
.qi { display:flex; flex-direction:column; gap:2px }
.tbl { overflow-x:auto }
table { border-collapse:collapse; width:100%; font-size:14px; font-variant-numeric:tabular-nums }
th, td { border-bottom:1px solid var(--line); padding:6px 8px; text-align:left; vertical-align:top }
th { color:var(--sub); font-weight:600; font-size:13px }
td.n { white-space:nowrap }
.note { color:var(--sub); font-size:13.5px }
@media (max-width:520px) { dl { grid-template-columns:1fr } dt { padding-top:0 } h1 { font-size:22px } }
@media (prefers-reduced-motion: reduce) { * { scroll-behavior:auto } }
"""

e = html.escape


def card(c):
    chg = f'<span class="chg">{e(c["chg"])} 바뀜</span>' if c.get("chg") else ""
    note = f'<dt>비고</dt><dd>{c["note"]}</dd>' if c.get("note") else ""
    return (f'<article class="card"><header><h3>{e(c["t"])}</h3><span class="nm">{e(c["nm"])}</span>{chg}</header><dl>'
            f'<dt>구하는 값</dt><dd>{c["gets"]}</dd>'
            f'<dt>용도</dt><dd><span class="k">계산</span>{c["calc"]}<br><span class="k">운전</span>{c["plant"]}</dd>'
            f'<dt>식</dt><dd class="eq">{c["eq"]}</dd>'
            f'<dt>지금 값</dt><dd class="val">{c["val"]}</dd>{note}</dl></article>')


def qa_block(items, title="예상 질문"):
    return '<div class="qa"><h3>' + e(title) + '</h3>' + "".join(f'<div class="qi"><p class="q">{e(q)}</p><p class="a">{a}</p></div>' for q, a in items) + "</div>"


def body():
    SEC, FIELD, FIELD_NOTE, CHANGES, QA_ALL, TERMS = content()
    secs = "".join(f'<section id="{s["id"]}"><h2><span class="no">{s["no"]}</span>{e(s["name"])}</h2><p class="gist">{s["gist"]}</p>'
                   f'<div class="cards">{"".join(card(c) for c in s["cards"])}</div>{qa_block(s["qa"])}</section>' for s in SEC)
    toc = "".join(f'<a href="#{s["id"]}">{s["no"]} {e(s["name"])}</a>' for s in SEC) + ('' if PUB else '<a href="#field">현장값과 견줌</a>') + '<a href="#qa">자주 나올 질문</a><a href="#terms">용어</a>'
    chg = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td class='n'>{e(d)}</td></tr>" for a, b, c, d in CHANGES)
    fld = "".join(f"<tr><td>{e(a)}</td><td>{e(u)}</td><td class='n'>{e(b)}</td><td class='n'>{e(c)}</td></tr>" for a, u, b, c in FIELD)
    terms = "".join(f"<tr><td class='n'>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in TERMS)
    return (f'<div class="wrap"><header class="lead"><h1>정제 시뮬레이터 구간별 공식</h1>'
            f'<p class="meta">{e(VER)} 빌드 · CpHf 조건 · 레시피 운전. 지금 값은 이 빌드를 돌려 읽은 값이다(초류 6 h · 본류 30 h · 배치 끝).</p>'
            '<p>공식마다 구하는 값 → 용도(계산 · 운전) → 식 → 지금 값 순서로 적었다. 바뀐 판 표시는 11-21 교과서(v130) 뒤에 바뀐 계산이다.</p>'
            '<div class="chain" aria-label="계산 순서"><span>스팀 밸브</span><i>→</i><span>자켓</span><i>→</i><span>정제기(끓음 · 증발)</span><i>→</i><span>충전 컬럼</span><i>→</i>'
            '<span>증기 배관</span><i>→</i><span>1차 응축기</span><i>→</i><span>환류 · 유출</span><i>→</i><span>회수 탱크</span></div>'
            '<div class="chain pr" aria-label="압력이 정해지는 순서"><i>압력은 거꾸로:</i><span>진공펌프</span><i>→</i><span>응축기</span><i>→</i><span>증기 배관</span><i>→</i><span>컬럼</span><i>→</i><span>정제기 압력 → 끓는점</span></div>'
            f'<nav class="toc" aria-label="차례">{toc}</nav></header>'
            f'<section id="chg"><h2>v130 교과서 뒤 바뀐 계산</h2><div class="tbl"><table><thead><tr><th>항목</th><th>v130</th><th>{e(VER.split(" ")[0])}</th><th>판</th></tr></thead><tbody>{chg}</tbody></table></div></section>'
            f'{secs}'
            + ('' if PUB else f'<section id="field"><h2>현장값과 견줌</h2><p class="gist">{e(FS.get("field_gist", "현장 DB 6배치의 범위와 시뮬레이터 기본 운전(투입 350 kg) 한 경우."))}</p>'
            f'<div class="tbl"><table><thead><tr><th>항목</th><th>단위</th><th>현장 DB</th><th>계산</th></tr></thead><tbody>{fld}</tbody></table></div><p class="note">{e(FIELD_NOTE)}</p></section>') +
            f'<section id="qa"><h2>자주 나올 질문</h2>{qa_block(QA_ALL, "질문과 답")}</section>'
            f'<section id="terms"><h2>용어</h2><div class="tbl"><table><tbody>{terms}</tbody></table></div></section></div>')


TITLE = "정제 구간별 공식"
OUT = {}
MISS0 = sorted(set(MISS))   # 모듈 앞부분(계산에서 바로 쓰는 값)에서 빠진 값 — 판마다 목록을 비우기 전에 모아 둔다
for PUB in (True, False):
    MISS.clear(); B = body()
    OUT[PUB] = (B, sorted(set(MISS)))
FULL = lambda B: (f'<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
                  f'<title>{TITLE}</title>{FONTS}<style>{CSS}</style></head><body>{B}</body></html>\n')
pubB, fullB = OUT[True][0], OUT[False][0]
# 공개 판에 현장 원자료가 남지 않았는지 확인한다
CHK = FS.get("check", [])   # 현장 원자료 숫자(검사 낱말도 현장_문장_구간별공식.json에 둔다 — 소스에 숫자를 남기지 않으려고)
bad = [w for w in ["현장 DB", "현장값과 견줌"] + CHK if w in pubB]
if DBV:
    for k in ("승온_90도_h", "탑_70도_h", "전환류_h", "초류_h", "본류_h", "전체_h"):
        r_ = rng(DBV[k]);  bad += [f"{k} {r_}"] if r_ in pubB and "~" in r_ else []
assert not bad, ("공개 판에 현장 원자료", bad)
_src = (HERE / "구간별공식.py").read_text(encoding="utf-8")
_srcbad = [w for w in CHK if w in _src]
assert not _srcbad, ("소스(깃에 올라감)에 현장 원자료 문장", _srcbad)
(HERE.parent / "정제_구간별_공식.html").write_text(FULL(pubB), encoding="utf-8", newline="\n")
(HERE.parent / "정제_구간별_공식_현장비교.html").write_text(FULL(fullB), encoding="utf-8", newline="\n")
(HERE / "구간별공식_아티팩트.html").write_text(f'<title>{TITLE}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n{FONTS}\n<style>{CSS}</style>\n{pubB}\n', encoding="utf-8", newline="\n")
SECn = content()[0]
print("공개 판", len(FULL(pubB)), "자 · 현장 비교 판", len(FULL(fullB)), "자 · 카드", sum(len(x["cards"]) for x in SECn), "· 빠진 값", sorted(set(MISS0 + OUT[False][1] + OUT[True][1])) or "없음")
