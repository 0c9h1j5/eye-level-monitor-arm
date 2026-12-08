# D06-1 기능 분해 — 눈높이 자동 모니터암

D06-1 · 기능 분해서 · 작성 최현준 · 검토 최현준 · 상태 작성 · v0.6 · 2026-12-08 · 근거 D03 요구사항 v1.5

자세가 바뀌면 알아채서 묻고, 손바닥 신호를 받으면 화면을 시선(위로 기울 때만 시선 방향, 아니면 수평)·거리에 맞춘다. 이 일을 기능 15개로 나눴다. R-01~R-18이 모두 어떤 기능에 이어진다.

## 기능 표

<table>
<tr><th width="50" align="left">ID</th><th width="170" align="left">기능</th><th width="60" align="left">종류</th><th width="130" align="left">요구사항</th><th width="470" align="left">하는 일</th></tr>
<tr><td nowrap>F-01</td><td>눈·어깨 위치 읽기</td><td>감지</td><td nowrap>R-04, R-06</td><td>베이스 카메라(팔 받침 옆 기둥 위, 모니터 몸체엔 센서 없음)로 사용자의 눈과 어깨 위치를 안다</td></tr>
<tr><td nowrap>F-02</td><td>자세가 바뀐 걸 알아채기</td><td>판단</td><td nowrap>R-04</td><td>어깨가 기준에서 앞뒤 80 mm 또는 위아래 100 mm 넘게 옮겨 간 채 3초 유지되는지 본다</td></tr>
<tr><td nowrap>F-03</td><td>"맞출까요?" 묻기</td><td>판단</td><td nowrap>R-04, R-05</td><td>2초 안에 제안을 띄우고, 10초 안에 손바닥 신호가 없으면 제안을 지운다</td></tr>
<tr><td nowrap>F-04</td><td>손바닥 신호 알아보기</td><td>감지</td><td nowrap>R-03</td><td>손바닥을 편 신호를 알아본다. 이때부터 5초를 잰다</td></tr>
<tr><td nowrap>F-05</td><td>화면 목표 위치 정하기</td><td>판단</td><td nowrap>R-01, R-02, R-14</td><td>시선이 위로 기울면(기대기) 눈에서 시선 방향으로 0.60 m에 화면 가운데를 두고 화면 면을 시선에 수직으로, 그 밖에는 눈에서 수평으로 0.60 m에 화면 가운데 높이를 눈 높이에 두고 화면을 수직으로 하는 목표 자리와 기울기를 정한다</td></tr>
<tr><td nowrap>F-06</td><td>화면 옮기기</td><td>행동</td><td nowrap>R-01, R-02, R-03, R-14</td><td>6축 팔을 움직여 화면을 목표 자리와 기울기로 옮긴다</td></tr>
<tr><td nowrap>F-07</td><td>맞췄는지 확인</td><td>감지</td><td nowrap>R-01, R-02, R-03, R-14</td><td>눈–화면 거리 0.50~0.70 m, 기준선(시선이 위로 기울면 시선 선, 그 밖에는 눈 높이)에서 벗어난 거리 ±30 mm, 화면 면 기준 방향 수직 오차 ±10° 안에 들어와 1초 유지되는지 본다</td></tr>
<tr><td nowrap>F-08</td><td>거북목 알림</td><td>판단</td><td nowrap>R-06</td><td>어깨는 그대로인데 눈만 50 mm 넘게 앞으로 나온 채 10초면 화면은 두고 알림을 띄운다</td></tr>
<tr><td nowrap>F-09</td><td>아래 물건 간격 지키기</td><td>안전</td><td nowrap>R-08</td><td>모니터·모니터암과 책상·물건 사이가 40 mm 안이 되려 하면 그 위에서 멈추고 경고한다</td></tr>
<tr><td nowrap>F-10</td><td>뒷벽·사람 간격 지키기</td><td>안전</td><td nowrap>R-09, R-10</td><td>뒷벽 30 mm, 사람 50 mm 안으로 들어가려 하면 멈춘다</td></tr>
<tr><td nowrap>F-11</td><td>정지 버튼과 다시 켜기</td><td>안전</td><td nowrap>R-11, R-12</td><td>버튼을 누르면 0.12초 안에 멈추고, 버튼을 푼 뒤 새 손바닥 신호가 있어야 다시 움직인다</td></tr>
<tr><td nowrap>F-12</td><td>결과 기록</td><td>운영</td><td nowrap>R-07</td><td>시험마다 <code>logs/results.csv</code>에 한 줄 남긴다</td></tr>
<tr><td nowrap>F-13</td><td>자세 불안정 경고</td><td>판단</td><td nowrap>R-13</td><td>어깨까지 기준보다 앞으로 80 mm 넘게 나와 F-09·F-10 때문에 눈–화면 0.60 m까지 못 가면, 갈 수 있는 데까지 가 멈춘 뒤 "더 이상 뒤로 못 가요" 안내와 "자세가 불안정해요. 거북목·일자목이 될 수 있어요" 경고를 띄운다(F-08과 달리 어깨도 함께 나온 경우)</td></tr>
<tr><td nowrap>F-14</td><td>부하 읽고 균형 안내</td><td>판단</td><td nowrap>R-15, R-16</td><td>전원을 켜면 부하를 읽어 나사를 조일지 풀지 알리고, 2~7 kg 균형이 맞아야 대기로 간다</td></tr>
<tr><td nowrap>F-15</td><td>PC 팝업과 연결 감시</td><td>운영·안전</td><td nowrap>R-17, R-18</td><td>문구를 PC 팝업으로 띄우고, PC 신호가 끊기면 멈춘다</td></tr>
</table>

