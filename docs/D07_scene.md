# D07 장면 구성표 — 눈높이 자동 모니터암

D07 · 장면 구성표 · 작성 최현준 · 검토 최현준 · 상태 초안 · v0.7 · 파일 scenes/desk.xml

장면 v0은 움직임 없이 무대만 놓는다. 사람을 따라 움직이기, 인식, 안전 감시 같은 동작 코드는 04 Development 단계부터 만든다.

## 좌표

- 원점은 책상 가운데 바로 아래 바닥이다. 바닥 z = 0, 책상면 z = 0.72 m. D03의 "높이 0 = 책상면"은 장면의 z = 0.72 m다.
- +x는 사용자 기준 오른쪽, +y는 사용자에게서 화면·벽 쪽(D03의 "앞"), +z는 위다.
- 책상 뒤 끝은 y = +0.35 m, 앞 끝은 y = -0.35 m다. 상판(두께 30 mm) 가운데는 z = 0.705 m다. 뒷벽 앞면은 y = +0.40 m(책상 뒤 끝에서 50 mm), 뒷벽(두께 50 mm) 가운데는 y = 0.425 m다.
- 시간 간격(timestep)은 0.002 s다. 500걸음이 1초다.

## 구성표

<table>
<tr><th width="150" align="left">항목</th><th width="730" align="left">내용</th></tr>
<tr><td>로봇 모델</td><td>기준 모델은 6일차 기구 설계의 v3(<code>models/monitor_arm_v3.xml</code>, 6축 모니터암: 수직 다관절, 윗팔 450 mm · 앞팔 300 mm · 어깨 높이 180 mm · 손목 중심→J6 피벗 뒤 56 mm·앞팔 끝 너머 80 mm). 클램프(베이스 축)는 책상 뒤 끝에서 80 mm 안쪽, x = -0.45 m(책상면 위)다. 맨 위 몸체 이름 <code>arm_base</code>, 관절 j1~j6에 위치 구동기 6개를 달고 손끝에 모니터를 단다. <b>장면 파일 <code>scenes/desk.xml</code>이 이 v3를 <code>../models/monitor_arm_v3.xml</code>로 불러온다</b>(D06-4 PR-B). 모니터는 <code>models/monitor_v3.xml</code>(웹캠·gravcomp 없음)이고, 모델에는 중력(gravcomp 없음)·균형 스프링 등가(J2·J3)·구동기 한도·센서가 들어 있다(<code>docs/D06-4_drive_sensor_bom_plan.md</code>). 이유와 계산은 <code>docs/D06-3_mechanism.md</code></td></tr>
<tr><td>작업 물체</td><td>27인치 모니터 1대: 몸체 이름 <code>monitor</code>, 상자 615 × 55 × 365 mm(x 가로 · y 두께 · z 높이), 장착판 포함 몸체 하나로 5.0 kg(잠정). 표시점: 화면 가운데(<code>monitor_screen_center</code>, 사용자 쪽 앞면), 몸체 모서리 4개(<code>monitor_corner_*</code>)</td></tr>
<tr><td>고정물</td><td>책상 1.50 × 0.70 m, 상판 두께 30 mm. 의자 1(앉는 면 높이 0.45 m. 의자 본체 <code>chair</code>와 등받이 <code>chair_back</code>이 각각 mocap 몸체라 서기 자세에서 의자를 뒤로 빼고 등받이를 바로·기울임 두 자세로 둔다). 뒷벽 <code>wall_back</code>(몸체, 두께 50 mm 상자 geom). C클램프 표시: 클램프에 물린 J1(팔 받침 축) 위치는 책상 가운데를 x 0, y 0으로 두고(+y가 벽 쪽) 앞뒤 y +0.27 m(책상 뒤 끝에서 80 mm 안쪽), 높이 책상면 위 z 0.72 m다. 좌우는 장면과 6일차 기준 모델 v3가 같은 x -0.45 m(가운데에서 왼쪽 450 mm, 책상 왼쪽 끝 x -0.75 m에서 300 mm)다. 클램프 표시(<code>clamp_mark</code>·<code>clamp_site</code>)도 x -0.45 m다(이전 V3 원본 장면은 x -0.25 m였다)</td></tr>
<tr><td>책상 위 물건</td><td>아래 표. 4개 모두 <code>freejoint</code>를 가진 몸체이고, geom 가운데는 물건 바닥에서 반높이 위(예: 머그 가운데 z = 0.72 + 0.06 = 0.78 m)</td></tr>
<tr><td>사람 대역</td><td>사람 대역은 1명이고 mocap 몸체 4개로 이뤄진다: <code>person_user</code>(골반·몸통·위팔·아래팔·손), <code>person_user_head</code>(머리·목·눈. 몸통과 따로 움직여 고개만 내미는 자세도 만든다), <code>person_user_thigh</code>(허벅지), <code>person_user_shin</code>(정강이·발. 서기 자세에서 다리를 곧게 펴려고 따로 둔 D07 밖 보조 몸체). 표시점 <code>user_eye</code>(두 눈 가운데, 머리에), <code>user_shoulder_l</code>·<code>user_shoulder_r</code>(몸통에). 장면 전체의 mocap 몸체는 의자 둘을 합해 6개다(keyframe <code>mpos</code>·<code>mquat</code> 순서: <code>chair</code>, <code>chair_back</code>, <code>person_user</code>, <code>person_user_head</code>, <code>person_user_thigh</code>, <code>person_user_shin</code>). R-10 사람 몸 범위는 <code>person_user</code>와 <code>person_user_head</code> 둘이다(머리·몸·팔·손). 다리는 책상 아래라 뺀다(<code>check_scene.py</code>·<code>check_reach.py</code>가 같은 값을 쓴다)</td></tr>
<tr><td>충돌 설정</td><td>접촉은 contype·conaffinity 비트로 가른다(두 geom의 <code>contype &amp; conaffinity</code>를 서로 맞대 0이 아니면 접촉). 월드(책상·물건·뒷벽·의자·바닥)는 기본값 1/1, 모니터암·모니터는 contype 2 / conaffinity 5(월드 1과 사람 4에 부딪히고 팔끼리는 안 부딪힘), 사람 몸 geom은 contype 4 / conaffinity 0(모니터암·모니터에만 접촉이 잡히고 책상·벽·물건·의자와는 안 부딪힘). 눈·눈동자·화면 면·표시용 geom은 접촉 없음(0/0). 접촉이 없는 간격 위반(예: 뒷벽 20 mm)은 접촉이 아니라 최단 거리로 잰다(D06 인터페이스 ⑥·⑧)</td></tr>
<tr><td>사람 자세(keyframe)</td><td>이름과 순서: 0 <code>sit</code>(앉기, 기본), 1 <code>lean</code>(숙이기), 2 <code>recline</code>(기대기), 3 <code>stand</code>(서기), 4 <code>head_forward</code>(고개 내밀기). 눈·어깨 위치는 아래 표. 앉기를 먼저 확인한 뒤 나머지를 더한다</td></tr>
<tr><td>센서</td><td>모니터 몸체에는 센서를 달지 않는다. 베이스 카메라 <code>cam_base</code>: 팔 받침 옆(x -0.15 m)의 짧은 기둥(높이 0.15 m) 위, 회전하지 않는 고정부, 사용자 가운데를 본다(RGB, fovy 75°, 실제 카메라 사양은 확인 필요). 5개 자세 모두 눈 2점·어깨 2점이 팔·모니터에 가려지지 않고 시야 안(최소 여유 +17.7°)이다(<code>scripts/check_basecam.py</code>). 벽 거리 ToF <code>tof_wall</code>(VESA 판 뒤, 벽 쪽 +y)와 물건 ToF <code>tof_item</code>(VESA 판에서 내려온 받침, 앞·아래 45°)는 <code>rangefinder</code>이고 잡음 ±5 mm는 임시다(데이터시트 확인 필요). 관절 엔코더 <code>enc_j1~6</code>(<code>jointpos</code>, 12비트 양자화)와 토크 추정 <code>trq_j1~6</code>(<code>actuatorfrc</code> + 잡음, 한도의 5%는 임시값). 정지 버튼은 입력값</td></tr>
<tr><td>무작위로 바꿀 값</td><td>사람 키: 눈 높이 z ±50 mm. 책상 위 물건 위치: x·y 각 ±50 mm, 서로 겹치지 않게, 팔 받침(베이스 기둥)과 띄우기</td></tr>
</table>

