import hashlib
import hmac

from odoo.tests import BaseCase

from ..tools.signature import is_valid_signature

SECRET = "whsec_test"
NOW = 1800000000
BODY = b'{"event":"ping"}'


def sign(time=NOW, secret=SECRET):
    return f"t={time},v1=" + hmac.new(secret.encode(), f"{time}.".encode() + BODY, hashlib.sha256).hexdigest()


class TestSignature(BaseCase):
    def test_accepts_five_minutes(self):
        for offset, expected in ((0, True), (-300, True), (300, True), (-301, False), (301, False)):
            with self.subTest(offset=offset):
                self.assertIs(is_valid_signature(sign(NOW + offset), BODY, SECRET, NOW), expected)

    def test_accepts_one_of_two_signatures(self):
        self.assertTrue(is_valid_signature(sign().replace("v1=", "v1=00,v1="), BODY, SECRET, NOW))

    def test_refuses_a_bad_header(self):
        for header in ("", "t,v1", f"t={NOW}", f"t={NOW},v1=é", "t=²,v1=00", sign().replace("v1", "v0")):
            with self.subTest(header=header):
                self.assertFalse(is_valid_signature(header, BODY, SECRET, NOW))

    def test_refuses_another_time_body_or_secret(self):
        self.assertFalse(is_valid_signature(sign().replace(str(NOW), str(NOW - 1)), BODY, SECRET, NOW))
        self.assertFalse(is_valid_signature(sign(), BODY + b" ", SECRET, NOW))
        self.assertFalse(is_valid_signature(sign(), BODY, "whsec_other", NOW))

    def test_refuses_each_request_without_a_saved_secret(self):
        self.assertFalse(is_valid_signature(sign(secret=""), BODY, "", NOW))
