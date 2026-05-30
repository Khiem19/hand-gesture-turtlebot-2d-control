from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Direction(str, Enum):
    STOP = "stop"
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True)
class ControlCommand:
    direction: Direction = Direction.STOP
    speed_multiplier: float = 1.0


@dataclass(frozen=True)
class GestureResult:
    command: ControlCommand
    label: str
    confidence: float = 0.0
    hand_center: tuple[float, float] | None = None


STOP_COMMAND = ControlCommand(Direction.STOP)

