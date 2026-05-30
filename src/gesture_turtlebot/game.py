from __future__ import annotations

from dataclasses import dataclass

from .commands import ControlCommand, Direction


@dataclass
class BotState:
    x: float = 0.0
    y: float = 0.0
    heading: float = 90.0


@dataclass(frozen=True)
class WorldBounds:
    left: float = -300.0
    right: float = 300.0
    bottom: float = -220.0
    top: float = 220.0

    def clamp_x(self, value: float) -> float:
        return min(self.right, max(self.left, value))

    def clamp_y(self, value: float) -> float:
        return min(self.top, max(self.bottom, value))


class GameModel:
    def __init__(self, speed: float = 160.0, bounds: WorldBounds | None = None) -> None:
        self.state = BotState()
        self.speed = speed
        self.bounds = bounds or WorldBounds()

    def reset(self) -> None:
        self.state = BotState()

    def update(self, command: ControlCommand, dt: float) -> BotState:
        step = self.speed * max(dt, 0.0) * max(command.speed_multiplier, 0.0)
        dx = 0.0
        dy = 0.0

        if command.direction == Direction.UP:
            dy = step
            self.state.heading = 90.0
        elif command.direction == Direction.DOWN:
            dy = -step
            self.state.heading = 270.0
        elif command.direction == Direction.LEFT:
            dx = -step
            self.state.heading = 180.0
        elif command.direction == Direction.RIGHT:
            dx = step
            self.state.heading = 0.0

        self.state.x = self.bounds.clamp_x(self.state.x + dx)
        self.state.y = self.bounds.clamp_y(self.state.y + dy)
        return self.state

