"""자세 변화·고개 내밂·자리 비움을 시간으로 판단한다. D06-6 모듈 표대로 만든 빈 틀(9일차). 내용은 10일차에 채운다."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import mujoco
    import numpy as np

    from interfaces import PostureEvents


class PostureMonitor:
    """자세 변화·고개 내밂·자리 비움을 시간으로 판단한다."""

    def __init__(self, reference) -> None:
        """기준 어깨·눈 → 객체

        Args:
            reference: 기준 자세의 사람 상태(PersonState, m).

        단위: m. 근거: D03 ②③.
        """
        raise NotImplementedError

    def update(self, person, t) -> PostureEvents:
        """사람 상태, 시각 → 자세 변화·고개 내밂·자리 비움

        Args:
            person: 지금 사람 상태(PersonState, m).
            t: 시각 또는 경과 시간(s).

        Returns:
            자세 변화·고개 내밂·자리 비움.

        단위: m, s. 근거: R-04, R-06, D06-5.
        """
        raise NotImplementedError

    def set_reference(self, person) -> None:
        """도착한 때의 사람 상태 → 기준 자세 교체, 억제 해제

        Args:
            person: 지금 사람 상태(PersonState, m).

        단위: m. 근거: D06-5 TR-14.
        """
        raise NotImplementedError

    def suppress(self, person) -> None:
        """무응답·시간 초과 때의 어깨 → 30 mm 안에서는 다시 묻지 않음

        Args:
            person: 지금 사람 상태(PersonState, m).

        단위: m. 근거: D06-5(같은 자세).
        """
        raise NotImplementedError
