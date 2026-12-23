"""Lightweight contract tests with simulated predictor; image tests use Pillow if installed."""
import asyncio
from io import BytesIO
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np
from fastapi import HTTPException, Request

from app import agent
from app.action_queue import ActionQueue
from app.model_inference import ModelSimulation
from app.seed_image import InvalidSeed, SeedTooLarge, decode_seed_image
from app.simulation import SimulationController, StaleAction, simulation


class Predictor:
    width, height = 4, 2

    def predict(self, frame, action_id):
        return np.minimum(frame + np.float32(.01), 1)


def model_engine():
    return ModelSimulation(Predictor(), np.zeros((2, 4, 3), np.float32))


def request(data=b"image", mime="image/png", length=None):
    headers = [(b"content-type", mime.encode())]
    if length is not None:
        headers.append((b"content-length", str(length).encode()))
    async def receive():
        return {"type": "http.request", "body": data, "more_body": False}
    return Request({"type": "http", "headers": headers, "method": "POST", "path": "/agent/seed"},
                   receive=receive)


class ContractTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        simulation.configure({})
        self.model = model_engine()

    def tearDown(self):
        simulation.configure({})

    def enable_model(self):
        with patch("app.simulation.build_engine", return_value=self.model):
            simulation.configure()

    async def test_dummy_reports_engine_and_rejects_seed(self):
        state = agent.state()
        self.assertEqual(state["engine"], "dummy")
        self.assertEqual(state["actions"], ["UP", "DOWN", "LEFT", "RIGHT"])
        self.assertFalse(state["supports_seed_upload"])
        with self.assertRaises(HTTPException) as caught:
            await agent.upload_seed(request())
        self.assertEqual(caught.exception.status_code, 409)

    async def test_upload_changes_seed_and_reset(self):
        self.enable_model()
        seed = np.full((2, 4, 3), .5, np.float32)
        generation = simulation.generation
        simulation.step("UP")
        with patch("app.seed_image.decode_seed_image", return_value=seed):
            state = await agent.upload_seed(request())
        self.assertEqual(state["seed_revision"], 1)
        self.assertEqual(state["seed_source"], "uploaded")
        self.assertEqual(state["steps"], 0)
        self.assertTrue(np.all(simulation.render() == 128))
        with self.assertRaises(StaleAction):
            simulation.step("UP", generation=generation)
        simulation.step("LEFT")
        simulation.reset()
        self.assertTrue(np.all(simulation.render() == 128))

    async def test_invalid_upload_does_not_mutate_state(self):
        self.enable_model()
        simulation.step("UP")
        snapshot = simulation.render().copy()
        state = simulation.state()
        generation = simulation.generation
        with patch("app.seed_image.decode_seed_image", side_effect=InvalidSeed("Invalid image")):
            with self.assertRaises(HTTPException) as caught:
                await agent.upload_seed(request())
        self.assertEqual(caught.exception.status_code, 400)
        self.assertEqual(simulation.state(), state)
        self.assertEqual(simulation.generation, generation)
        np.testing.assert_array_equal(simulation.render(), snapshot)

    async def test_media_type_empty_and_length_rejected(self):
        self.enable_model()
        for req, expected in [
            (request(mime="text/plain"), 415),
            (request(data=b""), 400),
            (request(length=11 * 1024**2), 413),
            (request(length="invalid"), 400),
        ]:
            with self.assertRaises(HTTPException) as caught:
                await agent.upload_seed(req)
            self.assertEqual(caught.exception.status_code, expected)

    async def test_chunked_body_limit(self):
        self.enable_model()
        with patch("app.agent.MAX_SEED_BYTES", 3):
            with self.assertRaises(HTTPException) as caught:
                await agent.upload_seed(request(data=b"1234"))
        self.assertEqual(caught.exception.status_code, 413)

    async def test_queued_old_generation_discarded_after_reset(self):
        controller = SimulationController()
        replies = asyncio.Queue()
        queue = ActionQueue(controller.step, lambda channel, value: replies.put_nowait(value))
        try:
            old_generation = controller.generation
            queue.submit(None, "UP", old_generation)
            queue.submit(None, "LEFT", old_generation)
            # Reset occurs before either scheduled action gets its turn.
            controller.reset()
            queue.submit(None, "RIGHT", controller.generation)
            results = [await asyncio.wait_for(replies.get(), 2) for _ in range(3)]
            self.assertEqual(sum(r["ok"] for r in results), 1)
            self.assertEqual(controller.state()["steps"], 1)
            self.assertEqual(controller.state()["x"], 290)
        finally:
            await queue.close()


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow optional in dummy environment")
class RealImageTests(unittest.TestCase):
    def make_image(self, format):
        from PIL import Image
        out = BytesIO()
        Image.new("RGB", (16, 9), (70, 130, 180)).save(out, format=format)
        return out.getvalue()

    def test_actual_png_jpeg_webp(self):
        from PIL import features
        for mime, fmt in [("image/png", "PNG"), ("image/jpeg", "JPEG"), ("image/webp", "WEBP")]:
            if fmt == "WEBP" and not features.check("webp"):
                continue
            with self.subTest(fmt=fmt):
                result = decode_seed_image(self.make_image(fmt), mime, 4, 2)
                self.assertEqual(result.shape, (2, 4, 3))
                self.assertEqual(result.dtype, np.float32)
                np.testing.assert_allclose(result[0, 0], np.array([70,130,180])/255, atol=.02)

    def test_corrupt_and_mismatch(self):
        for data, mime in [(b"not an image", "image/png"), (self.make_image("PNG"), "image/jpeg")]:
            with self.assertRaises(InvalidSeed):
                decode_seed_image(data, mime, 4, 2)

    def test_pixel_limit(self):
        with patch("app.seed_image.MAX_SEED_PIXELS", 100):
            with self.assertRaises(SeedTooLarge):
                decode_seed_image(self.make_image("PNG"), "image/png", 4, 2)

    def test_animated_rejected(self):
        from PIL import Image
        out = BytesIO()
        frames = [Image.new("RGB", (8,8), color) for color in ("red","blue")]
        frames[0].save(out, "PNG", save_all=True, append_images=frames[1:], duration=100)
        with self.assertRaises(InvalidSeed):
            decode_seed_image(out.getvalue(), "image/png", 4, 2)
