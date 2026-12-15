"""고정 무게 일체형(2.8~3.3 kg) 비교 — 2026-12-16 재검토 반영판.
A안 혼합 보상(1안 분리 구동 + 위팔 영길이 코일 + 아래팔 절대각 가스) vs B안(현 직렬 구조 + 현 코일 등가 + 감속기 강화).
실행: cd research/j2_mixed_balance && uv run --frozen python evaluate.py [코일] [가스] [출력.json] [가스배율]

판정: 설계 = (정적 잔여 + 정지 동적) × 1.35 ≤ 21.0 N·m, 브레이크 유지 = 정적 × 1.35 ≤ 21.0.
공차 정의(모든 조합의 최댓값):
  - 보상 배율: 축마다 독립으로 강성(또는 가스 힘) {0.9,1,1.1} × 출고 설정 {0.9,1,1.1} → 0.81~1.21 (토크에 선형이라 양 끝이 최악)
  - 가스 F2/F1(X) {1.2, 1.3, 1.4} (제조사 값 미확인)
  - 모니터 무게중심: 축별 6방향(±30 mm 한 축씩)과 세 축 독립 상자 8모서리(정적은 c에 선형이라 모서리가 최악) — 둘 다 보고, 판정은 상자
  - 동적: 관성을 그 무게로, 무게중심 상자 모서리 9곳(공칭 포함) 최대로 계산(결합항 절댓값 합)
  - 브레이크 유지: 실제 7경로 전 표본 × 손목 격자(J4 −175~175° 13점 × J5 −100~+14.5° 7점, 격자라 연속 최악 보장은 아님)
"""
import itertools, json, sys
import numpy as np, arm, mech

KG = tuple(np.round(np.arange(2.80, 3.3001, 0.05), 2))
AXIS6 = [tuple(v) for v in 0.03 * np.vstack([np.eye(3), -np.eye(3)])]
BOX = arm.CORNERS
SC = (0.81, 1.0, 1.21)
XS = (1.2, 1.3, 1.4)
ZFL = sys.argv[1] if len(sys.argv) > 1 else "SWM30-200"
GAS = sys.argv[2] if len(sys.argv) > 2 else "SUSPA 16-4-153-100-A23-B23 (01625043, Ø22/10)"
OUT = sys.argv[3] if len(sys.argv) > 3 else "results.json"
GSCALE = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
W4 = np.radians(np.linspace(-175, 175, 13)); W5 = np.radians(np.linspace(-100, 14.5, 7))


def wrist_grid(Q):
    n = len(Q)
    W = np.repeat(Q, len(W4) * len(W5), axis=0)
    g4, g5 = np.meshgrid(W4, W5, indexing="ij")
    W[:, 3] = np.tile(g4.ravel(), n); W[:, 4] = np.tile(g5.ravel(), n)
    return W


def worst(B, kg, comps, coms, cols):
    """comps: [(j, 보상 토크 배열들의 목록)] → 축별 max|중력 − 배율·보상| (조합 전부)."""
    out = []
    for j, ts in comps:
        w = 0.0
        for com in coms:
            G = arm.static_from_basis(B, kg, com)
            gj = cols[j](G)
            for t in ts:
                for sc in SC:
                    w = max(w, float(np.abs(gj - sc * t).max()))
        out.append(w)
    return out


