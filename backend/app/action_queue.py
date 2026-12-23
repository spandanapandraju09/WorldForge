"""Bounded asynchronous queue for WebRTC movement messages."""
import asyncio
import logging

logger = logging.getLogger(__name__)


class ActionQueue:
    def __init__(self, apply_action, reply, capacity=8):
        self._apply_action = apply_action
        self._reply = reply
        self._queue = asyncio.Queue(maxsize=capacity)
        self._closed = False
        self._task = asyncio.create_task(self._run())

    def submit(self, channel, action):
        if self._closed or self._queue.full():
            return False
        self._queue.put_nowait((channel, action))
        return True

    def _notify(self, channel, payload):
        try:
            self._reply(channel, payload)
        except Exception:
            logger.debug("Action response could not be sent", exc_info=True)

    async def _run(self):
        while True:
            item = await self._queue.get()
            if item is None:
                return
            channel, action = item
            try:
                await asyncio.to_thread(self._apply_action, action)
            except Exception:
                logger.exception("WebRTC action failed")
                self._notify(channel, {"ok": False, "action": action, "error": "Simulation step failed"})
            else:
                self._notify(channel, {"ok": True, "action": action})

    async def close(self):
        if not self._closed:
            self._closed = True
            while not self._queue.empty():
                self._queue.get_nowait()
            self._queue.put_nowait(None)
        # Await in-flight inference so a closed session cannot apply late actions.
        await asyncio.shield(self._task)
