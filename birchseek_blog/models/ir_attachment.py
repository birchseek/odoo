import logging
import time

import requests

from odoo import api, models

from ..tools.image import TOTAL_SECONDS, TYPES, ImageError, download_image, is_allowed_url

_logger = logging.getLogger(__name__)


class IrAttachment(models.Model):
    _inherit = "ir.attachment"

    @api.model
    def _birchseek_copier(self, website, hashes):
        """Give a function that copies a BirchSeek image to a public attachment.

        The function takes the URL and the alt text. It gives the address of the copy, or None when the URL is not a
        BirchSeek image or the copy failed.
        """
        deadline = time.monotonic() + TOTAL_SECONDS

        def copy(url, alt):
            if not is_allowed_url(url):
                return None
            attachment = self._birchseek_find(website, hashes.get(url))
            if not attachment:
                try:
                    content, extension, sha256 = download_image(url, deadline)
                except (requests.RequestException, ImageError) as error:
                    _logger.warning("BirchSeek could not copy the image %s: %s", url, error)
                    return None
                attachment = self._birchseek_find(website, sha256) or self.create(
                    {
                        "name": f"{sha256}.{extension}",
                        "description": alt,
                        "raw": content,
                        "public": True,
                        "res_model": "ir.ui.view",
                        "website_id": website.id,
                    }
                )
            return f"/web/image/{attachment.id}/{attachment.name}"

        return copy

    def _birchseek_find(self, website, sha256):
        if not sha256:
            return self.browse()
        names = [f"{sha256}.{extension}" for extension in TYPES]
        return self.search([("name", "in", names), ("public", "=", True), ("website_id", "=", website.id)], limit=1)
