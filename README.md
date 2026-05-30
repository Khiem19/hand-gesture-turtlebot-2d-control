# Hand Gesture TurtleBot 2D Control

A small Python prototype that maps webcam hand gestures to 2D game-style movement and visualizes the result with Python's built-in `turtle` renderer.

The app supports two control modes:

- **Gesture mode:** uses OpenCV + MediaPipe to detect your hand and convert its position into movement.
- **Keyboard mode:** uses arrow keys or WASD, useful for testing the turtle bot without a webcam.

## Gesture Mapping

Hold an open palm in front of the camera:

| Hand position | Bot movement |
| --- | --- |
| Above center | Up |
| Below center | Down |
| Left of center | Left |
| Right of center | Right |
| Near center | Stop |
| Closed fist or no hand | Stop |

## Quick Start

Requires Python 3.10 or newer. On Windows, if `python` opens the Microsoft Store, install Python from python.org or try replacing `python` with `py -3`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m gesture_turtlebot
```

PowerShell may block `.venv\Scripts\Activate.ps1` on some Windows machines. Activation is optional; you can run the app directly with the venv Python:

```powershell
.\.venv\Scripts\python.exe -m gesture_turtlebot
.\.venv\Scripts\python.exe -m gesture_turtlebot --keyboard
```

Or use the included launchers:

```powershell
.\run_gesture.bat
.\run_keyboard.bat
```

If `python`, `py`, and `pip` are not available, install Python 3.10+ first, then rerun the quick start commands.

If you only want to test the 2D movement display:

```powershell
python -m gesture_turtlebot --keyboard
```

## Controls

Keyboard mode:

- Arrow keys or WASD: move
- Space: stop
- Escape or Q: quit

Gesture mode also opens a camera preview window. Press `q` in the preview or Escape/Q in the turtle window to quit.

## Project Layout

```text
src/gesture_turtlebot/
  __main__.py          CLI entry point
  commands.py          Shared direction and gesture result models
  game.py              2D movement state and world bounds
  gesture_detector.py  OpenCV + MediaPipe gesture detection
  turtle_app.py        Turtle renderer and app loop
tests/
  test_game.py         Movement model tests
```
