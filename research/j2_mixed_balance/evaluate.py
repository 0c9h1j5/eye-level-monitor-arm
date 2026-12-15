"""고정 무게 일체형(2.8~3.3 kg) 비교: A안 혼합 보상(1안 분리 구동 + 위팔 영길이 코일 + 아래팔 절대각 가스) vs B안(현 직렬 구조 + 현 코일 등가 + J2 감속기 강화).
실행: cd research/j2_mixed_balance && uv run --frozen python evaluate.py  → results.json
판정: 설계 = (정적 잔여 + 정지 동적) × 1.35 ≤ 21.0 N·m(EG23-G20 허용 30 × 0.7). 브레이크 유지 = 정적 × 1.35 ≤ 21.0.
공차: 강성/가스 힘 ±10%, 출고 설정 오차 ±10%(고정 설정이라 '조절 오차' 대신), 가스 P2/P1 1.2~1.4(미확인), 모니터 무게중심 ±30 mm(축별 6방향),
손목 처짐(J4 ±175°·J5 −100~+14.5° 격자, 브레이크 유지에만), 0 kg(일체형 본체를 뗀 정비 상태).
"""
import itertools, json, sys
import numpy as np, arm, mech

KG = tuple(np.round(np.arange(2.80, 3.3001, 0.05), 2))
COMS = [(0, 0, 0)] + [tuple(v) for v in 0.03 * np.vstack([np.eye(3), -np.eye(3)])]
STOPS = (0.6, 1.0)
E = (-0.1, 0.0, 0.1)
XS = (1.2, 1.3, 1.4)
ZFL = sys.argv[1] if len(sys.argv) > 1 else "SWM30-250"
GAS = sys.argv[2] if len(sys.argv) > 2 else "SUSPA 16-4-153-100-A23-B23 (01625043, Ø22/10)"
W4 = np.radians(np.linspace(-175, 175, 13)); W5 = np.radians(np.linspace(-100, 14.5, 7))


def wrist_grid(Q, step=25):
    out = []
    for q in Q[::step]:
        for a4, a5 in itertools.product(W4, W5):
            p = q.copy(); p[3] = a4; p[4] = a5; out.append(p)
    return np.array(out)


def mixed():
    s = arm.build(True)
    Q = arm.samples(s); q2 = Q[:, 1]; u = Q[:, 1] + Q[:, 2]
    z = json.load(open(f"zfl_{ZFL}.json"))
    gz = json.load(open("gas_fit.json"))[GAS]
    a, phi, b, F1 = gz["p"]
    tz, dz, _ = mech.zfl_pulley(q2, z["a"], z["phi"], z["b"], z["r"], z["k"], z["c0"])
    tg = {X: mech.gas(u, a, phi, b, F1, X, gz["S"], gz["Lext"])[0] for X in XS}
    QW = wrist_grid(Q); uW = QW[:, 1] + QW[:, 2]
    tgW = {X: mech.gas(uW, a, phi, b, F1, X, gz["S"], gz["Lext"])[0] for X in XS}
    dyn = {kg: arm.dynamic(s, kg=kg) for kg in (KG[0], KG[-1])}
    rows = []
    for kg in KG + (0.0,):
        r = {"kg": kg}
        for stack, es in (("k", [(e, 0) for e in E]), ("k+set", list(itertools.product(E, E)))):
            w2 = w3 = 0.0
            for com in COMS:
                g, f, _ = arm.gravity(s, Q, kg, com)
                for e1, e2 in es:
                    sc = (1 + e1) * (1 + e2)
                    w2 = max(w2, np.abs(g - sc * tz).max())
                    for X in XS:
                        w3 = max(w3, np.abs(f - sc * tg[X]).max())
            r[stack] = (w2, w3)
        # 손목 처짐(브레이크): 공칭 무게중심, k+set 최악
        _, fW, _ = arm.gravity(s, QW, kg)
        r["wrist_J3"] = max(np.abs(fW - (1 + e1) * (1 + e2) * tgW[X]).max() for e1, e2 in itertools.product(E, E) for X in XS)
        g0, f0, _ = arm.gravity(s, Q, kg)
        r["nominal"] = (float(np.abs(g0 - tz).max()), float(np.abs(f0 - tg[1.3]).max()))
        rows.append(r)
    d = dyn[KG[-1]]
    return dict(rows=rows, dyn=d, zfl=z, gas=dict(name=GAS, **gz), defl=[float(dz.min()), float(dz.max())])


