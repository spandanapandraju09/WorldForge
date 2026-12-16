"""Deterministic walks. Coordinates are metres. Yaw is clockwise from +Y."""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "artifacts" / "phase2"
SCENES = ["North_Studio", "Loft", "Office", "Warehouse", "Market_Street"]
ACTIONS = {0:"turn_left", 1:"turn_right", 2:"move_forward"}


def routes(scene):
    for i in range(10):
        n = SCENES.index(scene)*10+i
        seed = 20261213+n
        rng = random.Random(seed)
        split = "train" if i < 7 else "validation" if i < 9 else "test"
        x = rng.uniform(-.54,.54)
        y = -1.3+i*1.48+rng.uniform(-.16,.16)
        z = rng.uniform(1.38,1.76)
        direction = rng.choice([-1,1])
        heading = rng.uniform(-9,9)
        anchors = []
        for j in range(10):
            angles = [direction*(2*k-9) for k in range(10)]
            anchors.append(dict(x=x,y=y,z=z,heading=heading,angles=angles))
            yaw = math.radians(heading+angles[-1])
            x += .28*math.sin(yaw)
            y += .28*math.cos(yaw)
            direction *= -1
        yield dict(scene=scene,episode_id=f"episode_{n:04}",seed=seed,split=split,anchors=anchors)
