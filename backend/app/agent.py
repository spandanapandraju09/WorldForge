import asyncio
import logging
import struct
import zlib
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict

from app.seed_image import FORMATS, MAX_SEED_BYTES, InvalidSeed, SeedTooLarge
from app.simulation import SeedUnavailable, simulation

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


@router.post("/seed", openapi_extra={"requestBody": {
    "required": True,
    "content": {mime: {"schema": {"type": "string", "format": "binary"}} for mime in FORMATS}
}})
async def upload_seed(request: Request):
    """Replace the initial model frame with raw PNG, JPEG or WebP bytes."""
    if not simulation.supports_seed_upload:
        raise HTTPException(status_code=409, detail="Seed upload requires the motion_vae engine")
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type not in FORMATS:
        raise HTTPException(status_code=415, detail="Use image/png, image/jpeg or image/webp")
    # Stream into bounded memory, including requests without Content-Length.
    length = request.headers.get("content-length")
    if length is not None:
        try:
            length = int(length)
            if length < 0:
                raise ValueError()
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid Content-Length")
        if length > MAX_SEED_BYTES:
            raise HTTPException(status_code=413, detail="Image exceeds 10 MiB")
    data = bytearray()
    async for chunk in request.stream():
        if len(chunk) > MAX_SEED_BYTES - len(data):
            raise HTTPException(status_code=413, detail="Image exceeds 10 MiB")
        data.extend(chunk)
    if not data:
        raise HTTPException(status_code=400, detail="Image is empty")
    try:
        return await asyncio.to_thread(simulation.set_seed, bytes(data), content_type)
    except SeedUnavailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except SeedTooLarge as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except InvalidSeed as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Seed initialization failed")
        raise HTTPException(status_code=503, detail="Seed initialization failed") from exc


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
