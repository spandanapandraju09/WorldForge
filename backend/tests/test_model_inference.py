"""Lightweight adapter tests. No actual checkpoint or GPU is needed."""
from concurrent.futures import ThreadPoolExecutor
import unittest

import numpy as np

from app.model_inference import ModelSimulation, UnsupportedAction


class FakePredictor:
    width = 4
    height = 2

    def __init__(self):
        self.calls = []
        self.failure = False

    def predict(self, current, action_id):
        self.calls.append(action_id)
        if self.failure:
            raise RuntimeError("test inference failure")
        return np.minimum(current + np.float32((action_id + 1) / 100), 1)


class ModelSimulationTests(unittest.TestCase):
    def setUp(self):
        self.predictor = FakePredictor()
        self.seed = np.zeros((2, 4, 3), dtype=np.float32)
        self.simulation = ModelSimulation(self.predictor, self.seed)

    def test_actions_and_feedback(self):
        for action in ("LEFT", "RIGHT", "UP"):
            self.simulation.step(action)
        self.assertEqual(self.predictor.calls, [0, 1, 2])
        self.assertEqual(self.simulation.state()["steps"], 3)
        self.assertTrue(np.all(self.simulation.render() == 15))

    def test_reset(self):
        self.simulation.step("UP")
        self.assertEqual(self.simulation.reset()["steps"], 0)
        self.assertTrue(np.all(self.simulation.render() == 0))

    def test_unsupported_backward(self):
        with self.assertRaises(UnsupportedAction):
            self.simulation.step("DOWN")
        self.assertEqual(self.simulation.state()["steps"], 0)
        self.assertEqual(self.predictor.calls, [])

    def test_failure_preserves_state(self):
        self.simulation.step("LEFT")
        frame = self.simulation.render()
        self.predictor.failure = True
        with self.assertRaises(RuntimeError):
            self.simulation.step("UP")
        self.assertEqual(self.simulation.state()["steps"], 1)
        np.testing.assert_array_equal(frame, self.simulation.render())

    def test_invalid_prediction(self):
        self.predictor.predict = lambda frame, action: np.full_like(frame, np.nan)
        with self.assertRaises(ValueError):
            self.simulation.step("UP")
        self.assertEqual(self.simulation.state()["steps"], 0)

    def test_concurrent_actions(self):
        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(self.simulation.step, ["LEFT"] * 12))
        self.assertEqual(self.simulation.state()["steps"], 12)
        self.assertTrue(np.all(self.simulation.render() == 31))

    def test_render_has_no_side_effects(self):
        frame = self.simulation.render()
        frame[:] = 255
        self.assertTrue(np.all(self.simulation.render() == 0))
        self.assertEqual(self.simulation.state()["steps"], 0)


if __name__ == "__main__":
    unittest.main()
