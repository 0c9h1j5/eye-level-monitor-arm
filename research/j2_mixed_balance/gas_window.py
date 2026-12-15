"""가스 F1 배율 창(교집합)·최소최대 교점·온도 별도 누적·앞 판 비교·코일 +16° 횡여유를 직접 계산한다(검산 수치 재현).
배율 x = F1 / 맞춤 F1(gas_fit.json). 각 자세에서 |h − x·sc·t| + 무게중심 상자 반경(정적이 무게중심에 선형이라 kg·0.03·Σ|D_i|)이 볼록이라
제약을 만족하는 x는 구간이며, 양 끝을 이분법으로 찾는다. 경로 설계(0.6 s, 동적 포함)와 손목 처짐 유지(동적 없음) 두 제약.
실행: uv run --frozen python gas_window.py > gas_window.txt"""
import json, numpy as np, arm, mech, evaluate as ev

s = arm.build(True); Q = arm.samples(s); W = ev.wrist_grid(Q)
gz = json.load(open("gas_fit.json"))[ev.GAS]; a, phi, b, F1 = gz["p"]; S, Lx = gz["S"], gz["Lext"]
BQ, BW = arm.basis(s, Q), arm.basis(s, W)
dyn = {kg: arm.dynamic(s, kg=kg, coms=[(0, 0, 0)] + arm.CORNERS)["ku"] for kg in ev.KG}
tQ = {X: mech.gas(Q[:, 1] + Q[:, 2], a, phi, b, F1, X, S, Lx)[0] for X in ev.XS}
tW = {X: mech.gas(W[:, 1] + W[:, 2], a, phi, b, F1, X, S, Lx)[0] for X in ev.XS}
LIM = 21.0 / 1.35


def pre(B, kg):
    h = arm.static_from_basis(B, kg, (0, 0, 0))[:, 2]
    rad = kg * 0.03 * sum(np.abs(d[:, 2]) for d in B[2])
    return h, rad


PQ = {kg: pre(BQ, kg) for kg in ev.KG}; PW = {kg: pre(BW, kg) for kg in ev.KG}


def path_pct(x, extra=1.0):
    return max((np.abs(h - x * extra * sc * tQ[X]) + rad).max() + dyn[kg] / 0.6 for kg, (h, rad) in PQ.items() for sc in ev.SC for X in ev.XS) / LIM * 100


def hold_pct(x, extra=1.0):
    return max((np.abs(h - x * extra * sc * tW[X]) + rad).max() for kg, (h, rad) in PW.items() for sc in ev.SC for X in ev.XS) / LIM * 100


def edge(f, lo, hi):
    """f(lo) > 100 ≥ f(hi) 또는 반대인 경계를 이분법으로."""
    flo = f(lo) > 100
    for _ in range(40):
        m = (lo + hi) / 2
        if (f(m) > 100) == flo:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


xs = np.arange(0.70, 1.15, 0.01)
pp = [path_pct(x) for x in xs]; hh = [hold_pct(x) for x in xs]
ip = [x for x, v in zip(xs, pp) if v <= 100]; ih = [x for x, v in zip(xs, hh) if v <= 100]
p_lo, p_hi = edge(path_pct, ip[0] - 0.01, ip[0]), edge(path_pct, ip[-1], ip[-1] + 0.01)
h_lo, h_hi = edge(hold_pct, ih[0] - 0.01, ih[0]), edge(hold_pct, ih[-1], ih[-1] + 0.01)
print(f"맞춤 F1 {F1:.2f} N (gas_fit.json)")
print(f"경로 0.6 s ≤100% 창: {p_lo:.5f}~{p_hi:.5f}배 ({p_lo*F1:.0f}~{p_hi*F1:.0f} N)")
print(f"손목 처짐 유지 ≤100% 창: {h_lo:.5f}~{h_hi:.5f}배 ({h_lo*F1:.0f}~{h_hi*F1:.0f} N)")
lo, hi = max(p_lo, h_lo), min(p_hi, h_hi)
print(f"교집합: {lo:.5f}~{hi:.5f}배 ({lo*F1:.0f}~{hi*F1:.0f} N)")
l, u = 0.90, 0.97
for _ in range(40):
    m = (l + u) / 2
    if path_pct(m) > hold_pct(m):
        l = m
    else:
        u = m
xm = (l + u) / 2
print(f"최소최대 교점: {xm:.5f}배 = {xm*F1:.1f} N → 경로 {path_pct(xm):.2f}% · 유지 {hold_pct(xm):.2f}%")
for x in (xm, 0.945):
    print(f"배율 {x:.5f} ({x*F1:.1f} N): 기본 공차 경로 {path_pct(x):.2f}% 유지 {hold_pct(x):.2f}% | 온도 +10°C(+3.5% 별도 누적) 경로 {path_pct(x,1.035):.2f}% 유지 {hold_pct(x,1.035):.2f}%"
          f" | −10°C(−3.5%) 경로 {path_pct(x,0.965):.2f}% 유지 {hold_pct(x,0.965):.2f}%")

# 앞 판 비교: 옛 기하(커밋 523a5b8 gas_fit) + 새 힘식, 2.8 kg 손목 처짐 유지(N·m)
old = dict(p=[0.02342627876880882, 2.97079799724843, 0.24179260165669, 1147.095642644863])
oa, ophi, ob, oF = old["p"]
tWo = {X: mech.gas(W[:, 1] + W[:, 2], oa, ophi, ob, oF, X, S, Lx)[0] for X in ev.XS}
h, rad = PW[2.8]
v_old = max((np.abs(h - sc * tWo[X]) + rad).max() for sc in ev.SC for X in ev.XS) * 1.35
v_new = max((np.abs(h - sc * tW[X]) + rad).max() for sc in ev.SC for X in ev.XS) * 1.35
print(f"앞 판 옛 기하 F1 1147.1 N + 새 힘식: 2.8 kg 손목 유지 {v_old:.2f} N·m ({v_old/21*100:.1f}%)")
print(f"새 기하 맞춤 F1 {F1:.1f} N(배율 1.0): 2.8 kg 손목 유지 {v_new:.2f} N·m ({v_new/21*100:.1f}%)")

# 0 kg 정비 상태
h0, r0 = pre(BW, 0.0)
for x in (xm, 0.945):
    v0 = max((np.abs(h0 - x * sc * tW[X]) + r0).max() for sc in ev.SC for X in ev.XS) * 1.35
    print(f"0 kg(본체 분리) 배율 {x:.5f}: 손목 처짐 J3 유지 {v0:.2f} N·m ({v0/21*100:.1f}%)")

# 코일: 줄 이탈각과 +16°에서의 명목 횡여유
z = json.load(open("zfl_SWM30-200.json"))
dep = np.degrees(z["phi"] + np.arcsin(z["r"] / z["a"]))
marg = 1000 * (z["r"] - z["a"] * np.sin(np.radians(16) - z["phi"]))
print(f"코일 줄 이탈각 +{dep:.5f}° · +16°에서 명목 횡여유 {marg:.3f} mm(줄 굵기·핀 머리·공차·면외 오프셋 제외, 실물 마진 아님)")
print(f"코일 공칭 최대 힘 {z['F_max']:.0f} N, 배율 1.21 {z['F_max']*1.21:.0f} N")
