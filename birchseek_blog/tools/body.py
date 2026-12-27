import re

from lxml import html as lxml_html
from lxml.builder import E as element

from odoo.tools import html_sanitize

VIDEO = re.compile(r"https://www\.youtube-nocookie\.com/embed/[\w-]+")
MARKER = "birchseek-video-"


def prepare_body(html, copy_image):
    """Make the article text ready for the content field of a blog post.

    :param copy_image: gives the address of the copy for a URL and an alt text, or None to keep the URL
    """
    root = lxml_html.fragment_fromstring(html, create_parent="div")
    videos = _take_videos(root)
    # Odoo does not sanitize the content of a blog post in each version, so do it here.
    clean = html_sanitize(_inner_html(root), sanitize_attributes=True, sanitize_form=True, silent=False)
    root = lxml_html.fragment_fromstring(str(clean), create_parent="div")
    for image in root.iter("img"):
        copy = copy_image(image.get("src", ""), image.get("alt", ""))
        if copy:
            image.set("src", copy)
        image.set("class", "img-fluid")
        image.set("loading", "lazy")
    for table in root.iter("table"):
        table.set("class", "table table-bordered")
    for placeholder in root.xpath(f"//p[starts-with(@id, '{MARKER}')]"):
        url, title = videos[int(placeholder.get("id")[len(MARKER) :])]
        placeholder.getparent().replace(placeholder, _video(url, title))
    return (
        '<section class="s_text_block pt24 pb24" data-snippet="s_text_block" data-name="Text">'
        f'<div class="container s_allow_columns">{_inner_html(root)}</div></section>'
    )


def _take_videos(root):
    """Put a paragraph in the place of each YouTube player. The sanitizer takes out all frames."""
    videos = []
    for frame in list(root.iter("iframe")):
        url = frame.get("src", "")
        if VIDEO.fullmatch(url):
            placeholder = element.p("video", id=f"{MARKER}{len(videos)}")
            placeholder.tail = frame.tail
            frame.getparent().replace(frame, placeholder)
            videos.append((url, frame.get("title", "")))
    return videos


def _video(url, title):
    """The markup of the video block of the website editor."""
    video = element.div(
        element.div({"class": "css_editable_mode_display"}, " "),
        element.div({"class": "media_iframe_video_size", "contenteditable": "false"}, " "),
        element.iframe(
            {"src": url, "title": title, "loading": "lazy", "frameborder": "0", "allowfullscreen": "allowfullscreen"},
        ),
        {
            "class": "media_iframe_video",
            "data-oe-expression": url,
            "contenteditable": "false",
        },
    )
    video.tail = "\n"
    return video


def _inner_html(root):
    children = "".join(lxml_html.tostring(child, encoding="unicode") for child in root)
    return (root.text or "") + children