## 기능 흐름

F-01 → F-02 → F-03 → F-04 → F-05 → F-06 → F-07 → 대기(다시 F-01).

- F-03에서 10초 안에 손바닥 신호가 없으면 → 제안을 지우고 대기(F-01)
- F-08은 대기 중 늘 함께 돈다
- F-06이 F-09·F-10 때문에 0.60 m까지 못 가고 멈추면(어깨가 앞으로 80 mm 넘게 나온 자세) → F-13이 안내·경고를 띄우고 대기(F-01)
- F-09·F-10·F-11·F-12는 항상 함께 돈다. F-09~F-11이 멈추면 F-06이 멈춘다

```mermaid
flowchart LR
  F01["F-01 눈·어깨 읽기<br/>감지 · R-04·06"] --> F02["F-02 자세 변화 알아채기<br/>판단 · R-04"]
  F02 --> F03["F-03 맞출까요? 묻기<br/>판단 · R-04·05"]
  F03 --> F04["F-04 손바닥 신호<br/>감지 · R-03"]
  F04 --> F05["F-05 목표 위치 정하기<br/>판단 · R-01·02·14"]
  F05 --> F06["F-06 화면 옮기기<br/>행동 · R-01~03·14"]
  F06 --> F07["F-07 맞췄는지 확인<br/>감지 · R-01~03·14"]
  F07 -->|대기| F01
  F03 -.->|10초 무응답| F01
  F08["F-08 거북목 알림<br/>판단 · R-06 · 대기 중 늘"]
  F13["F-13 자세 불안정 경고<br/>판단 · R-13"]
  subgraph 항상
    F09["F-09 아래 물건 간격<br/>안전 · R-08"]
    F10["F-10 뒷벽·사람 간격<br/>안전 · R-09·10"]
    F11["F-11 정지 버튼·다시 켜기<br/>안전 · R-11·12"]
    F12["F-12 결과 기록<br/>운영 · R-07"]
  end
  F06 -.->|간격 때문에 0.60 m 못 감| F13
  F13 -.-> F01
  F09 -.->|멈춤| F06
  F10 -.->|멈춤| F06
  F11 -.->|멈춤| F06
```

칸 = 기능(종류 · 근거 요구사항) · 실선 = 순서 · 점선 = 실패하거나 멈출 때 · '항상' 묶음 = 늘 함께 도는 기능

