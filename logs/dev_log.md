# 개발 기록 (dev_log)

## 요청 1 (3일차 판정 함수)

날짜: 2026-12-02

### 요청문

[맥락] docs/requirements.md(D03 v0.3)의 ② 말과 재는 법, ④ 요구사항 표, ⑤ 판정을 먼저 읽어.
[할 일] src/judge.py에 judge_episode(eye_screen_m, height_err_mm, settle_s, collisions, safety_stop=False)를 만들어. 반환값은 "success", "fail", "safety_stop" 중 하나다.
[조건]
- R-01: 0.50 <= eye_screen_m <= 0.70
- R-02: -30.0 <= height_err_mm <= 30.0
- R-03: settle_s <= 5.0
- 충돌: collisions == 0이어야 한다. 충돌이 있으면 언제나 "fail"이다.
- safety_stop이 True면 R-01~R-03을 보지 않고, 충돌이 0이면 "safety_stop", 아니면 "fail"이다.
- 위가 모두 맞으면 "success", 하나라도 어기면 "fail"이다.
- 함수와 모듈에 짧은 한국어 docstring을 붙인다(요구사항 번호 포함). 외부 패키지를 쓰지 않는다.
- tests/ 아래 파일과 docs/ 문서는 고치지 마.
[완료 기준] uv run pytest -q가 모두 통과한다(tests/test_judge.py 10개). tests/ 파일이 바뀌지 않았는지 git diff로 확인한다.
[보고] 바꾼 파일과 pytest 결과를 알려 줘.

### 결과

- 바뀐 파일: `src/judge.py`(새 파일), `logs/dev_log.md`(새 파일). `tests/`와 `docs/`는 바꾸지 않았다(`git diff -- tests` 비어 있음).
- `uv run pytest -q` 출력:

```
..........                                                               [100%]
10 passed in 0.01s
```

- 통과 횟수: 1번 만에 통과(수정 없이 첫 실행에서 10개 모두 통과).

## 요청 2 (4일차 장면 v0)

날짜: 2026-12-02

### 요청문

[맥락] docs/scene.md(D07 장면 구성표 v0.2)와 docs/architecture.md를 먼저 읽어. 좌표·이름·크기·질량·keyframe 값은 D07에 적힌 그대로 따른다.
[할 일]
1. MuJoCo Menagerie의 universal_robots_ur5e를 scenes/ur5e/에 복사한다. LICENSE와 원본 커밋(scenes/ur5e/SOURCE.md)을 함께 둔다. 원본 home keyframe은 쓰지 않는다. UR5e 맨 위 몸체 이름은 base 그대로 둔다(확인 코드가 이 이름을 쓴다).
2. scenes/desk.xml을 만든다. D07대로 책상·의자(등받이 mocap)·wall_back·책상 위 물건 4개(freejoint)·person_user(몸통 mocap)·person_user_head(머리 mocap)·monitor(UR5e 손끝에 달린 몸체, 장착판 포함 5.0 kg)·cam_webcam·표시점을 넣는다. timestep 0.002.
3. keyframe 5개(sit, lean, recline, stand, head_forward 순서)를 D07 자세 표 값으로 넣는다. 각 keyframe은 qpos·ctrl·mpos·mquat를 모두 가진다. UR5e 관절각은 5개 모두 같게, 화면 가운데가 대략 (0, +0.15, 1.20)에 오게 정한다. 앉기 먼저 확인하고 나머지를 더한다.
4. scripts/render_scene.py를 만든다. keyframe 5개마다 사람 옆에서 비스듬히 보는 고정 카메라로 렌더링해 docs/img/scene_v0_<keyframe 이름>.png로 저장하고, 앉기 자세의 cam_webcam 그림을 docs/img/scene_v0_cam_webcam.png로 저장한다.
5. tests/test_judge.py 맨 끝에 아래 시험을 그대로 붙이고(사람이 준 시험), src/judge.py가 이 시험도 통과하게 고친다.
```
def test_negative_settle_is_fail():  # R-03 맞춘 시간은 0 이상
    assert run(settle_s=-0.1) == "fail"
```
[조건] 단위는 m·kg·rad. docs/의 문서 파일과 scripts/check_scene.py(사람이 준 확인 코드)는 고치지 마. tests/test_judge.py는 위 시험을 붙이는 것 말고는 고치지 마. docs/img/scene_v0_*.png만 새로 만든다. 사람·물건·모니터암이 처음부터 서로 겹치지 않게 놓는다.
[완료 기준]
- `uv run python scripts/check_scene.py` 첫 줄이 정확히 `4 3.15 1 1 5.0`이고, 모든 검사(assert)가 통과하며, 자세별 눈·어깨 좌표가 D07 표와 ±10 mm 안이고, 앉기 간격 줄이 출력된다.
- `uv run pytest -q`가 모두 통과한다(11 passed).
- 그림을 직접 열어 보고, 물체가 겹치거나 떠 있지 않고 사람 자세가 이름대로 보이는지 확인한다. 이상하면 고치고 다시 렌더링한다.
- `uv run mjpython -m mujoco.viewer --mjcf=scenes/desk.xml`로 열리는지(창이 뜨면 닫아도 됨) 확인한다. 화면이 없는 환경이면 그 사실을 적는다.
[보고] 바꾼 파일, 확인 코드 출력 전체, pytest 결과, 그림 경로, PR 주소를 알려 줘.

