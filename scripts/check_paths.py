"""자세 5개(외형 4차) 사이 이동의 최소 간격(R-08~R-10)과 겹침, 일찍 감지(0.60 s). 8일차 검사를 v4로 다시 쓴 것.

길: models/exterior_v4/overrides.json의 transition_via_rad(경유 자세, 반대 방향은 거꾸로)를 따르는 꺾은선. 기대기에서 떠나는 이동은 승인 순서(2026-12-11)대로
기대기→후퇴(2.0 s)와 후퇴→목표 4곳(scripts/recline_leave.py)만 계획한 길이다(기대기에서 직접 가는 길은 쓰지 않는다). 사람은 도착 자세에 있고 팔만 움직인다.
기구학 계산이며 처짐·추종 오차는 넣지 않는다.
**뒷벽(R-09)**: [2026-12-14 주인 결정: 기본 전제는 벽 없는 책상. 이 벽 계산과 SETBACK 220 mm 시간 계획은 벽 있는 설치용 옵션이다.] D03 ②의 벽(책상 뒤 50 mm)은 외형 4차와 맞지 않는다. 팔이 책상 가장자리 뒤로 171~251 mm 나오기 때문에 실제 벽에서는 거의 모든 길이 위반이다(표의 R-09).
이 위반은 숨기지 않고 표에 그대로 둔다. 그 뒤의 이동 시간·일찍 감지(벽 규칙)는 "벽을 SETBACK만큼 뒤로 물린 가정"에서 계산한 것이라 **미검증**이다(요구 변경 안건).
이동의 시간 계획은 src/motion.py의 time_profile이다(4.0 s minimum jerk, 일찍 감지에 걸리는 길만 벽 가까이에서 속도를 낮춤).
마지막 줄들: 팔·모니터의 가장 빠른 점 속도, 등감속으로 설 때 더 가는 거리(0.6 s = R-18 배분, 1.0 s = R-11 버튼 한도), USB가 끊긴 뒤 설 때까지 가는 거리,
일찍 감지하는 규칙(간격 − 다가가는 속도 × 0.60 s < R-09·R-10 값이면 정지)이 계획한 길에서 헛정지하지 않는지(남는 예측 간격)와 계획에 없는 접근에서 선 뒤 간격.
0.60 s 안에 감지가 끝나는 센서는 아직 없다(opah docs/exterior_v4/safety.md): 이 값은 요구이고 현 센서로는 미충족이다.
s는 길에서 최소가 나온 위치(0 = 출발: 사람은 옮겨 갔고 팔은 아직, 1 = 도착).
사용: uv run --frozen python scripts/check_paths.py
"""
import json
import sys

import mujoco
import numpy as np

from check_reach import LIMITS, ROOT, Reach

sys.path.insert(0, str(ROOT / "src"))
import motion  # noqa: E402

POSES = ["sit", "lean", "recline", "stand", "head_forward"]
T_MOVE, T_STOP = 4.0, 0.6    # s. R-03 이동, 정지 0.6 s(R-18 배분. 버튼 1 s 안도 지킨다)
T_BUTTON = 1.0               # s. R-11 버튼 정지 한도
T_LINK = 0.4                 # s. R-18 끊김 판정
T_DETECT = 0.1               # s. 감지 지연 상한: 인식 10 Hz 한 주기. 실물 처리·USB 지연은 확인 필요
HORIZON = T_DETECT + T_BUTTON / 2   # 0.60 s(2026-12-11 확정). 가장 긴 정지에도 지키게 T_STOP이 아니라 버튼 한도로 잡는다
N = 201

r = Reach(ROOT / "models/monitor_arm_v4.xml")
m, d = r.m, r.d
OVR = json.loads((ROOT / "models/exterior_v4/overrides.json").read_text(encoding="utf8"))
VIA = OVR["transition_via_rad"]
sys.path.insert(0, str(ROOT / "scripts"))
import recline_leave as leave  # noqa: E402

KEYQ = {k: m.key_qpos[r.key[k]][:6].copy() for k in POSES}