책상 위 물건(처음 위치는 물건 바닥 가운데, 책상면 위)

<table>
<tr><th width="160" align="left">이름</th><th width="330" align="left">모양 · 크기</th><th width="90" align="left">질량</th><th width="300" align="left">처음 위치 x, y (m)</th></tr>
<tr><td><code>item_mug</code></td><td>원기둥 지름 80 · 높이 120 mm</td><td>0.35 kg</td><td>+0.20, +0.10 (모니터 아래 근처)</td></tr>
<tr><td><code>item_laptop</code></td><td>상자 320 × 220 × 20 mm(덮음)</td><td>1.40 kg</td><td>-0.45, +0.03 (팔 받침 가장자리와 65 mm 띄움)</td></tr>
<tr><td><code>item_speaker</code></td><td>상자 80 × 80 × 150 mm</td><td>0.80 kg</td><td>+0.55, +0.20</td></tr>
<tr><td><code>item_keyboard</code></td><td>상자 440 × 130 × 30 mm</td><td>0.60 kg</td><td>0.00, -0.15</td></tr>
</table>

사람 자세별 위치(x = 0, 단위 m, 장면 좌표)

<table>
<tr><th width="120" align="left">keyframe</th><th width="160" align="left">어깨 가운데 y, z</th><th width="160" align="left">눈 위치 y, z</th><th width="110" align="left">머리 기울기</th><th width="330" align="left">이 자세로 볼 것</th></tr>
<tr><td>0 <code>sit</code></td><td>-0.50, 1.00</td><td>-0.45, 1.20</td><td>0°</td><td>기본 자세, 눈–화면 0.60 m</td></tr>
<tr><td>1 <code>lean</code></td><td>-0.38, 0.95</td><td>-0.31, 1.13</td><td>앞으로 10°</td><td>어깨 앞 120 mm → 자세 변화(R-04)</td></tr>
<tr><td>2 <code>recline</code></td><td>-0.70, 0.85</td><td>-0.62, 0.99</td><td>뒤로 14°</td><td>어깨 뒤 200 mm·아래 150 mm → 자세 변화, 시선(+14°) 기준으로 맞추면 화면이 위·앞으로 기울어 물건과 여유 확보(시선이 위로 기운 유일한 자세)</td></tr>
<tr><td>3 <code>stand</code></td><td>-0.50, 1.36</td><td>-0.45, 1.56</td><td>0°</td><td>어깨 위 360 mm → 자세 변화</td></tr>
<tr><td>4 <code>head_forward</code></td><td>-0.50, 1.00</td><td>-0.39, 1.19</td><td>앞으로 15°</td><td>어깨 그대로, 눈만 앞 60 mm → 거북목 알림(R-06). 화면은 옮기지 않는 참고점</td></tr>
</table>

