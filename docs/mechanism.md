# 기구 설계 — 눈높이 자동 모니터암

03 Design ③ · 작성 최현준 · 검토 최현준 · 상태 작성 · v0.1 · 2026-12-03

## 자유도와 관절

6축 팔 하나(개념 설계 ① 선택). 관절은 모두 회전이고, v1·v2 모두 같다(모델 `models/monitor_arm_v1.xml`, `models/monitor_arm_v2.xml`).

<table>
<tr><th width="150" align="left">관절</th><th width="230" align="left">움직임</th><th width="130" align="left">범위</th><th width="370" align="left">필요한 기능</th></tr>
<tr><td>J1 베이스 요</td><td>팔 전체를 위에서 보아 돌리기</td><td>±150°</td><td>F-06 화면을 눈 앞 자리로 옆으로 옮기기</td></tr>
<tr><td>J2 어깨 피치</td><td>윗팔 앞뒤로 기울이기</td><td>±110°</td><td>F-06 화면 높이·눈에서의 거리 맞추기</td></tr>
<tr><td>J3 팔꿈치 피치</td><td>앞팔 굽히기</td><td>±155°</td><td>F-06 화면 높이·눈에서의 거리 맞추기</td></tr>
<tr><td>J4 손목 요</td><td>앞팔 축으로 돌리기</td><td>±210°</td><td>F-06 화면이 눈을 보게 하는 자세(F-05 목표 자세)</td></tr>
<tr><td>J5 손목 피치</td><td>손목 앞뒤로 기울이기</td><td>±210°</td><td>F-06 화면이 눈을 보게 하는 자세(F-05 목표 자세)</td></tr>
<tr><td>J6 피벗 롤</td><td>화면 법선 축으로 돌리기</td><td>±180°</td><td>F-06 화면 위쪽을 위(+z)로 유지</td></tr>
</table>

F-05(목표 위치 정하기)는 판단 기능이라 관절이 없다. 목표 위치와 자세는 아래 "닿아야 할 곳"에서 정한다. 화면은 27인치 모니터 5.0 kg이 손끝에 달린다(`scenes/monitor.xml`).

## 치수

<table>
<tr><th width="200" align="left">부분</th><th width="110" align="left">v1</th><th width="110" align="left">v2</th><th width="460" align="left">바꾼 이유</th></tr>
<tr><td>클램프(베이스) 위치 x</td><td>-0.25 m</td><td>-0.45 m</td><td>후보 가. 책상 옆쪽으로 옮긴다. 책상 가장자리(x -0.75 m)와 받침 반지름 0.065 m 안에 둔다. y 0.27 m는 그대로</td></tr>
<tr><td>어깨 높이</td><td>0.18 m</td><td>0.18 m</td><td>—</td></tr>
<tr><td>윗팔 L1</td><td>0.450 m</td><td>0.450 m</td><td>—</td></tr>
<tr><td>아래팔 L2</td><td>0.300 m</td><td>0.300 m</td><td>후보 나(0.35~0.45 m)는 눈–화면 최대 거리를 거의 못 바꿔서(아래 표) 늘리지 않음</td></tr>
<tr><td>손목 중심 → J6 피벗</td><td>뒤로 80 mm, 아래로 80 mm</td><td>뒤로 56 mm, 아래로 80 mm</td><td>후보 다. 손목에서 화면 가운데까지 뒤쪽 거리가 155 → 131 mm. 56 mm가 VESA 판이 손목 블록에 닿는 한계</td></tr>
<tr><td>J6 피벗 → 화면 가운데</td><td>75 mm</td><td>75 mm</td><td>—</td></tr>
<tr><td>모니터</td><td>615 × 55 × 365 mm, 5.0 kg</td><td>같음</td><td>—</td></tr>
</table>

## 닿아야 할 곳

키프레임 5개마다 화면 가운데(`monitor_screen_center`)가 눈(`user_eye`) + (0, +0.60, 0) m에 오고 화면이 눈을 보는 자세(위쪽 +z)다. 좌표는 `docs/scene.md`의 장면 좌표(x = 0, m)다. 목표마다 R-08(모니터 아래 끝–책상면·물건 40 mm), R-09(팔·모니터–뒷벽 30 mm), R-10(팔·모니터–사람 50 mm)을 함께 본다.

<table>
<tr><th width="140" align="left">자세</th><th width="150" align="left">목표 y, z</th><th width="150" align="left">눈 y, z</th><th width="440" align="left">필요한 기능</th></tr>
<tr><td>sit</td><td>+0.150, 1.200</td><td>-0.45, 1.20</td><td>F-05, F-06 기본 자세</td></tr>
<tr><td>lean</td><td>+0.290, 1.130</td><td>-0.31, 1.13</td><td>F-05, F-06 앞으로 기댐(뒷벽에 가까워짐)</td></tr>
<tr><td>recline</td><td>-0.020, 0.990</td><td>-0.62, 0.99</td><td>F-05, F-06 뒤로 기댐(모니터 아래 끝이 머그에 가까워짐)</td></tr>
<tr><td>stand</td><td>+0.150, 1.560</td><td>-0.45, 1.56</td><td>F-05, F-06 서기(높이)</td></tr>
<tr><td>head_forward</td><td>+0.210, 1.190</td><td>-0.39, 1.19</td><td>F-05, F-06 고개만 앞으로</td></tr>
</table>

