"""D06-4 PR-B 시험: 장면이 v3 팔을 쓰는지, keyframe이 v3 해인지, 센서(cam_base·ToF·엔코더·토크 추정)가 있고 맞는 값을 내는지."""
import json
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_basecam as cb  # noqa: E402

SCENE = str(ROOT / "scenes/desk.xml")
KEYS = ["sit", "lean", "recline", "stand", "head_forward"]


@pytest.fixture(scope="module")
def model():
    return mujoco.MjModel.from_xml_path(SCENE)


def test_scene_uses_v3_arm_and_no_gravcomp(model):
    m = model
    assert np.allclose(m.body("arm_base").pos, [-0.45, 0.27, 0.72])
    assert float(np.abs(m.body_gravcomp).sum()) == 0.0
    assert "cam_webcam" not in {m.camera(i).name for i in range(m.ncam)}
    assert "monitor_cam_housing" not in {m.geom(i).name for i in range(m.ngeom)}


def test_clamp_mark_matches_arm_base(model):
    m = model
    assert m.geom("clamp_mark").pos[0] == pytest.approx(m.body("arm_base").pos[0])
    assert m.site("clamp_site").pos[0] == pytest.approx(m.body("arm_base").pos[0])


# head_forward는 J1 -1.42 rad 거울 해 대신 J1 +1.72 rad 해를 쓴다(J2 정적 토크가 한도 안). blender/scene_v3_poses.json도 PR-C에서 이 해로 다시 만들었다.
HEAD_FORWARD_Q = [1.72088, 0.22777, 1.72385, -1.51465, 0.13925, -1.95554]


def test_keyframes_are_v3_solutions(model):
    poses = {p["name"]: p["q_rad"] for p in json.load(open(ROOT / "blender/scene_v3_poses.json"))["poses"]}
    assert np.allclose(poses["head_forward"], HEAD_FORWARD_Q, atol=1e-3)    # json은 PR-C에서 새 해로 다시 만들었다
    poses["head_forward"] = HEAD_FORWARD_Q
    for k in KEYS:
        i = model.key(k).id
        assert np.allclose(model.key_qpos[i][:6], poses[k], atol=1e-4), k
    # lean·head_forward는 간격을 지키는 최대 거리 해(눈–화면 0.60 m보다 짧다)
    d = mujoco.MjData(model)
    for k, lo, hi in (("lean", 0.49, 0.52), ("head_forward", 0.57, 0.60)):
        mujoco.mj_resetDataKeyframe(model, d, model.key(k).id)
        mujoco.mj_forward(model, d)
        dist = float(np.linalg.norm(d.site("monitor_screen_center").xpos - d.site("user_eye").xpos))
        assert lo < dist < hi, (k, dist)


@pytest.mark.parametrize("key", KEYS)
def test_pose_holds_without_gravcomp(model, key):
    """gravcomp가 없어도 ctrl의 중력 피드포워드로 1 s 동안 화면이 2 mm 넘게 움직이지 않고 구동기가 한도에 닿지 않는다."""
    m, d = model, mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(m, d, m.key(key).id)
    mujoco.mj_forward(m, d)
    p0 = d.site("monitor_screen_center").xpos.copy()
    worst, force = 0.0, 0.0
    for _ in range(500):
        mujoco.mj_step(m, d)
        worst = max(worst, float(np.linalg.norm(d.site("monitor_screen_center").xpos - p0)))
        force = max(force, float(np.max(np.abs(d.actuator_force[:6]) / m.actuator_forcerange[:6, 1])))
    assert worst < 0.002, worst
    assert force < 0.99, force


