"""8일차: 자세 4개 사이 12개 이동의 최소 간격(R-08~R-10)과 겹침.

관절 공간 직선 보간(minimum jerk와 같은 길), 사람은 도착 자세에 있고 팔만 움직인다.
기구학 계산이며 처짐·추종 오차는 넣지 않는다. keyframe 관절각을 목표로 쓴다.
s는 길에서 최소가 나온 위치(0 = 출발: 사람은 옮겨 갔고 팔은 아직, 1 = 도착).
사용: uv run python scripts/check_paths.py
"""
import mujoco
import numpy as np

from check_reach import LIMITS, ROOT, Reach

POSES = ["sit", "lean", "recline", "stand"]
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
