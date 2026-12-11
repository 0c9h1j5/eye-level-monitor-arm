"""전원 없이 스프링이 받치는지(check_hold.py)와 일찍 감지(check_paths.py)의 회귀 시험."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_hold as h   # noqa: E402


@pytest.mark.parametrize("kind", ["coil", "gas"])
def test_max_setting_never_sags(kind):
    s = {j: h.setting_for(kind, j, 7.0, "up") for j in (1, 2)}
    for kg in (0.0, 2.0, 7.0):
        for j in (1, 2):
            assert h.net(kind, j, s[j], kg).min() >= -1e-6
        assert h.unpowered_drop(kind, s, kg, "sit")[1] > -20


@pytest.mark.parametrize("kind", ["coil", "gas"])
def test_balanced_setting_does_not_hold_unpowered(kind):
    """한계를 그대로 기록한다: 맞춘 뒤에는 마찰 없이 처진다."""
    s = {j: h.setting_for(kind, j, 7.0, "mid") for j in (1, 2)}
    assert h.unpowered_drop(kind, s, 7.0, "sit")[1] < -50


@pytest.mark.parametrize("kind", ["coil", "gas"])
def test_never_sag_setting_exceeds_motor_rule_at_7kg(kind):
    stop = h.stop_torque()
    lim = h.ct.RULE * h.ct.available(h.ct.NEMA23_EG23)
    assert max(h.motor_design(kind, j, h.setting_for(kind, j, 7.0, "up"), 7.0, stop) for j in (1, 2)) > lim


def test_early_detection_keeps_wall_and_person_gaps():
    out = subprocess.run([sys.executable, str(ROOT / "scripts/check_paths.py")], capture_output=True, text=True, check=True).stdout
    assert out.count("헛정지 없음") == 2
    assert "정지 1.0 s에서 선 뒤 최소 R-09: 30.0 mm" in out and "정지 1.0 s에서 선 뒤 최소 R-10: 50.0 mm" in out
