"""벽 가까이에서 속도를 낮추는 시간 계획(motion.time_profile): lean으로 가는 3개 길 (D06-5, R-03·R-09)."""
import sys
from pathlib import Path

import mujoco
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import check_torque as ct  # noqa: E402
import motion  # noqa: E402
from check_reach import Reach  # noqa: E402

MODEL = str(ROOT / "models/monitor_arm_v3.xml")
SLOW = ["sit", "recline", "stand"]
S = np.linspace(0, 1, 2001)


@pytest.fixture(scope="module")
def reach():
    return Reach(MODEL)


def wall_gap(r, a, b):
    r.set_person(b)
    qa, qb = (r.m.key_qpos[r.key[k]][:6].copy() for k in (a, b))
    out = []
    for s in S:
        r.d.qpos[:6] = qa + (qb - qa) * s
        mujoco.mj_forward(r.m, r.d)
        out.append(min(mujoco.mj_geomDistance(r.m, r.d, i, j, 1.0, None) for i in r.robot for j in r.wall))
    return np.array(out)


@pytest.fixture(scope="module")
def plans(reach):
    out = {}
    for a in SLOW:
        gap = wall_gap(reach, a, "lean")
        out[a] = (gap, *motion.time_profile(S, gap))
    return out


@pytest.mark.parametrize("a", SLOW)
def test_lean_move_fits_4s_without_false_stop(plans, a):
    gap, t, s = plans[a]
    assert t[-1] <= 4.0
    assert s[0] == 0 and s[-1] == pytest.approx(1.0) and np.all(np.diff(s) >= 0)
    g = np.interp(s, S, gap)
    pred = g - np.maximum(0, -np.gradient(g, t)) * 0.60
    assert pred.min() >= 0.030


@pytest.mark.parametrize("a", SLOW)
def test_lean_move_starts_and_ends_at_rest_within_speed_and_accel(plans, a):
    _, t, s = plans[a]
    v = np.diff(s) / np.diff(t)
    acc = np.diff(v) / np.diff(t)[1:]
    assert v[0] < 0.01 and v[-1] < 0.01
    assert v.max() <= 0.5 + 1e-6                 # 토크 설계의 관절 속도 2·이동량/4 s
    assert np.abs(acc).max() <= 1.6 + 1e-3


@pytest.mark.parametrize("a", SLOW)
def test_lean_move_torque_stays_inside_part_and_model_limits(plans, a):
    _, t, s = plans[a]
    res = ct.analyze(MODEL)
    m, d = ct.load(MODEL)
    P = ct.poses()
    for j in (1, 2):
        m.qpos_spring[m.jnt_qposadr[j]] = ct.spring_study(MODEL, j)["matched_ref"][7.0]
    ct.set_payload(m, 7.0)
    dq = P["lean"] - P[a]
    v = np.gradient(s, t)
    acc = np.gradient(v, t)
    assert np.all(np.abs(dq) * v.max() <= res["omega"] + 1e-4)
    top = np.zeros(6)
    M = np.zeros((m.nv, m.nv))
    for i in range(0, len(t), 5):
        d.qpos[:6] = P[a] + dq * s[i]
        d.qvel[:6] = dq * v[i]
        mujoco.mj_forward(m, d)
        mujoco.mj_fullM(m, d, M)
        top = np.maximum(top, np.abs(d.qfrc_bias[:6] - d.qfrc_passive[:6] + M[:6, :6] @ (dq * acc[i])))
    part = np.array([ct.RULE * ct.available(ct.DRIVES[j][0]) for j in ct.JOINTS])
    assert np.all(top * ct.MARGIN <= part)
    assert np.all(top <= res["forcerange"])


def test_path_that_already_passes_keeps_minimum_jerk(reach):
    t, s = motion.time_profile(S, wall_gap(reach, "lean", "sit"))
    u = t / 4.0
    assert t[-1] == pytest.approx(4.0)
    assert np.allclose(s, 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)


def test_impossible_wall_profile_is_rejected():
    """4.0 s 안에 규칙을 지킬 수 없으면 느린 계획을 몰래 늘리지 않고 거절한다."""
    gap = 0.0301 + 0.2 * (1 - S)
    with pytest.raises(ValueError):
        motion.time_profile(S, gap)
