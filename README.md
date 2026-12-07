# 눈높이 자동 모니터암

자세가 바뀌어도 화면이 눈높이·거리를 스스로 맞추는 것을 MuJoCo로 입증한다.

새싹 로보틱스 SW 운영 팀프로젝트 저장소다.

- D02-1 산출물 목록: [docs/D02-1_register.md](docs/D02-1_register.md)
- D02 팀 차터: [docs/D02_charter.md](docs/D02_charter.md)
- D02-2 개발 환경 명세: [docs/D02-2_env.md](docs/D02-2_env.md)
- D01 문제 정의서: [docs/D01_problem.md](docs/D01_problem.md)
- D03 요구사항 명세: [docs/D03_requirements.md](docs/D03_requirements.md)
- D07 장면 구성표: [docs/D07_scene.md](docs/D07_scene.md)
- D06 시스템 구조 · D08 안전 개념: [docs/D06_architecture.md](docs/D06_architecture.md)
- D06-1 기능 분해서(5일차): [docs/D06-1_functions.md](docs/D06-1_functions.md)
- D06-2 개념 설계서(5일차): [docs/D06-2_concept.md](docs/D06-2_concept.md)
- D06-3 기구 설계서(6일차): [docs/D06-3_mechanism.md](docs/D06-3_mechanism.md)
- DH 파라미터·정기구학(D06-3): [docs/D06-3_mechanism.md](docs/D06-3_mechanism.md#dh-파라미터와-정기구학)
- D06-4 구동·센서·BOM 설계서(7일차, 확정): [docs/D06-4_drive_sensor_bom_plan.md](docs/D06-4_drive_sensor_bom_plan.md) · 한 장 요약 [docs/D06-4_summary.html](docs/D06-4_summary.html)
- 판정 시험: [tests/test_judge.py](tests/test_judge.py) (`uv run pytest -q`)
- 다음 단계(백로그): [D03 맨 아래](docs/D03_requirements.md#다음-단계백로그)

이번 범위는 첫 프로젝트 4주에 맞춘 MVP다. 줄이기 전 판은 태그 `full-scope-day3`, 브랜치 `day4-scene-full`에 있다.

## 폴더

<table>
<tr><th width="160" align="left">폴더</th><th width="720" align="left">들어갈 것</th></tr>
<tr><td><code>docs/</code></td><td>산출물 문서 D번호_이름.md(D01_problem.md, D02_charter.md …), 그림 <code>img/</code>, 데모 영상 <code>media/</code></td></tr>
<tr><td><code>scenes/</code></td><td>MuJoCo 장면 XML (4일차 장면 v0)</td></tr>
<tr><td><code>models/</code></td><td>모니터암 모델 v1·v2·v3 (6일차 기구 설계), v3는 구동·균형 스프링·센서 포함(7일차)</td></tr>
<tr><td><code>scripts/</code></td><td>확인 코드: check_scene.py(장면), check_reach.py(닿는지), check_basecam.py(베이스 카메라 시야·ToF), check_torque.py(구동 토크·70% 규칙), check_fk_dh.py(DH 정기구학 대조), check_webcam.py(옛 웹캠 시야, v3 장면에는 없음), plot_reach.py·render_scene.py(그림), demo_motion.py(데모), v2_candidates.py(v2 후보 비교)</td></tr>
<tr><td><code>src/</code></td><td>로봇 프로그램 (04 스테이지부터)</td></tr>
<tr><td><code>tests/</code></td><td>시험 (3일차 판정 시험부터, 7일차 test_torque.py·test_scene_sensors.py), test_fk_dh.py(DH 정기구학)</td></tr>
<tr><td><code>logs/</code></td><td>실행 기록, 에이전트 요청 기록</td></tr>
</table>

## 환경 맞추기

```bash
git clone https://github.com/0c9h1j5/eye-level-monitor-arm.git
cd eye-level-monitor-arm
uv sync
# 장면 열기 (맥은 python 대신 mjpython)
uv run mjpython -m mujoco.viewer --mjcf=scenes/desk.xml
```