def mixed():
    s = arm.build(True)
    Q = arm.samples(s); W = wrist_grid(Q)
    z = json.load(open(f"zfl_{ZFL}.json")); gz = json.load(open("gas_fit.json"))[GAS]
    a, phi, b, F1 = gz["p"]; F1 *= GSCALE
    tz, dz, _ = mech.zfl_pulley(Q[:, 1], z["a"], z["phi"], z["b"], z["r"], z["k"], z["c0"])
    assert not np.isnan(tz).any(), "코일 모델 무효 자세가 경로에 있음"
    tg = [mech.gas(Q[:, 1] + Q[:, 2], a, phi, b, F1, X, gz["S"], gz["Lext"])[0] for X in XS]
    tgW = [mech.gas(W[:, 1] + W[:, 2], a, phi, b, F1, X, gz["S"], gz["Lext"])[0] for X in XS]
    BQ, BW = arm.basis(s, Q), arm.basis(s, W)
    cols = {2: lambda G: G[:, 1] - G[:, 2], 3: lambda G: G[:, 2]}
    rows = []
    for kg in KG + (0.0,):
        r = {"kg": kg}
        r["nominal"] = worst(BQ, kg, [(2, [tz]), (3, [tg[1]])], [(0, 0, 0)], cols) if True else None
        r["nominal"] = [float(np.abs(cols[2](arm.static_from_basis(BQ, kg, (0, 0, 0))) - tz).max()),
                        float(np.abs(cols[3](arm.static_from_basis(BQ, kg, (0, 0, 0))) - tg[1]).max())]
        r["axis6"] = worst(BQ, kg, [(2, [tz]), (3, tg)], AXIS6 + [(0, 0, 0)], cols)
        r["box"] = worst(BQ, kg, [(2, [tz]), (3, tg)], BOX, cols)
        r["k_only_box"] = None
        r["hold_box"] = worst(BW, kg, [(2, [np.repeat(tz, len(W) // len(Q))]), (3, tgW)], BOX, cols)
        d = arm.dynamic(s, kg=kg, coms=[(0, 0, 0)] + BOX)
        r["dyn"] = {k: float(v) for k, v in d.items()}
        rows.append(r)
    x = mech.gas(Q[:, 1] + Q[:, 2], a, phi, b, F1, 1.3, gz["S"], gz["Lext"])
    ang, rel, lat = mech.gas_pin_angles(Q[:, 1] + Q[:, 2], a, phi, b)
    geo = dict(L=[float(x[1].min()), float(x[1].max())], x=[float(x[2].min()), float(x[2].max())],
               gamma_deg=[float(np.degrees(x[3].min())), float(np.degrees(x[3].max()))],
               F_max_X14_nom=float(F1 * (1 + 0.4 * (x[2].max() - 0.005) / (gz["S"] - 0.010))),
               bracket_angle_span_deg=float(np.degrees(np.ptp(ang))), forearm_angle_span_deg=float(np.degrees(np.ptp(rel))),
               pinA_lateral_mm=[float(lat.min() * 1e3), float(lat.max() * 1e3)], F1=F1)
    return dict(rows=rows, zfl=z, gas=dict(name=GAS, **gz), gas_geo=geo, defl=[float(dz.min()), float(dz.max())], gscale=GSCALE)


def serial():
    s = arm.build(reloc=False)
    s.m.body_mass[s.m.body("j1_link").id] += 0.35
    s.m.body_mass[s.m.body("j2_link").id] += 0.35
    Q = arm.samples(s); W = wrist_grid(Q)
    k = s.k.copy()
    om = np.max([s.omega(key) for key in arm.REAL], axis=0)
    G0 = s.gravity(Q, 3.05)
    ref = {j: ((Q[:, j] + G0[:, j] / k[j - 1]).max() + (Q[:, j] + G0[:, j] / k[j - 1]).min()) / 2 for j in (1, 2)}
    BQ, BW = arm.basis(s, Q), arm.basis(s, W)
    cols = {1: lambda G: G[:, 1], 2: lambda G: G[:, 2]}
    sp = lambda X, j: -k[j - 1] * (X[:, j] - ref[j])       # 스프링이 내 주는 토크(구동기 몫 = G − 이것)
    rows = []
    mb = s.m.body("monitor").id
    for kg in KG + (0.0,):
        r = {"kg": kg}
        r["nominal"] = [float(np.abs(arm.static_from_basis(BQ, kg, (0, 0, 0))[:, j] - sp(Q, j)).max()) for j in (1, 2)]
        r["axis6"] = worst(BQ, kg, [(1, [sp(Q, 1)]), (2, [sp(Q, 2)])], AXIS6 + [(0, 0, 0)], cols)
        r["box"] = worst(BQ, kg, [(1, [sp(Q, 1)]), (2, [sp(Q, 2)])], BOX, cols)
        r["hold_box"] = worst(BW, kg, [(1, [sp(W, 1)]), (2, [sp(W, 2)])], BOX, cols)
        # 관성: 그 무게, 무게중심 모서리 최대(대각, 저장소 Study와 같은 식)
        s.design_kg = max(kg, 1e-6)
        inert = np.zeros(6)
        for c in [(0, 0, 0)] + BOX:
            old = s.m.body_ipos[mb].copy(); s.m.body_ipos[mb] = old + np.array(c)
            inert = np.maximum(inert, s.max_inertia(Q)); s.m.body_ipos[mb] = old
        r["dynk"] = (inert * om)[1:3].tolist()
        rows.append(r)
    return dict(rows=rows, omega=om[1:3].tolist(), k=k.tolist(), ref=ref)


def pct(st, dy, t):
    return 100 * (st + dy / t) * 1.35 / 21


if __name__ == "__main__":
    out = {"mixed": mixed(), "serial": serial(), "zfl": ZFL, "gas": GAS}
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1, default=float)
    M, S = out["mixed"], out["serial"]
    print("A안 가스 기하", {k: (np.round(v, 2).tolist() if isinstance(v, list) else round(v, 2)) for k, v in M["gas_geo"].items()})
    for r in M["rows"]:
        d = r["dyn"]
        line = f"A {r['kg']:.2f} kg 공칭 {r['nominal'][0]:.2f}/{r['nominal'][1]:.2f} 동적계수 {d['k2']:.3f}/{d['ku']:.3f}"
        for tag in ("axis6", "box"):
            w2, w3 = r[tag]
            line += f" | {tag} " + " ".join(f"{t}s {pct(w2, d['k2'], t):.0f}/{pct(w3, d['ku'], t):.0f}%" for t in (0.6, 1.0))
        h2, h3 = r["hold_box"]
        line += f" | 경로유지 {100*r['box'][0]*1.35/21:.1f}/{100*r['box'][1]*1.35/21:.1f}% 손목유지(상자) {h2*1.35:.2f}/{h3*1.35:.2f} N·m ({100*h2*1.35/21:.1f}/{100*h3*1.35/21:.1f}%)"
        print(line)
    for r in S["rows"]:
        dk = r["dynk"]
        line = f"B {r['kg']:.2f} kg 공칭 {r['nominal'][0]:.1f}/{r['nominal'][1]:.1f} 동적계수 {dk[0]:.3f}/{dk[1]:.3f}"
        for tag in ("axis6", "box"):
            w2, w3 = r[tag]
            line += f" | {tag} " + " ".join(f"{t}s J2 {(w2+dk[0]/t)*1.35:.2f} N·m J3 {pct(w3, dk[1], t):.0f}%" for t in (0.6, 1.0))
        h2, h3 = r["hold_box"]
        line += f" | 손목유지(상자) J2 {h2*1.35:.2f} J3 {h3*1.35:.2f} N·m"
        print(line)
