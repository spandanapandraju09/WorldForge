"""Decode bounded raw seed images. Pillow is needed only for uploaded images."""
from io import BytesIO

import numpy as np

MAX_SEED_BYTES = 10 * 1024 * 1024
MAX_SEED_PIXELS = 16_777_216
FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG", "image/webp": "WEBP"}


class InvalidSeed(ValueError):
    pass


class SeedTooLarge(InvalidSeed):
    pass


def decode_seed_image(data: bytes, content_type: str, width: int, height: int) -> np.ndarray:
    from PIL import Image, ImageOps, UnidentifiedImageError

    if not data:
        raise InvalidSeed("Image is empty")
    if len(data) > MAX_SEED_BYTES:
        raise SeedTooLarge("Image exceeds 10 MiB")
    try:
        with Image.open(BytesIO(data), formats=list(FORMATS.values())) as image:
            if image.format != FORMATS.get(content_type):
                raise InvalidSeed("Image format does not match Content-Type")
            if image.width * image.height > MAX_SEED_PIXELS:
                raise SeedTooLarge("Image exceeds 16777216 pixels")
            if getattr(image, "n_frames", 1) != 1:
                raise InvalidSeed("Animated images are unsupported")
            # Fully decode the image before replacing the active seed.
            image.load()
            resized = ImageOps.exif_transpose(image).convert("RGB").resize(
                (width, height), Image.Resampling.LANCZOS
            )
            return np.array(resized, dtype=np.float32) / 255.0
    except InvalidSeed:
        raise
    except Image.DecompressionBombError as exc:
        raise SeedTooLarge("Image exceeds the pixel limit") from exc
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError) as exc:
        raise InvalidSeed("Invalid or corrupt image") from exc
