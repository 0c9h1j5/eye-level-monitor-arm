"""길을 계획하고 매 걸음 관절 명령을 만든다. D06-6 모듈 표대로 만든 빈 틀(9일차). time_profile만 구현했고 나머지는 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    import mujoco

    from interfaces import MovePlan


T_MOVE = 4.0                    # s. R-03 이동
DT = 0.002                      # s. 제어 주기
WALL_LIMIT = 0.030              # m. R-09
HORIZON = 0.60                  # s. 일찍 감지(D06-5, safety.gap_violation과 같은 값)
WALL_RESERVE = 0.0001           # m. 계획 예측 간격을 R-09보다 이만큼 위에 둔다
PATH_SPEED = 0.5                # 1/s. 토크 설계의 관절 속도 2·최대 이동량/4 s를 어느 관절도 넘지 않는다
PATH_ACCELS = (0.5 / 0.6, 1.6)  # 1/s². 먼저 정지 설계와 같은 감속, 4.0 s에 안 들면 1.6(recline → lean). 계획 토크는 tests/test_motion_time.py가 확인


def _predicted_gap(s_grid, wall_gap, t, s) -> float:
    gap = np.interp(s, s_grid, wall_gap)
    return float((gap - np.maximum(0, -np.gradient(gap, t)) * HORIZON).min())


def time_profile(s_grid, wall_gap) -> tuple:
    """길의 진행률 격자와 그 위의 뒷벽 간격 → (시각, 진행률) 표본

    4.0 s minimum jerk가 일찍 감지 규칙에 걸리지 않으면 그대로 쓴다. 걸리면 같은 길에서 벽에 다가갈 때
    속도를 낮춘다: 속도 ≤ (간격 − 30.1 mm) / (0.60 s × 진행률당 간격 감소), 속도 ≤ 0.5 /s, 가속 ≤ 0.83 /s²(4.0 s에 안 들면 1.6 /s²).
    가속은 계단으로 바뀐다(jerk 제한 없음: 위치를 평균해 매끈하게 하면 recline → lean이 R-09에 걸린다).

    Args:
        s_grid: 진행률 0~1의 등간격 격자.
        wall_gap: 격자마다 팔·모니터와 뒷벽의 최단 거리(m).

    Returns:
        (t, s): 시각(s)과 진행률 배열. t[-1] ≤ 4.0.

    Raises:
        ValueError: 4.0 s 안에 R-09 일찍 감지 규칙을 지키는 계획이 없다.

    단위: m, s. 근거: R-03, R-09, D06-5.
    """
    t = np.linspace(0, T_MOVE, round(T_MOVE / DT) + 1)
    u = t / T_MOVE
    s = 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5
    if _predicted_gap(s_grid, wall_gap, t, s) >= WALL_LIMIT:
        return t, s

    h = s_grid[1] - s_grid[0]
    slope = np.diff(wall_gap) / h
    # 양옆 기울기 중 빨리 다가가는 쪽: 가장 가까운 부분이 바뀌어 간격이 꺾이는 점에서 속도를 크게 잡지 않는다
    closing = np.maximum(-np.minimum(np.append(slope, slope[-1]), np.insert(slope, 0, slope[0])), 1e-12)
    limit = np.clip((wall_gap - WALL_LIMIT - WALL_RESERVE) / (HORIZON * closing), 0, PATH_SPEED)
    limit[0] = limit[-1] = 0
    for accel in PATH_ACCELS:
        v = limit.copy()
        for i in range(1, len(v)):
            v[i] = min(v[i], np.sqrt(v[i - 1] ** 2 + 2 * accel * h))
        for i in range(len(v) - 2, -1, -1):
            v[i] = min(v[i], np.sqrt(v[i + 1] ** 2 + 2 * accel * h))
        pair = v[1:] + v[:-1]
        if np.any(pair <= 0):
            raise ValueError("길 중간에 뒷벽 여유가 없다(R-09)")
        knots = np.concatenate([[0.0], np.cumsum(2 * h / pair)])
        t = np.arange(int(np.ceil(knots[-1] / DT)) + 1) * DT
        if t[-1] > T_MOVE:
            continue
        i = np.clip(np.searchsorted(knots, t, side="right") - 1, 0, len(pair) - 1)
        tau = np.minimum(t, knots[-1]) - knots[i]
        s = s_grid[i] + v[i] * tau + (v[i + 1] - v[i]) / (2 * (knots[i + 1] - knots[i])) * tau ** 2   # 구간마다 등가속
        if _predicted_gap(s_grid, wall_gap, t, s) >= WALL_LIMIT:
            return t, s
    raise ValueError(f"{T_MOVE} s 안에 뒷벽 일찍 감지 규칙(R-09)을 지키는 계획이 없다")


def plan_move(model, data, q_from, eye, gaze) -> MovePlan:
    """현재 관절각, 눈, 시선 → 목표 관절각과 결과(ok·해 없음·토크 초과·길 막힘·거리 줄임)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q_from: 출발 관절각 6개(rad).
        eye: 눈 위치 x·y·z (m).
        gaze: 시선 방향 단위벡터.

    Returns:
        목표 관절각과 결과(ok·해 없음·토크 초과·길 막힘·거리 줄임).

    단위: m, rad. 근거: D06-5 TR-15·16·19, R-08~R-10, R-13.
    """
    raise NotImplementedError


def joint_command(model, data, q_from, q_goal, t) -> np.ndarray:
    """이동 시작·목표, 경과 시간 → data.ctrl(time_profile의 시간 계획 + 중력 보상 + 남은 오차 적분)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q_from: 출발 관절각 6개(rad).
        q_goal: 목표 관절각 6개(rad).
        t: 시각 또는 경과 시간(s).

    Returns:
        data.ctrl(time_profile의 시간 계획 + 중력 보상 + 남은 오차 적분).

    단위: rad, s. 근거: R-03, D08-D09 기획안 5절.
    """
    raise NotImplementedError


def alignment_error(model, data, eye, gaze) -> tuple:
    """장면 상태 → (눈–화면 거리 m, 기준선 오차 mm, 화면 면 오차 deg)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        eye: 눈 위치 x·y·z (m).
        gaze: 시선 방향 단위벡터.

    Returns:
        (눈–화면 거리 m, 기준선 오차 mm, 화면 면 오차 deg).

    단위: m, mm, deg. 근거: R-01, R-02, R-14.
    """
    raise NotImplementedError
