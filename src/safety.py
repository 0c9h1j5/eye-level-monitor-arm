"""간격·고장 감시. 매 걸음 돈다. D06-6 모듈 표대로 만든 빈 틀(9일차). 내용은 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import mujoco
    import numpy as np

    from interfaces import Clearances


def clearances(model, data) -> Clearances:
    """장면 상태 → 물건·책상, 뒷벽, 사람 최단 거리

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).

    Returns:
        물건·책상, 뒷벽, 사람 최단 거리.

    단위: m. 근거: R-08~R-10, D08.
    """
    raise NotImplementedError


def path_clearances(model, data, q_from, q_to) -> Clearances:
    """길의 시작·끝 관절각 → 길 전체 최소 간격

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q_from: 출발 관절각 6개(rad).
        q_to: 도착 관절각 6개(rad).

    Returns:
        길 전체 최소 간격.

    단위: rad → m. 근거: D06-5 경로 표.
    """
    raise NotImplementedError


def gap_violation(clearance) -> bool:
    """간격 → 뒷벽 30 mm 미만 또는 사람 50 mm 미만

    Args:
        clearance: 최단 거리 묶음(Clearances, m).

    Returns:
        뒷벽 30 mm 미만 또는 사람 50 mm 미만.

    단위: m. 근거: R-09, R-10.
    """
    raise NotImplementedError


def encoder_fault(q_command, q_encoder, limit_rad) -> bool:
    """명령 관절각, 엔코더 값, 임계(확인 필요) → 고장

    Args:
        q_command: 명령한 관절각 6개(rad, 중력 보상분 제외).
        q_encoder: 엔코더 관절각 6개(rad).
        limit_rad: 고장으로 볼 오차 임계(rad, 값 확인 필요).

    Returns:
        고장.

    단위: rad. 근거: D08 H-05.
    """
    raise NotImplementedError


def link_alive(last_heartbeat_s, t, timeout_s) -> bool:
    """PC 신호를 마지막으로 받은 시각 → 연결 정상인가

    Args:
        last_heartbeat_s: PC 신호를 마지막으로 받은 시각(s).
        t: 시각 또는 경과 시간(s).
        timeout_s: 끊김으로 볼 시간(s, 값 확인 필요).

    Returns:
        연결 정상인가.

    단위: s. 근거: R-18, D06-5 S6.
    """
    raise NotImplementedError


def hold_command(model, data) -> np.ndarray:
    """지금 자세 → 그 자세를 유지하는 data.ctrl(0으로 보내지 않음)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).

    Returns:
        그 자세를 유지하는 data.ctrl(0으로 보내지 않음).

    단위: rad. 근거: R-11.
    """
    raise NotImplementedError
