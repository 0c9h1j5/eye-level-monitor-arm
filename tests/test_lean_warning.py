"""R-13·17: 사람만 숙이고 팔은 앉기 명령을 유지한다. PC 출력은 요청까지 본다."""
from pathlib import Path
import sys

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fsm import Fsm
from interfaces import Observation, PersonState, PostureEvents
from posture import LeanDetector


def person(y, t=0.0, palm=False):
    return PersonState(True, t, (0, 0, 1.2), (0, 1, 0), (-0.2, y, 1), (0.2, y, 1),
                       palm, False, False, False)


def test_threshold_and_interrupted_lean():
    detector = LeanDetector(person(-0.50))
    for t, y in [(0, -0.42), (3, -0.42), (4, -0.419), (6.9, -0.419),
                 (7, -0.50), (8, -0.419), (10.9, -0.419)]:
        assert not detector.update(person(y), t)
    assert detector.update(person(-0.419), 11)
    assert not detector.update(person(-0.50), 11.1)


def observe(p, lean, changed=False, **kw):
    return Observation(p.last_seen_s, p, PostureEvents(changed, False, False, lean),
                       balanced=True, balance="ok", link_ok=True, button=kw.get("button", False),
                       encoder_fault=False, gap_violation=False, gap_recovered=False,
                       plan=None, aligned=False)


def test_pending_palm_and_button_priority():
    f = Fsm()
    f.state = "S2"
    p = person(-0.38, 3, palm=True)
    cmd = f.step(observe(p, True, True))
    assert cmd.state == "S1" and cmd.action == "hold" and cmd.warning_sound
    assert f.step(observe(p, True, button=True)).state == "S9"


def test_mujoco_lean_warning():
    m = mujoco.MjModel.from_xml_path(str(ROOT / "scenes/desk.xml"))
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, m.key("sit").id)
    mujoco.mj_forward(m, d)

    def read():
        p = person(0, d.time)
        p.shoulder_l = tuple(d.site("user_shoulder_l").xpos)
        p.shoulder_r = tuple(d.site("user_shoulder_r").xpos)
        return p

    detector = LeanDetector(read())
    f = Fsm()
    f.state = "S1"
    start = d.site("monitor_screen_center").xpos.copy()
    ctrl = d.ctrl.copy()
    worst = 0.0
    # lean의 팔 관절각·구동 명령을 불러오지 않고 사람 위치와 방향만 바꾼다.
    d.mocap_pos[:] = m.key("lean").mpos.reshape(-1, 3)
    d.mocap_quat[:] = m.key("lean").mquat.reshape(-1, 4)
    mujoco.mj_forward(m, d)
    requests = []
    for step in range(2001):
        if step % 50 == 0:
            p = read()
            lean = detector.update(p, d.time)
            p.palm_new = step == 1500
            cmd = f.step(observe(p, lean, changed=step >= 1500))
            assert (cmd.state, cmd.action, cmd.brake_release) == ("S1", "hold", None)
            if cmd.message or cmd.warning_sound:
                requests.append((step, cmd.message, cmd.warning_sound))
        mujoco.mj_step(m, d)
        worst = max(worst, np.linalg.norm(d.site("monitor_screen_center").xpos - start))
    assert requests == [(1500, "자세가 불안정해요. 거북목·일자목이 될 수 있어요", True)]
    np.testing.assert_array_equal(d.ctrl, ctrl)
    assert worst < 0.002  # check_scene.py의 화면 유지 기준
    print(f"lean 3.0 s: popup=1 sound_request=1 hold, max drift={worst*1000:.3f} mm")
    for key in ("recline", "stand", "head_forward"):
        mujoco.mj_resetDataKeyframe(m, d, m.key(key).id)
        mujoco.mj_forward(m, d)
        assert not detector.update(read(), 0)
        assert not detector.update(read(), 3)
