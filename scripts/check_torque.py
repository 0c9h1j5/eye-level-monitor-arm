"""구동 토크 확인(D06-4 PR-A): v3 모델의 축별 필요 토크를 구하고 후보 구동 부품과 비교한다.

사용: uv run python scripts/check_torque.py [모델 파일, 기본 models/monitor_arm_v3.xml] [--strict] [--fit]

- 자세: blender/scene_v3_poses.json의 q_rad(sit·lean·recline·stand = 이동 목표 4곳, head_forward = 참고점).
  head_forward는 J1이 반대쪽으로 도는 해(J2 부호가 뒤집힘)라 균형 스프링 계산·필요 토크에서 뺀다.
- 정적 토크: 모니터 질량 2·5·6 kg마다 중력 토크(MuJoCo qfrc_bias)에서 수동 힘(균형 스프링 qfrc_passive)을 뺀 값 = 구동기가 내야 할 토크.
- 동적 토크(R-11): 목표 4곳 사이 최대 이동량을 4.0 s 삼각 속도로 가다 0.1 s에 멈출 때 `최대 관성 × 최대 각속도 / 0.1 s`.
- 설계 토크 = (6 kg 정적 최댓값 + 정지 동적) × 1.5.
- 후보 비교: DRIVES 표의 사용 가능 토크 = min(모터 토크 × 감속비 × 효율, 감속기 최대 허용 토크). 판정은 주인 규칙대로 `설계 토크 ≤ 0.7 × 사용 가능 토크`(RULE)다. 값이 확인되지 않은 칸은 None(확인 필요)이라 판정하지 않는다.
- 백래시: 후보의 백래시(arcmin) × 관절축에서 화면 가운데까지 수직 거리(목표 4곳 최댓값)를 팔끝 위치 오차(mm)로 환산해 R-02 15 mm 몫과 비교한다(출력축 엔코더 폐루프로 줄어들 수 있으나 여기서는 최악으로 더한다).
- --fit: 4 kg 기준으로 J2·J3 균형 스프링 stiffness·springref를 맞춰 출력하고, 스프링을 달았을 때 잔여·설계 토크를 (고정 스프링 / 설치 때 무게에 맞춰 springref만 조절)로 비교한다.
- --strict: 판정이 FAIL인 후보가 있으면 종료 코드 1.
"""
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_reach as cr   # noqa: E402  (load_scene 재사용)

ROOT = Path(__file__).resolve().parent.parent
POSES_JSON = ROOT / "blender/scene_v3_poses.json"
TARGETS = ["sit", "lean", "recline", "stand"]
PAYLOADS = (2.0, 5.0, 6.0)      # kg. D03 범위 2~6 kg, 장면 기본 5 kg
T_MOVE, T_STOP = 4.0, 0.1       # s. R-03 이동 4.0 s, R-11 정지 0.1 s
MARGIN = 1.5                    # 설계 여유(링크 실제 질량·효율·동적 합산, 가정)
RULE = 0.7                      # 주인 규칙: 설계 토크가 부품 사용 가능 토크의 70% 이하
R02_MM = 15.0                   # D03 R-02 중 모니터암이 화면을 놓는 오차 몫
JOINTS = ["J1", "J2", "J3", "J4", "J5", "J6"]

# 후보 구동. (이름, 모터 토크 N·m, 감속비, 효율, 감속기 최대 허용 N·m, 확인 상태/비고, 백래시 arcmin). 숫자는 모두 웹 검색 결과(2026-12-04), None은 확인 필요.
# 출처: StepperOnline EG23-G20(20:1, ≤20 arcmin, 최대 허용 30 N·m, 효율 94%) · EG23-G5(최대 허용 28 N·m, 15 arcmin) · EG23-G50(25 N·m, 20 arcmin) ·
#       MG23-G10(10:1, ≤30 arcmin, 최대 허용 15 N·m는 재판매처 표기, 효율은 확인 필요) · NEMA23 23HS30-2694S 1.85 N·m ·
#       NEMA17 27:1 소형(17HS13-0404S-CG27: 최대 허용 3 N·m, 백래시 1° 이하) · STS3215 12 V 정지 30 kg·cm(2.94 N·m), 정격 10 kg·cm(0.98 N·m).
NEMA23_EG23 = ("NEMA23+EG23-G20", 1.85, 20, 0.94, 30.0, "", 20)
DRIVES = {
    "J1": [NEMA23_EG23,
           ("NEMA23+MG23-G10", 1.85, 10, None, None, "효율·최대 허용 토크 확인 필요(재판매처 15 N·m)", 30),
           ("(폐기) NEMA17+27:1 소형 유성", 0.44, 26.85, None, 3.0, "감속기 허용치 미달, 백래시 1°", 60)],
    "J2": [NEMA23_EG23],
    "J3": [NEMA23_EG23,
           ("NEMA34+EG34-G20", None, 20, None, None, "EG34-G20 허용 토크·가격 확인 필요(EG34-G50은 100 N·m, $114.93)", 20)],
    "J4": [NEMA23_EG23,
           ("NEMA23+MG23-G10", 1.85, 10, None, None, "효율·최대 허용 토크 확인 필요(재판매처 15 N·m)", 30)],
    "J5": [NEMA23_EG23,
           ("NEMA23+MG23-G10", 1.85, 10, None, None, "효율·최대 허용 토크 확인 필요(재판매처 15 N·m)", 30)],
    "J6": [("STS3215(정지 토크 기준)", 2.94, 1, 1.0, None, "정격(연속)은 0.98 N·m라 순간 토크로만 비교", None),
           ("NEMA17+14:1 소형 유성", None, 14, None, None, "모터 토크·감속기 제원 확인 필요", None)],
}


