from datetime import datetime, timedelta

from odoo.tests import BaseCase

from ..tools.article import Article, InvalidPayload

VALID = {"id": "0197F9C8-1a2b-7d4e-8f3c-5b6a7c8d9e0f", "title": " Title ", "slug": "title", "html": "<p>x</p>"}


class TestArticle(BaseCase):
    def test_reads_the_fields(self):
        image = {"url": "https://api.birchseek.com/m/a.webp", "alt": "A", "sha256": "a" * 64}
        article = Article.from_payload(
            {
                **VALID,
                "tags": ["a", " a ", "", 3, "b"],
                "meta": {"title": "SEO", "description": None},
                "featured_image": image,
                "images": [{"url": "https://api.birchseek.com/m/b.webp", "sha256": "../x"}, "broken"],
                "published_at": "2026-01-02T03:00:00.000+02:00",
                "schema": {"@type": "Article", "name": "é"},
            }
        )
        self.assertEqual(article.id, "0197f9c8-1a2b-7d4e-8f3c-5b6a7c8d9e0f")
        self.assertEqual(article.title, "Title")
        self.assertEqual(article.tags, ("a", "b"))
        self.assertEqual((article.seo_title, article.seo_description), ("SEO", ""))
        self.assertEqual(article.image_hashes, {image["url"]: "a" * 64})
        self.assertEqual(article.published_at, datetime(2026, 1, 2, 1, 0))
        self.assertEqual(article.json_ld, '{"@type": "Article", "name": "é"}')

    def test_a_date_in_the_future_becomes_now(self):
        article = Article.from_payload({**VALID, "published_at": "2999-01-01"})
        self.assertLess(article.published_at, datetime.now() + timedelta(days=1))

    def test_takes_out_an_opening_h1_that_repeats_the_title(self):
        for title, body, expected in (
            ("Tom & Jerry's", "<h1>tom &amp; Jerry's</h1>\n<p>x</p>", "<p>x</p>"),
            ("Title", "<h1>Other</h1><p>x</p>", "<h1>Other</h1><p>x</p>"),
            ("Title", "<p>x</p><h1>Title</h1>", "<p>x</p><h1>Title</h1>"),
        ):
            with self.subTest(body=body):
                self.assertEqual(Article.from_payload({**VALID, "title": title, "html": body}).html, expected)

    def test_refuses_a_bad_article(self):
        for data in (None, [], {**VALID, "id": "1"}, {**VALID, "title": " "}, {**VALID, "html": []}):
            with self.subTest(data=data), self.assertRaises(InvalidPayload):
                Article.from_payload(data)