## 요구사항 연결 확인

<table>
<tr><th width="440" align="left">요구사항</th><th width="440" align="left">기능</th></tr>
<tr><td nowrap>R-01 거리</td><td nowrap>F-05, F-06, F-07</td></tr>
<tr><td nowrap>R-02 기준선 오차(±30 mm)</td><td nowrap>F-05, F-06, F-07</td></tr>
<tr><td nowrap>R-03 5초</td><td nowrap>F-04, F-06, F-07</td></tr>
<tr><td nowrap>R-04 알아채고 묻기</td><td nowrap>F-01, F-02, F-03</td></tr>
<tr><td nowrap>R-05 무응답이면 그대로</td><td nowrap>F-03</td></tr>
<tr><td nowrap>R-06 거북목 알림</td><td nowrap>F-01, F-08</td></tr>
<tr><td nowrap>R-07 결과 기록</td><td nowrap>F-12</td></tr>
<tr><td nowrap>R-08 아래 물건 40 mm</td><td nowrap>F-09</td></tr>
<tr><td nowrap>R-09 뒷벽 30 mm</td><td nowrap>F-10</td></tr>
<tr><td nowrap>R-10 사람 50 mm</td><td nowrap>F-10</td></tr>
<tr><td nowrap>R-11 0.12초 정지</td><td nowrap>F-11</td></tr>
<tr><td nowrap>R-12 정지 뒤 다시 켜기</td><td nowrap>F-11</td></tr>
<tr><td nowrap>R-13 자세 불안정 경고</td><td nowrap>F-06, F-09, F-10, F-13</td></tr>
<tr><td nowrap>R-14 화면 면 기준 방향 수직(±10°)</td><td nowrap>F-05, F-06, F-07</td></tr>
<tr><td nowrap>R-15 2~7 kg</td><td nowrap>F-06, F-14</td></tr>
<tr><td nowrap>R-16 나사 균형 안내</td><td nowrap>F-14</td></tr>
<tr><td nowrap>R-17 PC 팝업</td><td nowrap>F-15</td></tr>
<tr><td nowrap>R-18 연결 끊기면 멈춤</td><td nowrap>F-15</td></tr>
</table>

빠진 요구사항 없음. 흐름은 8일차 동작 설계(상태 기계)의 입력이 된다.

## 바뀐 기록

- v0.2: F-05를 "화면 위쪽이 눈높이"에서 "화면 가운데가 눈높이"로 고쳤다(D03 R-02는 화면 가운데 기준, 위쪽이면 약 170 mm 어긋남). F-09 설명에 모니터암을 더했다(D03 R-08 문장과 맞춤). F-13(R-13)과 흐름·연결표 한 줄씩을 더했다.
- v0.3: D03 v1.3(시선 방향 기준 목표, R-14 추가)에 맞춰 F-05·F-06·F-07 설명과 요구사항 연결표를 갱신했다.
- v0.4: D03 v1.4(시선이 위로 기울 때만 시선 기준, 그 밖에는 수평 기준)에 맞춰 F-05·F-07 설명과 요구사항 연결표를 고쳤다. 지운 문장: "화면 가운데가 시선 선 위에 오고 화면 면이 시선에 수직인 목표"(기대기에만 해당).
- v0.5: F-01의 "모니터 위 웹캠"을 베이스 카메라로 고쳤다(D06-4 센서 결정: 모니터 몸체엔 센서를 달지 않는다). 5개 자세에서 눈 2점·어깨 2점이 팔·모니터에 가려지지 않음을 `scripts/check_basecam.py`로 확인했다. 지운 문장: "모니터 위 웹캠으로 사용자의 눈과 어깨 위치를 안다".
- v0.6: D03 v1.5에 맞춰 F-14·F-15와 연결 줄 4개를 더하고 F-11을 0.12초로 고쳤다. 기능 흐름 그림은 두 기능을 더하지 않았다(F-14는 전원 직후, F-15는 늘 함께 돈다).
