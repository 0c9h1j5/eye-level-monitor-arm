"""설치·무게 등록(S0). D06-6 모듈 표대로 만든 빈 틀(9일차). 내용은 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import mujoco
    import numpy as np


def register_payload(model, mass_kg) -> None:
    """모니터 무게(시뮬 입력값) → J2·J3 springref 적용

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        mass_kg: 모니터 무게(kg).

    단위: kg → rad. 근거: D06-4, D06-5 TR-01.
    """
    raise NotImplementedError


def torque_within_limit(model, data, q) -> bool:
    """관절각 → 정적 토크가 6축 모두 한도 안인가

    Args:
        model: MuJoCo 모델(mujoco.MjModel).
        data: MuJoCo 상태(mujoco.MjData).
        q: 관절각 6개(rad).

    Returns:
        정적 토크가 6축 모두 한도 안인가.

    단위: rad, N·m. 근거: D08 H-01.
    """
    raise NotImplementedError