def serial():
    s = arm.build(reloc=False)
    s.m.body_mass[s.m.body("j1_link").id] += 0.35
    s.m.body_mass[s.m.body("j2_link").id] += 0.35
    Q = arm.samples(s)
    k = s.k.copy()
    om = np.max([s.omega(key) for key in arm.REAL], axis=0)
    s.ct.set_payload(s.m, KG[-1])
    dynk = s.max_inertia(Q) * om
    G0 = s.gravity(Q, 3.05)
    ref = {j: ((Q[:, j] + G0[:, j] / k[j - 1]).max() + (Q[:, j] + G0[:, j] / k[j - 1]).min()) / 2 for j in (1, 2)}
    QW = wrist_grid(Q)
    rows = []
    for kg in KG + (0.0,):
        r = {"kg": kg}
        for stack, es in (("k", [(e, 0) for e in E]), ("k+set", list(itertools.product(E, E)))):
            w = [0.0, 0.0]
            for com in COMS:
                G = arm.gravity(s, Q, kg, com)[2]
                for e1, e2 in es:
                    for i, j in enumerate((1, 2)):
                        # 설정 오차는 springref를 (토크 진폭 기준) ±10% 옮긴 것과 같게: 스프링 토크 전체에 배율
                        w[i] = max(w[i], np.abs(G[:, j] + k[j - 1] * (1 + e1) * (1 + e2) * (Q[:, j] - ref[j])).max())
            r[stack] = tuple(w)
        GW = arm.gravity(s, QW, kg)[2]
        r["wrist"] = tuple(max(np.abs(GW[:, j] + k[j - 1] * (1 + e1) * (1 + e2) * (QW[:, j] - ref[j])).max() for e1, e2 in itertools.product(E, E)) for j in (1, 2))
        G = arm.gravity(s, Q, kg)[2]
        r["nominal"] = tuple(float(np.abs(G[:, j] + k[j - 1] * (Q[:, j] - ref[j])).max()) for j in (1, 2))
        rows.append(r)
    return dict(rows=rows, dynk=dynk[1:3].tolist(), omega=om[1:3].tolist(), k=k.tolist(), ref=ref)


if __name__ == "__main__":
    out = {"mixed": mixed(), "serial": serial(), "zfl": ZFL, "gas": GAS}
    json.dump(out, open(sys.argv[3] if len(sys.argv) > 3 else "results.json", "w"), ensure_ascii=False, indent=1, default=float)
    M, S = out["mixed"], out["serial"]
    d = M["dyn"]
    print("A안 동적 계수(N·m·s, 결합항 포함) J2'", round(d["k2"], 3), "Ju", round(d["ku"], 3))
    for r in M["rows"]:
        line = f"A {r['kg']:.2f} kg 공칭 {r['nominal'][0]:.2f}/{r['nominal'][1]:.2f}"
        for st in ("k", "k+set"):
            w2, w3 = r[st]
            for t in STOPS:
                line += f" | {st} {t}s J2 {100*(w2+d['k2']/t)*1.35/21:.0f}% J3 {100*(w3+d['ku']/t)*1.35/21:.0f}%"
            line += f" brake {100*w2*1.35/21:.0f}/{100*w3*1.35/21:.0f}%"
        line += f" wrist-brake J3 {100*r['wrist_J3']*1.35/21:.0f}%"
        print(line)
    dk = S["dynk"]
    for r in S["rows"]:
        line = f"B {r['kg']:.2f} kg 공칭 {r['nominal'][0]:.1f}/{r['nominal'][1]:.1f}"
        for st in ("k", "k+set"):
            w2, w3 = r[st]
            for t in STOPS:
                line += f" | {st} {t}s J2 {(w2+dk[0]/t)*1.35:.1f}N·m({100*(w2+dk[0]/t)*1.35/21:.0f}%) J3 {100*(w3+dk[1]/t)*1.35/21:.0f}%"
        line += f" brake(wrist) J2 {r['wrist'][0]*1.35:.1f} J3 {r['wrist'][1]*1.35:.1f} N·m"
        print(line)