keyframe에 넣는 값

- 모든 keyframe에 `qpos`(모니터암 관절 6개 + 물건 freejoint 4개), `ctrl`(모니터암 6개, `qpos`의 관절각과 같게), `mpos`·`mquat`(사람 몸통·머리, 의자 등받이)를 모두 적는다.
- 모니터암 관절각은 5개 keyframe 모두 같다. 모니터 화면 가운데가 앉기 눈 앞(대략 x 0, y +0.15, z 1.20)에 오게 정한다.
- 자세별 맞춤 목표(D03 v1.4 · D06-3): 사람 머리(`person_user_head`) 정면 방향(+y 축)이 시선 방향이다. **시선이 위로 향할 때(기대기)만** 목표 = `user_eye + 0.60 m × 시선 방향`, 화면 면은 시선에 수직(시선 각도만큼 기울임). 시선이 수평이거나 아래로 향하는 자세(앉기·서기·숙이기)는 목표 = `user_eye + 0.60 m 수평`(화면 가운데 높이 = 눈 높이), 화면은 수직. head_forward는 화면을 옮기지 않는 참고점이고 계산만 수평 기준으로 한다.

## 확인 코드 기대값

- `scripts/check_scene.py` 첫 줄 `4 3.15 1 1 5.0`(책상 위 물건 수, 질량 합 kg, 사람 대역 수, 카메라 수, 모니터 질량 kg). 사람 대역 수는 몸통 `person_user`로 센다.
- 이름: 물건 4개(`item_mug`, `item_laptop`, `item_speaker`, `item_keyboard`, 각각 freejoint), `person_user`, `person_user_head`, `monitor`, `wall_back`, 표시점(`user_eye`, `user_shoulder_l`, `user_shoulder_r`, `monitor_screen_center`, `monitor_corner_*` 4개), keyframe 5개(이름·순서 위와 같게), timestep 0.002 s
- 물건 질량 각각 0.35 · 1.40 · 0.80 · 0.60 kg
- MuJoCo 상자 size는 각 변의 절반이다. 모니터는 `size="0.3075 0.0275 0.1825"`, 머그(원기둥)는 `size="0.04 0.06"`(반지름, 반높이)
- 앉기 자세로 1초(500걸음) 진행하는 동안 물건이 튀지 않고(어느 순간이든 처음 자리에서 1 mm 미만), 모니터 화면 가운데가 2 mm 넘게 처지지 않는다
- 앉기 자세의 간격을 찍는다: 모니터 아래 끝–머그 윗면, 모니터암·모니터–뒷벽, 모니터암·모니터–사람(MuJoCo 최단 거리, 사람 몸 범위는 위 표)
- 5개 자세 모두 처음 상태에서 모니터암·모니터가 책상·물건·뒷벽·사람과 접촉하지 않는다(접촉 0개)

