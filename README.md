# Field Notes: blog and photo portfolio

## Writing a post (the 30-second version)

1. Make a new file in `posts/` named with today's date and a few words:
   `posts/2026-12-03-ferry-to-naxos.md`
2. Write:
   ```
   # Ferry to Naxos

   The sea was flat as glass and nobody on deck said a word for an hour.
   ```
3. Commit and push. The post is live about a minute later, with a banner illustration, date, reading time,
   a place in the post list, and links to the posts before and after it.

You can do this from your phone: on github.com (or the GitHub app) open the `posts` folder → **Add file → Create new file**,
type the name and the text, and press **Commit**.

### Optional extras

Put a small block at the very top of the post when you want more control:

```
---
title: Ferry to Naxos
place: Greece               # shown above the title, and picks a Greek illustration automatically
banner: greece-santorini    # choose the banner yourself (names below), or "none"
summary: One line for the home page, otherwise the first paragraph is used
draft: yes                  # keeps it off the site until you delete this line
---
```

Inside a post, put either of these on a line of its own:

| You type | You get |
|---|---|
| `{photo DSC02415}` | that photo from your gallery, with lens and settings underneath |
| `{art finland-aurora}` | an illustration as a pause between paragraphs |

Everything else is ordinary Markdown: blank line between paragraphs, `## Heading`, `> quote`, `*italic*`, `**bold**`, `[link](https://…)`.

### Illustrations you can use as banners

`finland-lakeland` · `finland-aurora` · `greece-santorini` · `greece-temple` · `india-kerala` · `india-varanasi` ·
`lisbon-rooftops` · `dusk-mountains` · `calm-sea` · `balcony-leaves` · `desk-notebook` · `desert-dunes` · `mountain-lake` · `foggy-oak`

With no `banner:` the site picks one: from the matching country if you set `place:`, otherwise from all of them.
The choice is fixed per post, so it won't change between visits. Every banner is labelled "illustration" so readers
never mistake it for one of your photos.

To add more illustrations, drop an `.svg` into `art/` and add a line for it to `art/art.json`. `focus` says which part
stays in view when it's cropped into a wide banner, and `focus_strip` does the same for the thin breaks in the post list.

## Adding photos

On the site every photo first shows as an **illustration of itself**; visitors click to flip the card and see the real photo
(click again for it large). The real photo only downloads when a card is flipped, so the gallery stays fast.
Each photo's illustration is named in `photos/captions.json` (`"art": "dandelion"` → `art/photos/dandelion.svg`).
A photo without one simply shows as a photo. The 12 current photos are crops from an Instagram screenshot (357 px wide);
replace them with full-size originals using the same file names and everything else stays connected.
New illustrations are drawn by `../illustrations/draw_photo_art.py`, or ask Claude.


1. Export full-size JPEGs (keep the metadata) into `photos/originals/`.
2. Run `python3 tools/build_photos.py`, fill in titles and categories in `photos/captions.json`, run it again.
3. Commit and push.

The script turns portrait shots upright, makes web-size copies (about 300 KB instead of 10 MB) and strips all
metadata from them, **including GPS location**. The camera settings are kept in the gallery data so they still
show. Originals stay on your computer: `photos/originals/` is never uploaded.

Delete the nine sample photos (`DSC0*.JPG`) and their entries in `captions.json` before going live. They're
illustrations with made-up camera settings, for testing only.

## Previewing on your computer (optional)

```
pip install -r tools/requirements.txt     # once
python3 tools/build_site.py               # builds into _site/
```
Then open `_site/index.html` in a browser. Add `--drafts` to see drafts too.
The builder prints a note if something's off, like a banner name that doesn't exist.

## How the site is put together

```
posts/            your writing, one Markdown file per post
art/              illustrations + art.json (titles, crops, country)
photos/           captions.json, generated large/ and thumb/ copies (originals/ stays local)
templates/        page layouts: home, post, photos, about, 404
assets/           style.css (colours and fonts at the top), site.js, gallery.js, photos.js
config.toml       site name, your handle, domain, how often illustrations appear in the post list
tools/            build_site.py (the website), build_photos.py (the photos)
.github/workflows/deploy.yml   GitHub builds and publishes the site on every push
```

`_site/` is the finished website. It's rebuilt from scratch every time, so never edit it by hand.

## The look: "Safelight Glow"

Dark and calm by default, with a light **Paper** mode one click away.
Serif headlines (Instrument Serif), IBM Plex Sans for reading, JetBrains Mono for labels and camera settings.
Amber appears only on the headline phrase, link hover, keyboard focus and the active photo filter. A faint safelight
glow sits at the top of each page, and a small red lamp slowly fades in and out beside your name (it stays still for visitors whose
device asks for reduced motion). Colours, the glow and the lamp are all set at the top of `assets/style.css`.

**Illustrations on or off:** `illustrated = true` in `config.toml` gives the illustrated site; `false` gives photos only
(no banners, breaks or flip cards). `python3 tools/build_site.py --photos-only` builds a photos-only copy into `_site_photos/`
for comparing, without changing anything.

## Publishing (GitHub Pages, home.prabhatr.com)

This repository is `thyprabhat/myblog`; the live branch is `master`.

- Every push to `master` runs `.github/workflows/deploy.yml`, which builds the site with `tools/build_site.py`
  and publishes it. Progress shows under the repository's **Actions** tab, usually done in about a minute.
- One-time setting: **Settings → Pages → Source: GitHub Actions** (instead of the old Jekyll "Deploy from a branch").
- The domain lives in `CNAME` (`home.prabhatr.com`) and in Settings → Pages; neither needs changing.
- The previous Jekyll site is kept on the branch `old-jekyll-site`. To go back, set Pages to deploy from that branch.
- Sample posts written by Claude are marked `draft: yes` and are not published; delete them whenever you like.

Other looks we tried along the way are saved in `../archive/`.
