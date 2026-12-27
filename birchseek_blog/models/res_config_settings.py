from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    birchseek_blog_id = fields.Many2one(related="website_id.birchseek_blog_id", readonly=False)
    birchseek_author_id = fields.Many2one(related="website_id.birchseek_author_id", readonly=False)
    birchseek_tag_ids = fields.Many2many(related="website_id.birchseek_tag_ids", readonly=False)
    birchseek_publish = fields.Boolean(related="website_id.birchseek_publish", readonly=False)
    birchseek_endpoint = fields.Char(string="Endpoint URL", compute="_compute_birchseek_state")
    birchseek_has_secret = fields.Boolean(compute="_compute_birchseek_state")
    birchseek_last_delivery = fields.Char(string="Last Delivery", compute="_compute_birchseek_state")
    # The form never gets the saved secret.
    birchseek_new_secret = fields.Char(string="Signing Secret", store=False)

    @api.depends("website_id")
    def _compute_birchseek_state(self):
        for settings in self:
            website = settings.website_id
            delivery = self.env["birchseek.delivery"].sudo().search([("website_id", "=", website.id)], limit=1)
            settings.birchseek_endpoint = website and website._birchseek_endpoint()
            settings.birchseek_has_secret = bool(website.sudo().birchseek_secret)
            settings.birchseek_last_delivery = delivery and delivery._describe()

    def set_values(self):
        result = super().set_values()
        if self.birchseek_new_secret and self.website_id:
            self.website_id.birchseek_secret = self.birchseek_new_secret.strip()
        return result
