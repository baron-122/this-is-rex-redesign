"""SEO helper: per-page <head> tags, robots.txt and sitemap.xml.
Edit the PAGES text below to change titles / descriptions."""
import html as _html
import json
import re
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, PlainTextResponse, Response

SITE = "https://thisisrex.org"
OG_IMAGE = SITE + "/static/images/rex-main-logo-nbg.webp"
TEMPLATE = Path("templates/index.html")

# Real profiles only.
SAME_AS = [
    "https://www.instagram.com/_rexmeansking/",
    "https://open.spotify.com/artist/3UqdRlGOC1RShlcC3uhJHv",
    "https://music.apple.com/us/artist/rexxx-music/1739375387",
    "https://www.youtube.com/@Officialrexxxmusic",
]

PAGES = {
    "/": dict(
        page="home", name="Home",
        title="Rex | Ghanaian Music, Kente & Illustration",
        description="Rex (Rexxx Music) is a Ghanaian lead singer, kente designer and illustrator. Hear his music, order custom kente made to order, and explore his art.",
    ),
    "/music": dict(
        page="music", name="The Music",
        title="Rex Live Performances & Music | Ghana Afrobeat",
        description="Rex (Rexxx Music) is the lead singer of a live band performing on cruise ships. Watch live performance videos and stream his music, including Odo Mu Anigye, on Spotify, Apple Music and YouTube.",
    ),
    "/african-king": dict(
        page="kente", name="The African King",
        title="Authentic Kente from Ghana | Custom Kente by Rex",
        description="Authentic Ghanaian kente, made to order. Commission custom kente designs and materials from Rex, and order directly on WhatsApp.",
    ),
    "/creator": dict(
        page="books", name="The Creator",
        title="Rex the Illustrator | Original Art & The YES Series",
        description="Explore Rex's original African illustrations and the YES Series, and commission an illustration of your own.",
    ),
}

router = APIRouter()


def _e(s):
    return _html.escape(s, quote=True)


def _jsonld(path):
    graph = [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Rex"},
        {
            "@type": "Person", "@id": SITE + "/#rex", "name": "Rex", "url": SITE + "/",
            "alternateName": ["Rexxx Music", "Rexxx"],
            "jobTitle": "Lead singer",
            "image": OG_IMAGE, "sameAs": SAME_AS,
            "description": "Ghanaian lead singer (Rexxx Music), kente designer and illustrator.",
        },
    ]
    if path == "/music":
        graph.append({
            "@type": "MusicRecording", "name": "Odo Mu Anigye",
            "byArtist": {"@id": SITE + "/#rex"},
            "url": "https://open.spotify.com/track/23qTOQrUAAWSS07k7rlytS",
        })
    if path != "/":
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": PAGES[path]["name"], "item": SITE + path},
            ],
        })
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def head_block(path):
    p = PAGES[path]
    url = SITE + path
    titles = {v["page"]: v["title"] for v in PAGES.values()}
    paths = {v["page"]: k for k, v in PAGES.items()}
    return f"""<!-- SEO:START -->
<title>{_e(p['title'])}</title>
<meta name="description" content="{_e(p['description'])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0d0b09">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Rex">
<meta property="og:title" content="{_e(p['title'])}">
<meta property="og:description" content="{_e(p['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{_e(p['title'])}">
<meta name="twitter:description" content="{_e(p['description'])}">
<meta name="twitter:image" content="{OG_IMAGE}">
<script type="application/ld+json">{_jsonld(path)}</script>
<script>window.SEO_TITLES={json.dumps(titles)};window.SEO_PATHS={json.dumps(paths)};</script>
<!-- SEO:END -->"""


def render(path):
    text = TEMPLATE.read_text(encoding="utf-8")
    return re.sub(r"<!-- SEO:START -->.*?<!-- SEO:END -->", lambda m: head_block(path), text, count=1, flags=re.S)


def _make_route(path):
    async def _page():
        return HTMLResponse(render(path))
    return _page


for _path in PAGES:
    router.add_api_route(_path, _make_route(_path), methods=["GET"], include_in_schema=False)


@router.get("/robots.txt", include_in_schema=False)
async def robots():
    return PlainTextResponse(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


@router.get("/sitemap.xml", include_in_schema=False)
async def sitemap():
    import datetime
    lastmod = datetime.date.fromtimestamp(TEMPLATE.stat().st_mtime).isoformat()
    urls = "".join(
        f"  <url><loc>{SITE}{p if p != '/' else '/'}</loc><lastmod>{lastmod}</lastmod></url>\n" for p in PAGES
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    return Response(xml, media_type="application/xml")