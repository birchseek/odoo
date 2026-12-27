import hashlib
import hmac

TOLERANCE_SECONDS = 300


def is_valid_signature(header, body, secret, now):
    """Check a "t=<unix seconds>,v1=<hex>" header against HMAC-SHA256(secret, "{t}." + body)."""
    timestamp = ""
    signatures = []
    for part in header.split(","):
        key, _separator, value = part.strip().partition("=")
        if key == "t":
            timestamp = value
        elif key == "v1":
            signatures.append(value.encode())
    if not secret or not (timestamp.isascii() and timestamp.isdigit()):
        return False
    if abs(now - int(timestamp)) > TOLERANCE_SECONDS:
        return False
    expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(expected.encode(), signature) for signature in signatures)
