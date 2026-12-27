import hashlib
import time
from urllib.parse import urlsplit

import requests

HOST = "api.birchseek.com"
MAX_BYTES = 10 * 1024 * 1024
TIMEOUT_SECONDS = 10
# BirchSeek waits 30 seconds for the answer.
TOTAL_SECONDS = 20
TYPES = {
    "webp": (8, b"WEBP"),
    "png": (0, b"\x89PNG"),
    "jpg": (0, b"\xff\xd8\xff"),
    "gif": (0, b"GIF8"),
    "avif": (4, b"ftypavif"),
}


class ImageError(Exception):
    pass


def is_allowed_url(url):
    try:
        parts = urlsplit(url)
        return parts.scheme == "https" and parts.netloc == HOST
    except ValueError:
        return False


def image_extension(content):
    for extension, (offset, start) in TYPES.items():
        if content[offset : offset + len(start)] == start:
            return extension
    return None


def download_image(url, deadline):
    """Give the bytes, the extension and the SHA-256 of a BirchSeek image.

    :param deadline: a time.monotonic() value after which no download starts
    """
    if time.monotonic() > deadline:
        raise ImageError("There is no time left for this delivery.")
    end = time.monotonic() + TIMEOUT_SECONDS
    content = b""
    with requests.get(url, allow_redirects=False, stream=True, timeout=TIMEOUT_SECONDS) as response:
        if response.status_code != 200:
            raise ImageError(f"HTTP status {response.status_code}")
        for chunk in response.iter_content(65536):
            content += chunk
            if len(content) > MAX_BYTES:
                raise ImageError("The file is larger than 10 MB.")
            if time.monotonic() > end:
                raise ImageError("The download took too long.")
    extension = image_extension(content)
    if not extension:
        raise ImageError("The file is not an allowed image type.")
    return content, extension, hashlib.sha256(content).hexdigest()
