import json

from odoo import api, fields, models

KEEP = 100


class BirchSeekDelivery(models.Model):
    """The last deliveries.

    They answer a repeated delivery with the same result, and show the last one in the settings.
    """

    _name = "birchseek.delivery"
    _description = "BirchSeek Delivery"
    _order = "id desc"
    _rec_name = "title"

    website_id = fields.Many2one("website", required=True, ondelete="cascade", index=True)
    delivery_id = fields.Char(index=True)
    title = fields.Char()
    accepted = fields.Boolean()
    # The answer as JSON, or the error
    result = fields.Text()

    @api.model
    def _find_result(self, website, delivery_id):
        if not delivery_id:
            return None
        delivery = self.search(
            [("website_id", "=", website.id), ("delivery_id", "=", delivery_id), ("accepted", "=", True)], limit=1
        )
        return json.loads(delivery.result) if delivery else None

    @api.model
    def _log(self, website, delivery_id, title, result=None, error=None):
        self.create(
            {
                "website_id": website.id,
                "delivery_id": delivery_id,
                "title": title,
                "accepted": error is None,
                "result": json.dumps(result) if error is None else error,
            }
        )
        self.search([("website_id", "=", website.id)], offset=KEEP).unlink()

    def _describe(self):
        """One line for the settings page."""
        self.ensure_one()
        time = fields.Datetime.context_timestamp(self, self.create_date).strftime("%Y-%m-%d %H:%M")
        if not self.accepted:
            result = self.env._("Failed: %s", self.result)
        elif json.loads(self.result)["status"] == "published":
            result = self.env._("Published.")
        else:
            result = self.env._("Saved as unpublished.")
        return f"{time}, {self.title}. {result}"
