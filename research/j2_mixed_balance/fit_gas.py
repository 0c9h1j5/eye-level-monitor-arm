"""아래팔 절대각 가스 쇼바 설치 기하 찾기(고정 무게 3.05 kg 맞춤). 후보 품번별로 행정·펼친 길이 고정, F1만 주문 충전 범위 안에서 자유.
P2/P1(X)는 제조사 페이지에서 확인 못 해 1.3을 가운데로 두고 평가 때 1.2~1.4로 흔든다."""
import json
import numpy as np, arm, mech
from nm import minimize

# (이름, 행정 S, 펼친 핀 간 길이 Lext, F1 최소, 최대, 근거)
PARTS = [
    ("Bansbach QS-19-050 (Ø8/19)", 0.050, 0.164, 50, 700, "bansbach.com/en/quick-ship EL2 164, 50–700 N"),
    ("Bansbach QS-22-050 (Ø10/22)", 0.050, 0.164, 80, 1300, "bansbach.com/en/quick-ship EL2 164, 80–1300 N"),
    ("SUSPA 16-4-153-100-A23-B23 (01625043, Ø22/10)", 0.095, 0.283, 100, 1200, "SUSPA Liftline p12 L 283±2, 행정 95, 100–1200 N"),
]
X0 = 1.3
GMIN, GMAX = np.radians(5), np.radians(175)
s = arm.build(True)
Q = arm.samples(s)
u = Q[:, 1] + Q[:, 2]
_, f, _ = arm.gravity(s, Q, 3.05)
sel = slice(None, None, 3)


def make_cost(S, Lext, Fmin, Fmax):
    def cost(p):
        a, phi, b, F1 = p
        if not (0.02 < a < 0.10 and 0.05 < b < 0.29 and Fmin <= F1 <= Fmax):
            return 1e9
        t, L, x, gam = mech.gas(u[sel], a, phi, b, F1, X0, S, Lext)
        if x.min() < 0.005 or x.max() > S - 0.005 or gam.min() < GMIN or gam.max() > GMAX:
            return 1e9 + 1e3 * (max(0, 0.005 - x.min()) + max(0, x.max() - S + 0.005))
        return np.abs(f[sel] - t).max()
    return cost


out = {}
rng = np.random.default_rng(11)
for name, S, Lext, Fmin, Fmax, src in PARTS:
    cost = make_cost(S, Lext, Fmin, Fmax)
    best = None
    for i in range(400):
        p0 = np.array([rng.uniform(.02, .10), rng.uniform(-np.pi, np.pi), rng.uniform(.05, .29), rng.uniform(Fmin, Fmax)])
        if cost(p0) >= 1e9:
            continue
        o = minimize(cost, p0, options=dict(maxiter=1500))
        if best is None or o.fun < best.fun:
            best = o
    if best is None:
        print(name, "→ 행정·γ 제약을 만족하는 설치 기하를 찾지 못함(무작위 400회)"); out[name] = None; continue
    a, phi, b, F1 = best.x
    t, L, x, gam = mech.gas(u, a, phi, b, F1, X0, S, Lext)
    print(f"{name}: a {a*1e3:.1f} mm φA {np.degrees(phi):.1f}° b {b*1e3:.1f} mm F1 {F1:.0f} N → 잔여 최대 {np.abs(f-t).max():.2f} N·m"
          f" · 압축 {x.min()*1e3:.1f}~{x.max()*1e3:.1f}/{S*1e3:.0f} mm · γ {np.degrees(gam.min()):.1f}~{np.degrees(gam.max()):.1f}° · 힘 최대 {F1*(1+(X0-1)*(x.max()-0.005)/(S-0.010)):.0f} N")
    out[name] = dict(p=best.x.tolist(), S=S, Lext=Lext, Fmin=Fmin, Fmax=Fmax, src=src, res=float(np.abs(f - t).max()))
json.dump(out, open("gas_fit.json", "w"), ensure_ascii=False, indent=1)
