"""B안(가스 없음): 현 직렬 구조(J3 모듈 위팔 끝, 모델 그대로) + 현 선형 코일 등가(J2 32.60, J3 9.92 N·m/rad) + J2 감속기 강화.
일체형 고정 무게 2.8~3.3 kg, 무게 조절 나사 없음(고정 springref 하나). 실제 이동 7경로.
출력: 필요한 J2 감속기 출력 토크 = 설계 토크 / 0.7 (70% 규칙), 브레이크 유지 정적×1.35.
"""
import itertools
import numpy as np
import arm

KG = tuple(np.round(np.arange(2.8, 3.3001, 0.1), 2))
COMS = [(0, 0, 0)] + [tuple(v) for v in 0.03 * np.vstack([np.eye(3), -np.eye(3)])]


def run(k_scale=(1.0, 1.0), refit_k=False):
    s = arm.build(reloc=False)
    s.m.body_mass[s.m.body("j1_link").id] += 0.35   # 브레이크 모터 차(check_torque_paths BRAKE_KG)
    s.m.body_mass[s.m.body("j2_link").id] += 0.35
    s.inertia = s.max_inertia(arm.samples(s))
    Q = arm.samples(s)
    k = s.k.copy()
    om = np.max([s.omega(key) for key in arm.REAL], axis=0)
    dyn_k = s.max_inertia(Q) * om            # N·m·s
    # 고정 설정: 3.05 kg 공칭 중력에서 다섯 점 잔여 최대를 최소화하는 springref(직선 스프링, 경로 전체)
    G0 = s.gravity(Q, 3.05)
    ref = {}
    for j in (1, 2):
        c = Q[:, j] + G0[:, j] / k[j - 1]
        ref[j] = (c.max() + c.min()) / 2
    res = {}
    for kg in KG:
        for com in COMS:
            G = arm.gravity(s, Q, kg, com)[2]
            for e in itertools.product((-0.1, 0, 0.1), repeat=2):
                for j in (1, 2):
                    r = G[:, j] + k[j - 1] * (1 + e[j - 1]) * (Q[:, j] - ref[j])
                    res[j] = max(res.get(j, 0), np.abs(r).max())
    return s, res, dyn_k, k, ref


if __name__ == "__main__":
    s, res, dyn_k, k, ref = run()
    print("고정 springref(rad)", {j: round(v, 3) for j, v in ref.items()}, "k", k)
    print("최악 정적 잔여(2.8~3.3 kg, k ±10%%, 무게중심 ±30 mm): J2 %.1f J3 %.1f N·m" % (res[1], res[2]))
    for t in (0.6, 1.0):
        d2 = (res[1] + dyn_k[1] / t) * arm.MARGIN
        d3 = (res[2] + dyn_k[2] / t) * arm.MARGIN
        print(f" 정지 {t}s: 동적 J2 {dyn_k[1]/t:.2f} J3 {dyn_k[2]/t:.2f} → 설계 J2 {d2:.1f} N·m({100*d2/21:.0f}% of EG23-G20 한도) 필요 감속기 허용 ≥ {d2/0.7:.1f} N·m · J3 {d3:.1f}({100*d3/21:.0f}%)")
    print(" 브레이크 유지 J2 %.1f (필요 출력 유지력 ≥ %.1f) J3 %.1f N·m" % (res[1]*1.35, res[1]*1.35/0.7, res[2]*1.35))
