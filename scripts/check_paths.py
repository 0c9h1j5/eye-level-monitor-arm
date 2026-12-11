"""8일차: 자세 4개 사이 12개 이동의 최소 간격(R-08~R-10)과 겹침.

관절 공간 직선 보간(minimum jerk와 같은 길), 사람은 도착 자세에 있고 팔만 움직인다.
기구학 계산이며 처짐·추종 오차는 넣지 않는다. keyframe 관절각을 목표로 쓴다.
이동의 시간 계획은 src/motion.py의 time_profile이다(4.0 s minimum jerk, 일찍 감지에 걸리는 길만 벽 가까이에서 속도를 낮춤).
마지막 줄: 그 이동에서 팔·모니터의 가장 빠른 점 속도와, 등감속으로 설 때 더 가는 거리
(0.6 s = R-18 배분, 1.0 s = R-11 버튼 한도), USB가 끊긴 뒤 설 때까지 가는 거리.
그 아래: 일찍 감지하는 규칙(간격 − 다가가는 속도 × 0.60 s < R-09·R-10 값이면 정지)이
계획한 길에서 헛정지하지 않는지(남는 예측 간격), 계획에 없는 접근에서 선 뒤 간격이 지켜지는지 확인한다.
s는 길에서 최소가 나온 위치(0 = 출발: 사람은 옮겨 갔고 팔은 아직, 1 = 도착).
사용: uv run python scripts/check_paths.py
"""
import sys

import mujoco
import numpy as np

from check_reach import LIMITS, ROOT, Reach

sys.path.insert(0, str(ROOT / "src"))
import motion  # noqa: E402

POSES = ["sit", "lean", "recline", "stand"]
T_MOVE, T_STOP = 4.0, 0.6    # s. R-03 이동, 정지 0.6 s(R-18 배분. 버튼 1 s 안도 지킨다)
T_BUTTON = 1.0               # s. R-11 버튼 정지 한도
T_LINK = 0.4                 # s. R-18 끊김 판정
T_DETECT = 0.1               # s. 감지 지연 상한: 인식 10 Hz 한 주기. 실물 처리·USB 지연은 확인 필요
HORIZON = T_DETECT + T_BUTTON / 2   # 0.60 s(2026-12-11 확정). 가장 긴 정지에도 지키게 T_STOP이 아니라 버튼 한도로 잡는다
N = 201

r = Reach(ROOT / "models/monitor_arm_v3.xml")
m, d = r.m, r.d


def dist(a, b):
    return min(mujoco.mj_geomDistance(m, d, i, j, 1.0, None) for i in a for j in b)


print("| 이동 | R-08 물건·책상 (≥40) | R-09 뒷벽 (≥30) | R-10 사람 (≥50) | 팔 겹침 (≥0) | 판정 |")
print("|---|---|---|---|---|---|")
for a in POSES:
    for b in POSES:
        if a == b:
            continue
        r.set_person(b)
        qa, qb = (m.key_qpos[r.key[k]][:6].copy() for k in (a, b))
        best = {k: (9.0, 0.0) for k in ("R-08", "R-09", "R-10", "겹침")}
        for s in np.linspace(0, 1, N):
            d.qpos[:6] = qa + (qb - qa) * s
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
profiles = {}
for a in POSES:
    for b in POSES:
        if a == b:
            continue
        r.set_person(b)
        qa, qb = (m.key_qpos[r.key[k]][:6].copy() for k in (a, b))
        gap = []
        for s in S:
            d.qpos[:6] = qa + (qb - qa) * s
            mujoco.mj_forward(m, d)
            gap.append(dist(r.robot, r.wall))
        profiles[a, b] = motion.time_profile(S, np.array(gap))
print("\n이동 시간(s): " + " · ".join(f"{a} → {b} {t[-1]:.2f}{'' if t[-1] == T_MOVE else '(벽 감속)'}" for (a, b), (t, _) in profiles.items()))

vmax = 0.0
for (a, b), (t, s) in profiles.items():
    qa, qb = (m.key_qpos[r.key[k]][:6].copy() for k in (a, b))
    ds = np.gradient(s, t)
    for i in range(0, len(t), 5):
        p0 = at(qa + (qb - qa) * s[i])
        p1 = at(qa + (qb - qa) * min(s[i] + ds[i] * 1e-3, 1.0))
        vmax = max(vmax, float(np.linalg.norm(p1 - p0, axis=1).max()) / 1e-3)
print(f"\n가장 빠른 점 {vmax:.3f} m/s · 정지 거리 {vmax * T_STOP / 2 * 1000:.1f} mm({T_STOP} s) · {vmax * T_BUTTON / 2 * 1000:.1f} mm({T_BUTTON} s)")
print(f"USB 끊김 뒤 설 때까지: 판정 {T_LINK} s {vmax * T_LINK * 1000:.1f} mm + 정지 {T_STOP} s {vmax * T_STOP / 2 * 1000:.1f} mm = {vmax * (T_LINK + T_STOP / 2) * 1000:.1f} mm")


print(f"\n일찍 감지: 간격 − 다가가는 속도 × {HORIZON:.2f} s < 한계면 정지. 최고 속도에서 앞당기는 거리 {vmax * HORIZON * 1000:.1f} mm "
      f"→ 뒷벽 {LIMITS['R-09'] * 1000 + vmax * HORIZON * 1000:.1f} · 사람 {LIMITS['R-10'] * 1000 + vmax * HORIZON * 1000:.1f} mm")
for key, geoms in (("R-09", r.wall), ("R-10", r.person)):
    worst = (9.0, "")
    for (a, b), (t, s) in profiles.items():
        r.set_person(b)
        qa, qb = (m.key_qpos[r.key[k]][:6].copy() for k in (a, b))
        gap = []
        for x in s:
            d.qpos[:6] = qa + (qb - qa) * x
            mujoco.mj_forward(m, d)
            gap.append(dist(r.robot, geoms))
        gap = np.array(gap)
        pred = gap - np.maximum(0, -np.gradient(gap, t)) * HORIZON
        if pred.min() < worst[0]:
            worst = (float(pred.min()), f"{a} → {b}")
    print(f"  계획한 12개 길의 최소 예측 간격 {key}: {worst[0] * 1000:.1f} mm({worst[1]}) — {'헛정지 없음' if worst[0] >= LIMITS[key] else '헛정지'}")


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
