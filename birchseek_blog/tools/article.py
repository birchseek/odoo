import html
import json
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

HEADING = re.compile(r"\s*<h1\b[^>]*>(.*?)</h1>\s*", re.IGNORECASE | re.DOTALL)
SHA256 = re.compile(r"[0-9a-f]{64}")


class InvalidPayload(ValueError):
    """The body is signed but is not an article. The message is safe to send back."""


@dataclass(frozen=True)
class Article:
    """The part of the article.published payload that the module uses."""

    id: str
    title: str
    slug: str
    html: str
    excerpt: str
    seo_title: str
    seo_description: str
    tags: tuple
    locale: str
    published_at: datetime
    image_url: str
    image_alt: str
    # SHA-256 by image URL
    image_hashes: dict
    # Empty when the article has no structured data
    json_ld: str

    @classmethod
    def from_payload(cls, data):
        if not isinstance(data, dict):
            raise InvalidPayload("The article is missing.")
        try:
            article_id = str(uuid.UUID(_text(data, "id")))
        except ValueError as error:
            raise InvalidPayload("article.id is not a UUID.") from error
        for field in ("title", "slug", "html"):
            if not _text(data, field):
                raise InvalidPayload(f"article.{field} is missing.")
        meta = _child(data, "meta", dict)
        featured = _child(data, "featured_image", dict)
        schema = _child(data, "schema", dict)
        tags = [tag.strip() for tag in _child(data, "tags", list) if isinstance(tag, str)]
        return cls(
            id=article_id,
            title=_text(data, "title"),
            slug=_text(data, "slug"),
            html=_without_heading(_text(data, "html"), _text(data, "title")),
            excerpt=_text(data, "excerpt"),
            seo_title=_text(meta, "title"),
            seo_description=_text(meta, "description"),
            tags=tuple(dict.fromkeys(tag for tag in tags if tag)),
            locale=_text(data, "locale"),
            published_at=_publish_time(_text(data, "published_at")),
            image_url=_text(featured, "url"),
            image_alt=_text(featured, "alt"),
            image_hashes=_hashes([featured, *_child(data, "images", list)]),
            json_ld=json.dumps(schema, ensure_ascii=False) if schema else "",
        )


def _text(data, key):
    value = data.get(key)
    return value.strip() if isinstance(value, str) else ""


def _without_heading(body, title):
    """The body starts with the title as an h1. Odoo prints the title of a post itself."""
    match = HEADING.match(body)
    if match and _plain(re.sub(r"<[^>]*>", "", match[1])) == _plain(title):
        return body[match.end() :]
    return body


def _plain(text):
    return html.unescape(text).strip().casefold()


def _child(data, key, kind):
    value = data.get(key)
    return value if isinstance(value, kind) else kind()


def _publish_time(text):
    """A naive UTC time, as Odoo stores it. Never in the future."""
    now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    try:
        time = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return now
    if time.tzinfo:
        time = time.astimezone(timezone.utc).replace(tzinfo=None)
    return min(time.replace(microsecond=0), now)


def _hashes(images):
    return {
        _text(image, "url"): _text(image, "sha256")
        for image in images
        if isinstance(image, dict) and SHA256.fullmatch(_text(image, "sha256"))
    }
