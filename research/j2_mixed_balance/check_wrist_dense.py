"""손목 격자 조밀도 점검: J4 5°·J5 5° 간격(경로 표본 3개마다 1개)에서 A안 J3 브레이크 유지 최악(2.8·3.3 kg, 상자 무게중심, 모든 배율·X)."""
import json, sys, numpy as np, arm, mech, evaluate as ev
GS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.945
ev.W4 = np.radians(np.arange(-175, 175.01, 5)); ev.W5 = np.radians(np.append(np.arange(-100, 14.5, 5), 14.5))
s = arm.build(True); Q = arm.samples(s)[::3]; W = ev.wrist_grid(Q)
gz = json.load(open("gas_fit.json"))[ev.GAS]; a, phi, b, F1 = gz["p"]
tgW = [mech.gas(W[:, 1] + W[:, 2], a, phi, b, F1 * GS, X, gz["S"], gz["Lext"])[0] for X in ev.XS]
BW = arm.basis(s, W)
for kg in (2.8, 3.3):
    h = ev.worst(BW, kg, [(3, tgW)], ev.BOX, {3: lambda G: G[:, 2]})[0] * 1.35
    print(f"{kg} kg 조밀 손목 격자({len(W)}점) J3 유지 {h:.2f} N·m ({100*h/21:.1f}%)")