### 결과

- 바뀐 파일
  - 새로: `scenes/desk.xml`, `scenes/monitor.xml`(손끝 모니터 몸체), `scenes/ur5e/`(`ur5e.xml`, `assets/`, `LICENSE`, `SOURCE.md`), `scripts/render_scene.py`, `docs/img/scene_v0_{sit,lean,recline,stand,head_forward,cam_webcam}.png`
  - 고침: `src/judge.py`(R-03에 `0.0 <=` 추가), `tests/test_judge.py`(요청받은 시험 1개를 끝에 붙임), `logs/dev_log.md`
  - 안 바꿈: `docs/` 문서, `scripts/check_scene.py`
- 확인 코드 출력 전체(`uv run python scripts/check_scene.py`):

```
4 3.15 1 1 5.0
안정: 1초 동안 물건 최대 이동 0.18 mm, 화면 가운데 최대 이동 0.00 mm
sit: 눈 y -0.45 z 1.20, 어깨 y -0.50 z 1.00
lean: 눈 y -0.31 z 1.13, 어깨 y -0.38 z 0.95
recline: 눈 y -0.62 z 0.99, 어깨 y -0.70 z 0.85
stand: 눈 y -0.45 z 1.56, 어깨 y -0.50 z 1.36
head_forward: 눈 y -0.39 z 1.19, 어깨 y -0.50 z 1.00
간격: 모니터–머그 177 mm, 모니터암·모니터–뒷벽 40 mm, 모니터암·모니터–사람 533 mm
```

- `uv run pytest -q` 출력:

```
...........                                                              [100%]
11 passed in 0.00s
```

- 그림: `docs/img/scene_v0_sit.png`, `scene_v0_lean.png`, `scene_v0_recline.png`, `scene_v0_stand.png`, `scene_v0_head_forward.png`, `scene_v0_cam_webcam.png`(앉기 자세, cam_webcam). 그림은 직접 열어 보고 확인했다.
- 몇 번 만에 통과
  - 확인 코드: 장면 파일이 완성된 뒤 첫 실행부터 통과(첫 줄·모든 assert·눈·어깨 ±10 mm). 그 전에 UR5e 관절각을 정하는 계산은 여러 번 했다.
  - pytest: 2번째 실행에서 통과. 1번째는 새 시험 `test_negative_settle_is_fail`만 실패(10 passed, 1 failed) → `src/judge.py`에 `0.0 <=`를 넣어 11 passed.
  - 그림 확인으로 장면을 3번 다시 고쳐 렌더링했다.
