from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from aiortc import (
    RTCConfiguration,
    RTCPeerConnection,
    RTCSessionDescription
)

from app.video_track import SimulationVideoTrack

router = APIRouter(prefix="/webrtc", tags=["WebRTC"])

peer = None


class Offer(BaseModel):
    sdp: str
    type: Literal["offer"]


async def close_peer():
    global peer

    if peer is not None:
        old_peer = peer
        peer = None
        await old_peer.close()


@router.get("/demo")
def demo():
    return FileResponse(
        Path(__file__).with_name("webrtc_demo.html")
    )


@router.post("/offer")
async def receive_offer(offer: Offer):
    global peer

    await close_peer()

    pc = RTCPeerConnection(
        RTCConfiguration(iceServers=[])
    )
    peer = pc

    track = SimulationVideoTrack()

    @pc.on("datachannel")
    def on_datachannel(channel):

        if channel.label != "actions":
            return

        print("Action DataChannel connected")

        @channel.on("message")
        def on_message(message):

            if isinstance(message, str) and message in (
                "UP", "DOWN", "LEFT", "RIGHT"
            ):
                track.apply_action(message)

                print("Received action:", message)

    @pc.on("connectionstatechange")
    async def on_connection_state():
        print("WebRTC connection:", pc.connectionState)

        if pc.connectionState == "failed" and peer is pc:
            await close_peer()

    try:
        await pc.setRemoteDescription(
            RTCSessionDescription(
                sdp=offer.sdp,
                type=offer.type
            )
        )

        pc.addTrack(track)

        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)

        return {
            "sdp": pc.localDescription.sdp,
            "type": pc.localDescription.type
        }

    except Exception as exc:
        await close_peer()
        raise HTTPException(
            status_code=400,
            detail="WebRTC negotiation failed"
        ) from exc


@router.post("/stop")
async def stop():
    await close_peer()
    return {"status": "stopped"}
