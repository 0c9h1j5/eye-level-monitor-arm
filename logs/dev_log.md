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