- 다시 고친 이유
  1. 처음 정한 관절각에서는 UR5e 아래팔이 화면 앞(사용자 쪽)을 지나갔고, 장착판이 웹캠 시야를 가렸다. → 팔이 화면 뒤·위로 돌아 모니터 윗면에서 손끝이 아래를 향해 달리는 자세(관절각 `1.76 -1.661 0.203 -0.114 -1.571 -1.223`)로 다시 풀고, 장착판을 받침판·기둥·윗판으로 바꿨다. 웹캠은 모니터 앞면 위 가운데에 붙였다.
  2. 서기 자세에서 사람 다리가 의자 앉는 면을 뚫고 있었다. → 의자 본체도 mocap으로 해 서기 keyframe에서 뒤로 0.6 m 뺐다.
  3. 뒷벽 폭이 3 m라 그림 왼쪽이 비었다. → 벽 가로를 8 m로 넓혔다.
- D07에 없는 것을 더한 곳(판단): 서기 자세에서 다리를 곧게 펴려고 mocap 몸체 `person_user_thigh`·`person_user_shin`, 의자 본체 mocap `chair`를 더했다(mocap 6개, keyframe `mpos`·`mquat`는 chair, chair_back, person_user, person_user_head, person_user_thigh, person_user_shin 순서). D07은 torso 기울기를 정하지 않아서, 어깨 위치를 맞추며 엉덩이가 의자에 붙게 몸통 기울기를 lean 15°, recline 47°로 잡았다(머리 기울기는 D07 값 그대로). UR5e는 중력을 gravcomp로 상쇄해 `ctrl`을 관절각과 같게 했다(`scenes/ur5e/SOURCE.md`에 원본과 다른 곳을 적음). 앉기 자세 모니터암–뒷벽 간격은 40 mm로 R-09의 30 mm에 가깝다.
- `uv run mjpython -m mujoco.viewer --mjcf=scenes/desk.xml`: 이 환경에서는 창을 열지 못했다(`RuntimeError: Caught an unknown exception!`). 장면 대신 구 하나뿐인 최소 xml로도 같은 오류가 나서 화면이 없는 환경 문제로 본다. 대신 `mujoco.MjModel.from_xml_path`로 읽기와 렌더링(`render_scene.py`)은 성공했다.

## 요청 3 (4일차 임시 로봇 교체)

날짜: 2026-12-02

### 요청문

[맥락] docs/scene.md v0.3의 '로봇 모델' 줄과 keyframe 절을 다시 읽어. 모니터암 원본은 이전 저장소의 models/monitor_arm_v2.xml이다: `git -C "/Users/hyjun/orca/workspaces/새싹/monitor-arm-class-submission" show origin/0c9h1j5/day6-mechanism:models/monitor_arm_v2.xml` (커밋은 같은 명령에 rev-parse로 찾는다).
[할 일]
1. 그 파일에서 팔 부분(arm_base 몸체와 그 아래, 관절 j1~j6, tip 표시점)을 가져와 scenes/arm/monitor_arm.xml로 둔다. 원본의 desk_top geom과 원본의 모니터는 쓰지 않고, 우리 monitor 몸체(scenes/monitor.xml, 5.0 kg, 표시점 그대로)를 손끝에 단다. 원본 파일 경로·커밋은 scenes/arm/SOURCE.md에 적는다.
2. 베이스 축을 (x -0.25, y 0.27, 책상면 z 0.72), C클램프 표시를 (x -0.25, y 0.35)에 둔다. 관절 6개에 위치 구동기(position actuator)를 달고, 자세가 처지지 않게 중력 보상(gravcomp)이나 충분한 kp를 쓴다. 원본 팔 geom은 충돌이 꺼져 있으니, 간격 계산이 되도록 팔 geom의 충돌을 켜되 팔끼리는 서로 충돌하지 않게(contype/conaffinity 또는 exclude) 한다.
3. scenes/ur5e/를 지우고 desk.xml에서 UR5e를 뺀다.
4. keyframe 5개의 모니터암 관절각(5개 모두 같게)을 새로 정해, 화면 가운데가 대략 (0, +0.15, 1.20)이고 화면이 사용자 쪽(-y)을 보게 한다. 모니터암·모니터가 뒷벽(앞면 y 0.40)에서 30 mm 넘게, 사람에게서 50 mm 넘게, 머그 위로 40 mm 넘게 떨어져 있어야 한다.
5. 그림(docs/img/scene_v0_*.png 6장)을 다시 렌더링한다.
[조건] docs/ 문서와 scripts/check_scene.py, tests/는 고치지 마.
[완료 기준] `uv run python scripts/check_scene.py` 첫 줄 `4 3.15 1 1 5.0`, 모든 검사 통과, 간격 줄에서 뒷벽 30 mm 넘음·사람 50 mm 넘음·머그 40 mm 넘음. `uv run pytest -q` 11 passed. 그림을 직접 열어 모니터암이 V3 모양(작고 가는 6축 팔)으로 보이고 겹침·뜸이 없는지 확인한다. PR 본문을 새 내용에 맞게 고친다.
[보고] 바꾼 파일, 확인 코드 출력 전체, 그림 경로를 알려 줘.

