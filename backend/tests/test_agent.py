"""Run from backend with python -m unittest discover -s tests -v."""
import asyncio
import unittest

from app import agent


class AgentTests(unittest.TestCase):
    def setUp(self):
        agent.reset()

    def test_move_reset(self):
        self.assertEqual(agent.step(agent.Step(action="RIGHT"))["x"], 290)
        self.assertEqual(agent.step(agent.Step(action="UP"))["y"], 190)
        self.assertEqual(agent.state()["steps"], 2)
        self.assertEqual(agent.reset()["steps"], 0)
        self.assertEqual((agent.state()["x"], agent.state()["y"]), (280, 200))

    def test_bounds(self):
        for action, key, expected in [("LEFT", "x", 0), ("UP", "y", 0),
                                      ("RIGHT", "x", 560), ("DOWN", "y", 400)]:
            for _ in range(70):
                agent.step(agent.Step(action=action))
            self.assertEqual(agent.state()[key], expected)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            agent.Step(action="JUMP")
        self.assertEqual(agent.state()["steps"], 0)

    def test_observation(self):
        self.assertTrue(agent.observation().body.startswith(b"\x89PNG"))
        self.assertEqual(agent.state()["steps"], 0)

    def test_track_shares_state(self):
        from app.video_track import SimulationVideoTrack
        track = SimulationVideoTrack()
        try:
            track.apply_action("LEFT")
            self.assertEqual(agent.state()["x"], 270)
            agent.step(agent.Step(action="UP"))
            frame = asyncio.run(track.recv()).to_ndarray(format="rgb24")
            self.assertEqual(frame[190, 270].tolist(), [34, 197, 94])
        finally:
            track.stop()
