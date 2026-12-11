"""전원이 꺼지면 걸리는 브레이크 비교 연구(J2~J5 후보)의 회귀 시험. scripts/check_brake.py. 확정 구성(J2·J3만 + J2 가스)은 test_install.py."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_brake as b   # noqa: E402
import check_hold as h    # noqa: E402

J25 = {j: b.out_rating(j, 2.0) for j in (1, 2, 3, 4)}


def worst(kind, kgset, kg, brake):
    s = {j: h.setting_for(kind, j, kgset or kg, "mid") for j in (1, 2)}
    return min(h.unpowered_drop(kind, s, kg, st, brake=brake)[1] for st in ("stand", "sit"))


def test_rating_is_limited_by_gearbox():
    assert b.out_rating(1, 2.0) == pytest.approx(30.0)      # 2.0 × 20 × 0.94 = 37.6 → 감속기 30
    assert b.out_rating(5, 0.25) == pytest.approx(4.7)


@pytest.mark.parametrize("kind,kgset,kg", [("coil", None, 7.0), ("gas", None, 2.0), ("coil", 4.5, 7.0)])
def test_braked_arm_does_not_sag(kind, kgset, kg):
    assert worst(kind, kgset, kg, J25) > -2.0
    assert worst(kind, kgset, kg, None) < -100.0            # 브레이크가 풀린 채 고장나면 처짐은 그대로


def test_coil_fails_70_percent_rule_on_j2_but_gas_passes():
    req = b.required()[1]
    rule = b.ct.RULE * b.out_rating(1, 2.0)
    assert req["균형 맞춘 뒤(코일)"] * b.ct.MARGIN > rule
    assert req["균형 맞춘 뒤(가스)"] * b.ct.MARGIN <= rule
    assert req["맞추기 전 가운데 조임(코일)"] * b.ct.MARGIN > rule   # 설치할 때(가운데 조임·7 kg)는 규칙 밖


def test_brake_mass_keeps_j3_within_rule_for_j2_to_j5():
    lim = b.ct.RULE * b.ct.available(b.ct.NEMA23_EG23)
    base = b.design({})["design"][2]
    j25 = b.design({j: b.BRAKE23[3] for j in (1, 2, 3, 4)})["design"][2]
    assert base == pytest.approx(7.55, abs=0.05)
    assert base < j25 <= lim
    assert b.max_extra([3, 4]) == pytest.approx(1.0, abs=1e-3)  # 탐색 상한 1 kg까지 한도에 안 닿는다(0.12 s에서는 약 0.58 kg)


def test_budget_overrun_with_brake_motors():
    add = 4 * b.BRAKE23[2]
    assert (b.BASE_USD[0] + add) * b.KRW / 1e4 > b.BUDGET_MAN
    assert (b.BASE_USD[0] + add) * b.KRW / 1e4 == pytest.approx(90.6, abs=0.1)
