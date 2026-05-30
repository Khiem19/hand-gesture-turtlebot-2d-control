import unittest

from gesture_turtlebot.commands import ControlCommand, Direction
from gesture_turtlebot.game import GameModel, WorldBounds


class GameModelTest(unittest.TestCase):
    def test_moves_up_within_bounds(self):
        game = GameModel(speed=100, bounds=WorldBounds(top=50))

        state = game.update(ControlCommand(Direction.UP), dt=0.25)

        self.assertEqual(state.y, 25)
        self.assertEqual(state.heading, 90)

    def test_clamps_to_bounds(self):
        game = GameModel(speed=100, bounds=WorldBounds(right=10))

        state = game.update(ControlCommand(Direction.RIGHT), dt=1.0)

        self.assertEqual(state.x, 10)
        self.assertEqual(state.heading, 0)


if __name__ == "__main__":
    unittest.main()
