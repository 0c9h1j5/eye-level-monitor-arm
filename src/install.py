"""전원을 켠 뒤 부하를 읽어 균형을 안내한다(S0). 무게는 입력받지 않는다. D06-6 모듈 표대로 만든 빈 틀(9일차). 내용은 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import mujoco
    import numpy as np


def estimate_mass(model, data, torque_estimate) -> float:
    """토크 추정 6개, 지금 자세 → 모니터 무게 추정(손목 J5)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        torque_estimate: 토크 추정 6개(N·m, 출력축 엔코더 오차로 읽음).

    Returns:
        모니터 무게 추정(손목 J5).

    단위: N·m → kg. 근거: D06-5 S0, R-15·R-16.
    """
    raise NotImplementedError


def balance_advice(model, data, torque_estimate, mass_kg, tolerance, left_stop) -> dict:
    """토크 추정, 추정 무게, 위 끝 멈춤에서 내려왔는가 → J2·J3마다 ok·tighten·loosen, 무게 범위 밖이면 out_of_range

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        torque_estimate: 토크 추정 6개(N·m, 출력축 엔코더 오차로 읽음).
        mass_kg: 손목 토크로 추정한 모니터 무게(kg).
        tolerance: 균형으로 볼 허용 오차(N·m, 값 확인 필요).
        left_stop: 구동 한도 안에서 위 끝 멈춤에서 내려왔는가. False면 loosen(출고 최대 조임 제안).

    Returns:
        J2·J3마다 ok·tighten·loosen, 무게 범위 밖이면 out_of_range.

    단위: N·m. 근거: D06-5 TR-01~04, R-16.
    """
    raise NotImplementedError


def torque_within_limit(model, data, q, mass_kg) -> bool:
    """관절각, 추정 무게 → 정적 토크가 6축 모두 한도 안인가

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q: 관절각 6개(rad).
        mass_kg: 손목 토크로 추정한 모니터 무게(kg).

    Returns:
        정적 토크가 6축 모두 한도 안인가.

    단위: rad, kg, N·m. 근거: D08 H-01.
    """
    raise NotImplementedError


def brake_holds(model, data, q_encoder_before, q_encoder_after, limit_rad) -> bool:
    """브레이크를 건 채 모터 전류를 줄이기 전후 엔코더 → 버티는가 (브레이크 제안, 주인 확정 전)

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q_encoder_before: 전류를 줄이기 전 엔코더 관절각 J2~J5(rad).
        q_encoder_after: 0.5 s 뒤 엔코더 관절각 J2~J5(rad).
        limit_rad: 버틴다고 볼 움직임 상한(rad, 0.05° ≈ 0.00087 rad, 값 확인 필요).

    Returns:
        버티는가. False면 S0에서 알림.

    단위: rad. 근거: R-19, D08 H-16.
    """
    raise NotImplementedError

