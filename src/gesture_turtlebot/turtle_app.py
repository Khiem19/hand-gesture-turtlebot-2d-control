from __future__ import annotations

import time
import turtle
from dataclasses import dataclass

from .commands import ControlCommand, Direction, GestureResult, STOP_COMMAND
from .game import GameModel
from .gesture_detector import CameraConfig, GestureDetector


@dataclass(frozen=True)
class AppConfig:
    keyboard_only: bool = False
    camera_index: int = 0
    preview: bool = True
    tick_ms: int = 33


class TurtleBotApp:
    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or AppConfig()
        self.model = GameModel()
        self.last_tick = time.perf_counter()
        self.running = True
        self.keys: set[str] = set()
        self.latest_result = GestureResult(STOP_COMMAND, "ready")
        self.detector: GestureDetector | None = None

        self.screen = turtle.Screen()
        self.screen.title("Hand Gesture TurtleBot 2D Control")
        self.screen.setup(width=760, height=620)
        self.screen.bgcolor("#111318")
        self.screen.tracer(0)

        self.bot = turtle.Turtle(shape="turtle")
        self.bot.color("#45d483")
        self.bot.penup()
        self.bot.shapesize(1.6, 1.6)

        self.pen = turtle.Turtle(visible=False)
        self.pen.penup()
        self.pen.color("#c8d1dc")

        self._draw_world()
        self._bind_keys()

        if not self.config.keyboard_only:
            try:
                self.detector = GestureDetector(CameraConfig(camera_index=self.config.camera_index))
            except RuntimeError as exc:
                self.latest_result = GestureResult(STOP_COMMAND, str(exc))
                self.config = AppConfig(
                    keyboard_only=True,
                    camera_index=self.config.camera_index,
                    preview=False,
                    tick_ms=self.config.tick_ms,
                )

    def run(self) -> None:
        self.screen.ontimer(self._tick, self.config.tick_ms)
        turtle.mainloop()

    def stop(self) -> None:
        self.running = False
        if self.detector is not None:
            self.detector.close()
        try:
            self.screen.bye()
        except turtle.Terminator:
            pass

    def _bind_keys(self) -> None:
        self.screen.listen()
        for key in ("Up", "Down", "Left", "Right", "w", "a", "s", "d"):
            self.screen.onkeypress(lambda k=key: self.keys.add(k), key)
            self.screen.onkeyrelease(lambda k=key: self.keys.discard(k), key)
        self.screen.onkeypress(lambda: self.keys.add("space"), "space")
        self.screen.onkeyrelease(lambda: self.keys.discard("space"), "space")
        self.screen.onkeypress(self.stop, "Escape")
        self.screen.onkeypress(self.stop, "q")

    def _tick(self) -> None:
        if not self.running:
            return

        now = time.perf_counter()
        dt = now - self.last_tick
        self.last_tick = now

        command = self._read_command()
        if not self.running:
            return

        state = self.model.update(command, dt)
        self.bot.setheading(state.heading)
        self.bot.goto(state.x, state.y)
        self._draw_hud()
        self.screen.update()
        self.screen.ontimer(self._tick, self.config.tick_ms)

    def _read_command(self) -> ControlCommand:
        keyboard_command = self._keyboard_command()
        if keyboard_command.direction != Direction.STOP or self.config.keyboard_only:
            self.latest_result = GestureResult(keyboard_command, f"keyboard {keyboard_command.direction.value}")
            return keyboard_command

        if self.detector is None:
            return STOP_COMMAND

        result, frame = self.detector.read()
        self.latest_result = result
        if self.config.preview and not self.detector.show_preview(frame):
            self.stop()
        return result.command

    def _keyboard_command(self) -> ControlCommand:
        if "space" in self.keys:
            return STOP_COMMAND
        if "Up" in self.keys or "w" in self.keys:
            return ControlCommand(Direction.UP)
        if "Down" in self.keys or "s" in self.keys:
            return ControlCommand(Direction.DOWN)
        if "Left" in self.keys or "a" in self.keys:
            return ControlCommand(Direction.LEFT)
        if "Right" in self.keys or "d" in self.keys:
            return ControlCommand(Direction.RIGHT)
        return STOP_COMMAND

    def _draw_world(self) -> None:
        bounds = self.model.bounds
        self.pen.clear()
        self.pen.goto(bounds.left, bounds.bottom)
        self.pen.pendown()
        self.pen.pencolor("#3b424f")
        for x, y in (
            (bounds.right, bounds.bottom),
            (bounds.right, bounds.top),
            (bounds.left, bounds.top),
            (bounds.left, bounds.bottom),
        ):
            self.pen.goto(x, y)
        self.pen.penup()

        self.pen.pencolor("#252b35")
        self.pen.goto(bounds.left, 0)
        self.pen.pendown()
        self.pen.goto(bounds.right, 0)
        self.pen.penup()
        self.pen.goto(0, bounds.bottom)
        self.pen.pendown()
        self.pen.goto(0, bounds.top)
        self.pen.penup()

    def _draw_hud(self) -> None:
        self.pen.goto(-360, 265)
        self.pen.pencolor("#111318")
        self.pen.fillcolor("#111318")
        self.pen.begin_fill()
        for x, y in ((360, 265), (360, 305), (-360, 305), (-360, 265)):
            self.pen.goto(x, y)
        self.pen.end_fill()

        state = self.model.state
        mode = "keyboard" if self.config.keyboard_only else "gesture + keyboard override"
        hud = (
            f"mode: {mode} | command: {self.latest_result.label} | "
            f"position: ({state.x:.0f}, {state.y:.0f})"
        )
        self.pen.goto(-350, 282)
        self.pen.pencolor("#dfe7f1")
        self.pen.write(hud, font=("Consolas", 12, "normal"))
