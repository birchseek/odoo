# BirchSeek for Odoo

Receives articles from [BirchSeek](https://birchseek.com) and saves them as blog posts of an Odoo website.
BirchSeek writes SEO articles and checks each claim against its source. Article delivery needs a paid
BirchSeek plan.

Odoo 18, 19 and 20, Community and Enterprise. Your site must use https. Each version has its own branch:
`18.0`, `19.0` and `20.0`. The module needs the **Blog** app (`website_blog`).

## Install

On Odoo.sh or your own server:

1. Put the folder `birchseek_blog` of the branch for your version in your addons folder. On Odoo.sh, add
   this repository as a submodule.
2. In **Apps**, click **Update Apps List** and activate **BirchSeek Blog**.
3. Open **Website > Configuration > Settings > BirchSeek** and copy the endpoint URL.
4. In BirchSeek, add a **Webhook** connector with that URL. BirchSeek shows a signing secret.
5. In Odoo, paste the secret, select a blog and save.
6. In BirchSeek, click **Send a test**.

Odoo Online does not accept modules like this one. Use the connector there, see below. Each website of a
database has its own settings.

On a server with more than one database, Odoo must know the database from the host name (`dbfilter`).
Without this, the endpoint answers `404`.

## What it saves

| BirchSeek | Blog post |
| --- | --- |
| Title | Title |
| Address | SEO name. Odoo adds the post ID |
| Text, tables, images | Content |
| YouTube video | A video block of the website editor |
| Excerpt | Teaser |
| Featured image | Cover image, and the image for social networks |
| SEO title and description | SEO title, SEO description |
| Tags | Tags. A tag that does not exist is made |
| Publish date | Publishing date |
| Language | The language of the website that matches, or its default language |
| Structured data | JSON-LD in the head of the page. In Odoo 20 it replaces the data that Odoo makes for the post |

The text from BirchSeek starts with the title as an h1. The module takes this heading out, because the
page already has the title. It keeps a different h1.

Images become public attachments of the website.

New posts are unpublished. Turn on **Publish at once** to change this. The author is the contact in the
settings, or your company.

## Updates of an article

BirchSeek sends an article again after a refresh. The module then replaces the title, the content, the
teaser, the cover image, the SEO fields and the structured data. It keeps the status, the blog, the author,
the tags, the date, the address and the other cover options. When you delete the post, the next delivery
makes it again. An archived post stays archived.

## This module or the Odoo connector

BirchSeek also has an [Odoo connector](https://birchseek.com/docs/odoo/) that writes through the external
API. Use one of the two for a website.

Use this module when:

- You do not want to give an API key to an external service. BirchSeek gets no access to your database.
- Your Odoo.sh plan has no external API, or you do not want to renew a key each three months.

Use the connector when:

- You use Odoo Online with the Custom plan. Odoo Online does not accept modules like this one.
- The database runs Odoo 16 or 17.

## Security

- A request needs a valid HMAC-SHA256 signature that is not older than 5 minutes.
- Odoo's sanitizer cleans the text. Only YouTube players from `www.youtube-nocookie.com` stay.
- The module downloads images from `api.birchseek.com` only: https, no redirects, 10 MB at most, and only
  WebP, PNG, JPEG, GIF or AVIF. It makes no other external request.
- Only administrators can read the signing secret, and the settings page does not show it.

## Problems

**Last Delivery** in the settings shows the result of the last article. The details are in the Odoo log.

- `401`: the secret is not the one of this connector, or the clock of the server is wrong.
- `404`: the module is not installed in the database of this host name.
- The endpoint URL shows a wrong host: set the domain of the website, or the system parameter
  `web.base.url`.
- An image still has an `api.birchseek.com` address: the copy failed. The next delivery tries again.

## Development

```sh
odoo -d test -i birchseek_blog --test-tags /birchseek_blog --stop-after-init
ruff check . && ruff format --check .
pylint --rcfile=.pylintrc birchseek_blog
```

To send a signed article to your site, use `tools/deliver.mjs` of
[birchseek/integrations](https://github.com/birchseek/integrations).

For a release, change the version in `__manifest__.py` and `controllers/deliver.py`.

Mail security reports to contact@birchseek.com. Do not open a public issue.

LGPL-3.