### 결과

- 바뀐 파일: 새로 `scenes/arm/monitor_arm.xml`, `scenes/arm/SOURCE.md`(원본 경로·커밋 38dccff), 고침 `scenes/desk.xml`(UR5e 뺌, 모니터암 include, C클램프 표시 x -0.25), `scenes/monitor.xml`(손끝 monitor_mount에 달리게 다시 씀, 장착판 3개 geom은 모니터암의 VESA 판으로 대체), `docs/img/scene_v0_*.png` 6장, `logs/dev_log.md`. 지움 `scenes/ur5e/`. `docs/` 문서, `scripts/check_scene.py`, `tests/`는 안 바꿨다.
- 모니터암 관절각(j1~j6, 5개 keyframe 모두 같음): `1.768 -0.231 2.153 1.639 -3.326 1.213`. 화면 가운데 (0, 0.15, 1.20), 모니터 자세는 세계 축과 같아 화면이 -y를 본다(계산으로 확인).
- 확인 코드 출력 전체(`uv run python scripts/check_scene.py`):

```
4 3.15 1 1 5.0
안정: 1초 동안 물건 최대 이동 0.18 mm, 화면 가운데 최대 이동 0.00 mm
sit: 눈 y -0.45 z 1.20, 어깨 y -0.50 z 1.00
lean: 눈 y -0.31 z 1.13, 어깨 y -0.38 z 0.95
recline: 눈 y -0.62 z 0.99, 어깨 y -0.70 z 0.85
stand: 눈 y -0.45 z 1.56, 어깨 y -0.50 z 1.36
head_forward: 눈 y -0.39 z 1.19, 어깨 y -0.50 z 1.00
간격: 모니터–머그 178 mm, 모니터암·모니터–뒷벽 52 mm, 모니터암·모니터–사람 560 mm
```

  간격: 뒷벽 52 mm(>30), 사람 560 mm(>50), 머그 178 mm(>40). 관절각을 정할 때 팔 geom과 머그 사이도 80 mm 이상 떨어지게 했다(최소 178 mm).
- `uv run pytest -q`: `11 passed`.
- 그림: `docs/img/scene_v0_sit.png`, `scene_v0_lean.png`, `scene_v0_recline.png`, `scene_v0_stand.png`, `scene_v0_head_forward.png`, `scene_v0_cam_webcam.png`. 앉기 그림과 가까이 본 그림을 열어 보니 가는 6축 팔이 베이스에서 위로 올라가 모니터 뒤로 접히고 겹침·뜸은 없다. 앉기에서는 팔이 대부분 모니터 뒤에 가려 보인다.
- 고친 곳·판단: 베이스가 x -0.25, 화면은 x 0이라 팔이 옆으로 꺾인 접힌 자세가 된다. 모니터 질량·표시점은 그대로이고 장착판은 팔의 VESA 판이 맡는다. 중력은 gravcomp로 상쇄하고 kp 200~400(+kv)을 썼다. 팔 geom은 `contype 2 / conaffinity 0`이라 월드와만 충돌한다.

## 요청 4 (눈, 보기 각도, 움직임 데모)

날짜: 2026-12-02

### 요청문

