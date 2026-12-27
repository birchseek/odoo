==============
BirchSeek Blog
==============

Receives articles from `BirchSeek <https://birchseek.com>`_ and saves them as blog posts of an Odoo website.
BirchSeek writes SEO articles and checks each claim against its source. Article delivery needs a paid BirchSeek
plan.

Setup
=====

1. Install the module. It needs the Blog app.
2. Open *Website > Configuration > Settings > BirchSeek* and copy the endpoint URL.
3. In BirchSeek, add a *Webhook* connector with that URL. BirchSeek shows a signing secret.
4. In Odoo, paste the secret, select a blog and save.
5. In BirchSeek, click *Send a test*.

The full documentation is at https://github.com/birchseek/odoo.
