# Odoo Apps Store

The rules were read on 2026-12-27: https://apps.odoo.com/apps/vendor-guidelines and
https://apps.odoo.com/apps/faq. "If your app requires external services to run, it should be clearly
advertised as such." The first screen of the description does this. A public repository may host only free
modules, and this one is free. So the store accepts it.

The store reads each field from the repository.

| Field | Value | Where it comes from |
| --- | --- | --- |
| Name | BirchSeek Blog | `__manifest__.py` |
| Technical name | birchseek_blog | Folder name |
| Summary | Receive SEO articles from BirchSeek as blog posts | `__manifest__.py` |
| Category | Website | `__manifest__.py` |
| License | LGPL-3 | `__manifest__.py` |
| Price | None | `__manifest__.py` has no price |
| Author, website | BirchSeek, https://birchseek.com | `__manifest__.py` |
| Support | contact@birchseek.com | `__manifest__.py` |
| Versions | 18.0.1.0.1, 19.0.1.0.1, 20.0.1.0.1 | One branch for each Odoo version |
| Depends | website_blog | `__manifest__.py` |
| Description | `static/description/index.html` | Bootstrap classes, no external link, only a mailto link |
| Icon | `static/description/icon.png` (256 x 256) | |
| Cover | `static/description/banner.png` (1120 x 560) | `images` in the manifest |
| Screenshot | `static/description/main_screenshot.png` (1440 x 900) | `images` in the manifest |

Privacy: the app sends no data about the database or the visitors to BirchSeek. The answer to a delivery has
the ID, the status and the address of the post. It downloads images from api.birchseek.com. It has no
tracking.

## Steps

1. Make an account at https://www.odoo.com and sign in at https://apps.odoo.com/apps/dashboard.
2. Accept the vendor agreement.
3. Click **Submit your repositories** and give one line for each version:

   ```
   ssh://git@github.com/birchseek/odoo.git#18.0
   ssh://git@github.com/birchseek/odoo.git#19.0
   ssh://git@github.com/birchseek/odoo.git#20.0
   ```

4. The repository is public. If the store asks for access, add the GitHub user `online-odoo` as a reader.
5. Click **Scan** and read the result. Publish the app for each version.

## Test without an account

```sh
git clone https://github.com/birchseek/integrations && cd integrations
node tools/deliver.mjs --url https://YOUR-SITE/birchseek/deliver --secret whsec_test --event article
```

Type the same secret in the settings first.

## Package

The store builds the package from the branch. For a manual upload:
`git archive --format=zip -o birchseek_blog.zip 19.0 birchseek_blog`
