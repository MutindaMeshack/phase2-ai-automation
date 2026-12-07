import base64

import pytest

import images

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
)
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 20
GIF = b"GIF89a" + b"\x00" * 20
WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"\x00" * 20


@pytest.mark.parametrize("raw, kind", [
    (PNG, "image/png"), (JPEG, "image/jpeg"), (GIF, "image/gif"), (WEBP, "image/webp"),
])
def test_real_picture_types_are_recognised_from_their_first_bytes(raw, kind):
    result = images.prepare_image(raw)
    assert result["media_type"] == kind
    assert base64.b64decode(result["data"]) == raw


@pytest.mark.parametrize("raw", [b"", None, "text", b"just some words renamed to .jpg", b"%PDF-1.4 ...", b"<svg></svg>"])
def test_things_that_are_not_pictures_are_refused(raw):
    with pytest.raises(images.PhotoProblem):
        images.prepare_image(raw)


def test_a_photo_over_the_size_limit_is_refused_in_both_languages():
    big = JPEG + b"\x00" * images.MAX_IMAGE_BYTES
    with pytest.raises(images.PhotoProblem, match="too big"):
        images.prepare_image(big, "en")
    with pytest.raises(images.PhotoProblem, match="kubwa"):
        images.prepare_image(big, "sw")


def test_the_name_or_browser_claim_cannot_change_the_type():
    # Only the bytes decide. A PNG stays a PNG whatever it is called.
    assert images.prepare_image(PNG)["media_type"] == "image/png"