# D06 시스템 구조 · D08 안전 개념 — 눈높이 자동 모니터암

D06·D08 · 작성 최현준 · 검토 최현준 · 상태 작성 · v0.1

## 모듈과 고리

감지 → 판단 → 행동 → 진행 고리를 돈다. 안전 감시는 고리와 따로 매 제어 주기 돈다.

```mermaid
flowchart LR
  M["MuJoCo 장면<br/>mj_step"] -->|⑥ 장면 상태| S["센서·인식<br/>(시뮬: 장면 값을 읽음)"]
  S -->|① 사람 상태| F["상태 기계<br/>대기·제안·맞춤·안전 중단·정지"]
  S -->|② 장애물·정지 버튼| W["안전 감시<br/>간격 · 정지 버튼"]
  F -->|③ 목표| G["목표·모니터암 제어<br/>눈 위치 → 화면 목표 → 관절 명령"]
  G -->|④ data.ctrl| M
  M -->|⑥ 장면 상태| W
  W -->|⑤ 정지·안전 사건| G
  W -->|⑤ 정지·안전 사건| F
  F -->|⑦ 제안·알림·경고| D["화면 표시"]
  F -->|⑧ 시험 값| J["판정·로그"]
```

번호 = 아래 인터페이스 표의 줄.

- **인식은 시뮬레이션에서 장면 값을 읽는다.** 실제 얼굴·손 인식 코드는 범위 밖(D03 Won't)이다. 장면의 표시점(눈·어깨) 위치와 시험 대본이 주는 손바닥 신호·정지 버튼 값을 읽어 같은 형식으로 내보낸다. 웹캠은 장면을 눈으로 확인하는 데 쓴다.
- **주기**: MuJoCo 한 걸음은 2 ms(500 Hz)다. 센서·인식은 50걸음마다(10 Hz) 돈다. 안전 감시와 제어는 매 걸음 돌고, 순서는 안전 감시 → 정지 우선 적용 → 제어 → mj_step이다.

## 인터페이스 표

좌표는 D07 장면 좌표(바닥 z = 0, +y = 화면·벽 쪽), 단위는 m·rad·s다.

<table>
<tr><th width="50" align="left">번호</th><th width="190" align="left">보내는 쪽 → 받는 쪽</th><th width="120" align="left">데이터</th><th width="400" align="left">형식 · 단위</th><th width="120" align="left">언제</th></tr>
<tr><td>①</td><td>센서·인식 → 상태 기계</td><td>사람 상태</td><td>얼굴 보임 True/False, 눈 위치 x·y·z m, 어깨 위치 좌·우 x·y·z m, 손바닥 신호 True/False</td><td>10 Hz</td></tr>
<tr><td>②</td><td>센서·인식 → 안전 감시</td><td>장애물·정지 버튼</td><td>책상 물건 [(이름, x·y m, 윗면 z m)], 사람 몸 점 [x·y·z m], 정지 버튼 True/False</td><td>물건·사람 10 Hz, 버튼 매 걸음</td></tr>
<tr><td>③</td><td>상태 기계 → 목표·제어</td><td>목표</td><td>눈 위치 x·y·z m(맞춤 시작 때 값)</td><td>맞춤이 시작될 때</td></tr>
<tr><td>④</td><td>목표·제어 → MuJoCo</td><td>관절 명령</td><td>data.ctrl 6개, rad(위치 명령)</td><td>매 걸음(500 Hz)</td></tr>
<tr><td>⑤</td><td>안전 감시 → 목표·제어, 상태 기계</td><td>정지·안전 사건</td><td>정지 True/False(지금 자세 유지, 0으로 보내지 않음), 이유(R-08~R-12)</td><td>위험을 본 그 걸음</td></tr>
<tr><td>⑥</td><td>MuJoCo → 센서·인식, 안전 감시</td><td>장면 상태</td><td>관절각 rad, 모니터 모서리 4점·화면 가운데 x·y·z m, 접촉 쌍 목록</td><td>매 걸음</td></tr>
<tr><td>⑦</td><td>상태 기계 → 화면 표시</td><td>메시지</td><td>종류(제안·알림·경고), 띄운 시각 s, 지운 시각 s</td><td>띄우고 지울 때</td></tr>
<tr><td>⑧</td><td>상태 기계 → 판정·로그</td><td>시험 값</td><td><code>judge_episode</code> 입력: 눈–화면 거리 m, 높이 오차 mm, 맞춘 시간 s, 충돌 수 개, 안전 중단 True/False. 결과를 <code>logs/results.csv</code>에 한 줄(R-07)</td><td>시험 한 번이 끝날 때</td></tr>
</table>

## 상태 기계

<table>
<tr><th width="160" align="left">상태</th><th width="480" align="left">받는 신호</th><th width="240" align="left">다음 상태</th></tr>
<tr><td>대기</td><td>자세 변화(R-04)</td><td>제안</td></tr>
<tr><td>대기</td><td>고개만 내밂(R-06)</td><td>대기 + 알림</td></tr>
<tr><td>제안</td><td>손바닥 신호</td><td>맞춤</td></tr>
<tr><td>제안</td><td>10초 신호 없음(R-05)</td><td>대기</td></tr>
<tr><td>맞춤</td><td>도착</td><td>대기</td></tr>
<tr><td>맞춤</td><td>가는 길에 물건(R-08)</td><td>안전 중단 + 경고</td></tr>
<tr><td>안전 중단</td><td>물건 치움 + 손바닥 신호</td><td>맞춤</td></tr>
<tr><td>어느 상태든</td><td>정지 버튼, 안전 사건</td><td>정지</td></tr>
<tr><td>정지</td><td>버튼 풀림 → 그 뒤 새 손바닥 신호(R-12)</td><td>대기</td></tr>
</table>

## D08 안전 개념

<table>
<tr><th width="240" align="left">하면 안 되는 일</th><th width="260" align="left">감지</th><th width="300" align="left">막는 동작</th><th width="80" align="left">요구</th></tr>
<tr><td>모니터가 책상면·물건(키보드 포함)에 닿음</td><td>② 물건 윗면, ⑥ 모니터 모서리 높이, 가는 길 전체에서 간격 40 mm 검사</td><td>걸리면 그 위에서 멈추고 경고(안전 중단). 물건을 치우고 손바닥 신호를 주면 다시 검사한 뒤 움직임</td><td>R-08</td></tr>
<tr><td>뒷벽에 닿음</td><td>벽 위치(y = 0.40 m)와 ⑥ 모니터암·모니터 표면</td><td>30 mm 전에 멈추고 유지</td><td>R-09</td></tr>
<tr><td>사람(머리·몸·팔·손)에 닿음</td><td>② 사람 몸 점과 모니터암·모니터 표면 사이 거리</td><td>50 mm 전에 멈추고 유지</td><td>R-10</td></tr>
<tr><td>정지 버튼을 눌렀는데 계속 움직임</td><td>② 버튼(매 걸음)</td><td>0.1초 안에 멈추고 유지, 하던 움직임은 버림</td><td>R-11</td></tr>
<tr><td>정지 뒤 저절로 다시 움직임</td><td>버튼 풀림, 그 뒤 새 손바닥 신호</td><td>둘 다 있어야 대기로 돌아감. 다시 움직이기 전에 간격을 다시 검사</td><td>R-12</td></tr>
</table>

줄이기 전 판(설정·경로 결과·제스처·watchdog 등 14줄 인터페이스, 9줄 안전 개념)은 브랜치 `day4-scene-full`에 있다.
