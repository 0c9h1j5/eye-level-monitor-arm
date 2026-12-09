"""설치 순서(전원 먼저 → 모니터 → 나사 균형)와 J2·J3 브레이크 + J2 가스 스프링 구성의 회귀 시험. scripts/check_install.py."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_install as ci   # noqa: E402

FS = ci.factory_setting()
RULE_NM = ci.ct.RULE * ci.BRAKE_J23[1]          # 21.0 N·m


def frac(j, kg, pose):
    return abs(ci.pose_net(j, FS[j][0], kg, pose)) * ci.ct.MARGIN / RULE_NM


def test_brakes_only_on_j2_j3():
    assert set(ci.BRAKE_J23) == {1, 2}
    assert ci.BRAKE_J23[1] == pytest.approx(30.0)


def test_install_pose_sit_is_within_brake_rule_for_0_to_7_kg():
    for kg in (0.0, 2.0, 4.5, 7.0):
        assert frac(1, kg, "sit") <= 1.01       # J2는 모니터 없음·7 kg 양쪽 끝에서 규칙 한계(100%·97%)
        assert frac(2, kg, "sit") <= 1.0
    assert frac(1, 0.0, "sit") > 0.95           # 여유가 없다


def test_no_load_outside_sit_exceeds_rule():
    # 모니터 없이 sit 밖 자세에 두면 J2 브레이크가 규칙(70%)을 넘는다 → 출하·설치 자세는 sit
    assert frac(1, 0.0, "lean") > 1.15
    assert frac(1, 0.0, "stand") > 1.3


def test_monitor_detection_by_j4_j5_torque():
    P = ci.P["sit"]
    d = {}
    for kg in (0.0, 2.0, 7.0):
        ci.ct.set_payload(ci.h.m, max(kg, 1e-4))
        stiff = ci.h.m.jnt_stiffness.copy()
        ci.h.m.jnt_stiffness[:] = 0
        d[kg] = ci.ct.needed_torque(ci.h.m, ci.h.d, P)
        ci.h.m.jnt_stiffness[:] = stiff
    dj4 = abs(d[2.0][3] - d[0.0][3])
    assert dj4 / ci.SIGMA[3] > 3.0              # 2 kg 단계가 잡음의 3배 넘게 뚜렷하다
    per_kg = abs(d[7.0][3] - d[0.0][3]) / 7.0
    assert ci.SIGMA[3] / 5 ** 0.5 / per_kg < 0.3    # 5회 평균 무게 오차 0.3 kg 안


@pytest.mark.parametrize("stops,lo,hi", [(True, -45.0, -30.0), (False, -210.0, -180.0)])
def test_j4_j5_sag_when_unpowered_with_j2_j3_braked(stops, lo, hi):
    for kg in (2.0, 7.0):
        low = min(ci.j45_sag(kg, st, stops)[0] for st in ("stand", "lean"))
        assert lo < low < hi


def test_j4_j5_sag_reaches_wall():
    # 접촉을 끈 계산에서 뒷벽을 파고든다 = 실제로는 벽에 닿는다
    r = ci.j45_sag(7.0, "lean", True)
    assert r[4] < 0


def test_design_torque_j2_gas_j3_coil_with_brake_mass():
    withb, _ = ci.design_mixed({1: ci.cb.BRAKE23[3], 2: ci.cb.BRAKE23[3]})
    lim = ci.ct.RULE * ci.ct.available(ci.ct.NEMA23_EG23)
    assert withb[2] == pytest.approx(20.11, abs=0.05)      # J3 96%, 지금 설계 그대로
    assert withb[1] == pytest.approx(13.7, abs=0.1) and withb[1] <= lim
    assert all(withb[j] <= lim for j in range(5))


def test_bom_overrun_brakes_plus_gas():
    add = 2 * ci.cb.BRAKE23[2]
    low = (ci.BASE_USD[0] + add) * ci.KRW / 1e4
    high = (ci.BASE_USD[1] + add) * ci.KRW / 1e4
    assert low == pytest.approx(84.0, abs=0.1) and low - ci.BUDGET == pytest.approx(4.0, abs=0.1)
    assert high == pytest.approx(92.9, abs=0.1)