def route(a, b):
    """a→b의 꺾은선(관절각 점들). 반대 방향은 경유를 거꾸로."""
    if a == "recline" and b == "retreat":
        return [KEYQ["recline"], leave.Q.copy()]
    if a == "retreat":
        return [leave.Q.copy(), KEYQ[b]]
    if f"{a}>{b}" in VIA:
        return [KEYQ[a], *map(np.array, VIA[f"{a}>{b}"]), KEYQ[b]]
    return [KEYQ[a], *map(np.array, VIA[f"{b}>{a}"][::-1]), KEYQ[b]]


def moves():
    """(출발, 도착, 사람 자세): 기대기에서 직접 가는 길 대신 승인 순서의 다리를 쓴다."""
    out = [(a, b, b) for a in POSES for b in POSES if a != b and a != "recline"]
    return out + [("recline", "retreat", "recline")] + [("retreat", b, b) for b in leave.TO]


def q_at(pts, s):
    """꺾은선을 구간 최대 관절 이동량에 비례해 진행률 s로 매긴 위치."""
    seg = np.array([np.abs(b - a).max() for a, b in zip(pts, pts[1:])])
    edge = np.concatenate([[0.0], np.cumsum(seg) / seg.sum()])
    i = min(int(np.searchsorted(edge, s, side="right")) - 1, len(seg) - 1)
    f = (s - edge[i]) / (edge[i + 1] - edge[i])
    return pts[i] + (pts[i + 1] - pts[i]) * f


def dist(a, b):
    return min(mujoco.mj_geomDistance(m, d, i, j, 1.0, None) for i in a for j in b)


print("| 이동 | R-08 물건·책상 (≥40) | R-09 뒷벽 (≥30) | R-10 사람 (≥50) | 팔 겹침 (≥0) | 판정 |")
print("|---|---|---|---|---|---|")
for a, b, who in moves():
    r.set_person(who)
    pts = route(a, b)
    best = {k: (9.0, 0.0) for k in ("R-08", "R-09", "R-10", "겹침")}
    for s in np.linspace(0, 1, N):
        d.qpos[:6] = q_at(pts, s)
        mujoco.mj_forward(m, d)
        now = {"R-08": dist(r.moving, r.under_mon), "R-09": dist(r.robot, r.wall), "R-10": dist(r.robot, r.person),
               "겹침": min([dist(r.monitor, r.far_arm)] + [mujoco.mj_geomDistance(m, d, i, j, 1.0, None) for i, j in r.self_pairs])}
        for k, v in now.items():
            if v < best[k][0]:
                best[k] = (v, s)
    bad = [k for k, (v, _) in best.items() if v < LIMITS[k] - 1e-4]
    cells = " | ".join(f"{v * 1000:.1f} (s={s:.2f})" for v, s in best.values())
    print(f"| {a} → {b} | {cells} | {'위반 ' + '·'.join(bad) if bad else '통과'} |")