def load(model_path):
    m = cr.load_scene(model_path)
    return m, mujoco.MjData(m)


def poses():
    return {p["name"]: np.array(p["q_rad"], dtype=float) for p in json.loads(POSES_JSON.read_text(encoding="utf8"))["poses"]}


_BASE = {}


def set_payload(m, kg):
    """모니터 몸체 질량과 관성을 같은 비율로 바꾼다(기준 5.0 kg)."""
    b = m.body("monitor").id
    if id(m) not in _BASE:
        _BASE[id(m)] = (m.body_mass[b], m.body_inertia[b].copy())
    base_mass = _BASE[id(m)]
    r = kg / base_mass[0]
    m.body_mass[b] = kg
    m.body_inertia[b] = base_mass[1] * r


def needed_torque(m, d, q):
    """구동기가 내야 할 정적 토크(부호 있음): 중력·바이어스 − 수동 힘(스프링)."""
    d.qpos[:6] = q
    d.qvel[:] = 0
    mujoco.mj_forward(m, d)
    return (d.qfrc_bias[:6] - d.qfrc_passive[:6]).copy()


def analyze(model_path):
    m, d = load(model_path)
    P = poses()
    out = {"static": {}, "spring_residual": {}}
    for kg in PAYLOADS:
        set_payload(m, kg)
        out["static"][kg] = {k: needed_torque(m, d, P[k]) for k in TARGETS}
    set_payload(m, 6.0)
    # 최대 관성(대각, 목표 4곳)
    inertia = np.zeros(6)
    for k in TARGETS:
        d.qpos[:6] = P[k]
        mujoco.mj_forward(m, d)
        M = np.zeros((m.nv, m.nv))
        mujoco.mj_fullM(m, d, M)
        inertia = np.maximum(inertia, np.diag(M)[:6])
    travel = np.ptp(np.array([P[k] for k in TARGETS]), axis=0)
    omega = 2 * travel / T_MOVE
    stop = inertia * omega / T_STOP
    static6 = np.max([np.abs(out["static"][6.0][k]) for k in TARGETS], axis=0)
    out.update(inertia=inertia, travel=travel, omega=omega, stop=stop, static6=static6,
               design=(static6 + stop) * MARGIN)
    out["static_max"] = {kg: np.max([np.abs(out["static"][kg][k]) for k in TARGETS], axis=0) for kg in PAYLOADS}
    out["arm_mass"] = float(sum(m.body_mass[m.body(n).id] for n in
                                ("arm_base", "j1_link", "j2_link", "j3_link", "j4_wrist", "j5_wrist", "monitor_mount")))
    out["gravcomp"] = float(np.abs(m.body_gravcomp).sum())
    out["forcerange"] = m.actuator_forcerange[:6, 1].copy()
    out["model"] = m
    return out


def available(c):
    """사용 가능 토크 상한. 모터·효율을 모르면 감속기 허용치만으로 상한을 둔다(상한이 필요 토크에 못 미치면 FAIL로 충분). 둘 다 없으면 None(확인 필요)."""
    _, motor, ratio, eff, gear_max = c[:5]
    if motor is not None and eff is not None:
        v = motor * ratio * eff
        return min(v, gear_max) if gear_max is not None else v
    return gear_max


def lever_mm(model_path):
    """관절축에서 화면 가운데까지 수직 거리(mm), 목표 4곳 최댓값. 백래시 → 팔끝 오차 환산용."""
    m, d = load(model_path)
    P = poses()
    sid = m.site("monitor_screen_center").id
    lev = np.zeros(6)
    for k in TARGETS:
        d.qpos[:6] = P[k]
        mujoco.mj_forward(m, d)
        for j in range(6):
            ax = d.xaxis[j]
            lev[j] = max(lev[j], np.linalg.norm(np.cross(ax, d.site_xpos[sid] - d.xanchor[j])))
    return lev * 1000


