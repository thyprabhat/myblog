#!/usr/bin/env python3
"""
Build the website into _site/.

Posts are plain Markdown files in posts/, named  YYYY-MM-DD-some-title.md
The quickest possible post is just:

    # Ferry to Naxos
    The sea was flat as glass and ...

Optional settings go in a small block at the very top:

    ---
    title: Ferry to Naxos
    place: Greece            # also picks a Greek illustration if no banner is set
    banner: greece-santorini # any name from art/art.json, or "none"
    lang: hi                 # if the post is in another language (here Hindi)
    old_url: /posts/2020/... # its address on a previous site; that address will forward here
    summary: One line for the home page (otherwise the first paragraph is used)
    draft: yes               # keeps it off the site until you remove this line
    ---

Inside a post, put either of these on a line of its own:
    {photo DSC02415}         a photo from the gallery, with its camera settings underneath
    {art finland-aurora}     an illustration as a break between paragraphs

Usage (from the site folder):
    pip install -r tools/requirements.txt    # once
    python3 tools/build_site.py              # then open _site/index.html
    python3 tools/build_site.py --drafts     # include drafts, for previewing
    python3 tools/build_site.py --photos-only   # a copy with no illustrations, built into _site_photos/
"""
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

try:
    import markdown
    from jinja2 import Environment, FileSystemLoader, select_autoescape
except ImportError:
    sys.exit("Missing packages. Run:  pip install -r tools/requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
ILLUSTRATED = True      # post banners and list breaks: config.toml "illustrated" (off with --photos-only)
FLIP_PHOTOS = False     # photos shown as flip cards: config.toml "flip_photos" (off with --photos-only)
STATIC = ["assets", "art", "photos/large", "photos/thumb"]
NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)\.md$")
FRONT = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", re.S)
SHORTCODE = re.compile(r"^[ \t]*\{(photo|art)[ \t]+([\w.-]+)\}[ \t]*$", re.M | re.I)
warnings = []


