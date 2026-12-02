# 눈높이 자동 모니터암

자세가 바뀌어도 화면이 눈높이·거리를 스스로 맞추는 것을 MuJoCo로 입증한다.

새싹 로보틱스 SW 운영 팀프로젝트 저장소다. 산출물 목록은 [docs/register.md](docs/register.md), 팀 차터는 [docs/charter.md](docs/charter.md)에 있다.

## 폴더

| 폴더 | 들어갈 것 |
|---|---|
| `docs/` | 산출물 문서: charter.md, register.md … |
| `scenes/` | MuJoCo 장면 XML (4일차 장면 v0) |
| `src/` | 로봇 프로그램 (04 스테이지부터) |
| `tests/` | 테스트 (3일차 판정 테스트부터) |
| `logs/` | 실행 기록, 에이전트 요청 기록 |

## 환경 맞추기

```bash
git clone https://github.com/0c9h1j5/eye-level-monitor-arm.git
cd eye-level-monitor-arm
uv sync
# 장면 열기 (맥은 python 대신 mjpython)
uv run mjpython -m mujoco.viewer --mjcf=scenes/<장면>.xml
```
