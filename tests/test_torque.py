"""D06-4 PR-A 구동 모델 시험: gravcomp 제거, 기구 불변, 토크 값 범위, 구동기 한도, 스프링 효과.

토크 숫자의 범위는 scripts/check_torque.py의 가정 질량(models/monitor_arm_v3.xml의 inertial)에 묶여 있다.
질량 가정을 바꾸면 이 범위도 같이 고친다.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_torque as ct  # noqa: E402

MODEL = str(ROOT / "models/monitor_arm_v3.xml")


@pytest.fixture(scope="module")
def res():
    return ct.analyze(MODEL)


def test_no_gravcomp_anywhere(res):
    assert res["gravcomp"] == 0.0


def test_kinematics_unchanged():
    """질량·구동만 바꿨다: 목표 4곳에서 화면 가운데 좌표가 v3 원래 값(D06-3, check_reach)과 같다."""
    m, d = ct.load(MODEL)
    P = ct.poses()
    sid = m.site("monitor_screen_center").id
    expect = {"sit": (0.0, 0.15, 1.2), "lean": (0.0, 0.19469, 1.13),
              "recline": (0.0, -0.03782, 1.13516), "stand": (0.0, 0.15, 1.56)}
    for k, e in expect.items():
        d.qpos[:6] = P[k]
        mujoco.mj_forward(m, d)
        assert np.allclose(d.site_xpos[sid], e, atol=2e-5), k


def test_static_torque_ranges(res):
    s = res["static_max"][6.0]
    assert s[0] < 0.5 and s[5] < 0.5            # J1·J6는 축이 수직·화면 법선이라 정적 토크 거의 0
    assert 10 < s[1] < 20                       # J2(스프링 반영)
    assert 25 < s[2] < 34                       # J3
    assert res["static_max"][2.0][2] < res["static_max"][5.0][2] < s[2]   # 질량이 늘면 토크가 는다


def test_spring_reduces_j2():
    m, d = ct.load(MODEL)
    P = ct.poses()
    ct.set_payload(m, 6.0)
    with_spring = abs(ct.needed_torque(m, d, P["sit"])[1])
    m.jnt_stiffness[:] = 0
    without = abs(ct.needed_torque(m, d, P["sit"])[1])
    assert without > 35 and with_spring < 0.5 * without


def test_spring_residual_sign_flips_with_payload(res):
    low = [res["static"][2.0][k][1] for k in ct.TARGETS]
    high = [res["static"][6.0][k][1] for k in ct.TARGETS]
    assert min(low) > 0 > max(high)             # 2 kg는 스프링이 과보상(+), 6 kg는 모자람(−)


def test_actuator_limits_cover_design_torque(res):
    assert np.all(res["forcerange"] >= res["design"] - 1e-9)


def test_hold_pose_not_saturated():
    """실제 중력에서 6 kg로 sit 자세를 0.5 s 잡을 때 어느 구동기도 한도에 닿지 않는다."""
    m, d = ct.load(MODEL)
    P = ct.poses()
    ct.set_payload(m, 6.0)
    d.qpos[:6] = P["sit"]
    d.ctrl[:6] = P["sit"]
    for _ in range(250):
        mujoco.mj_step(m, d)
    assert np.all(np.abs(d.actuator_force[:6]) < 0.99 * m.actuator_forcerange[:6, 1])


def test_available_torque_rules():
    assert ct.available(("x", 1.85, 20, 0.94, 30.0, "")) == pytest.approx(30.0)    # 감속기 허용치가 먼저
    assert ct.available(("x", 0.44, 20, 0.94, 12.0, "")) == pytest.approx(8.272)
    assert ct.available(("x", None, 14, None, None, "")) is None                   # 확인 필요
    assert ct.available(("x", 0.44, 26.85, None, 3.0, "")) == 3.0                  # 상한만 아는 경우
