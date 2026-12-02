"""D07 장면 확인 코드. 작성 최현준.

사용: uv run python scripts/check_scene.py [scenes/desk.xml]
첫 줄 기대 출력: 4 3.15 2 2 5.0
"""
import sys

import mujoco

path = sys.argv[1] if len(sys.argv) > 1 else "scenes/desk.xml"
m = mujoco.MjModel.from_xml_path(path)                      # 1 장면 읽기(문법 오류면 여기서 멈춤)

ITEMS = {"item_mug": 0.35, "item_laptop": 1.40, "item_speaker": 0.80, "item_keyboard": 0.60}
PEOPLE = {"person_user", "person_other"}
CAMS = {"cam_webcam", "cam_clamp"}

bodies = {m.body(i).name for i in range(m.nbody)}
cams = {m.camera(i).name for i in range(m.ncam)}

# 2 개수·질량 합·사람·카메라·모니터를 한 줄로
print(len(ITEMS.keys() & bodies),
      round(sum(m.body(n).mass[0] for n in ITEMS if n in bodies), 2),
      len(PEOPLE & bodies), len(CAMS & cams),
      round(m.body("monitor").mass[0], 1))

# 3 이름과 물건 질량 하나하나
for name, kg in ITEMS.items():
    assert name in bodies, f"{name} 없음"
    assert abs(m.body(name).mass[0] - kg) < 1e-6, f"{name} 질량 {m.body(name).mass[0]} ≠ {kg}"
assert PEOPLE <= bodies, f"사람 대역 없음: {PEOPLE - bodies}"
assert CAMS <= cams, f"카메라 없음: {CAMS - cams}"
assert "wall_back" in bodies, "wall_back 없음"
assert m.nkey >= 6, f"keyframe {m.nkey}개 (6개 이상이어야 함)"

# 4 앉기(keyframe 0)로 1초(500걸음) 진행해도 물건이 튀지 않는지
d = mujoco.MjData(m)
mujoco.mj_resetDataKeyframe(m, d, 0)
mujoco.mj_forward(m, d)
before = {n: d.body(n).xpos.copy() for n in ITEMS}
for _ in range(500):
    mujoco.mj_step(m, d)
moved = {n: float(((d.body(n).xpos - before[n]) ** 2).sum() ** 0.5) for n in ITEMS}
assert all(v < 0.001 for v in moved.values()), f"물건이 움직임(m): {moved}"
print("안정: 1초 동안 물건 이동", {n: round(v * 1000, 2) for n, v in moved.items()}, "mm")
