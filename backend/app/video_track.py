from av import VideoFrame
from aiortc import VideoStreamTrack

from app.simulation import simulation


class SimulationVideoTrack(VideoStreamTrack):

    def apply_action(self, action, generation=None):
        simulation.step(action, generation=generation)

    async def recv(self):
        pts, time_base = await self.next_timestamp()
        image = simulation.render()
        frame = VideoFrame.from_ndarray(image, format="rgb24")
        frame.pts = pts
        frame.time_base = time_base
        return frame
