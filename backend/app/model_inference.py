"""Optional inference adapter for the team's MotionVAE baseline.

Torch and Pillow are imported only when an instance is created. Importing this
module does not load a checkpoint, change the dummy sandbox or use a GPU.
"""
from pathlib import Path
from threading import Lock, RLock
from typing import Protocol

import numpy as np


ACTION_IDS = {"LEFT": 0, "RIGHT": 1, "UP": 2}


class UnsupportedAction(ValueError):
    pass


class Predictor(Protocol):
    width: int
    height: int

    def predict(self, current: np.ndarray, action_id: int) -> np.ndarray:
        """Predict a float32 RGB frame (H,W,3) with values in [0,1]."""
        ...


class MotionVAEPredictor:
    """Load a trusted repository checkpoint and run its actual architecture."""

    def __init__(self, repo_root: Path, checkpoint: Path, device: str = "cpu"):
        import importlib.util

        import torch

        if device not in ("cpu", "cuda"):
            raise ValueError("device must be cpu or cuda")
        if device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA is unavailable")
        self.torch = torch
        self.device = torch.device(device)
        checkpoint = Path(checkpoint)
        weights = torch.load(checkpoint, map_location="cpu", weights_only=True)
        scale = weights["scale"]
        if type(scale) is not int or scale not in (1, 2):
            raise ValueError("Unsupported MotionVAE scale")
        source = Path(repo_root) / "scripts" / "phase3_motion.py"
        spec = importlib.util.spec_from_file_location("worldforge_motion_vae", source)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load {source}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        model = module.MotionVAE(scale=scale)
        model.load_state_dict(weights["model_state_dict"], strict=True)
        self.model = model.eval().to(self.device)
        self.width, self.height = 320 * scale, 180 * scale

    def read_seed(self, path: Path) -> np.ndarray:
        from PIL import Image

        with Image.open(path) as image:
            resized = image.convert("RGB").resize(
                (self.width, self.height), Image.Resampling.LANCZOS
            )
            return np.asarray(resized, dtype=np.float32) / 255.0

    def predict(self, current: np.ndarray, action_id: int) -> np.ndarray:
        if action_id not in ACTION_IDS.values():
            raise UnsupportedAction("Invalid model action ID")
        current = _validate(current, self.width, self.height)
        torch = self.torch
        with torch.inference_mode():
            frame = torch.from_numpy(current).permute(2, 0, 1).unsqueeze(0)
            frame = frame.contiguous().to(self.device)
            action = torch.tensor([action_id], dtype=torch.long, device=self.device)
            result = self.model(frame, action)
            rgb = result[0].permute(1, 2, 0).contiguous().cpu().numpy()
        return _validate(rgb, self.width, self.height)


def _validate(image: np.ndarray, width: int, height: int) -> np.ndarray:
    image = np.asarray(image, dtype=np.float32)
    if image.shape != (height, width, 3):
        raise ValueError(f"Expected RGB shape {(height, width, 3)}, got {image.shape}")
    if not np.isfinite(image).all():
        raise ValueError("Prediction contains non-finite pixel values")
    if image.min() < -1e-5 or image.max() > 1.00001:
        raise ValueError("Prediction is outside the normalized RGB range")
    return np.ascontiguousarray(np.clip(image, 0, 1))


class ModelSimulation:
    """Independent, single-session autoregressive simulation.

    Human controls and an Agent API can call the same step method in a future
    integration. A frame is committed only after a successful prediction.
    While inference runs, render returns the last completed frame.
    """

    engine = "motion_vae"
    directions = ACTION_IDS.copy()

    def __init__(self, predictor: Predictor, seed: np.ndarray):
        self.predictor = predictor
        self.width, self.height = predictor.width, predictor.height
        self._seed = _validate(seed, self.width, self.height).copy()
        self._step_lock = Lock()
        self._state_lock = RLock()
        self._seed_revision = 0
        self._seed_source = "configured"
        self.reset()

    def state(self) -> dict:
        with self._state_lock:
            return {"engine": self.engine, "steps": self.steps,
                    "width": self.width, "height": self.height,
                    "actions": list(self.directions), "supports_seed_upload": True,
                    "seed_revision": self._seed_revision, "seed_source": self._seed_source}

    def reset(self) -> dict:
        with self._step_lock, self._state_lock:
            self._frame = self._seed.copy()
            self.steps = 0
            return self.state()

    def replace_seed(self, seed: np.ndarray) -> dict:
        validated = _validate(seed, self.width, self.height).copy()
        with self._step_lock, self._state_lock:
            self._seed = validated
            self._frame = validated.copy()
            self.steps = 0
            self._seed_revision += 1
            self._seed_source = "uploaded"
            return self.state()

    def step(self, action: str) -> dict:
        if action not in self.directions:
            raise UnsupportedAction(f"Unsupported model action: {action}")
        with self._step_lock:
            with self._state_lock:
                current = self._frame.copy()
            predicted = self.predictor.predict(current, self.directions[action])
            validated = _validate(predicted, self.width, self.height).copy()
            with self._state_lock:
                self._frame = validated
                self.steps += 1
                return self.state()

    def render(self) -> np.ndarray:
        with self._state_lock:
            frame = self._frame.copy()
        return np.rint(frame * 255).astype(np.uint8)