## 장면 그림

`uv run python scripts/render_scene.py`로 만든다(사람 오른쪽·뒤에서 본 그림, 벽 쪽 위에서 모니터암이 보이게 본 그림, 앉기 자세의 베이스 카메라(`cam_base`) 그림).

<table>
<tr><th width="140" align="left">자세</th><th width="370" align="left">사람 쪽에서 본 그림</th><th width="370" align="left">모니터암이 보이는 그림</th></tr>
<tr><td>0 sit</td><td><a href="img/scene_v0_sit.png">img/scene_v0_sit.png</a></td><td><a href="img/scene_v0_sit_arm.png">img/scene_v0_sit_arm.png</a></td></tr>
<tr><td>1 lean</td><td><a href="img/scene_v0_lean.png">img/scene_v0_lean.png</a></td><td><a href="img/scene_v0_lean_arm.png">img/scene_v0_lean_arm.png</a></td></tr>
<tr><td>2 recline</td><td><a href="img/scene_v0_recline.png">img/scene_v0_recline.png</a></td><td><a href="img/scene_v0_recline_arm.png">img/scene_v0_recline_arm.png</a></td></tr>
<tr><td>3 stand</td><td><a href="img/scene_v0_stand.png">img/scene_v0_stand.png</a></td><td><a href="img/scene_v0_stand_arm.png">img/scene_v0_stand_arm.png</a></td></tr>
<tr><td>4 head_forward</td><td><a href="img/scene_v0_head_forward.png">img/scene_v0_head_forward.png</a></td><td><a href="img/scene_v0_head_forward_arm.png">img/scene_v0_head_forward_arm.png</a></td></tr>
</table>

베이스 카메라(`cam_base`)가 앉기 자세에서 본 그림: ![베이스 카메라 그림](img/scene_v0_cam_base.png)

Blender 재렌더(팔 관절·기둥·ToF 광선·스프링 고리·사람 몸 전체)와 한 장 요약: [D06-4_summary.html](D06-4_summary.html), [img/blender_v3_grid.png](img/blender_v3_grid.png).

모니터암이 움직이는 모습은 `docs/media/demo_motion_back.gif`, `docs/media/demo_motion_arm.gif`(보기용 데모, 판정 아님)에 있다.

## 알아 둘 점

