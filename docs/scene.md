# D07 장면 구성표 — 눈높이 자동 모니터암

D07 · 장면 구성표 · 작성 최현준 · 검토 최현준 · 상태 작성 · v0.1 · 파일 scenes/desk.xml

장면 v0은 움직임 없이 무대만 놓는다. 사람을 따라 움직이기, 인식, 안전 감시 같은 동작 코드는 04 Development 단계부터 만든다.

## 좌표

- 원점은 책상 가운데 바로 아래 바닥이다. 바닥 z = 0, 책상면 z = 0.72 m. D03의 "높이 0 = 책상면"은 장면의 z = 0.72 m다.
- +x는 사용자 기준 오른쪽, +y는 사용자에게서 화면·벽 쪽(D03의 "앞"), +z는 위다.
- 책상 뒤 끝은 y = +0.35 m, 앞 끝은 y = -0.35 m다. 뒷벽 앞면은 y = +0.40 m(책상 뒤 끝에서 50 mm)다.

## 구성표

<table>
<tr><th width="150" align="left">항목</th><th width="730" align="left">내용</th></tr>
<tr><td>로봇 모델</td><td>MuJoCo Menagerie UR5e(6관절)를 <b>임시로</b> 쓴다. C클램프 표시는 책상 뒤 끝 가운데(x = 0, y = 0.35)에 두고, UR5e 바닥 축은 그보다 120 mm 안쪽(x = 0, y = 0.23, 책상면 위)에 세운다. 바닥 반지름 약 75 mm라 뒤 끝을 넘지 않는다. 손끝에 장착판으로 모니터를 단다. 모니터암 모양은 5일차 개념 설계·6일차 기구 설계에서 정해 바꾼다</td></tr>
<tr><td>작업 물체</td><td>27인치 모니터 1대: 상자 615 × 55 × 365 mm(x 가로 · y 두께 · z 높이), 장착판 포함 5.0 kg(잠정). 표시점(site): 화면 가운데(<code>monitor_screen_center</code>, 사용자 쪽 앞면, 법선 -y), 몸체 모서리 4개(<code>monitor_corner_*</code>)</td></tr>
<tr><td>고정물</td><td>책상 1.50 × 0.70 m, 상판 두께 30 mm. 의자 1(앉는 면 높이 0.45 m, 등받이는 따로 움직이는 몸체로 바로·기울임 두 자세). 뒷벽 <code>wall_back</code>(두께 50 mm). C클램프 표시</td></tr>
<tr><td>책상 위 물건</td><td>아래 표</td></tr>
<tr><td>사람 대역</td><td><code>person_user</code>(등록 사용자): 머리·목·몸통·위팔·아래팔·손을 기본 도형으로, 표시점 <code>user_eye</code>(두 눈 가운데), <code>user_shoulder_l</code>·<code>user_shoulder_r</code>, <code>user_hand_r</code>. <code>person_other</code>(다른 사람): 책상 뒤쪽 x = +0.5 m에 서 있음. 둘 다 mocap 몸체로 두어 자세(keyframe)마다 위치·방향을 바꾼다</td></tr>
<tr><td>사람 자세(keyframe)</td><td>앉기(기본), 숙이기, 기대기, 서기, 고개 내밀기(어깨 그대로), 화면 끝 보기(고개만 돌림). 앉기를 먼저 확인한 뒤 나머지를 더한다</td></tr>
<tr><td>센서</td><td><code>cam_webcam</code>: 모니터 위 가운데, 사용자 쪽을 봄(RGB, fovy 75°). <code>cam_clamp</code>: C클램프 표시 위 앞쪽, 사용자 쪽 위로 30° 기울여 책상 물건·모니터 아래 공간을 봄(RGB·깊이, fovy 75°, 깊이는 실행할 때 렌더로 얻음). 정지 버튼은 입력값</td></tr>
<tr><td>켜고 끄기</td><td>기본 장면은 뒷벽·다른 사람 모두 켬. <code>scripts/load_scene.py</code>가 "벽 없음", "다른 사람 없음"을 고르면 그 몸체를 장면에서 지운다(그림·충돌 모두 없음)</td></tr>
<tr><td>무작위로 바꿀 값</td><td>사람 키: 눈 높이 z ±50 mm. 책상 위 물건 위치: x·y 각 ±50 mm, 서로 겹치지 않게. 벽 있음/없음, 다른 사람 있음/없음</td></tr>
</table>

책상 위 물건(처음 위치는 물건 바닥 가운데, 책상면 위)

<table>
<tr><th width="160" align="left">이름</th><th width="330" align="left">모양 · 크기</th><th width="90" align="left">질량</th><th width="300" align="left">처음 위치 x, y (m)</th></tr>
<tr><td><code>item_mug</code></td><td>원기둥 지름 80 · 높이 120 mm</td><td>0.35 kg</td><td>+0.20, +0.10 (모니터 아래 근처)</td></tr>
<tr><td><code>item_laptop</code></td><td>상자 320 × 220 × 20 mm(덮음)</td><td>1.40 kg</td><td>-0.45, +0.05</td></tr>
<tr><td><code>item_speaker</code></td><td>상자 80 × 80 × 150 mm</td><td>0.80 kg</td><td>+0.55, +0.20</td></tr>
<tr><td><code>item_keyboard</code></td><td>상자 440 × 130 × 30 mm</td><td>0.60 kg</td><td>0.00, -0.15</td></tr>
</table>

## 확인 코드 기대값

- 한 줄 출력 `4 3.15 2 2 5.0`(책상 위 물건 수, 질량 합 kg, 사람 대역 수, 카메라 수, 모니터 질량 kg)
- 이름 집합: 물건 4개(`item_mug`, `item_laptop`, `item_speaker`, `item_keyboard`), 사람 2(`person_user`, `person_other`), 카메라 2(`cam_webcam`, `cam_clamp`), `wall_back` 있음, keyframe 6개 이상
- 물건 질량 각각 0.35 · 1.40 · 0.80 · 0.60 kg
- MuJoCo 상자 size는 각 변의 절반이다. 모니터는 `size="0.3075 0.0275 0.1825"`, 머그(원기둥)는 `size="0.04 0.06"`(반지름, 반높이)
- 앉기 자세로 1초(500걸음) 진행해도 물건이 튀지 않는다(속도 0.01 m/s 아래, 예상하지 않은 접촉 0)

## 알아 둘 점

- UR5e의 최대 하중은 5 kg이라 모니터 5.0 kg(장착판 포함)이 한계에 걸린다. 장면 v0에서는 보이기·자세 확인용으로만 쓰고, 힘은 7일차 구동 설계에서 우리 모니터암으로 다시 본다.
- Menagerie `universal_robots_ur5e`(BSD-3-Clause)를 `scenes/ur5e/`에 복사하고 LICENSE와 원본 커밋을 함께 둔다. 원본의 `home` keyframe은 빼고 우리 keyframe 6개에 UR5e 관절각을 넣는다.
