import json

from odoo import api, fields, models

from ..tools.body import prepare_body


class BlogPost(models.Model):
    _inherit = "blog.post"

    birchseek_article_id = fields.Char(string="BirchSeek Article ID", copy=False, readonly=True)
    birchseek_json_ld = fields.Text(string="BirchSeek Structured Data", copy=False, readonly=True)

    _birchseek_article_unique = models.UniqueIndex("(birchseek_article_id) WHERE birchseek_article_id IS NOT NULL")

    @api.model
    def _birchseek_save(self, website, article):
        """Create or update the post of an article, and give the answer for BirchSeek."""
        website._birchseek_check()
        language = website._birchseek_lang(article.locale)
        posts = self.with_context(lang=language.code, active_test=False)
        post = posts.search([("birchseek_article_id", "=", article.id)], limit=1)
        copy_image = self.env["ir.attachment"]._birchseek_copier(website, article.image_hashes)
        cover_url = copy_image(article.image_url, article.image_alt) or article.image_url
        values = self._birchseek_content(article, copy_image)
        if cover_url:
            values["website_meta_og_img"] = cover_url
            values["cover_properties"] = post._birchseek_cover(cover_url)
        if post:
            post.write(values)
        else:
            post = posts.create({**self._birchseek_defaults(website, article), **values})
            # Odoo tells the followers of the blog only about a post that has no date yet.
            post.published_date = article.published_at
        return {
            "id": str(post.id),
            "status": "published" if post._birchseek_is_public() else "draft",
            "url": post._birchseek_url(website, language),
        }

    @api.model
    def _birchseek_content(self, article, copy_image):
        """What each delivery replaces."""
        return {
            "name": article.title,
            "teaser_manual": article.excerpt,
            "content": prepare_body(article.html, copy_image),
            "website_meta_title": article.seo_title,
            "website_meta_description": article.seo_description,
            "birchseek_json_ld": article.json_ld,
        }

    @api.model
    def _birchseek_defaults(self, website, article):
        """What only a new post gets, so that an update keeps what a person set."""
        tags = website.birchseek_tag_ids | self.env["blog.tag"]._birchseek_find_or_create(article.tags)
        return {
            "birchseek_article_id": article.id,
            "blog_id": website.birchseek_blog_id.id,
            "author_id": (website.birchseek_author_id or website.company_id.partner_id).id,
            "tag_ids": [fields.Command.set(tags.ids)],
            "seo_name": article.slug,
            "is_published": website.birchseek_publish,
        }

    def _birchseek_cover(self, url):
        """Change the image of the cover and keep its other options."""
        properties = json.loads(self.cover_properties) if self else self._default_cover_properties()
        if not self:
            # The website editor adds this class to a post that has a cover image.
            properties.update(opacity="0.4", resize_class="o_record_has_cover o_half_screen_height")
        return json.dumps({**properties, "background-image": f"url('{url}')"})

    def _get_jsonld_dict(self, is_detail_page=False):
        """Print the structured data of the article in place of the data that Odoo makes for the post."""
        schemas = super()._get_jsonld_dict(is_detail_page)
        json_ld = is_detail_page and self.sudo().birchseek_json_ld
        if not json_ld:
            return schemas
        article = json.loads(json_ld)
        nodes = article.get("@graph") or [{key: value for key, value in article.items() if key != "@context"}]
        return [schema for schema in schemas if schema.get("@type") != "BlogPosting"] + nodes

    def _birchseek_is_public(self):
        self.ensure_one()
        return self.active and self.is_published

    def _birchseek_url(self, website, language):
        self.ensure_one()
        prefix = "" if language == website.default_lang_id else f"/{language.url_code}"
        return website.get_base_url().rstrip("/") + prefix + self.website_url


class BlogTag(models.Model):
    _inherit = "blog.tag"

    @api.model
    def _birchseek_find_or_create(self, names):
        tags = self.browse()
        for name in names:
            tags |= self.search([("name", "=ilike", name)], limit=1) or self.create({"name": name})
        return tags
