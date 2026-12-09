"""D06-5 전이표대로 상태를 바꾼다. D06-6 모듈 표대로 만든 빈 틀(9일차). 내용은 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import mujoco
    import numpy as np

    from interfaces import Command


class Fsm:
    """D06-5 전이표대로 상태를 바꾼다."""

    def __init__(self) -> None:
        """— → S0 설치·등록 상태

        단위: —. 근거: D06-5 상태.
        """
        raise NotImplementedError

    def step(self, obs) -> Command:
        """관측 → 상태 이름, 행동, 메시지

        Args:
            obs: 이번 걸음의 관측(Observation).

        Returns:
            상태 이름, 행동, 메시지.

        단위: s. 근거: D06-5 전이표 TR-01~50, 우선순위.
        """
        raise NotImplementedError