## 닿는지 확인 (모델 파일로 역기구학 계산)

`uv run python scripts/check_reach.py models/monitor_arm_v1.xml`(v2도 같게). 시작점 61개에서 역기구학을 풀어 위치 오차 1 mm 미만·자세 오차 0.01 rad 미만이면 "닿음"으로 보고, 닿는 해가 간격 조건(R-08·R-09·R-10)을 지키는지 본다. 간격을 못 지키면 눈–화면 거리를 줄여 가며(25 mm 간격 → 2 mm까지 이분) 간격을 지키며 닿는 가장 먼 눈–화면 거리를 찾는다. 이것이 "R-08·R-09·R-10을 지키며 맞출 수 있는 최대 눈–화면 거리"다(표의 최대 거리). 아래 간격 값은 0.60 m 목표에서 가장 덜 어기는 해의 값이다(500 mm는 계산 상한).

<table>
<tr><th width="110" align="left">목표</th><th width="190" align="left">v1 0.60 m</th><th width="190" align="left">v2 0.60 m</th><th width="80" align="left">v1 최대</th><th width="80" align="left">v2 최대</th><th width="230" align="left">R-01(0.50 m 이상) · 간격</th></tr>
<tr><td>sit</td><td>닿음</td><td>닿음</td><td>0.60 이상</td><td>0.60 이상</td><td>둘 다 통과 · v2 R-08 177.8 / R-09 65.0 / R-10 438.6 mm</td></tr>
<tr><td>lean</td><td>간격 위반 R-09 -67.0 mm(기준 30), 122 mm 줄여야 함</td><td>간격 위반 R-09 -64.0 mm(기준 30), 95 mm 줄여야 함</td><td>0.478 m</td><td>0.505 m</td><td>v1 미달, v2 통과(5 mm 여유)</td></tr>
<tr><td>recline</td><td>간격 위반 R-08 25.0 mm(기준 40), 16 mm 줄여야 함</td><td>간격 위반 R-08 25.0 mm(기준 40), 16 mm 줄여야 함</td><td>0.584 m</td><td>0.584 m</td><td>둘 다 통과 · R-09 65.0 / R-10 224.9 mm</td></tr>
<tr><td>stand</td><td>닿음</td><td>닿음</td><td>0.60 이상</td><td>0.60 이상</td><td>둘 다 통과 · v2 R-09 65.0 mm, R-08·R-10 500 이상</td></tr>
<tr><td>head_forward</td><td>간격 위반 R-09 -8.0 mm(기준 30), 39 mm 줄여야 함</td><td>간격 위반 R-09 16.0 mm(기준 30), 14 mm 줄여야 함</td><td>0.561 m</td><td>0.586 m</td><td>둘 다 통과</td></tr>
</table>

- 0.60 m에 닿고 간격까지 지키는 곳: v1 2곳(sit, stand), v2 2곳(sit, stand). 출력 줄 수는 목표 수 5와 같다. `--selftest`(눈 + 1.5 m)는 5곳 모두 "모자람"으로 나온다.
- recline의 R-08 25.0 mm는 팔 모양과 상관없이 모니터 위치(눈 높이 0.99 m + 머그)로 정해진다. 그래서 v1·v2가 같다. R-08에 따라 이 자리는 모니터를 멈추고 경고를 띄우는 안전 중단 자리다(요구사항 R-08).
- "겹침"(윗팔·앞팔이 모니터 몸체를 뚫지 않는지, 0 mm)과 "책상"(팔이 상판을 뚫지 않는지, 0 mm)은 요구사항이 아니라 계산에서 더한 몸체 확인이다. lean·head_forward 0.60 m 해는 R-09와 함께 겹침도 어긴다(v2 lean -30.7 mm, head_forward -0.7 mm).

### v2 후보 비교 (`uv run python scripts/v2_candidates.py`)

각 후보는 값 몇 개만 바꿔 같은 방법으로 계산했다. 숫자는 눈–화면 최대 거리(m, 0.60 m 목표에서 간격을 지키며 닿는 가장 먼 거리)다. 닿음 = 0.60 m에서 간격까지 지킴.

