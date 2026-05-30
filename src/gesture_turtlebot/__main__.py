from __future__ import annotations

import argparse

from .turtle_app import AppConfig, TurtleBotApp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gesture-controlled 2D turtle bot demo.")
    parser.add_argument("--keyboard", action="store_true", help="Run without webcam gesture control.")
    parser.add_argument("--camera", type=int, default=0, help="Camera index to use in gesture mode.")
    parser.add_argument("--no-preview", action="store_true", help="Hide the OpenCV camera preview window.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    app = TurtleBotApp(
        AppConfig(
            keyboard_only=args.keyboard,
            camera_index=args.camera,
            preview=not args.no_preview,
        )
    )
    app.run()


if __name__ == "__main__":
    main()

