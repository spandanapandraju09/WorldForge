import logging
import struct
import zlib
from typing import Literal

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict

from app.simulation import simulation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/agent", tags=["Agent"])


class Step(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["UP", "DOWN", "LEFT", "RIGHT"]


@router.get("/actions")
def actions():
    return {"actions": list(simulation.directions)}


@router.get("/state")
def state():
    return simulation.state()


@router.post("/reset")
def reset():
    return simulation.reset()


@router.post("/step")
def step(request: Step):
    if request.action not in simulation.directions:
        raise HTTPException(status_code=422, detail=f"Unsupported action: {request.action}")
    try:
        return simulation.step(request.action)
    except Exception as exc:
        logger.exception("Simulation step failed")
        raise HTTPException(status_code=503, detail="Simulation step failed") from exc


def png_chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data)))


@router.get("/observation", response_class=Response,
            responses={200: {"content": {"image/png": {}}}})
def observation():
    """Return the current RGB frame as a lossless PNG without advancing time."""
    image = simulation.render()
    height, width, _ = image.shape
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    # PNG filter type zero precedes each unfiltered RGB scanline.
    rows = b"".join(b"\x00" + row.tobytes() for row in image)
    png = (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header)
           + png_chunk(b"IDAT", zlib.compress(rows, 1)) + png_chunk(b"IEND", b""))
    return Response(png, media_type="image/png", headers={"Cache-Control": "no-store"})