def spring_study(model_path, joint, kg_fit=4.0):
    """관절 하나(1=J2, 2=J3)에 평형 스프링 등가(-k(q-qref))를 달았을 때 잔여 토크.
    스프링을 끈 중력 토크를 구해 4 kg·목표 4곳 직선 맞춤으로 k, qref를 정하고,
    (고정) 같은 k·qref로 2~6 kg, (조절) 질량마다 qref만 다시 맞춘 잔여 최댓값을 돌려준다."""
    m, d = load(model_path)
    P = poses()
    m.jnt_stiffness[:] = 0
    tau = {}
    for kg in PAYLOADS + (kg_fit,):
        set_payload(m, kg)
        tau[kg] = np.array([needed_torque(m, d, P[k])[joint] for k in TARGETS])
    q = np.array([P[k][joint] for k in TARGETS])
    b, a = np.polyfit(q, tau[kg_fit], 1)
    k = -b
    qref = a / k
    out = {"k": k, "qref": qref, "fixed": {}, "matched": {}, "nospring": {}}
    for kg in PAYLOADS:
        out["nospring"][kg] = float(np.max(np.abs(tau[kg])))
        out["fixed"][kg] = (float(np.min(tau[kg] + k * (q - qref))), float(np.max(tau[kg] + k * (q - qref))))
        c = q + tau[kg] / k
        ref = (c.max() + c.min()) / 2
        out["matched"][kg] = float(np.max(np.abs(k * (c - ref))))
    return out


def fit_spring(model_path, kg=4.0):
    """(호환) J2 균형 스프링 stiffness, springref."""
    s = spring_study(model_path, 1, kg)
    return s["k"], s["qref"]


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    model = args[0] if args else str(ROOT / "models/monitor_arm_v3.xml")
    if "--fit" in argv:
        for j, name in ((1, "J2"), (2, "J3")):
            s = spring_study(model, j)
            print(f"{name} 균형 스프링(4 kg 기준): stiffness {s['k']:.2f} N·m/rad, springref {s['qref']:.3f} rad")
            for kg in PAYLOADS:
                lo, hi = s["fixed"][kg]
                print(f"  {kg:.0f} kg  스프링 없음 최대 {s['nospring'][kg]:5.1f} · 고정 스프링 잔여 {lo:+6.1f}~{hi:+6.1f} · springref 조절 잔여 ±{s['matched'][kg]:.1f}")
            dyn = analyze(model)["stop"][j]
            fixed6 = max(abs(v) for v in s["fixed"][6.0])
            fixed_all = max(max(abs(v) for v in s["fixed"][kg]) for kg in PAYLOADS)
            matched_all = max(s["matched"].values())
            print(f"  설계 토크((잔여 최대 + 정지 {dyn:.1f}) × {MARGIN}): 고정 스프링(2~6 kg 전체) {(fixed_all + dyn) * MARGIN:.1f}, springref 조절 {(matched_all + dyn) * MARGIN:.1f}")
        return 0
    r = analyze(model)
    lev = lever_mm(model)
    print(f"팔 질량(모니터 제외 {r['arm_mass'] - r['model'].body_mass[r['model'].body('monitor').id]:.2f} kg, 가정값) · gravcomp 합 {r['gravcomp']:.0f}")
    print("정적 필요 토크(N·m, 목표 4곳 최댓값, 모델에 달린 스프링만 반영)")
    for kg in PAYLOADS:
        print(f"  {kg:.0f} kg  " + "  ".join(f"{j} {v:6.1f}" for j, v in zip(JOINTS, r["static_max"][kg])))
    sr = {kg: [r["static"][kg][k][1] for k in TARGETS] for kg in PAYLOADS}
    print("J2 스프링 잔여(부호 있음): " + ", ".join(f"{kg:.0f} kg {min(v):+.1f}~{max(v):+.1f}" for kg, v in sr.items()))
    print("최대 관성 kg·m²   " + "  ".join(f"{j} {v:5.2f}" for j, v in zip(JOINTS, r["inertia"])))
    print("정지 0.1 s 토크   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["stop"])))
    print("설계 토크(×1.5)   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["design"])))
    print("모델 구동기 한도   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["forcerange"])))
    print("관절축→화면 거리 mm " + "  ".join(f"{j} {v:5.0f}" for j, v in zip(JOINTS, lev)))
    fails = 0
    print(f"후보 판정(설계 토크 ≤ {RULE:.0%} × 사용 가능 토크) · 백래시는 팔끝 오차(mm)")
    for j, need, lv in zip(JOINTS, r["design"], lev):
        for c in DRIVES[j]:
            av = available(c)
            bl = "" if c[6] is None else f" · 백래시 {c[6]}′ → 팔끝 {c[6] / 60 * np.pi / 180 * lv:.1f} mm"
            if av is None:
                verdict = "확인 필요"
            else:
                full = c[1] is not None and c[3] is not None
                ok = need <= RULE * av
                verdict = f"{'PASS' if ok else 'FAIL'} (필요 {need:.1f} / 가용{'' if full else ' 상한'} {av:.1f} × {RULE} = {RULE * av:.1f})"
                if ok and not full:
                    verdict = "확인 필요 (상한만 알아 판정 못 함)"
                fails += (not ok)
            print(f"  {j} {c[0]}: {verdict}{bl}" + (f" — {c[5]}" if c[5] else ""))
    print(f"FAIL {fails}곳")
    return 1 if ("--strict" in argv and fails) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