def warn(msg):
    warnings.append(msg)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def summarize(html_text, limit=180):
    m = re.search(r"<p>(.*?)</p>", html_text, re.S)
    text = " ".join(strip_tags(m.group(1) if m else html_text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"


def load_json(path, default):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def photo_figure(photo, root):
    """A photo inside a post: shows its illustration, flips to the real photo when clicked."""
    settings = " · ".join(x for x in [
        photo.get("focal"), photo.get("aperture"),
        photo.get("shutter") and photo["shutter"] + "s",
        photo.get("iso") and f"ISO {photo['iso']}"] if x)
    tall = " tall" if photo["h"] > photo["w"] else ""
    title = html.escape(photo["title"])
    r = f'{photo["w"] / photo["h"]:.4f}'
    real = (f'<img data-src="{root}{photo["large"]}" alt="{title}" width="{photo["w"]}" height="{photo["h"]}">')
    caption = f'<figcaption><span>{title}</span><span>{html.escape(settings)}</span></figcaption>'
    if not photo.get("art") or not FLIP_PHOTOS:
        return (f'<figure class="photo{tall}"><a href="{root}photos.html#{photo["id"]}">' + real.replace("data-src", "src").replace("<img", '<img loading="lazy"')
                + '</a>' + caption + '</figure>')
    return (f'<figure class="photo-flip{tall}"><button type="button" class="flip" data-toggle style="--r:{r}" aria-label="{title}, illustrated. Reveal the photo">'
            f'<span class="flip-inner"><span class="face front"><img src="{root}{photo["art"]}" alt="" width="1200" height="1600" loading="lazy">'
            f'<span class="hint" aria-hidden="true">↻ reveal photo</span></span><span class="face back">{real}</span></span></button>{caption}</figure>')


def art_figure(a, root):
    return (f'<figure class="art-break"><img src="{root}art/{a["id"]}.svg" alt="{html.escape(a["alt"])}" width="1500" height="1000" '
            f'style="object-position: {a.get("focus_strip") or a.get("focus") or "center"}" loading="lazy"><figcaption>{html.escape(a["title"].lower())}</figcaption></figure>')


def pick_art(meta, slug, arts, by_id):
    choice = meta.get("banner", "").strip().lower()
    if choice in ("none", "no", "off"):
        return None
    if choice:
        if choice in by_id:
            return by_id[choice]
        warn(f"{slug}: banner '{choice}' isn't in art/art.json, picking one automatically")
    pool = arts
    place = meta.get("place", "").strip().lower()
    if place:
        matches = [a for a in arts if a.get("place", "").lower() == place or a["id"].startswith(place)]
        pool = matches or arts
    return pool[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(pool)] if pool else None


def read_post(path, cfg, arts, by_id, photos, include_drafts):
    m = NAME.match(path.name)
    if not m:
        warn(f"{path.name}: skipped, the name must look like 2026-12-03-my-title.md")
        return None
    date, slug = m.groups()
    try:
        dt.date.fromisoformat(date)
    except ValueError:
        warn(f"{path.name}: skipped, {date} isn't a real date")
        return None
    text = path.read_text("utf-8").replace("\r\n", "\n")
    meta, body = {}, text
    fm = FRONT.match(text)
    if fm:
        for line in fm.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                v = v.split(" #", 1)[0].strip().strip('"').strip("'")
                meta[k.strip().lower()] = v
        body = text[fm.end():]
    if meta.get("draft", "").lower() in ("yes", "true", "1") and not include_drafts:
        return None
    title = meta.get("title")
    if not title:
        h = re.match(r"\s*#\s+(.+)\n", body)
        if h:
            title, body = h.group(1).strip(), body[h.end():]
        else:
            title = slug.replace("-", " ").capitalize()

    def expand(sc):
        kind, key = sc.group(1).lower(), sc.group(2)
        if kind == "photo":
            p = photos.get(key.lower())
            if p:
                return "\n\n" + photo_figure(p, "../") + "\n\n"
            warn(f"{path.name}: no photo called {key} (run tools/build_photos.py after adding it)")
        else:
            if not ILLUSTRATED:
                return ""
            a = by_id.get(key.lower())
            if a:
                return "\n\n" + art_figure(a, "../") + "\n\n"
            warn(f"{path.name}: no illustration called {key} in art/art.json")
        return sc.group(0)

    body = SHORTCODE.sub(expand, body)
    html_text = markdown.markdown(body, extensions=["extra", "smarty", "sane_lists"], output_format="html")
    words = len(strip_tags(html_text).split())
    return {
        "slug": slug, "date": date, "title": title, "html": html_text,
        "place": meta.get("place", ""),
        "summary": meta.get("summary") or summarize(html_text),
        "minutes": max(1, round(words / cfg.get("words_per_minute", 200))),
        "art": pick_art(meta, slug, arts, by_id) if ILLUSTRATED else None,
        "draft": meta.get("draft", "").lower() in ("yes", "true", "1"),
        "lang": meta.get("lang", ""),
        "old_url": meta.get("old_url", ""),
    }


def group_posts(posts, every, arts, avoid=()):
    """Split the post list into runs of `every`, with an illustration between runs that
    doesn't repeat a banner from the posts right around it."""
    groups, cursor, last = [], 0, None
    chunks = [posts[i:i + every] for i in range(0, len(posts), every)]
    for n, chunk in enumerate(chunks):
        art = None
        if n < len(chunks) - 1 and arts:
            nearby = {p["art"]["id"] for p in chunk + chunks[n + 1] if p["art"]}
            for _ in range(len(arts)):
                cand = arts[cursor % len(arts)]
                cursor += 1
                if cand["id"] not in nearby and cand["id"] != last and cand["id"] not in avoid:
                    art = cand
                    break
            last = art["id"] if art else None
        groups.append({"posts": chunk, "art": art})
    return groups


def write_redirect(old_url, slug):
    """Leave a forwarding page at a post's old address, so existing links and bookmarks keep working."""
    parts = [p for p in old_url.strip("/").split("/") if p and p not in (".", "..")]
    if not parts:
        return
    dest = OUT.joinpath(*parts) / "index.html"
    if dest.exists():
        warn(f"old address {old_url} clashes with another page; no redirect written")
        return
    target = "../" * len(parts) + f"posts/{slug}.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{target}">'
                    f'<meta http-equiv="refresh" content="0; url={target}"><meta name="robots" content="noindex">'
                    f'<p>This post has moved: <a href="{target}">{target}</a></p>\n', "utf-8")


def rss(posts, cfg):
    base = cfg.get("url", "").rstrip("/")
    def link(p): return f"{base}/posts/{p['slug']}.html" if base else f"posts/{p['slug']}.html"
    items = "".join(
        f"<item><title>{html.escape(p['title'])}</title><link>{link(p)}</link><guid>{link(p)}</guid>"
        f"<pubDate>{dt.datetime.fromisoformat(p['date']).strftime('%a, %d %b %Y 12:00:00 +0000')}</pubDate>"
        f"<description>{html.escape(p['html'])}</description></item>" for p in posts[:30])
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<rss version="2.0"><channel>'
            f"<title>{html.escape(cfg['title'])}</title><link>{base or '/'}</link>"
            f"<description>{html.escape(cfg.get('description', ''))}</description>{items}</channel></rss>\n")


