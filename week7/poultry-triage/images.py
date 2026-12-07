"""Check a farmer's photo and turn it into the form the AI accepts.

The type is read from the file's first bytes, never from its name or from what
the browser says, so a text file renamed to .jpg is refused.
"""
import base64

from messages import say

MAX_IMAGE_BYTES = 5_000_000  # the page shrinks photos first, so real ones are far smaller


class PhotoProblem(ValueError):
    """The photo is missing, too big or not a picture."""


def sniff_type(raw: bytes):
    if raw[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if raw[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    return None


def prepare_image(raw, language: str = "en") -> dict:
    """Return {"media_type", "data"} (data is base64 text), or raise PhotoProblem."""
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise PhotoProblem(say("photo_type", language))
    if len(raw) > MAX_IMAGE_BYTES:
        raise PhotoProblem(say("photo_big", language))
    media_type = sniff_type(bytes(raw))
    if media_type is None:
        raise PhotoProblem(say("photo_type", language))
    return {"media_type": media_type, "data": base64.b64encode(bytes(raw)).decode("ascii")}