<table>
<tr><th width="190" align="left">후보 (바꾼 값)</th><th width="70" align="left">sit</th><th width="100" align="left">lean</th><th width="100" align="left">recline</th><th width="100" align="left">stand</th><th width="130" align="left">head_forward</th><th width="190" align="left">판단</th></tr>
<tr><td>v1 (기준)</td><td>닿음</td><td>0.478</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>가 베이스 x -0.35 m</td><td>닿음</td><td>0.481</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>가 베이스 x -0.45 m</td><td>닿음</td><td>0.481</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>가 베이스 x -0.55 m</td><td>닿음</td><td>0.481</td><td>0.584</td><td>못 닿음</td><td>0.561</td><td>stand 못 닿음</td></tr>
<tr><td>가 베이스 x -0.65 m</td><td>닿음</td><td>0.481</td><td>0.584</td><td>못 닿음</td><td>0.561</td><td>stand 못 닿음</td></tr>
<tr><td>나 아래팔 0.35 m</td><td>닿음</td><td>0.478</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>나 아래팔 0.40 m</td><td>닿음</td><td>0.480</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>나 아래팔 0.45 m</td><td>닿음</td><td>0.480</td><td>0.584</td><td>닿음</td><td>0.561</td><td>lean R-01 미달</td></tr>
<tr><td>다 손목 뒤 70 mm</td><td>닿음</td><td>0.480</td><td>0.584</td><td>닿음</td><td>0.572</td><td>lean R-01 미달</td></tr>
<tr><td>다 손목 뒤 60 mm</td><td>닿음</td><td>0.480</td><td>0.584</td><td>닿음</td><td>0.580</td><td>lean R-01 미달</td></tr>
<tr><td>다 손목 뒤 56 mm</td><td>닿음</td><td>0.481</td><td>0.584</td><td>닿음</td><td>0.580</td><td>lean R-01 미달</td></tr>
<tr><td><b>가 -0.45 + 다 56 mm (v2)</b></td><td>닿음</td><td>0.505</td><td>0.584</td><td>닿음</td><td>0.586</td><td>모든 목표 R-01 통과</td></tr>
</table>

후보 하나만 바꿔서는 lean의 최대 거리가 0.478~0.481 m에서 늘지 않았다. 두 개(가 + 다)를 합친 때만 0.505 m가 됐다. 어느 쪽도 0.60 m에서 모든 목표에 닿지는 못한다. recline의 0.584 m는 후보와 상관없다(위 설명).

### 그림

![닿는 범위 v1·v2](img/reach_v1_v2.png)

그림(`docs/img/reach_v1_v2.png`, `uv run python scripts/plot_reach.py models/monitor_arm_v1.xml models/monitor_arm_v2.xml docs/img/reach_v1_v2.png`)에서 볼 곳

- 빨간 점선 v1, 청록 실선 v2: 사람 앞 가운데(x = 0)에서 화면이 사람 쪽을 똑바로 볼 때 화면 가운데가 닿는 범위. 뒷벽 30 mm·책상·팔-모니터 겹침·모니터 아래 40 mm를 지키는 격자점(40 mm 간격)의 볼록 껍질이다.
- 노란 X 목표 5곳. 빨간 별은 v1이 0.60 m에서 못 닿은 3곳(lean, recline, head_forward), 청록 원은 v2도 못 닿은 같은 3곳이다. 각 곳에 v1·v2 최대 거리를 적었다.
- 뒷벽(갈색)과 벽 30 mm 선(주황), 책상과 물건(머그·스피커·키보드·노트북).
- v2는 베이스를 옆으로 옮겨 x = 0 앞 가운데에서는 사람 쪽으로 닿는 범위가 v1보다 좁다. 목표 5곳은 모두 범위 안쪽 또는 그 가까이다.

## 결정

가 + 다를 합친 v2를 기준 모델로 한다(`models/monitor_arm_v2.xml`). 이유: 후보 하나만으로는 lean이 R-01(0.50 m 이상)에 못 미치고, 합친 v2만 모든 목표에서 R-01을 지킨다.

주인 결정: 숙이기(lean)에서 0.60 m를 못 맞추면 팔이 뒤로 갈 수 있는 데까지 간 뒤 "더 이상 뒤로 못 가요" 안내와 "자세가 불안정해요. 거북목·일자목이 될 수 있어요" 자세 경고를 띄운다.

## 남은 위험

- 숙이기는 0.505 m까지(0.60 m 못 맞춤) → 8일차 동작 설계에 안내·자세 경고 전이 추가, 요구사항(D03)에 반영할지 그때 정함. 0.505 m는 R-01 하한 0.50 m보다 5 mm 위라 여유가 작다.
- 기대기(recline)는 눈 높이에 맞추면 R-08 25.0 mm라 0.584 m까지만 간격을 지킨다. 팔이 아니라 머그 위치와 눈 높이로 정해지니 안전 중단 동작(8일차)으로 다룬다.
- 확인은 자세별 계산이다. 한 자세에서 다음 자세로 가는 길의 간격은 보지 않는다 → 8일차 동작 설계에서 확인.
- 0.60 m가 아닌 최대 거리는 같은 눈–화면 방향 직선을 따라 줄인 값이다. 시작점을 61개 쓰는 계산이라 더 좋은 해를 못 찾았을 수 있다.
- `scenes/desk.xml`은 아직 V3 원본 팔을 불러온다. v2를 장면에 넣으려면 keyframe 관절각을 다시 풀고 C클램프 표시(x -0.25)를 옮겨야 한다(`docs/scene.md`).
- 모니터를 버티는 힘(토크)은 이 설계서에서 보지 않았다 → 7일차 구동 설계에서 v2 자세로 확인.
