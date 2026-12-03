# D07 장면 구성표 — 눈높이 자동 모니터암

D07 · 장면 구성표 · 작성 최현준 · 검토 최현준 · 상태 작성 · v0.3 · 파일 scenes/desk.xml

장면 v0은 움직임 없이 무대만 놓는다. 사람을 따라 움직이기, 인식, 안전 감시 같은 동작 코드는 04 Development 단계부터 만든다.

## 좌표

- 원점은 책상 가운데 바로 아래 바닥이다. 바닥 z = 0, 책상면 z = 0.72 m. D03의 "높이 0 = 책상면"은 장면의 z = 0.72 m다.
- +x는 사용자 기준 오른쪽, +y는 사용자에게서 화면·벽 쪽(D03의 "앞"), +z는 위다.
- 책상 뒤 끝은 y = +0.35 m, 앞 끝은 y = -0.35 m다. 상판(두께 30 mm) 가운데는 z = 0.705 m다. 뒷벽 앞면은 y = +0.40 m(책상 뒤 끝에서 50 mm), 뒷벽(두께 50 mm) 가운데는 y = 0.425 m다.
- 시간 간격(timestep)은 0.002 s다. 500걸음이 1초다.

## 구성표

<table>
<tr><th width="150" align="left">항목</th><th width="730" align="left">내용</th></tr>
<tr><td>로봇 모델</td><td>기준 모델은 6일차 기구 설계의 v2(<code>models/monitor_arm_v2.xml</code>, 6축 모니터암: 수직 다관절, 윗팔 450 mm · 앞팔 300 mm · 어깨 높이 180 mm · 손목 중심→J6 피벗 뒤 56 mm·아래 80 mm). 클램프(베이스 축)는 책상 뒤 끝에서 80 mm 안쪽, x = -0.45 m(책상면 위)다. 맨 위 몸체 이름 <code>arm_base</code>, 관절 j1~j6에 위치 구동기 6개를 달고 손끝에 모니터를 단다. <b>장면 파일 <code>scenes/desk.xml</code>은 아직 4일차의 V3 원본(<code>arm/monitor_arm.xml</code>, x = -0.25 m, 손목 뒤 80 mm)을 불러온다.</b> v2로 바꾸면 keyframe 관절각을 다시 풀고 C클램프 표시(x = -0.25)를 옮겨야 한다. 이유와 계산은 <code>docs/mechanism.md</code></td></tr>
<tr><td>작업 물체</td><td>27인치 모니터 1대: 몸체 이름 <code>monitor</code>, 상자 615 × 55 × 365 mm(x 가로 · y 두께 · z 높이), 장착판 포함 몸체 하나로 5.0 kg(잠정). 표시점: 화면 가운데(<code>monitor_screen_center</code>, 사용자 쪽 앞면), 몸체 모서리 4개(<code>monitor_corner_*</code>)</td></tr>
<tr><td>고정물</td><td>책상 1.50 × 0.70 m, 상판 두께 30 mm. 의자 1(앉는 면 높이 0.45 m, 등받이는 따로 움직이는 mocap 몸체로 바로·기울임 두 자세). 뒷벽 <code>wall_back</code>(몸체, 두께 50 mm 상자 geom). C클램프 표시</td></tr>
<tr><td>책상 위 물건</td><td>아래 표. 4개 모두 <code>freejoint</code>를 가진 몸체이고, geom 가운데는 물건 바닥에서 반높이 위(예: 머그 가운데 z = 0.72 + 0.06 = 0.78 m)</td></tr>
<tr><td>사람 대역</td><td><code>person_user</code>(몸통·위팔·아래팔·손)와 <code>person_user_head</code>(머리·목)를 따로 움직이는 mocap 몸체 둘로 나눠, 고개만 내미는 자세도 만든다. 표시점 <code>user_eye</code>(두 눈 가운데, 머리에), <code>user_shoulder_l</code>·<code>user_shoulder_r</code>(몸통에)</td></tr>
<tr><td>사람 자세(keyframe)</td><td>이름과 순서: 0 <code>sit</code>(앉기, 기본), 1 <code>lean</code>(숙이기), 2 <code>recline</code>(기대기), 3 <code>stand</code>(서기), 4 <code>head_forward</code>(고개 내밀기). 눈·어깨 위치는 아래 표. 앉기를 먼저 확인한 뒤 나머지를 더한다</td></tr>
<tr><td>센서</td><td><code>cam_webcam</code>: 모니터 위 가운데, 사용자 쪽을 봄(RGB, fovy 75°). 정지 버튼은 입력값</td></tr>
<tr><td>무작위로 바꿀 값</td><td>사람 키: 눈 높이 z ±50 mm. 책상 위 물건 위치: x·y 각 ±50 mm, 서로 겹치지 않게</td></tr>
</table>

책상 위 물건(처음 위치는 물건 바닥 가운데, 책상면 위)

