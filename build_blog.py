"""Builds the blog from posts/*.txt.

Each post file starts with `key: value` lines (title, date, description), then a
line of `---`, then the body. Blank lines separate paragraphs, a line of `***`
is a section break and *text* is italic.

Run: python3 build_blog.py
Writes blog/index.html and blog/<slug>/index.html.
"""
import datetime, glob, html, json, os, re

SITE = "https://liljanabottigliero.com"
e = html.escape

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' fill='%23141414'/><text x='50%25' y='56%25' dominant-baseline='middle' text-anchor='middle' font-family='Georgia,serif' font-weight='900' font-size='42' fill='%23F7F4EC'>Y</text></svg>">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@800;900&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;0,8..60,800;1,8..60,400;1,8..60,600&family=Libre+Franklin:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v=2">
<link rel="stylesheet" href="/blog/blog.css?v=2">
{jsonld}
</head>
<body>
<div class="page" id="top">
<header class="mast mast-small">
  <p class="nameplate"><a href="/">Yana Bottigliero</a></p>
</header>
<div class="folio">
  <span>Grosse Pointe, Michigan</span>
  <span>Opinion &amp; Essays</span>
  <span>Section D</span>
</div>
<nav class="sections" aria-label="Sections">
  <a href="/">Front Page</a><a href="/#about">About</a><a href="/#honors">Honors</a><a href="/#politics">Politics</a><a href="/#projects">Projects</a><a href="/#resume">Resume</a><a href="/#archive">Archive</a><a href="/blog/">Blog</a><a href="/#contact">Contact</a>
</nav>
"""

FOOT = """<footer class="foot">
  <span>&copy; {year} Yana Bottigliero</span>
  <span>liljanabottigliero.com</span>
  <a href="/">Back to the front page</a>
</footer>
</div>
</body>
</html>
"""


def parse(path):
    raw = open(path, encoding="utf-8").read()
    meta_txt, body = raw.split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in meta_txt.strip().splitlines())
    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    meta["date"] = datetime.date.fromisoformat(meta["date"])
    meta["body"] = body.strip()
    meta["words"] = len(re.findall(r"\w+", body))
    return meta


def inline(text):
    out = e(text, quote=False)
    return re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", out)


def render_body(body):
    parts = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block:
            continue
        if block == "***":
            parts.append('<hr class="break" aria-hidden="true">')
        else:
            parts.append(f"<p>{inline(' '.join(block.splitlines()))}</p>")
    return "\n".join(parts)


def nice_date(d):
    return d.strftime("%B %-d, %Y")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


posts = sorted((parse(p) for p in glob.glob("posts/*.txt")), key=lambda p: p["date"], reverse=True)
year = datetime.date.today().year

for p in posts:
    url = f"{SITE}/blog/{p['slug']}/"
    minutes = max(1, round(p["words"] / 230))
    ld = {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "datePublished": p["date"].isoformat(), "url": url,
        "author": {"@type": "Person", "name": "Yana Bottigliero", "url": SITE + "/"},
        "image": f"{SITE}/files/img/{p.get('image', 'hero-campaign.jpg')}", "wordCount": p["words"],
    }
    page = HEAD.format(
        title=e(f"{p['title']} | Yana Bottigliero"), og_title=e(p["title"]), desc=e(p["description"]),
        url=url, og_type="article", image=f"{SITE}/files/img/{p.get('image', 'hero-campaign.jpg')}",
        jsonld=f'<script type="application/ld+json">\n{json.dumps(ld, indent=2)}\n</script>')
    figure = ""
    if p.get("image"):
        figure = f"""    <figure class="post-art">
      <img src="/files/img/{p['image']}" alt="{e(p.get('image_caption', p['title']))}">
      <figcaption class="cap">{e(p.get('image_caption', ''))}</figcaption>
    </figure>
"""
    page += f"""<main class="post">
  <article>
    <p class="kicker"><a href="/blog/">Essay</a></p>
    <h1>{e(p['title'])}</h1>
    <p class="deck">{e(p['description'])}</p>
    <p class="byline">By Yana Bottigliero &middot; <time datetime="{p['date'].isoformat()}">{nice_date(p['date'])}</time> &middot; {minutes} min read</p>
{figure}    <div class="post-body text">
{render_body(p['body'])}
    </div>
    <p class="post-end"><a href="/blog/">&larr; All writing</a></p>
  </article>
</main>
"""
    page += FOOT.format(year=year)
    write(f"blog/{p['slug']}/index.html", page)

def thumb(p):
    return f'<img src="/files/img/{p["image"]}" alt="" loading="lazy">' if p.get("image") else ""


items = "\n".join(f"""    <li>
      <a href="/blog/{p['slug']}/">
        {thumb(p)}
        <div>
          <p class="kicker">Essay &middot; <time datetime="{p['date'].isoformat()}">{nice_date(p['date'])}</time></p>
          <h2>{e(p['title'])}</h2>
          <p>{e(p['description'])}</p>
        </div>
      </a>
    </li>""" for p in posts)

index = HEAD.format(
    title="Blog | Yana Bottigliero",
    og_title="Yana Bottigliero's Blog",
    desc="Personal essays and writing by student journalist Yana Bottigliero.",
    url=f"{SITE}/blog/", og_type="website", image=f"{SITE}/files/img/hero-campaign.jpg", jsonld="")
index += f"""<main class="blog-index">
  <header class="sec-head"><h2>Blog</h2><span>Personal essays and pieces outside the newsroom</span><span class="pg">D1</span></header>
  <ul class="post-list">
{items}
  </ul>
</main>
"""
index += FOOT.format(year=year)
write("blog/index.html", index)
print(f"built {len(posts)} post(s)")
