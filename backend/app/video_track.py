
import numpy as np

from av import VideoFrame
from aiortc import VideoStreamTrack


class SimulationVideoTrack(VideoStreamTrack):

    def __init__(self):
        super().__init__()

        self.width = 640
        self.height = 480
        self.size = 80
        self.speed = 10

        # Initial position at the centre.
        self.x = (self.width - self.size) // 2
        self.y = (self.height - self.size) // 2

    def apply_action(self, action):

        if action == "UP":
            self.y -= self.speed

        elif action == "DOWN":
            self.y += self.speed

        elif action == "LEFT":
            self.x -= self.speed

        elif action == "RIGHT":
            self.x += self.speed

        # Prevent movement outside the frame.
        self.x = max(0, min(self.x, self.width - self.size))
        self.y = max(0, min(self.y, self.height - self.size))

    async def recv(self):
        pts, time_base = await self.next_timestamp()

        # Create an RGB image.
        image = np.zeros(
            (self.height, self.width, 3),
            dtype=np.uint8
        )

        # Background colour.
        image[:, :] = (15, 23, 42)

        # Draw the green square.
        image[
            self.y:self.y + self.size,
            self.x:self.x + self.size
        ] = (34, 197, 94)

        # Convert image into video frame.
        frame = VideoFrame.from_ndarray(
            image,
            format="rgb24"
        )

        frame.pts = pts
        frame.time_base = time_base

        return frame
