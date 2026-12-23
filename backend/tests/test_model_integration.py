"""Unit tests for the optional engine and asynchronous action queue."""
import asyncio
import threading
import unittest
from unittest.mock import patch

import numpy as np
from fastapi import HTTPException

from app import agent
from app.action_queue import ActionQueue
from app.model_inference import ModelSimulation
from app.simulation import Simulation, build_engine, simulation


class Predictor:
    width, height = 4, 2

    def predict(self, frame, action_id):
        return np.minimum(frame + np.float32((action_id + 1) * .01), 1)


class EngineTests(unittest.TestCase):
    def setUp(self):
        simulation.configure({"WORLDFORGE_ENGINE": "dummy"})

    def tearDown(self):
        simulation.configure({"WORLDFORGE_ENGINE": "dummy"})

    def test_default(self):
        self.assertIsInstance(build_engine({}), Simulation)
        self.assertEqual(agent.state()["x"], 280)
        self.assertEqual(agent.step(agent.Step(action="DOWN"))["y"], 210)

    def test_model_action_and_observation(self):
        engine = ModelSimulation(Predictor(), np.zeros((2, 4, 3), np.float32))
        with patch("app.simulation.build_engine", return_value=engine):
            simulation.configure()
        self.assertEqual(agent.actions(), {"actions": ["LEFT", "RIGHT", "UP"]})
        self.assertEqual(agent.step(agent.Step(action="UP"))["steps"], 1)
        self.assertTrue(np.all(simulation.render() == 8))
        self.assertTrue(agent.observation().body.startswith(b"\x89PNG"))
        with self.assertRaises(HTTPException) as caught:
            agent.step(agent.Step(action="DOWN"))
        self.assertEqual(caught.exception.status_code, 422)
        self.assertEqual(agent.state()["steps"], 1)
        self.assertEqual(agent.reset()["steps"], 0)

    def test_unknown_engine_preserves_current(self):
        with self.assertRaises(ValueError):
            simulation.configure({"WORLDFORGE_ENGINE": "invalid"})
        self.assertEqual(agent.state()["x"], 280)

    def test_model_failure_returns_503(self):
        engine = ModelSimulation(Predictor(), np.zeros((2, 4, 3), np.float32))
        with patch("app.simulation.build_engine", return_value=engine):
            simulation.configure()
        with patch.object(engine.predictor, "predict", side_effect=RuntimeError("test failure")):
            with self.assertLogs("app.agent", level="ERROR"):
                with self.assertRaises(HTTPException) as caught:
                    agent.step(agent.Step(action="LEFT"))
        self.assertEqual(caught.exception.status_code, 503)
        self.assertEqual(agent.state()["steps"], 0)

    def test_motion_engine_configuration(self):
        seed = np.zeros((2, 4, 3), np.float32)
        predictor = Predictor()
        with patch("app.model_inference.MotionVAEPredictor", return_value=predictor) as factory:
            predictor.read_seed = lambda path: seed
            engine = build_engine({"WORLDFORGE_ENGINE": "motion_vae"}, repo_root="repo")
        self.assertIsInstance(engine, ModelSimulation)
        self.assertEqual(factory.call_args.kwargs["device"], "cpu")
        self.assertEqual(engine.state()["steps"], 0)


class QueueTests(unittest.IsolatedAsyncioTestCase):
    async def test_worker_actions_are_off_event_loop(self):
        calls, replies = [], asyncio.Queue()
        thread_id = threading.get_ident()
        def apply(action):
            calls.append((action, threading.get_ident()))
        worker = ActionQueue(apply, lambda c, result: replies.put_nowait(result))
        try:
            for action in ("LEFT", "RIGHT", "UP"):
                self.assertTrue(worker.submit(None, action))
            for action in ("LEFT", "RIGHT", "UP"):
                response = await asyncio.wait_for(replies.get(), 2)
                self.assertEqual(response, {"ok": True, "action": action})
            self.assertEqual([x[0] for x in calls], ["LEFT", "RIGHT", "UP"])
            self.assertTrue(all(x[1] != thread_id for x in calls))
        finally:
            await worker.close()
        self.assertFalse(worker.submit(None, "LEFT"))

    async def test_queue_is_bounded_and_close_discards_pending(self):
        running = threading.Event()
        release = threading.Event()
        calls = []
        def apply(action):
            calls.append(action)
            running.set()
            release.wait(3)
        worker = ActionQueue(apply, lambda c, result: None, capacity=1)
        try:
            self.assertTrue(worker.submit(None, "UP"))
            await asyncio.wait_for(asyncio.to_thread(running.wait, 2), 3)
            self.assertTrue(worker.submit(None, "LEFT"))
            self.assertFalse(worker.submit(None, "RIGHT"))
            closing = asyncio.create_task(worker.close())
            await asyncio.sleep(0)
            release.set()
            await asyncio.wait_for(closing, 3)
            self.assertEqual(calls, ["UP"])
        finally:
            release.set()
            await worker.close()

    async def test_failure_is_reported_without_stopping_worker(self):
        replies = asyncio.Queue()
        def apply(action):
            if action == "UP":
                raise RuntimeError("test")
        worker = ActionQueue(apply, lambda c, result: replies.put_nowait(result))
        try:
            with self.assertLogs("app.action_queue", level="ERROR"):
                worker.submit(None, "UP")
                worker.submit(None, "LEFT")
                failed = await asyncio.wait_for(replies.get(), 2)
            self.assertFalse(failed["ok"])
            self.assertTrue((await asyncio.wait_for(replies.get(), 2))["ok"])
        finally:
            await worker.close()