@pytest.mark.parametrize("key", KEYS)
@pytest.mark.parametrize("kg", [5.0])
def test_static_torque_within_actuator_limit_all_keys(model, key, kg):
    """장면 모니터 5 kg에서 5개 keyframe 모두 정적 토크가 구동기 한도 안(head_forward 거울 해는 J2가 한도의 6배라 바꿨다). 7 kg는 사용자가 나사로 springref를 다시 맞춘 상태가 전제라 여기선 보지 않는다(check_torque.py)."""
    m, d = model, mujoco.MjData(model)
    mass0 = m.body_mass[m.body("monitor").id]
    try:
        m.body_mass[m.body("monitor").id] = kg
        mujoco.mj_resetDataKeyframe(m, d, m.key(key).id)
        mujoco.mj_forward(m, d)
        ratio = np.abs((d.qfrc_bias - d.qfrc_passive)[:6]) / m.actuator_forcerange[:6, 1]
    finally:
        m.body_mass[m.body("monitor").id] = mass0
    assert np.all(ratio < 1.0), (key, kg, np.round(ratio, 2))


def test_head_forward_keeps_clearances_and_distance():
    import check_reach as cr
    R = cr.Reach(str(ROOT / "models/monitor_arm_v3.xml"))
    eye = R.set_person("head_forward")
    c = R.clearances(np.array(HEAD_FORWARD_Q))
    assert not R.violation(c), c
    d = R.d
    d.qpos[:6] = HEAD_FORWARD_Q
    mujoco.mj_forward(R.m, d)
    assert np.linalg.norm(d.site_xpos[R.site] - eye) == pytest.approx(0.5859, abs=0.001)


def test_sensors_exist_with_noise(model):
    m = model
    for n in [f"enc_j{i}" for i in range(1, 7)] + [f"trq_j{i}" for i in range(1, 7)] + ["tof_wall", "tof_item"]:
        assert m.sensor(n).id >= 0
        assert m.sensor_noise[m.sensor(n).id] > 0, n
    # 토크 추정 잡음 = 구동기 한도의 5%(임시)
    for i in range(6):
        assert m.sensor_noise[m.sensor(f"trq_j{i + 1}").id] == pytest.approx(0.05 * m.actuator_forcerange[i, 1], rel=0.02)


def test_tof_sensors_are_not_on_monitor_body(model):
    m = model
    for s in ("tof_wall_site", "tof_item_site"):
        assert m.body(m.site_bodyid[m.site(s).id]).name == "monitor_mount"
    assert m.body("monitor").id >= 0
    assert not any(m.site_bodyid[i] == m.body("monitor").id and "tof" in m.site(i).name for i in range(m.nsite))
    assert m.body(m.cam_bodyid[m.camera("cam_base").id]).name == "arm_base"


def test_tof_wall_matches_geometry(model):
    m, d = model, mujoco.MjData(model)
    for k in KEYS:
        mujoco.mj_resetDataKeyframe(m, d, m.key(k).id)
        mujoco.mj_forward(m, d)
        wall, true_wall, item = cb.tof_readings(m, d)
        assert wall == pytest.approx(true_wall, abs=0.001), k


def test_tof_item_sees_desk_in_sit(model):
    m, d = model, mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(m, d, m.key("sit").id)
    mujoco.mj_forward(m, d)
    site = d.site("tof_item_site")
    z = site.xmat.reshape(3, 3)[:, 2]
    assert z[1] < 0 and z[2] < 0                       # 앞(-y)·아래(-z)
    gid = np.zeros(1, dtype=np.int32)
    dist = mujoco.mj_ray(m, d, site.xpos.copy(), z.copy(), None, 1, m.body("monitor_mount").id, gid)
    assert d.sensor("tof_item").data[0] == pytest.approx(dist, abs=1e-6)
    assert 0.1 < dist < 0.8                            # 책상 면·물건에 닿는다


def test_basecam_sees_eyes_and_shoulders_in_all_keys():
    assert cb.main([SCENE]) == 0


def test_check_scene_still_passes():
    out = subprocess.run([sys.executable, str(ROOT / "scripts/check_scene.py")], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-500:]
    assert out.stdout.splitlines()[0] == "4 3.15 1 1 5.0"
