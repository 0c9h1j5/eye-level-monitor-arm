"""구동 토크 확인(D06-4 PR-A): v3 모델의 축별 필요 토크를 구하고 후보 구동 부품과 비교한다.

사용: uv run python scripts/check_torque.py [모델 파일, 기본 models/monitor_arm_v3.xml] [--strict] [--fit]

- 자세: blender/scene_v3_poses.json의 q_rad(sit·lean·recline·stand = 이동 목표 4곳, head_forward = 참고점).
  head_forward는 J1이 반대쪽으로 도는 해(J2 부호가 뒤집힘)라 균형 스프링 계산·필요 토크에서 뺀다.
- 정적 토크: 모니터 질량 2·5·6 kg마다 중력 토크(MuJoCo qfrc_bias)에서 수동 힘(균형 스프링 qfrc_passive)을 뺀 값 = 구동기가 내야 할 토크.
- 동적 토크(R-11): 목표 4곳 사이 최대 이동량을 4.0 s 삼각 속도로 가다 0.1 s에 멈출 때 `최대 관성 × 최대 각속도 / 0.1 s`.
- 설계 토크 = (6 kg 정적 최댓값 + 정지 동적) × 1.5.
- 후보 비교: DRIVES 표의 사용 가능 토크 = min(모터 토크 × 감속비 × 효율, 감속기 최대 허용 토크). 값이 확인되지 않은 칸은 None(확인 필요)이라 판정하지 않는다.
- --fit: 4 kg 기준으로 J2 균형 스프링 stiffness·springref를 다시 맞춰 출력한다(모델 XML의 값을 정한 방법).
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
JOINTS = ["J1", "J2", "J3", "J4", "J5", "J6"]

# 후보 구동. (이름, 모터 토크 N·m, 감속비, 효율, 감속기 최대 허용 N·m, 확인 상태). 숫자는 모두 웹 검색 결과(2026-12-04)이고 None은 확인 필요.
# 출처: StepperOnline EG17-G20(20:1, ≤20 arcmin, 최대 허용 12 N·m, 효율 94%) · EG23-G20(20:1, ≤20 arcmin, 30 N·m, 94%) ·
#       NEMA17 27:1 소형(17HS13-0404S-CG27: 최대 허용 3 N·m, 백래시 1° 이하) · NEMA17 44 N·cm급(oyostepper 목록) ·
#       NEMA23 1.85 N·m(StepperOnline 57x57x76 mm) · STS3215 12 V 정지 30 kg·cm(2.94 N·m), 정격 10 kg·cm(0.98 N·m)(Waveshare·DFRobot).
DRIVES = {
    "J1": [("승인안 NEMA17+27:1 소형 유성", 0.44, 26.85, None, 3.0, "감속기 허용치가 설계 토크 미달, 백래시 1°"),
           ("NEMA17+EG17-G20", 0.44, 20, 0.94, 12.0, "모터 토크 값은 목록 1건"),
           ("NEMA23+EG23-G20", 1.85, 20, 0.94, 30.0, "")],
    "J2": [("NEMA23+EG23-G20(균형 스프링 전제)", 1.85, 20, 0.94, 30.0, "")],
    "J3": [("NEMA23+EG23-G20", 1.85, 20, 0.94, 30.0, "30:1 NEMA23 감속기 제원은 확인 필요")],
    "J4": [("승인안 NEMA17+27:1 소형 유성", 0.44, 26.85, None, 3.0, "감속기 허용치가 설계 토크 미달, 백래시 1°"),
           ("NEMA17+EG17-G20", 0.44, 20, 0.94, 12.0, "모터 토크 값은 목록 1건"),
           ("NEMA23+EG23-G20", 1.85, 20, 0.94, 30.0, "")],
    "J5": [("승인안 NEMA17+27:1 소형 유성", 0.44, 26.85, None, 3.0, "감속기 허용치가 설계 토크 미달, 백래시 1°"),
           ("NEMA17+EG17-G20", 0.44, 20, 0.94, 12.0, "모터 토크 값은 목록 1건"),
           ("NEMA23+EG23-G20", 1.85, 20, 0.94, 30.0, "")],
    "J6": [("STS3215(정지 토크 기준)", 2.94, 1, 1.0, None, "정격(연속)은 0.98 N·m라 순간 토크로만 비교"),
           ("NEMA17+14:1 소형 유성", None, 14, None, None, "모터 토크·감속기 제원 확인 필요")],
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
    _, motor, ratio, eff, gear_max, _ = c
    if motor is not None and eff is not None:
        v = motor * ratio * eff
        return min(v, gear_max) if gear_max is not None else v
    return gear_max


def fit_spring(model_path, kg=4.0):
    """J2 균형 스프링: 목표 4곳에서 4 kg일 때 J2 필요 토크를 직선(−k·q + k·qref)에 맞춘다."""
    m, d = load(model_path)
    P = poses()
    set_payload(m, kg)
    # 스프링이 있어도 되게, 중력만(스프링 끈 값)을 구한다
    m.jnt_stiffness[:] = 0
    x = np.array([P[k][1] for k in TARGETS])
    y = np.array([needed_torque(m, d, P[k])[1] for k in TARGETS])
    b, a = np.polyfit(x, y, 1)
    return -b, a / -b          # stiffness k = -b, springref = a / k


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    model = args[0] if args else str(ROOT / "models/monitor_arm_v3.xml")
    if "--fit" in argv:
        k, ref = fit_spring(model)
        print(f"J2 균형 스프링(4 kg 기준): stiffness {k:.2f} N·m/rad, springref {ref:.3f} rad")
        return 0
    r = analyze(model)
    print(f"팔 질량(모니터 제외 {r['arm_mass'] - r['model'].body_mass[r['model'].body('monitor').id]:.2f} kg, 가정값) · gravcomp 합 {r['gravcomp']:.0f}")
    print("정적 필요 토크(N·m, 목표 4곳 최댓값, 스프링 반영)")
    for kg in PAYLOADS:
        print(f"  {kg:.0f} kg  " + "  ".join(f"{j} {v:6.1f}" for j, v in zip(JOINTS, r["static_max"][kg])))
    sr = {kg: [r["static"][kg][k][1] for k in TARGETS] for kg in PAYLOADS}
    print("J2 스프링 잔여(부호 있음): " + ", ".join(f"{kg:.0f} kg {min(v):+.1f}~{max(v):+.1f}" for kg, v in sr.items()))
    print("최대 관성 kg·m²   " + "  ".join(f"{j} {v:5.2f}" for j, v in zip(JOINTS, r["inertia"])))
    print("정지 0.1 s 토크   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["stop"])))
    print("설계 토크(×1.5)   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["design"])))
    print("모델 구동기 한도   " + "  ".join(f"{j} {v:5.1f}" for j, v in zip(JOINTS, r["forcerange"])))
    fails = 0
    print("후보 판정(사용 가능 토크 ≥ 설계 토크)")
    for j, need in zip(JOINTS, r["design"]):
        for c in DRIVES[j]:
            av = available(c)
            if av is None:
                verdict = "확인 필요"
            else:
                ok = av >= need
                bound = "" if (c[1] is not None and c[3] is not None) else " 상한"
                verdict = f"{'PASS' if ok else 'FAIL'} (가용{bound} {av:.1f} / 필요 {need:.1f})"
                if ok and bound:
                    verdict = "확인 필요 (상한만 알아 판정 못 함)"
                fails += (not ok)
            print(f"  {j} {c[0]}: {verdict}" + (f" — {c[5]}" if c[5] else ""))
    print(f"FAIL {fails}곳")
    return 1 if ("--strict" in argv and fails) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
