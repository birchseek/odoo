from lxml import html as lxml_html

from odoo.tests import BaseCase

from ..tools.body import prepare_body

VIDEO = '<iframe src="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ" title="A &amp; B" onload="x()"></iframe>'


def prepare(html, copy_image=lambda url, alt: None):
    return prepare_body(html, copy_image)


class TestBody(BaseCase):
    def test_uses_the_copy_of_an_image(self):
        asked = []

        def copy_image(url, alt):
            asked.append((url, alt))
            return "/web/image/1/a.webp"

        html = prepare(
            '<p><img src="https://api.birchseek.com/m/a.webp?x=1&amp;y=2" alt="A &quot;b&quot;" /></p>', copy_image
        )
        self.assertEqual(asked, [("https://api.birchseek.com/m/a.webp?x=1&y=2", 'A "b"')])
        self.assertIn('src="/web/image/1/a.webp"', html)
        self.assertEqual(lxml_html.fromstring(html).find(".//img").get("alt"), 'A "b"')

    def test_keeps_the_youtube_player_only(self):
        html = prepare(
            f"<p>One</p>{VIDEO}<p>Two</p>"
            '<iframe src="https://example.com/embed/x"></iframe>'
            '<iframe src="https://www.youtube-nocookie.com.example.com/embed/x"></iframe>'
        )
        self.assertEqual(html.count("<iframe"), 1)
        self.assertIn('data-oe-expression="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ"', html)
        self.assertIn('title="A &amp; B"', html)
        self.assertNotIn("onload", html)
        self.assertNotIn("example.com", html)
        self.assertLess(html.index("One"), html.index("<iframe"))
        self.assertLess(html.index("<iframe"), html.index("Two"))

    def test_a_marker_in_the_article_is_not_a_video(self):
        self.assertNotIn("<iframe", prepare('<p id="x">birchseek-video-0</p>'))

    def test_takes_out_scripts(self):
        html = prepare('<p onclick="x()">Text <a href="javascript:x()">a</a></p><script>alert(1)</script><form></form>')
        for part in ("onclick", "javascript:", "<script", "<form"):
            self.assertNotIn(part, html)

    def test_keeps_tables_code_and_other_languages(self):
        html = prepare(
            "<table><thead><tr><th>Ä</th></tr></thead><tbody><tr><td>日本</td></tr></tbody></table>"
            "<pre><code>&lt;b&gt; &amp;&amp;</code></pre>"
        )
        for part in ("<th>Ä</th>", "<td>日本</td>", "<pre><code>&lt;b&gt; &amp;&amp;</code></pre>"):
            self.assertIn(part, html)