def points():
    """팔·모니터 geom의 대표점(상자는 꼭짓점 8개, 그 밖에는 가운데)."""
    out = []
    for g in r.robot:
        c, rot, sz = d.geom_xpos[g], d.geom_xmat[g].reshape(3, 3), m.geom_size[g]
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX:
            out += [c + rot @ (sz * np.array([x, y, z])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        else:
            out.append(c.copy())
    return np.array(out)


def at(q):
    d.qpos[:6] = q
    mujoco.mj_kinematics(m, d)
    return points()


S = np.linspace(0, 1, 2001)


def gaps(a, b, who, geoms, grid=S):
    r.set_person(who)
    pts = route(a, b)
    out = []
    for x in grid:
        d.qpos[:6] = q_at(pts, x)
        mujoco.mj_forward(m, d)
        out.append(dist(r.robot, geoms))
    return np.array(out)


# 실제 벽은 거의 모든 길에서 겹친다(위 표). 시간 계획·일찍 감지는 벽을 뒤로 물린 가정에서만 계산할 수 있다.
wall_raw = {(a, b): gaps(a, b, who, r.wall) for a, b, who in moves()}
SETBACK = np.ceil((LIMITS["R-09"] + 0.050 - min(g.min() for g in wall_raw.values())) / 0.010) * 0.010   # 가장 가까운 점이 80 mm 이상이 되게
print(f"\n[미검증] 뒷벽 R-09: D03 ②의 실제 벽(책상 뒤 50 mm)에서는 위반이다. 벽을 {SETBACK * 1000:.0f} mm 뒤로 물린 가정"
      f"(책상 뒤 {50 + SETBACK * 1000:.0f} mm)에서 아래를 계산한다. 이 값은 D03 변경 안건이다.")
profiles = {}
for (a, b, who) in moves():
    profiles[a, b] = motion.time_profile(S, wall_raw[a, b] + SETBACK)
print("이동 시간(s): " + " · ".join(f"{a} → {b} {t[-1]:.2f}{'' if t[-1] == T_MOVE else '(벽 감속)'}" for (a, b), (t, _) in profiles.items()))

vmax = 0.0
for (a, b), (t, s) in profiles.items():
    pts = route(a, b)
    ds = np.gradient(s, t)
    for i in range(0, len(t), 5):
        p0 = at(q_at(pts, s[i]))
        p1 = at(q_at(pts, min(s[i] + ds[i] * 1e-3, 1.0)))
        vmax = max(vmax, float(np.linalg.norm(p1 - p0, axis=1).max()) / 1e-3)
print(f"\n가장 빠른 점 {vmax:.3f} m/s · 정지 거리 {vmax * T_STOP / 2 * 1000:.1f} mm({T_STOP} s) · {vmax * T_BUTTON / 2 * 1000:.1f} mm({T_BUTTON} s)")
print(f"USB 끊김 뒤 설 때까지: 판정 {T_LINK} s {vmax * T_LINK * 1000:.1f} mm + 정지 {T_STOP} s {vmax * T_STOP / 2 * 1000:.1f} mm = {vmax * (T_LINK + T_STOP / 2) * 1000:.1f} mm")


print(f"\n일찍 감지: 간격 − 다가가는 속도 × {HORIZON:.2f} s < 한계면 정지. 최고 속도에서 앞당기는 거리 {vmax * HORIZON * 1000:.1f} mm "
      f"→ 뒷벽 {LIMITS['R-09'] * 1000 + vmax * HORIZON * 1000:.1f} · 사람 {LIMITS['R-10'] * 1000 + vmax * HORIZON * 1000:.1f} mm")
print(f"(0.60 s 안에 감지가 끝나는 센서는 아직 없다: 현 센서로는 미충족. 위 거리는 그 요구를 만족한다고 가정한 값)")
for key, geoms in (("R-09", r.wall), ("R-10", r.person)):
    worst = (9.0, "")
    for (a, b, who) in moves():
        t, x = profiles[a, b]
        gap = gaps(a, b, who, geoms, x) + (SETBACK if key == "R-09" else 0.0)
        pred = gap - np.maximum(0, -np.gradient(gap, t)) * HORIZON
        if pred.min() < worst[0]:
            worst = (float(pred.min()), f"{a} → {b}")
    n = len(profiles)
    print(f"  계획한 {n}개 길의 최소 예측 간격 {key}: {worst[0] * 1000:.1f} mm({worst[1]}) — {'헛정지 없음' if worst[0] >= LIMITS[key] else '헛정지'}")


def stopped_gap(limit, v, phase, t_stop):
    """계획에 없는 접근(속도 v 일정): T_DETECT마다 재고, 규칙에 걸리면 t_stop 동안 등감속해 선 뒤 남는 간격."""
    gap = limit + v * HORIZON + v * T_DETECT * phase
    while gap - v * HORIZON >= limit - 1e-12:   # 한계 정확히는 위반이 아니다(부동소수점 끝자리와 상관없게)
        gap -= v * T_DETECT
    return gap - v * t_stop / 2


for key in ("R-09", "R-10"):
    for t in (T_STOP, T_BUTTON):
        low = min(stopped_gap(LIMITS[key], vmax, ph, t) for ph in np.linspace(0, 1, 101))
        print(f"  접근 {vmax:.3f} m/s·정지 {t} s에서 선 뒤 최소 {key}: {low * 1000:.1f} mm(한계 {LIMITS[key] * 1000:.0f}) · 일찍 감지 없이(한계에서 감지) {(LIMITS[key] - vmax * t / 2) * 1000:.1f} mm")
