import asyncio
import json
import logging
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from aiortc import RTCConfiguration, RTCPeerConnection, RTCSessionDescription

from app.action_queue import ActionQueue
from app.simulation import simulation
from app.video_track import SimulationVideoTrack

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webrtc", tags=["WebRTC"])

peer = None
peer_actions = None
peer_lock = asyncio.Lock()


class Offer(BaseModel):
    sdp: str
    type: Literal["offer"]


async def _close_peer_locked():
    global peer, peer_actions
    old_peer, old_actions = peer, peer_actions
    peer = None
    peer_actions = None
    try:
        if old_actions is not None:
            await old_actions.close()
    finally:
        if old_peer is not None:
            await old_peer.close()


async def close_peer():
    async with peer_lock:
        await _close_peer_locked()


def send_reply(channel, payload):
    if channel.readyState == "open":
        channel.send(json.dumps(payload))


@router.get("/demo")
def demo():
    return FileResponse(Path(__file__).with_name("webrtc_demo.html"))


@router.post("/offer")
async def receive_offer(offer: Offer):
    global peer, peer_actions

    async with peer_lock:
        await _close_peer_locked()
        pc = RTCPeerConnection(RTCConfiguration(iceServers=[]))
        peer = pc
        track = SimulationVideoTrack()
        actions = ActionQueue(track.apply_action, send_reply)
        peer_actions = actions

        @pc.on("datachannel")
        def on_datachannel(channel):
            if channel.label != "actions":
                return

            @channel.on("message")
            def on_message(message):
                if not isinstance(message, str):
                    return
                if message not in simulation.directions:
                    send_reply(channel, {"ok": False, "action": message,
                                         "error": "Unsupported action"})
                    return
                if not actions.submit(channel, message, generation=simulation.generation):
                    send_reply(channel, {"ok": False, "action": message,
                                         "error": "Action queue full or closed"})

        @pc.on("connectionstatechange")
        async def on_connection_state():
            logger.info("WebRTC connection: %s", pc.connectionState)
            if pc.connectionState in ("failed", "closed") and peer is pc:
                async with peer_lock:
                    if peer is pc:
                        await _close_peer_locked()

        try:
            await pc.setRemoteDescription(RTCSessionDescription(sdp=offer.sdp, type=offer.type))
            pc.addTrack(track)
            answer = await pc.createAnswer()
            await pc.setLocalDescription(answer)
            return {"sdp": pc.localDescription.sdp, "type": pc.localDescription.type}
        except Exception as exc:
            logger.exception("WebRTC negotiation failed")
            await _close_peer_locked()
            raise HTTPException(status_code=400, detail="WebRTC negotiation failed") from exc


@router.post("/stop")
async def stop():
    await close_peer()
    return {"status": "stopped"}