- 장면 v0의 모니터암은 보이기·자세 확인용이다. 모니터를 버티는 힘은 7일차 구동 설계에서 본다(장면에서는 위치 구동기와 중력 보상으로 자세를 지킨다).
- 모니터암 모델은 우리 이전 작업이라 라이선스 문제가 없다. 가져온 원본 파일과 커밋을 `scenes/arm/SOURCE.md`에 적는다. 처음 v0에서 썼던 Menagerie UR5e는 너무 커서 바꿨다(PR #5 기록).
- 팔 모델(`models/`·`scenes/arm/`)은 `<compiler angle="radian" autolimits="true"/>`를 스스로 갖는다. 그래서 `desk.xml` 없이 따로 열어도 관절 범위와 모양이 같다.
- 장면은 v3 팔(관절 6개 모두 ±150° 이내)을 쓴다. 이전 V3 원본(`scenes/arm/monitor_arm.xml`, J5 ±210°)은 이력으로 남기고 장면이 더 이상 부르지 않는다(D06-4 PR-B에서 keyframe을 v3 해로 다시 넣었다).
- 줄이기 전 구성표(다른 사람 대역, 클램프 깊이 카메라, 벽 없음 전환, 화면 끝 보기 자세)는 브랜치 `day4-scene-full`에 있다.

## 바뀐 기록

- 2026-12-03 로봇 모델 줄: "임시로 쓰는 V3 모니터암(윗팔 450 mm · 앞팔 300 mm · 어깨 높이 180 mm · 손목 띄움 80 mm), 베이스 축 x = -0.25, y = 0.27(클램프 표시 x = -0.25), 모양은 6일차 기구 설계에서 다시 정한다"를 6일차 기구 설계의 v2(베이스 x = -0.45, 손목 뒤 56 mm)가 기준이라고 고쳤다. 장면 파일은 그대로(V3 원본)다.
- 2026-12-03 v0.4 사람 대역 줄: "`person_user`(몸통·위팔·아래팔·손)와 `person_user_head`(머리·목)를 따로 움직이는 mocap 몸체 둘"을 사람 몸체 4개(몸통·머리·허벅지·정강이)와 의자 둘을 합한 mocap 6개, keyframe 배열 순서로 고쳤다(장면 파일은 처음부터 6개였다).
- 2026-12-03 v0.4 센서 줄: "모니터 위 가운데, 사용자 쪽을 봄(fovy 75°)"을 화면 밖 위 테두리 바로 위에서 12° 아래로 숙인 웹캠으로 고쳤다. 이전 위치(화면 안, 수평)에서는 숙이기 자세의 양쪽 어깨가 시야 밖(여유 -0.3°)이었다.
- 2026-12-03 v0.4 물건 표: 노트북 처음 위치 y +0.05를 +0.03으로 옮기고(팔 받침 가장자리와 45 mm → 65 mm), 무작위 조건에 '팔 받침과 띄우기'를 더했다. 이전 값에서는 노트북이 +y로 45 mm 넘게 움직이면 팔 받침과 겹쳤다.
- 2026-12-03 v0.4 충돌 설정 줄을 더했다. 이전에는 팔·모니터가 contype 2 / conaffinity 0이어서 책상·물건·뒷벽을 뚫어도 접촉이 0개였고 사람 몸도 접촉이 안 잡혔다.
- 2026-12-03 v0.4 고정물 줄: C클램프 표시에 J1(팔 받침 축) 위치(y +0.27, z 0.72, 좌우 V3 x -0.25 · v2 x -0.45)를 따로 적었다.
- 2026-12-03 v0.4 로봇 모델 줄: 기준 모델을 6일차 v2에서 손목을 고친 v3(손목→J6 피벗 앞팔 끝 너머 80 mm)로 바꿨다. 장면 파일은 그대로(V3 원본)다. 이유는 `docs/D06-3_mechanism.md`.
- 2026-12-03 v0.5 목표 정의: 자세별 맞춤 목표를 수평 눈높이에서 시선 방향(`person_user_head` +y 축, `눈 + 0.60 m × 시선 방향`, 화면 면 시선 수직) 기준으로 갱신하고, 기대기 행 설명을 시선 +14° 기준에 맞춰 고쳤다.
- 2026-12-03 v0.6 목표 정의: 시선이 위로 향할 때(기대기)만 시선 기준으로 하고, 수평이거나 아래로 향하는 자세(앉기·서기·숙이기)는 수평 기준으로 되돌렸다. 지운 문장: "자세별 맞춤 목표는 시선 방향 기준이다"(모든 자세에 적용되던 표현).
- 2026-12-07 v0.7 (D06-4 PR-B·C): 로봇 모델 줄을 "장면이 v3를 불러온다"로 고치고(x -0.45, 손목 뒤 56 mm), 클램프 표시를 x -0.25 → -0.45로 옮겼다. 센서 줄의 모니터 위 웹캠(`cam_webcam`)을 지우고 베이스 카메라·ToF 2개·엔코더·토크 추정으로 바꿨다. keyframe 관절각은 v3 해(lean·head_forward는 간격을 지키는 최대 거리 해, head_forward는 J2 토크 한도 안의 J1 +1.72 rad 해)다. 지운 문장: "장면 파일은 아직 4일차의 V3 원본을 불러온다", "cam_webcam: 모니터 화면 밖 … 12° 아래로 숙인다", 앉기 자세 웹캠 그림.
