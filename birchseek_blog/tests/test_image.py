from odoo.tests import BaseCase

from ..tools.image import image_extension, is_allowed_url


class TestImage(BaseCase):
    def test_allows_the_birchseek_host_only(self):
        self.assertTrue(is_allowed_url("https://api.birchseek.com/m/a.webp"))
        for url in (
            "http://api.birchseek.com/m/a.webp",
            "https://api.birchseek.com:8443/m/a.webp",
            "https://user@api.birchseek.com/m/a.webp",
            "https://api.birchseek.com@example.com/a.webp",
            "https://api.birchseek.com.example.com/a.webp",
            "https://[broken/",
            "file:///etc/passwd",
            "",
        ):
            with self.subTest(url=url):
                self.assertFalse(is_allowed_url(url))

    def test_reads_the_type_from_the_bytes(self):
        self.assertEqual(image_extension(b"RIFF0000WEBPVP8 "), "webp")
        self.assertEqual(image_extension(b"0000ftypavif"), "avif")
        self.assertEqual(image_extension(b"\x89PNG\r\n"), "png")
        self.assertIsNone(image_extension(b"<svg xmlns="))
        self.assertIsNone(image_extension(b""))
