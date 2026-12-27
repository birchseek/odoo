import json
import logging
import time

from odoo import SUPERUSER_ID, http
from odoo.exceptions import UserError
from odoo.http import request

from ..tools.article import Article, InvalidPayload
from ..tools.signature import is_valid_signature

_logger = logging.getLogger(__name__)

RECEIVER = "odoo/1.0.0"
MAX_BODY_BYTES = 10 * 1024 * 1024


class BirchSeekDeliver(http.Controller):
    """The public address that BirchSeek posts to.

    The rules are at https://birchseek.com/docs/webhook/
    """

    # No CSRF token and no user: the signature proves the sender.
    @http.route(
        "/birchseek/deliver",
        type="http",
        auth="public",
        website=True,
        multilang=False,
        sitemap=False,
        csrf=False,
        save_session=False,
    )
    def deliver(self, **_params):
        httprequest = request.httprequest
        if httprequest.method != "POST":
            return self._error(405, "Use POST.", {"Allow": "POST"})
        website = self._website()
        # A longer body is not read, and then its signature is wrong.
        is_too_long = (httprequest.content_length or 0) > MAX_BODY_BYTES
        body = b"" if is_too_long else httprequest.get_data()
        signature = httprequest.headers.get("X-BirchSeek-Signature", "")
        if not is_valid_signature(signature, body, website.birchseek_secret or "", time.time()):
            return self._error(401, "The signature is not valid.")
        try:
            payload = json.loads(body)
        except ValueError:
            return self._error(400, "The body is not valid JSON.")
        event = payload.get("event") if isinstance(payload, dict) else None
        if event == "ping":
            return self._answer(200, {"ok": True, "receiver": RECEIVER})
        if event != "article.published":
            return self._error(400, "The event is not known.")
        try:
            article = Article.from_payload(payload.get("article"))
        except InvalidPayload as error:
            return self._error(400, str(error))
        if payload.get("test") is True:
            return self._test(website)
        delivery_id = httprequest.headers.get("X-BirchSeek-Delivery-Id", "")
        return self._save(website, article, delivery_id)

    def _website(self):
        return request.env.website.with_user(SUPERUSER_ID)

    def _test(self, website):
        try:
            website._birchseek_check()
        except UserError as error:
            return self._error(500, str(error))
        return self._answer(200, {"ok": True, "test": True})

    def _save(self, website, article, delivery_id):
        deliveries = website.env["birchseek.delivery"]
        result = deliveries._find_result(website, delivery_id)
        if not result:
            try:
                with website.env.cr.savepoint():
                    result = website.env["blog.post"]._birchseek_save(website, article)
            except Exception as error:
                _logger.exception("BirchSeek could not save the article %s", article.id)
                deliveries._log(website, delivery_id, article.title, error=str(error))
                is_setup_error = isinstance(error, UserError)
                return self._error(500, str(error) if is_setup_error else "Odoo could not save the article.")
            deliveries._log(website, delivery_id, article.title, result=result)
        return self._answer(200, {"ok": True, **result})

    def _error(self, status, message, headers=None):
        return self._answer(status, {"ok": False, "error": message}, headers)

    def _answer(self, status, body, headers=None):
        return request.make_json_response(body, {"Cache-Control": "no-store", **(headers or {})}, status=status)
