from odoo import fields, models
from odoo.exceptions import UserError


class Website(models.Model):
    _inherit = "website"

    birchseek_secret = fields.Char(string="BirchSeek Signing Secret", groups="base.group_system", copy=False)
    birchseek_blog_id = fields.Many2one("blog.blog", string="Blog for BirchSeek Articles", ondelete="set null")
    birchseek_author_id = fields.Many2one("res.partner", string="Author of BirchSeek Articles", ondelete="set null")
    birchseek_tag_ids = fields.Many2many("blog.tag", string="Tags of BirchSeek Articles")
    birchseek_publish = fields.Boolean(string="Publish BirchSeek Articles at Once")

    def _birchseek_endpoint(self):
        self.ensure_one()
        # BirchSeek posts over https only.
        return self.get_base_url().replace("http://", "https://", 1).rstrip("/") + "/birchseek/deliver"

    def _birchseek_check(self):
        """Raise a UserError when the settings do not fit the website."""
        self.ensure_one()
        blog = self.birchseek_blog_id
        if not blog:
            raise UserError(self.env._("Select a blog in the BirchSeek settings of the website."))
        if blog.website_id and blog.website_id != self:
            raise UserError(self.env._("The blog in the BirchSeek settings is on another website."))

    def _birchseek_lang(self, locale):
        """The website language for a locale such as "en-US", or the default language."""
        self.ensure_one()
        code = locale.replace("-", "_")
        languages = self.language_ids
        language = languages.filtered(lambda lang: lang.code == code)
        language = language or languages.filtered(lambda lang: lang.code.split("_")[0] == code.split("_")[0])
        return language[:1] or self.default_lang_id