[할 일]
1. 사람 눈 그리기: person_user_head에 눈 두 개를 보이게 단다(흰자 구 + 검은 눈동자, 지름 약 24 mm, 두 눈 사이 약 64 mm, user_eye 표시점 좌우). 보기용이라 충돌은 끈다(contype=0, conaffinity=0, 질량 영향 없게). user_eye 표시점 위치는 바꾸지 않는다.
2. 팔이 보이는 각도: 지금 그림 카메라는 사람 뒤쪽에서 봐서 모니터암이 모니터 뒤에 가려진다. 벽 쪽 위에서 사람 쪽을 내려다보는 카메라(예: x -0.9, y 0.9, z 1.9 근처에서 책상 가운데를 봄)를 하나 더 만들어, keyframe 5개마다 docs/img/scene_v0_<이름>_arm.png를 저장한다. 모니터암 6관절이 보여야 한다.
3. 모니터암이 어떻게 움직이는지 보여 주는 데모(보기용, 판정·요구사항 아님):
   - scripts/demo_motion.py를 만든다. 자세 sit → lean → sit → recline → sit → stand → sit 순서로, 각 자세에서 화면 가운데가 눈 위치에서 +y 쪽으로 0.60 m, 높이는 눈 높이에 오고 화면이 눈을 보게 하는 모니터암 관절각을 MuJoCo로 푼다(감쇠 최소제곱 역기구학 등). 사람은 keyframe 값 사이를 1초 동안 옮기고, 그다음 모니터암이 4초 동안 부드럽게(minimum jerk) 옮겨 간다.
   - recline처럼 모니터 아래 끝이 책상 물건 위 40 mm 안으로 들어가는 목표면, 그 위 40 mm에서 멈추게 하고 화면에 "아래에 물건이 있어요"라고 글자를 띄운다(R-08 모양만 보여 주는 것).
   - 움직이는 동안 모니터암·모니터와 뒷벽·사람·물건 사이 최단 거리를 재서 가장 가까웠던 값을 출력한다.
   - 사람 뒤쪽 카메라와 2번의 팔이 보이는 카메라 두 각도로 렌더링해 docs/media/demo_motion_back.mp4, docs/media/demo_motion_arm.mp4와 같은 내용의 GIF(가로 640px 이하, 10 fps)를 만든다. 화면 위쪽에 지금 자세 이름과 눈–화면 거리·높이 오차를 글자로 띄운다.
[조건] docs/의 문서 파일, scripts/check_scene.py, tests/는 고치지 마. 장면 keyframe 5개의 값은 그대로 둔다(데모는 장면을 바꾸지 않고 따로 움직인다). ffmpeg가 없으면 imageio-ffmpeg를 uv로 쓴다.
[완료 기준] check_scene 첫 줄 4 3.15 1 1 5.0과 모든 검사 통과, pytest 11 passed. 그림과 영상을 직접 열어 눈이 보이고, 팔이 보이는 각도에서 6관절이 보이고, 데모에서 모니터암이 자세를 따라 움직이며 겹침이 없는지 확인한다. 데모에서 각 자세의 눈–화면 거리·높이 오차, 움직이는 동안 가장 가까웠던 거리를 dev_log에 표로 적는다. PR 본문에 그림·영상 경로를 더한다.

### 결과

- 바뀐 파일
  - 고침: `scenes/desk.xml`(눈 geom 4개를 `person_user_head`에, 고정 카메라 `view_arm` 추가), `scripts/render_scene.py`(팔 각도 그림 5장 추가), `pyproject.toml`·`uv.lock`(dev 그룹에 `pillow`, `imageio-ffmpeg` 추가: 글자 얹기와 mp4/GIF 만들기용), `docs/img/scene_v0_*.png` 6장 다시 렌더링, `logs/dev_log.md`
  - 새로: `scripts/demo_motion.py`, `docs/img/scene_v0_<이름>_arm.png` 5장, `docs/media/demo_motion_{back,arm}.{mp4,gif}`
  - 안 바꿈: `docs/` 문서, `scripts/check_scene.py`, `tests/`, keyframe 5개의 값
