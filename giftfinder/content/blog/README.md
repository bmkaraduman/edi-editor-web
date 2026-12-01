# giftdetect.com blog

One Markdown file per article and language: `content/blog/<lang>/<id>.md`. `id` is the
same in every language (it ties the translations together for hreflang); the URL uses the
language's own `slug`: `https://giftdetect.com/blog/<lang>/<slug>/`.
`scripts/export_static.py` turns them into static pages with the site's gift search bar on
top, and lists them in `sitemap-blog.xml`.

Languages: en, de, nl, fr, pl, it, es, sv, fi, da, pt (Brazil), ro — the languages of the
countries the site shows.

```markdown
---
id: christmas-gift-ideas
slug: weihnachtsgeschenke-ideen
title: Weihnachtsgeschenke 2026: 40 Ideen für die ganze Familie
description: Meta description, 140-160 characters, with the main search phrase.
date: 2026-11-12
search: occasion=christmas
---

Intro paragraph (the first paragraph is also the teaser on the blog index).

## A section heading

Text with **bold**, *italic* and [links](blog:gifts-for-dad).

- list item
- list item

1. numbered item

[[search occasion=christmas gender=female | Weihnachtsgeschenke für sie finden]]
```

* Front matter: `id`, `slug` (lowercase ASCII, hyphens), `title` (≤ 65 characters is ideal),
  `description` (140-160 characters), `date` (YYYY-MM-DD), `search` (the facets of the big
  search button under the article).
* Body: `##` / `###` headings, paragraphs, `-` and `1.` lists, `**bold**`, `*italic*`,
  `[text](url)` links. No HTML.
* Optional front matter: `emoji` (one emoji for the cover of an article that is not in
  `EMOJI` of `scripts/blog_pages.py`; the weekly articles use it). How to write and translate
  an article: WRITING.md.
* Optional front matter: `sources` (the URLs an article was researched from, for our records,
  not shown) and `image_alt` (the description of the article's picture in its language).
  A picture is `content/blog/img/<id>.jpg` with its author, license and source page in
  `content/blog/img/credits.json`; only freely licensed pictures (Wikimedia Commons: public
  domain, CC0, CC BY, CC BY-SA), always shown with the credit.
* `[[search key=value ... | Button text]]` on a line of its own is a button that opens the
  gift search with those filters. Keys: `gender` (female, male), `age` (baby, child, teen,
  young_adult, adult, senior), `occasion`, `personality` (up to 3, comma-separated),
  `category` (comma-separated), `max` (price ceiling in the local currency). Values are the
  ids from `app/taxonomy.py`.
* Links to other articles: `[text](blog:<id>)`; the export turns them into the same
  language's URL, so a translation keeps its links without knowing the other slugs.

## What the export adds

* The blog index groups the guides (gift guides, gifts by zodiac sign, gift customs around the
  world; `GROUPS` in `scripts/blog_pages.py`) and shows each with a cover: its picture when it
  has one, otherwise its emoji on a colour of its own.
* An article gets a contents row from its `##` headings and, under the text, eight products:
  what its `search` front matter finds in the language's main country (at most two per shop;
  articles with the same search get the next products). So `search` decides both the big
  button and the products; an empty `search` shows the country's general gift picks.
* `max` is a price in the currency of the language's main country (de 50 = 50 EUR,
  da 500 = 500 DKK), so a translation scales it and names the same figure on the button.
