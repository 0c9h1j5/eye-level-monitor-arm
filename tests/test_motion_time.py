"""[wall_option: 벽 있는 설치용 옵션(2026-12-14 주인 결정: 기본 전제는 벽 없는 책상). 아래 벽 감속 시험은 벽을 둘 때만 의미가 있고 기본 실행에는 그대로 들어 있다. time_profile 자체(거절 시험)는 벽과 무관]
벽 가까이에서 속도를 낮추는 시간 계획(motion.time_profile) (D06-5, R-03·R-09). 외형 4차(v4)로 다시 씀.

v4 팔은 책상 뒤로 171~251 mm 나와 D03 ②의 벽(책상 뒤 50 mm)과 겹친다(check_paths.py의 R-09 열). 그래서 시간 계획 시험은
"벽을 SETBACK(220 mm) 뒤로 물린 가정"의 간격에서 한다. 이 가정은 미검증이다(요구 변경 안건). 실제 벽에서는 time_profile이 계획을 거절한다(아래 시험)."""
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

MODEL = str(ROOT / "models/monitor_arm_v4.xml")
SETBACK = 0.220                   # m. 벽을 뒤로 물린 가정(미검증)
SLOW = [("lean", "recline")]       # v4에서 일찍 감지 규칙에 걸려 벽 감속이 필요한 길(2.68 s). 나머지는 4.0 s minimum jerk 그대로
PLAIN = [("sit", "lean"), ("stand", "lean"), ("lean", "sit")]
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
    for a, b in SLOW:
        gap = wall_gap(reach, a, b) + SETBACK
        out[a, b] = (gap, *motion.time_profile(S, gap))
    return out


@pytest.mark.wall_option
def test_real_wall_is_infeasible_at_v4(reach):
    """실제 벽(책상 뒤 50 mm)에서는 길에 R-09 여유가 없어 계획을 거절한다. 위반 값을 숨기지 않는다."""
    gap = wall_gap(reach, "lean", "recline")
    assert gap.min() < 0                       # 팔이 벽 안으로 들어간다(약 -134 mm)
    with pytest.raises(ValueError):
        motion.time_profile(S, gap)


@pytest.mark.wall_option
def test_wall_slowdown_only_on_lean_to_recline_at_v4(reach, plans):
    gap, t, s = plans["lean", "recline"]
    assert 2.0 < t[-1] < 4.0                   # 벽 감속으로 4.0 s보다 빠르게 끝난다(2.68 s): 조금 가다 서는 일 없이 4.0 s 안
    for a, b in PLAIN:
        tt, _ = motion.time_profile(S, wall_gap(reach, a, b) + SETBACK)
        assert tt[-1] == pytest.approx(4.0), (a, b)


@pytest.mark.wall_option
@pytest.mark.parametrize("ab", SLOW)
def test_slow_move_fits_4s_without_false_stop(plans, ab):
    gap, t, s = plans[ab]
    assert t[-1] <= 4.0
    assert s[0] == 0 and s[-1] == pytest.approx(1.0) and np.all(np.diff(s) >= 0)
    g = np.interp(s, S, gap)
    pred = g - np.maximum(0, -np.gradient(g, t)) * 0.60
    assert pred.min() >= 0.030


@pytest.mark.wall_option
@pytest.mark.parametrize("ab", SLOW)
def test_slow_move_starts_and_ends_at_rest_within_speed_and_accel(plans, ab):
    _, t, s = plans[ab]
    v = np.diff(s) / np.diff(t)
    acc = np.diff(v) / np.diff(t)[1:]
    assert v[0] < 0.01 and v[-1] < 0.01
    assert v.max() <= 0.5 + 1e-6                 # 토크 설계의 관절 속도 2·이동량/4 s
    assert np.abs(acc).max() <= 1.6 + 1e-3


@pytest.mark.wall_option
@pytest.mark.parametrize("ab", SLOW)
def test_slow_move_torque_at_v4(plans, ab):
    """계획한 길 위의 실제 구동 토크(7 kg, 조절한 스프링). v4에서 J1·J3~J6은 부품 70% 한도·모델 한도 안이고,
    J2는 한도(21.0)를 넘는다(코일 기준 규칙 미충족, check_torque_paths.py)."""
    a, b = ab
    _, t, s = plans[ab]
    res = ct.analyze(MODEL)
    m, d = ct.load(MODEL)
    P = ct.poses()
    for j in (1, 2):
        m.qpos_spring[m.jnt_qposadr[j]] = ct.spring_study(MODEL, j)["matched_ref"][7.0]
    ct.set_payload(m, 7.0)
    dq = P[b] - P[a]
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
    ok = top * ct.MARGIN <= part
    assert ok[[0, 2, 3, 4, 5]].all(), np.round(top * ct.MARGIN, 1)
    assert not ok[1]                                     # J2: v4 코일 기준 한도 초과(미해결)
    assert np.all(top[[0, 2, 3, 4, 5]] <= res["forcerange"][[0, 2, 3, 4, 5]] + 1e-9)


@pytest.mark.wall_option
def test_path_that_already_passes_keeps_minimum_jerk(reach):
    t, s = motion.time_profile(S, wall_gap(reach, "lean", "sit") + SETBACK)
    u = t / 4.0
    assert t[-1] == pytest.approx(4.0)
    assert np.allclose(s, 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)


def test_impossible_wall_profile_is_rejected():
    """4.0 s 안에 규칙을 지킬 수 없으면 느린 계획을 몰래 늘리지 않고 거절한다."""
    gap = 0.0301 + 0.2 * (1 - S)
    with pytest.raises(ValueError):
        motion.time_profile(S, gap)
