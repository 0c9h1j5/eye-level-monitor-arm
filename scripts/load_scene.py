"""장면 불러오기 (D07). 벽·다른 사람을 끄고 켠다.

사용 (모델 얻기):
    from load_scene import load_scene
    model = load_scene(wall=False, other=False)

사용 (임시 XML로 저장해 확인 코드에 넘기기):
    uv run python scripts/load_scene.py --no-wall --no-other -o /tmp/desk_nowall_noother.xml
    uv run python scripts/check_scene.py /tmp/desk_nowall_noother.xml

기본은 벽·다른 사람 모두 켬. --no-wall, --no-other를 주면 그 몸체를 장면에서 지운다(그림·충돌 모두 없음).
"""
import argparse
from pathlib import Path

import mujoco

DESK = Path(__file__).resolve().parent.parent / "scenes" / "desk.xml"


def load_spec(wall=True, other=True, path=DESK):
    """MjSpec을 읽고 끈 몸체(wall_back, person_other)를 지워 돌려준다."""
    spec = mujoco.MjSpec.from_file(str(path))
    if not wall:
        spec.delete(spec.body("wall_back"))
    if not other:
        order = [b.name for b in spec.bodies if b.mocap]  # keyframe의 mpos·mquat는 이 순서
        i = order.index("person_other")
        spec.delete(spec.body("person_other"))
        for key in spec.keys:  # 지운 mocap 몸체 몫을 keyframe에서도 뺀다
            key.mpos = _cut(key.mpos, i, 3)
            key.mquat = _cut(key.mquat, i, 4)
    return spec


def _cut(values, i, width):
    """mocap 몸체 i번째 몫(width개 숫자)을 값 목록에서 뺀다."""
    v = list(values)
    return v[: i * width] + v[(i + 1) * width :]


def load_scene(wall=True, other=True, path=DESK):
    """장면 MjModel을 돌려준다. wall/other가 False면 그 몸체를 뺀다."""
    return load_spec(wall, other, path).compile()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-wall", action="store_true", help="wall_back 몸체를 지움")
    ap.add_argument("--no-other", action="store_true", help="person_other 몸체를 지움")
    ap.add_argument("-o", "--out", help="결과를 XML로 저장할 경로(없으면 읽기만 확인)")
    a = ap.parse_args()
    spec = load_spec(wall=not a.no_wall, other=not a.no_other)
    model = spec.compile()
    print(f"nq={model.nq} nu={model.nu} nmocap={model.nmocap} nkey={model.nkey} nbody={model.nbody}")
    if a.out:
        Path(a.out).write_text(spec.to_xml())
        print("저장:", a.out)
