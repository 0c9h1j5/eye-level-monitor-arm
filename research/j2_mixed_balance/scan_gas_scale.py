"""가스 F1 배율 탐색: 손목 처짐 포함 J3 브레이크 유지(상자 무게중심, 배율 0.81~1.21, X 1.2~1.4)와 경로 설계(0.6 s) 최악을 F1 배율별로 본다."""
import json, numpy as np, arm, mech, evaluate as ev
s = arm.build(True); Q = arm.samples(s); W = ev.wrist_grid(Q)
gz = json.load(open("gas_fit.json"))[ev.GAS]; a, phi, b, F1 = gz["p"]
BQ, BW = arm.basis(s, Q), arm.basis(s, W)
cols = {3: lambda G: G[:, 2]}
dyn = {kg: arm.dynamic(s, kg=kg, coms=[(0, 0, 0)] + arm.CORNERS)["ku"] for kg in (2.8, 3.3)}
for sc in np.arange(0.80, 1.101, 0.02):
    tg = [mech.gas(Q[:, 1] + Q[:, 2], a, phi, b, F1 * sc, X, gz["S"], gz["Lext"])[0] for X in ev.XS]
    tgW = [mech.gas(W[:, 1] + W[:, 2], a, phi, b, F1 * sc, X, gz["S"], gz["Lext"])[0] for X in ev.XS]
    h = max(ev.worst(BW, kg, [(3, tgW)], ev.BOX, cols)[0] for kg in (2.8, 3.3)) * 1.35 / 21 * 100
    p = max(ev.pct(ev.worst(BQ, kg, [(3, tg)], ev.BOX, cols)[0], dyn[kg], 0.6) for kg in (2.8, 3.3))
    print(f"F1 배율 {sc:.2f} (F1 {F1*sc:.0f} N): 손목 유지 J3 최악 {h:.1f}% · 경로 0.6 s J3 최악 {p:.1f}%")
