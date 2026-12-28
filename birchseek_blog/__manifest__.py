{
    "name": "BirchSeek Blog",
    "summary": "Receive SEO articles from BirchSeek as blog posts",
    "version": "18.0.1.0.1",
    "category": "Website/Website",
    "author": "BirchSeek",
    "website": "https://birchseek.com",
    "support": "contact@birchseek.com",
    "license": "LGPL-3",
    "depends": ["website_blog"],
    "external_dependencies": {"python": ["lxml", "requests"]},
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_settings_views.xml",
        "views/website_templates.xml",
    ],
    "images": [
        "static/description/banner.png",
        "static/description/main_screenshot.png",
    ],
}
