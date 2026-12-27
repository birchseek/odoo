import hashlib
import hmac
import json
import time
from unittest.mock import patch

from odoo.tests import HttpCase, tagged

SECRET = "whsec_test"
ARTICLE = {
    "id": "0197f9c8-1a2b-7d4e-8f3c-5b6a7c8d9e0f",
    "title": "First title",
    "slug": "first-title",
    "html": "<p>Text</p>",
    "excerpt": "Short",
    "tags": ["birchseek test tag"],
    "meta": {"title": "SEO title", "description": "SEO description"},
    "schema": {"@type": "Article", "name": "</script><b>"},
}


@tagged("post_install", "-at_install")
class TestDeliver(HttpCase):
    def setUp(self):
        super().setUp()
        self.website = self.env["website"].search([], limit=1)
        self.blog = self.env["blog.blog"].create({"name": "BirchSeek test blog"})
        self.website.write({"birchseek_secret": SECRET, "birchseek_blog_id": self.blog.id, "birchseek_publish": False})

    def deliver(self, article=None, delivery_id="", **payload):
        body = json.dumps({"event": "article.published", "article": {**ARTICLE, **(article or {})}, **payload})
        now = int(time.time())
        signature = hmac.new(SECRET.encode(), f"{now}.{body}".encode(), hashlib.sha256).hexdigest()
        headers = {
            "Content-Type": "application/json",
            "X-BirchSeek-Signature": f"t={now},v1={signature}",
            "X-BirchSeek-Delivery-Id": delivery_id,
        }
        return self.url_open("/birchseek/deliver", data=body, headers=headers)

    def posts(self):
        return self.env["blog.post"].with_context(active_test=False).search([("blog_id", "=", self.blog.id)])

    def test_makes_an_unpublished_post(self):
        answer = self.deliver().json()
        post = self.posts()
        self.assertEqual((answer["ok"], answer["id"], answer["status"]), (True, str(post.id), "draft"))
        self.assertTrue(answer["url"].endswith(post.website_url))
        self.assertIn("first-title", answer["url"])
        self.assertEqual(post.website_meta_title, "SEO title")
        self.assertEqual(post.author_id, self.website.company_id.partner_id)
        self.assertEqual(post.tag_ids.mapped("name"), ["birchseek test tag"])

    def test_an_update_keeps_what_a_person_set(self):
        self.deliver()
        post = self.posts()
        author = self.env["res.partner"].create({"name": "Person"})
        post.write({"is_published": True, "author_id": author.id, "seo_name": "own", "tag_ids": [(5,)]})
        url = post.website_url
        answer = self.deliver({"title": "Second title"}).json()
        self.assertEqual(self.posts(), post)
        self.assertEqual((post.name, answer["status"]), ("Second title", "published"))
        self.assertEqual((post.author_id, post.website_url), (author, url))
        self.assertFalse(post.tag_ids)

    def test_a_repeated_delivery_writes_nothing(self):
        first = self.deliver(delivery_id="one").json()
        again = self.deliver({"title": "Other"}, delivery_id="one").json()
        self.assertEqual(first, again)
        self.assertEqual(self.posts().name, "First title")

    def test_makes_a_deleted_post_again(self):
        self.deliver()
        self.posts().unlink()
        self.deliver()
        self.assertEqual(len(self.posts()), 1)

    def test_a_test_event_writes_nothing(self):
        self.assertEqual(self.deliver(test=True).json(), {"ok": True, "test": True})
        self.assertFalse(self.posts())
        self.website.birchseek_blog_id = False
        answer = self.deliver(test=True)
        self.assertEqual(answer.status_code, 500)
        self.assertIn("Select a blog", answer.json()["error"])

    def test_an_error_answers_500_and_is_in_the_log(self):
        blog_post = type(self.env["blog.post"])
        with (
            patch.object(blog_post, "_birchseek_defaults", side_effect=ValueError("broken")),
            self.assertLogs("odoo.addons.birchseek_blog.controllers.deliver", "ERROR"),
        ):
            answer = self.deliver()
        self.assertEqual(answer.status_code, 500)
        self.assertEqual(answer.json()["error"], "Odoo could not save the article.")
        delivery = self.env["birchseek.delivery"].search([], limit=1)
        self.assertEqual((delivery.accepted, delivery.result), (False, "broken"))

    def test_the_page_has_the_structured_data(self):
        self.website.birchseek_publish = True
        self.deliver()
        page = self.url_open(self.posts().website_url).text
        head = page.partition("</head>")[0]
        self.assertIn("\\u003c/script\\u003e\\u003cb\\u003e", head)
        self.assertNotIn("</script><b>", page)

    def test_the_settings_do_not_show_the_secret(self):
        settings = self.env["res.config.settings"].create({"website_id": self.website.id})
        self.assertTrue(settings.birchseek_has_secret)
        self.assertNotIn(SECRET, str(settings.read()))
        settings.execute()
        self.assertEqual(self.website.birchseek_secret, SECRET)
        settings.birchseek_new_secret = " whsec_new "
        settings.execute()
        self.assertEqual(self.website.birchseek_secret, "whsec_new")