<table>
<tr><th width="160" align="left">이름</th><th width="330" align="left">모양 · 크기</th><th width="90" align="left">질량</th><th width="300" align="left">처음 위치 x, y (m)</th></tr>
<tr><td><code>item_mug</code></td><td>원기둥 지름 80 · 높이 120 mm</td><td>0.35 kg</td><td>+0.20, +0.10 (모니터 아래 근처)</td></tr>
<tr><td><code>item_laptop</code></td><td>상자 320 × 220 × 20 mm(덮음)</td><td>1.40 kg</td><td>-0.45, +0.05</td></tr>
<tr><td><code>item_speaker</code></td><td>상자 80 × 80 × 150 mm</td><td>0.80 kg</td><td>+0.55, +0.20</td></tr>
<tr><td><code>item_keyboard</code></td><td>상자 440 × 130 × 30 mm</td><td>0.60 kg</td><td>0.00, -0.15</td></tr>
</table>

사람 자세별 위치(x = 0, 단위 m, 장면 좌표)

<table>
<tr><th width="120" align="left">keyframe</th><th width="160" align="left">어깨 가운데 y, z</th><th width="160" align="left">눈 위치 y, z</th><th width="110" align="left">머리 기울기</th><th width="330" align="left">이 자세로 볼 것</th></tr>
<tr><td>0 <code>sit</code></td><td>-0.50, 1.00</td><td>-0.45, 1.20</td><td>0°</td><td>기본 자세, 눈–화면 0.60 m</td></tr>
<tr><td>1 <code>lean</code></td><td>-0.38, 0.95</td><td>-0.31, 1.13</td><td>앞으로 10°</td><td>어깨 앞 120 mm → 자세 변화(R-04)</td></tr>
<tr><td>2 <code>recline</code></td><td>-0.70, 0.85</td><td>-0.62, 0.99</td><td>뒤로 14°</td><td>어깨 뒤 200 mm·아래 150 mm → 자세 변화, 맞추면 모니터 아래 끝이 물건에 가까워짐(R-08)</td></tr>
<tr><td>3 <code>stand</code></td><td>-0.50, 1.36</td><td>-0.45, 1.56</td><td>0°</td><td>어깨 위 360 mm → 자세 변화</td></tr>
<tr><td>4 <code>head_forward</code></td><td>-0.50, 1.00</td><td>-0.39, 1.19</td><td>앞으로 15°</td><td>어깨 그대로, 눈만 앞 60 mm → 거북목 알림(R-06)</td></tr>
</table>

keyframe에 넣는 값

- 모든 keyframe에 `qpos`(모니터암 관절 6개 + 물건 freejoint 4개), `ctrl`(모니터암 6개, `qpos`의 관절각과 같게), `mpos`·`mquat`(사람 몸통·머리, 의자 등받이)를 모두 적는다.
- 모니터암 관절각은 5개 keyframe 모두 같다. 모니터 화면 가운데가 앉기 눈 앞(대략 x 0, y +0.15, z 1.20)에 오게 정한다.

## 확인 코드 기대값

- `scripts/check_scene.py` 첫 줄 `4 3.15 1 1 5.0`(책상 위 물건 수, 질량 합 kg, 사람 대역 수, 카메라 수, 모니터 질량 kg). 사람 대역 수는 몸통 `person_user`로 센다.
- 이름: 물건 4개(`item_mug`, `item_laptop`, `item_speaker`, `item_keyboard`, 각각 freejoint), `person_user`, `person_user_head`, `monitor`, `cam_webcam`, `wall_back`, 표시점(`user_eye`, `user_shoulder_l`, `user_shoulder_r`, `monitor_screen_center`, `monitor_corner_*` 4개), keyframe 5개(이름·순서 위와 같게), timestep 0.002 s
- 물건 질량 각각 0.35 · 1.40 · 0.80 · 0.60 kg
- MuJoCo 상자 size는 각 변의 절반이다. 모니터는 `size="0.3075 0.0275 0.1825"`, 머그(원기둥)는 `size="0.04 0.06"`(반지름, 반높이)
- 앉기 자세로 1초(500걸음) 진행하는 동안 물건이 튀지 않고(어느 순간이든 처음 자리에서 1 mm 미만), 모니터 화면 가운데가 2 mm 넘게 처지지 않는다
- 앉기 자세의 간격을 찍는다: 모니터 아래 끝–머그 윗면, 모니터암·모니터–뒷벽, 모니터암·모니터–사람(MuJoCo 최단 거리)

## 알아 둘 점

- 장면 v0의 모니터암은 보이기·자세 확인용이다. 모니터를 버티는 힘은 7일차 구동 설계에서 본다(장면에서는 위치 구동기와 중력 보상으로 자세를 지킨다).
- 모니터암 모델은 우리 이전 작업이라 라이선스 문제가 없다. 가져온 원본 파일과 커밋을 `scenes/arm/SOURCE.md`에 적는다. 처음 v0에서 썼던 Menagerie UR5e는 너무 커서 바꿨다(PR #5 기록).
- 줄이기 전 구성표(다른 사람 대역, 클램프 깊이 카메라, 벽 없음 전환, 화면 끝 보기 자세)는 브랜치 `day4-scene-full`에 있다.

## 바뀐 기록

- 2026-12-03 로봇 모델 줄: "임시로 쓰는 V3 모니터암(윗팔 450 mm · 앞팔 300 mm · 어깨 높이 180 mm · 손목 띄움 80 mm), 베이스 축 x = -0.25, y = 0.27(클램프 표시 x = -0.25), 모양은 6일차 기구 설계에서 다시 정한다"를 6일차 기구 설계의 v2(베이스 x = -0.45, 손목 뒤 56 mm)가 기준이라고 고쳤다. 장면 파일은 그대로(V3 원본)다.