def main():
    global OUT, ILLUSTRATED, FLIP_PHOTOS
    include_drafts = "--drafts" in sys.argv
    cfg = tomllib.loads((ROOT / "config.toml").read_text("utf-8"))
    ILLUSTRATED = bool(cfg.get("illustrated", True))
    FLIP_PHOTOS = bool(cfg.get("flip_photos", False))
    if "--photos-only" in sys.argv:
        ILLUSTRATED, FLIP_PHOTOS, OUT = False, False, ROOT / "_site_photos"
    cfg["illustrated"], cfg["flip_photos"] = ILLUSTRATED, FLIP_PHOTOS
    arts = load_json(ROOT / "art" / "art.json", [])
    by_id = {a["id"]: a for a in arts}
    photos = {p["id"]: p for p in load_json(ROOT / "photos" / "photos.json", [])}

    posts = [p for p in (read_post(f, cfg, arts, by_id, photos, include_drafts)
                         for f in sorted((ROOT / "posts").glob("*.md"))) if p]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    seen = set()
    for p in posts:
        if p["slug"] in seen:
            warn(f"two posts are called '{p['slug']}'; give one a different name")
        seen.add(p["slug"])
    for i, p in enumerate(posts):
        p["newer"] = posts[i - 1] if i > 0 else None
        p["older"] = posts[i + 1] if i + 1 < len(posts) else None

    if OUT.exists():
        shutil.rmtree(OUT)
    for d in STATIC:
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, OUT / d)
    (OUT / "posts").mkdir(parents=True, exist_ok=True)
    if (ROOT / "CNAME").exists():          # keeps the custom domain with the published site
        shutil.copy(ROOT / "CNAME", OUT / "CNAME")

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]),
                      trim_blocks=False, lstrip_blocks=False)
    common = {"site": cfg, "year": dt.date.today().year}

    def render(template, dest, **ctx):
        (OUT / dest).write_text(env.get_template(template).render(**common, **ctx), "utf-8")

    render("home.html", "index.html", root="", nav="posts", latest=posts[0] if posts else None,
           groups=group_posts(posts[1:], int(cfg.get("break_every", 3)), arts if ILLUSTRATED else [],
                              avoid={posts[0]["art"]["id"]} if posts and posts[0]["art"] else set()))
    render("photos.html", "photos.html", root="", nav="photos")
    render("about.html", "about.html", root="", nav="about")
    render("404.html", "404.html", root="/", nav="", art=by_id.get("foggy-oak") if ILLUSTRATED else None)
    for p in posts:
        render("post.html", f"posts/{p['slug']}.html", root="../", nav="posts", post=p)
        if p["old_url"]:
            write_redirect(p["old_url"], p["slug"])
    (OUT / "feed.xml").write_text(rss([p for p in posts if not p["draft"]], cfg), "utf-8")

    print(f"Built {len(posts)} post{'s' if len(posts) != 1 else ''} into {OUT.name}/"
          + ("" if ILLUSTRATED else " (photos only, no illustrations)")
          + (" (drafts included)" if include_drafts else ""))
    for w in warnings:
        print("  note:", w)


if __name__ == "__main__":
    main()
