# 눈높이 자동 모니터암

자세가 바뀌어도 화면이 눈높이·거리를 스스로 맞추는 것을 MuJoCo로 입증한다.

새싹 로보틱스 SW 운영 팀프로젝트 저장소다.

- 산출물 목록: [docs/register.md](docs/register.md)
- D02 팀 차터: [docs/charter.md](docs/charter.md)
- D01 문제 정의서: [docs/problem.md](docs/problem.md)
- D03 요구사항 명세: [docs/requirements.md](docs/requirements.md)
- 판정 시험: [tests/test_judge.py](tests/test_judge.py) (`uv run pytest -q`)

## 폴더

<table>
<tr><th width="160" align="left">폴더</th><th width="720" align="left">들어갈 것</th></tr>
<tr><td><code>docs/</code></td><td>산출물 문서: charter.md, register.md …</td></tr>
<tr><td><code>scenes/</code></td><td>MuJoCo 장면 XML (4일차 장면 v0)</td></tr>
<tr><td><code>src/</code></td><td>로봇 프로그램 (04 스테이지부터)</td></tr>
<tr><td><code>tests/</code></td><td>테스트 (3일차 판정 테스트부터)</td></tr>
<tr><td><code>logs/</code></td><td>실행 기록, 에이전트 요청 기록</td></tr>
</table>

## 환경 맞추기

```bash
git clone https://github.com/0c9h1j5/eye-level-monitor-arm.git
cd eye-level-monitor-arm
uv sync
# 장면 열기 (맥은 python 대신 mjpython)
uv run mjpython -m mujoco.viewer --mjcf=scenes/<장면>.xml
```