- 눈: 흰자 구 지름 24 mm 둘(x ±0.032, 두 눈 사이 64 mm) + 검은 눈동자(지름 13 mm), 모두 `contype=0 conaffinity=0 mass=0`. `user_eye` 표시점은 그대로(0, 0.085, 0.20).
- 팔이 보이는 카메라 `view_arm`: 위치 (-0.9, 0.9, 1.9), 책상 가운데(0, 0, 0.95)를 봄. 카메라가 뒷벽(y 0.40) 뒤에 있어서 이 그림과 영상에서만 벽 geom을 투명하게 그린다(장면 파일의 벽은 그대로). 그림에서 베이스 → 어깨(j1·j2) → 팔꿈치(j3) → 손목(j4·j5) → 모니터 피벗(j6)이 보인다.
- 데모(`uv run python scripts/demo_motion.py`, 약 20초):
  - 역기구학: 감쇠 최소제곱(λ 0.05) 위치 3 + 자세 3. 시작점 41개에서 풀어, 뒷벽 35 mm·사람 100 mm 넘게 떨어지고 가는 길(minimum jerk 15점)도 뒷벽 30 mm 넘는 해 중 이전 관절각과 가장 가까운 것을 고른다.
  - 사람 1초 이동 → 모니터암 4초 minimum jerk → 0.5초 유지, 구간마다 5.5초, 모두 33초(20 fps mp4, GIF는 10 fps·가로 480px).
  - 움직임은 MuJoCo 물리(위치 구동기 + gravcomp)로 돌렸고, 아래 값은 도착 뒤 0.5초 유지한 값이다.

| 도착 자세 | 눈–화면 거리(m) | 높이 오차(mm) | 모니터 아래 끝–물건(mm) | 화면 글자 |
|---|---|---|---|---|
| lean | 0.470 | +0.0 | 109.4 | 뒷벽이 가까워요 |
| sit | 0.600 | -0.0 | 177.9 | - |
| recline | 0.604 | +65.1 | 40.1 | 아래에 물건이 있어요 |
| sit | 0.600 | -0.0 | 177.9 | - |
| stand | 0.600 | -0.0 | 537.7 | - |
| sit | 0.600 | +0.0 | 177.9 | - |

  움직이는 동안 모니터암·모니터와 가장 가까웠던 거리: 뒷벽 42.0 mm, 사람 233.8 mm, 물건 40.1 mm. 모두 양수라 겹침은 없다.
- 요청과 다르게 나온 곳
  - recline: 눈 높이(z 0.99)에 맞추면 모니터 아래 끝이 물건 위 40 mm 안으로 들어가서, 목표를 65 mm 올려 40.1 mm에서 멈추고 "아래에 물건이 있어요"를 띄웠다(높이 오차 +65.1 mm, R-08 모양).
  - lean: 눈에서 0.60 m에 놓으면 손목(모니터 중심에서 뒤로 약 128 mm)이 뒷벽 35 mm 안으로 들어간다. 그래서 거리를 10 mm씩 줄여 처음 되는 0.470 m에서 멈추고 "뒷벽이 가까워요"를 띄웠다(요청에 없던 글자, 판정 아님). V3 모니터암은 이 위치에서 0.60 m를 못 맞춘다는 뜻이다.
- 그림·영상을 직접 열어 확인한 것: 눈이 보임(arm 각도 그림에서 흰자+눈동자), 6관절이 보임, 데모에서 자세를 따라 팔이 움직이고 겹침 없음(위 거리 값이 모두 양수). 앉기 외 자세의 arm 각도 그림도 렌더링했다.
- `check_scene.py` 출력 전체:

```
4 3.15 1 1 5.0
안정: 1초 동안 물건 최대 이동 0.18 mm, 화면 가운데 최대 이동 0.00 mm
sit: 눈 y -0.45 z 1.20, 어깨 y -0.50 z 1.00
lean: 눈 y -0.31 z 1.13, 어깨 y -0.38 z 0.95
recline: 눈 y -0.62 z 0.99, 어깨 y -0.70 z 0.85
stand: 눈 y -0.45 z 1.56, 어깨 y -0.50 z 1.36
head_forward: 눈 y -0.39 z 1.19, 어깨 y -0.50 z 1.00
간격: 모니터–머그 178 mm, 모니터암·모니터–뒷벽 52 mm, 모니터암·모니터–사람 560 mm
```

  `uv run pytest -q`: `11 passed`.
