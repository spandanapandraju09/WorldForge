"""One shared sandbox per server process, independent of WebRTC reconnects."""
import os
from pathlib import Path
from threading import RLock

import numpy as np


class Simulation:
    width, height, size, speed = 640, 480, 80, 10
    directions = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}

    def __init__(self):
        self.lock = RLock()
        self.reset()

    def reset(self):
        with self.lock:
            self.x = (self.width - self.size) // 2
            self.y = (self.height - self.size) // 2
            self.steps = 0
            return self.state()

    def state(self):
        with self.lock:
            return dict(x=self.x, y=self.y, steps=self.steps, width=self.width,
                        height=self.height, size=self.size, speed=self.speed)

    def step(self, action):
        dx, dy = self.directions[action]
        with self.lock:
            self.x = max(0, min(self.x + dx * self.speed, self.width - self.size))
            self.y = max(0, min(self.y + dy * self.speed, self.height - self.size))
            self.steps += 1
            return self.state()

    def render(self):
        with self.lock:
            x, y = self.x, self.y
        image = np.empty((self.height, self.width, 3), dtype=np.uint8)
        image[:] = (15, 23, 42)
        image[y:y + self.size, x:x + self.size] = (34, 197, 94)
        return image


def build_engine(env=None, repo_root=None):
    """Create the selected engine at application startup.

    Dummy is always the default. Torch is loaded only for explicit motion_vae.
    A model startup failure is reported instead of silently serving dummy frames.
    """
    env = os.environ if env is None else env
    root = Path(repo_root) if repo_root is not None else Path(__file__).resolve().parents[2]
    engine = env.get("WORLDFORGE_ENGINE", "dummy")
    if engine == "dummy":
        return Simulation()
    if engine != "motion_vae":
        raise ValueError(f"Unknown WORLDFORGE_ENGINE: {engine}")

    from app.model_inference import ModelSimulation, MotionVAEPredictor

    checkpoint = root / env.get("WORLDFORGE_CHECKPOINT", "artifacts/phase5/motion_320.pt")
    seed_path = root / env.get("WORLDFORGE_SEED", "artifacts/phase7/ticket_hall_0/frame_00.png")
    predictor = MotionVAEPredictor(root, checkpoint, device=env.get("WORLDFORGE_DEVICE", "cpu"))
    return ModelSimulation(predictor, predictor.read_seed(seed_path))


class SimulationController:
    """Stable reference shared by the API and video track.

    Engine selection is performed at startup before accepting requests.
    """
    def __init__(self):
        self._engine = Simulation()

    def configure(self, env=None, repo_root=None):
        self._engine = build_engine(env, repo_root)

    @property
    def directions(self):
        return self._engine.directions

    def state(self):
        return self._engine.state()

    def reset(self):
        return self._engine.reset()

    def step(self, action):
        return self._engine.step(action)

    def render(self):
        return self._engine.render()


simulation = SimulationController()
