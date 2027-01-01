"""Canonical addresses, structured data and public discovery files."""

import json
from collections.abc import Iterable
from pathlib import Path
from xml.etree import ElementTree as ET

from tharb.site.text import ARTICLE, GUIDE, LANGUAGES, SITE, esc, folder

URL = GUIDE["url"]


def address(filename: str) -> str:
    return URL + filename.removesuffix("index.html").removesuffix(".html")


def metadata(lang: str, path: str, title: str, description: str, image: str) -> tuple[str, str]:
    section, _, filename = path.rpartition("/")
    prefix = f"{section}/" if section else ""
    variants = {code: address(prefix + folder(code) + filename) for code in LANGUAGES}
    url = variants[lang]
    tags = [f'<link rel="canonical" href="{esc(url)}">']
    for code, href in {**variants, "x-default": variants["ar"]}.items():
        tags.append(f'<link rel="alternate" hreflang="{code}" href="{esc(href)}">')

    lab = {
        "@type": "Organization",
        "@id": URL + "#lab",
        "name": "ذرب",
        "alternateName": "Tharb",
        "url": URL,
        "sameAs": [GUIDE["repo"], GUIDE["huggingface"]],
    }
    site = {
        "@type": "WebSite",
        "@id": URL + "#website",
        "name": "ذرب",
        "alternateName": "Tharb",
        "url": URL,
        "inLanguage": LANGUAGES,
        "publisher": {"@id": lab["@id"]},
    }
    page = {
        "@type": "WebPage",
        "url": url,
        "name": title,
        "description": description,
        "inLanguage": lang,
        "isPartOf": {"@id": site["@id"]},
    }
    if path == "story/":
        page.update(
            {
                "@type": "Article",
                "headline": ARTICLE[lang]["title"],
                "author": {"@id": lab["@id"]},
                "datePublished": ARTICLE["date"],
                "image": image,
                "mainEntityOfPage": url,
            }
        )
        tags.append(f'<meta property="article:published_time" content="{ARTICLE["date"]}">')
    graph = {"@context": "https://schema.org", "@graph": [lab, site, page]}
    data = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    tags.append(f'<script type="application/ld+json">{data}</script>')
    return url, "\n".join(tags)


def write_discovery(out: Path, pages: Iterable[str], csv_name: str) -> None:
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for filename in sorted(pages):
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = address(filename)
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    robots = f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {URL}sitemap.xml\n"
    (out / "robots.txt").write_text(robots, encoding="utf-8")
    for name in ("agents.md", "llms.txt"):
        text = (SITE / name).read_text(encoding="utf-8")
        (out / name).write_text(text.format(url=URL, repo=GUIDE["repo"], csv=csv_name), encoding="utf-8")
