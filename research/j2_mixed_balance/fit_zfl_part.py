"""위팔 영길이 코일: 실제 품번 강성 고정으로 설치 기하 찾기. 사용: python fit_zfl_part.py 이름 k[N/mm] 허용처짐[mm]
제약: 도르래 r=18 mm, 핀–도르래 중심 ≥ 25 mm(정지 상자 J2 −89.4~+16°), 실제 경로 처짐 ≤ 허용의 80%, 상자 처짐 ≤ 허용의 100%."""
import json, sys
import numpy as np, arm, mech
from nm import minimize

name, K, DMAX = sys.argv[1], float(sys.argv[2]) * 1000, float(sys.argv[3]) / 1000
R, CLR = 0.018, 0.025
s = arm.build(True)
Q = arm.samples(s)
q2 = Q[:, 1]
g, _, _ = arm.gravity(s, Q, 3.05)
qs = q2[::6]; gs = g[::6]
qbox = np.radians(np.linspace(-89.4, 16.0, 60))


def cost(p):
    a, phi, b, c0 = p
    if not (0.015 < a < 0.15 and 0.03 < b < 0.25):
        return 1e9
    t, d, AB = mech.zfl_pulley(qs, a, phi, b, R, K, c0)
    _, db, ABb = mech.zfl_pulley(qbox, a, phi, b, R, K, c0)
    if np.isnan(t).any() or np.isnan(db).any():
        return 1e9
    pen = 3000 * (max(0, CLR - ABb.min()) + max(0, d.max() - 0.795 * DMAX) + max(0, db.max() - 0.995 * DMAX) + max(0, -db.min()))
    return np.abs(gs - t).max() + pen


best = None
rng = np.random.default_rng(5)
for i in range(30):
    p0 = np.array([rng.uniform(.02, .1), rng.uniform(-.4, .4), rng.uniform(.04, .15), rng.uniform(-.03, .03)])
    if cost(p0) >= 1e9:
        continue
    o = minimize(cost, p0, options=dict(maxiter=1500))
    if best is None or o.fun < best.fun:
        best = o
a, phi, b, c0 = best.x
t, d, AB = mech.zfl_pulley(q2, a, phi, b, R, K, c0)
_, db, ABb = mech.zfl_pulley(qbox, a, phi, b, R, K, c0)
r = dict(name=name, k=K, dmax=DMAX, a=a, phi=phi, b=b, c0=c0, r=R, res=float(np.abs(g - t).max()), d_path=[float(d.min()), float(d.max())],
         d_box=[float(db.min()), float(db.max())], AB_min=float(ABb.min()), F_max=float(K * db.max()))
print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, ensure_ascii=False))
json.dump(r, open(f"zfl_{name}.json", "w"), ensure_ascii=False)
