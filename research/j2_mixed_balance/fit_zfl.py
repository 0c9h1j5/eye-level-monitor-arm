"""위팔 영길이 코일 크기 찾기(고정 무게 3.05 kg 가운데 맞춤). r = 18 mm 고정, 핀–도르래 거리 ≥ 25 mm(18 + 핀 4 + 틈 3)."""
import numpy as np, arm, mech
from nm import minimize

R = 0.018
CLR = 0.025
s = arm.build(True)
Q = arm.samples(s)
q2 = Q[:, 1]
g, f, _ = arm.gravity(s, Q, 3.05)
qq = np.radians(np.linspace(-59.4, 10.5, 140))
gq = -np.interp(qq, np.sort(q2), g[np.argsort(q2)])  # 표본 보간 대신 사인 근사 확인용
C = np.linalg.lstsq(np.c_[np.sin(q2)], g, rcond=None)[0][0]
print("g(q2) = %.3f sin q2 (3.05 kg)" % C)
qbox = np.radians(np.linspace(-89.4, 16.0, 120))
qmech = np.radians(np.linspace(-100, 100, 201))


def unpack(p):
    a, phi, b, k, c0 = p
    return a, phi, b, k * 1000, c0


def cost(p, verbose=False):
    a, phi, b, k, c0 = unpack(p)
    if not (0.02 < a < 0.12 and 0.03 < b < 0.2 and k > 0):
        return 1e9
    t, d, AB = mech.zfl_pulley(q2[::4], a, phi, b, R, k, c0)
    _, db, ABb = mech.zfl_pulley(qbox, a, phi, b, R, k, c0)
    if np.isnan(t).any() or ABb.min() < CLR or db.min() < 0:
        return 1e9
    res = np.abs(g[::4] - t).max()
    return res + 2.0 * max(0, db.max() - 0.060) * 100     # 처짐 60 mm 넘으면 벌점(다이 스프링 크기 제한)


best = None
rng = np.random.default_rng(3)
for i in range(60):
    p0 = np.array([rng.uniform(.03, .08), rng.uniform(-.3, .3), rng.uniform(.06, .15), rng.uniform(5, 30), rng.uniform(-.02, .02)])
    if cost(p0) > 1e8:
        continue
    o = minimize(cost, p0, options=dict(maxiter=3000))
    if best is None or o.fun < best.fun:
        best = o
a, phi, b, k, c0 = unpack(best.x)
t, d, AB = mech.zfl_pulley(q2, a, phi, b, R, k, c0)
_, db, ABb = mech.zfl_pulley(qbox, a, phi, b, R, k, c0)
_, dm, ABm = mech.zfl_pulley(qmech, a, phi, b, R, k, c0)
print(f"a {a*1e3:.1f} mm φA {np.degrees(phi):.1f}° b {b*1e3:.1f} mm k {k/1e3:.2f} N/mm c0 {c0*1e3:.1f} mm")
print(f"잔여 최대 {np.abs(g-t).max():.2f} N·m · 처짐 경로 {d.min()*1e3:.1f}~{d.max()*1e3:.1f} mm, 정지 상자 {db.min()*1e3:.1f}~{db.max()*1e3:.1f}, 기계 ±100° 최대 {np.nanmax(dm)*1e3:.1f} mm")
print(f"힘 최대 {k*db.max():.0f} N · 핀–도르래 중심 거리 최소 {ABb.min()*1e3:.1f} mm(상자) {np.nanmin(ABm)*1e3:.1f} mm(±100°)")
np.save("zfl_best.npy", best.x)
