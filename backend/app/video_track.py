import numpy as np

from av import VideoFrame
from aiortc import VideoStreamTrack


class SimulationVideoTrack(VideoStreamTrack):

    def __init__(self):
        super().__init__()

        self.width = 640
        self.height = 480
        self.size = 80
        self.frame_count = 0

    async def recv(self):
        pts, time_base = await self.next_timestamp()

        # Create an RGB image.
        image = np.zeros(
            (self.height, self.width, 3),
            dtype=np.uint8
        )

        # Background colour.
        image[:, :] = (15, 23, 42)

        # Calculate square position.
        x = (self.frame_count * 4) % (
            self.width - self.size + 1
        )

        y = (self.height - self.size) // 2

        # Draw the green square.
        image[
            y:y + self.size,
            x:x + self.size
        ] = (34, 197, 94)

        # Convert image into video frame.
        frame = VideoFrame.from_ndarray(
            image,
            format="rgb24"
        )

        frame.pts = pts
        frame.time_base = time_base

        self.frame_count += 1

        return frame
