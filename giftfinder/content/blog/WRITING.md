# Writing and translating a giftdetect.com blog article

The format is in README.md (same folder). This file is the brief for whoever writes a new
article (the daily job writes three a day, see "The daily three") and for its translations.

## A new article (English first, content/blog/en/<id>.md)

* Pick a topic that no existing article covers (`ls content/blog/en`) and that people will
  search for in the coming four to eight weeks: the next gift occasion from another angle
  (for a group of people, a budget, last-minute, experiences instead of things), a season, or
  an evergreen question about giving. `id` and `slug`: lowercase ASCII with hyphens, the
  English search phrase.
* 900-1200 words. An intro of 2-3 sentences (it is also the teaser), then 5-8 `##` sections,
  `###` where it helps. Warm, concrete, a little playful, no fluff, no "in today's world",
  no em dashes, no emoji in the text. US spelling.
* Useful for someone choosing a gift: ideas by product type (never brands), for different
  budgets or relationships, and what tends to miss. No invented statistics, studies, brands
  or prices. If you state a fact about a custom or a date, be sure of it or leave it out.
* At least 3 `[[search ...]]` buttons (one in the first half, one near the end) with filters
  that fit the section; only the keys and ids README.md lists (`app/taxonomy.py` has the ids).
  `max` in an English article is in US dollars.
* 3-4 links to other articles with `[text](blog:<id>)`, only to ids that exist.
* End with `## FAQ` and three `###` questions (each ending in "?") with a short answer.
* Front matter: `id`, `slug`, `title` (at most 65 characters), `description` (120-160
  characters), `date` (today, YYYY-MM-DD), `search` (the main filter: it decides the big
  button and the eight products shown under the article), `emoji` (one emoji for its label), `art` (the drawing on its cover when it has
  no photo; one of the motifs in `scripts/art.py`: gift, tree, heart, cake, teddy, house, cap, cup,
  plane, plant, paw, gamepad, books, flowers, rings, globe, piggy, lantern, sun, envelope,
  headphones, dice, news, food, briefcase, question, santa, doll).

## Translations (content/blog/<lang>/<id>.md, same file name)

Languages: de, nl, fr, pl, it, es (Spain), sv, fi, da, pt (Brazil), ro, tr (Turkish; written
and kept complete, but only built once Türkiye is in ACTIVE_COUNTRIES).

* A natural rewrite as a native lifestyle writer would put it, not word for word; same
  sections, same facts, about the same length. Use the form of address of the language's
  existing articles. Local date format; holidays that only exist in the US become the
  country's own where the text allows. No em dashes.
* Keep `id`, `date`, `emoji`, `art`, `kind`, `sources` and the keys and values of `search`. Translate `title` (at most
  65 characters) and `description` (120-160). `slug`: the phrase people search for in the
  language, lowercase ASCII with hyphens (ä->ae, ö->oe, ü->ue, ß->ss, é->e, ł->l, å->a ...),
  unique within the language.
* `[[search ... | Button]]`: keep everything before the `|`, translate the button. The one
  exception is `max`: it is a price in the currency of the language's main country, so scale
  it (EUR as USD; DKK and SEK x10; PLN x4; RON and BRL x5; TRY x40) and name the same figure on the
  button.
* `[text](blog:<id>)`: keep the `(blog:<id>)` part and the order, translate the text.
* Keep `## FAQ` with three `###` questions ending in "?".

`python3 -m pytest tests/test_blog.py` checks that every language has every article with the
same filters and links. Languages in PAUSED (scripts/blog_pages.py; now ro and tr) get no new
translations: their earlier articles stay published, new ones exist in the other languages only.

## A news article (`kind: news`)

The blog's news section retells real, current news about giving and gift shopping: what is
selling this season, a retail or toy-fair announcement, a survey by a named institution, a
new tradition or record, delivery deadlines, a notable product launch. Everything above
applies, plus:

* Research on the web first. Only news from roughly the last two weeks that at least two
  independent, established sources report (news agencies, national newspapers, trade press,
  the institution's own release). Open the pages and read them; do not rely on snippets.
* Write your own article in your own words and structure: what happened, why it matters to
  someone buying a present, and what to do with it. Name who said what ("according to ...").
  Never copy or closely paraphrase a source's sentences, no quotes longer than a few words.
  Every figure, date and name must be in your sources; if sources disagree, say so or leave it
  out. No speculation presented as fact. Nothing about living private persons, no politics, no
  health claims.
* 600-900 words, 4-6 `##` sections, at least 2 `[[search ...]]` buttons, 2-3 `blog:` links, a
  short `## FAQ` with three questions.
* Front matter also has `kind: news` and `sources:` (the URLs you used, separated by spaces;
  kept for our records, not shown). `date` is today.
* A picture: find one photo on commons.wikimedia.org that shows the subject (not a logo, not
  a person's portrait) and run `.venv/bin/python scripts/blog_image.py <id> <its File: page
  URL>` from the giftfinder folder; it checks the license and stores the picture and credit.
  If it refuses, try another file; after three refusals go without (the page then shows our
  own illustration). Add `image_alt:` (one sentence describing the picture) when it worked.
  Never take a picture from any other site.

## The daily three

Every day the blog gets three new articles about giving around the world, each in every
language. They are dated articles: the blog index and the home pages show the newest first,
older ones move to the archive page. Per day:

* As many of the three as honestly possible are news (`kind: news`, section above): real
  stories of roughly the last two weeks, from different countries where you can, never one
  an existing article already covers.
* The rest are stories (no `kind`): one custom, festival, craft, object or piece of gift
  history from one country or culture, picked for the calendar where possible (a festival or
  season of the coming four weeks somewhere in the world). Not a topic an existing article
  already covers in depth (`ls content/blog/en`; the series of the first fifty guides cover
  countries broadly, a story goes deep on one thing). Research it on the web like news: at
  least two independent, reliable sources (encyclopedias, museums, cultural institutes,
  national tourism or government culture pages, established newspapers), opened and read.
  Every fact, date and name must be in them. 600-900 words, 4-6 `##` sections, at least 2
  `[[search ...]]` buttons, 2-3 `blog:` links, a `## FAQ` with three questions. Front matter
  has `sources:` like news (shown under the article), `date` today, `emoji` and `art`.
  `id`: `story-<slug>`; for news `news-<slug>`.
* The three of a day differ in country and in kind of topic (not three Christmas pieces).
* One of the three is, whenever an honest one can be found, from Denmark, Sweden, Finland or
  Norway, or about something readers there search for in the coming weeks (a Nordic custom,
  festival, craft or gift news). In the first week of Search Console data (December 2026) the
  Danish and Swedish pages earned over half of the blog's impressions, English and Dutch almost
  none. Not at the price of a weak or unverified article: then the day has no Nordic piece.
* Pictures as for news (Wikimedia Commons through `scripts/blog_image.py`, else `art:`).
* Fewer than three is fine and better than a weak or unverified article; none on a day when
  web search does not work.

