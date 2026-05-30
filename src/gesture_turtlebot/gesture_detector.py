from __future__ import annotations

from dataclasses import dataclass

from .commands import ControlCommand, Direction, GestureResult, STOP_COMMAND


@dataclass(frozen=True)
class CameraConfig:
    camera_index: int = 0
    dead_zone: float = 0.18
    min_detection_confidence: float = 0.65
    min_tracking_confidence: float = 0.55


class GestureDetector:
    """OpenCV + MediaPipe detector that converts an open palm position to motion."""

    def __init__(self, config: CameraConfig | None = None) -> None:
        self.config = config or CameraConfig()
        try:
            import cv2  # type: ignore
            import mediapipe as mp  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Gesture mode requires opencv-python and mediapipe. "
                "Install them with: pip install -r requirements.txt"
            ) from exc

        self.cv2 = cv2
        self.mp = mp
        self.capture = cv2.VideoCapture(self.config.camera_index)
        if not self.capture.isOpened():
            raise RuntimeError(f"Could not open camera index {self.config.camera_index}.")

        self.hands = mp.solutions.hands.Hands(
            max_num_hands=1,
            min_detection_confidence=self.config.min_detection_confidence,
            min_tracking_confidence=self.config.min_tracking_confidence,
        )
        self.drawer = mp.solutions.drawing_utils
        self.hand_connections = mp.solutions.hands.HAND_CONNECTIONS

    def close(self) -> None:
        self.capture.release()
        self.hands.close()
        self.cv2.destroyAllWindows()

    def read(self) -> tuple[GestureResult, object | None]:
        ok, frame = self.capture.read()
        if not ok:
            return GestureResult(STOP_COMMAND, "camera read failed"), None

        frame = self.cv2.flip(frame, 1)
        rgb = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        if not results.multi_hand_landmarks:
            return GestureResult(STOP_COMMAND, "no hand"), frame

        hand_landmarks = results.multi_hand_landmarks[0]
        self.drawer.draw_landmarks(frame, hand_landmarks, self.hand_connections)
        result = self._classify(hand_landmarks.landmark)
        self._draw_overlay(frame, result)
        return result, frame

    def show_preview(self, frame: object | None) -> bool:
        if frame is None:
            return True
        self.cv2.imshow("Gesture Control Preview", frame)
        key = self.cv2.waitKey(1) & 0xFF
        return key != ord("q")

    def _classify(self, landmarks: list[object]) -> GestureResult:
        fingers_up = self._count_fingers_up(landmarks)
        if fingers_up == 0:
            return GestureResult(STOP_COMMAND, "fist stop", confidence=0.9)

        if fingers_up < 4:
            return GestureResult(STOP_COMMAND, "open palm to move", confidence=0.55)

        center_x, center_y = self._palm_center(landmarks)
        dx = center_x - 0.5
        dy = 0.5 - center_y
        threshold = self.config.dead_zone

        if abs(dx) < threshold and abs(dy) < threshold:
            direction = Direction.STOP
            label = "center stop"
        elif abs(dx) > abs(dy):
            direction = Direction.RIGHT if dx > 0 else Direction.LEFT
            label = direction.value
        else:
            direction = Direction.UP if dy > 0 else Direction.DOWN
            label = direction.value

        return GestureResult(
            command=ControlCommand(direction),
            label=label,
            confidence=min(1.0, max(abs(dx), abs(dy)) + 0.5),
            hand_center=(center_x, center_y),
        )

    def _count_fingers_up(self, landmarks: list[object]) -> int:
        # MediaPipe coordinates are normalized, with y increasing downward.
        finger_pairs = ((8, 6), (12, 10), (16, 14), (20, 18))
        return sum(1 for tip, pip in finger_pairs if landmarks[tip].y < landmarks[pip].y - 0.025)

    def _palm_center(self, landmarks: list[object]) -> tuple[float, float]:
        palm_ids = (0, 5, 9, 13, 17)
        x = sum(landmarks[i].x for i in palm_ids) / len(palm_ids)
        y = sum(landmarks[i].y for i in palm_ids) / len(palm_ids)
        return x, y

    def _draw_overlay(self, frame: object, result: GestureResult) -> None:
        text = f"{result.label.upper()}  confidence={result.confidence:.2f}"
        self.cv2.putText(
            frame,
            text,
            (16, 36),
            self.cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (20, 240, 120),
            2,
            self.cv2.LINE_AA,
        )

