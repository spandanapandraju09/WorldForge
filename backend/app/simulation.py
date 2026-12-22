"""One shared sandbox per server process, independent of WebRTC reconnects."""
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


simulation = Simulation()
