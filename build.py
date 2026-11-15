"""Builds the getgoodhabits.app static site into _site/.

Usage:
    python build.py [--base-path /good-habits-web] [--out _site]
"""

import argparse
import re
import shutil
import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent
LEGAL_PAIRS = {
    "/privacy/": "/es/privacy/",
    "/terms/": "/es/terms/",
    "/account-deletion/": "/es/account-deletion/",
}
FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


@dataclass
class LegalPage:
    title: str
    path: str
    lang: str
    alternate: str
    body: Markup


def load_toml(path: Path) -> dict:
    with path.open("rb") as file:
        return tomllib.load(file)


def parse_legal(path: Path) -> LegalPage:
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        raise ValueError(f"{path} has no front matter")
    meta = dict(line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    meta = {key.strip(): value.strip() for key, value in meta.items()}
    body = markdown.markdown(text[match.end():], extensions=["tables", "toc"])
    permalink = meta["permalink"]
    lang = "es" if permalink.startswith("/es/") else "en"
    alternate = next(
        (es if lang == "en" else en for en, es in LEGAL_PAIRS.items() if permalink in (en, es)),
        "/",
    )
    return LegalPage(meta["title"], permalink, lang, alternate, Markup(body))


def write(out: Path, path: str, html: str) -> None:
    target = out / path.lstrip("/")
    if path.endswith("/"):
        target = target / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


def sitemap(origin: str, entries: list[tuple[str, str | None]]) -> str:
    today = date.today().isoformat()
    rows = []
    for path, alternate in entries:
        links = ""
        if alternate:
            links = "".join(
                f'<xhtml:link rel="alternate" hreflang="{lang}" href="{origin}{href}"/>'
                for lang, href in sorted(
                    {("es" if p.startswith("/es/") or p == "/" else "en"): p for p in (path, alternate)}.items()
                )
            )
        rows.append(f"<url><loc>{origin}{path}</loc><lastmod>{today}</lastmod>{links}</url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows)
        + "\n</urlset>\n"
    )


def build(base_path: str, out: Path) -> None:
    site = load_toml(ROOT / "site.toml")
    homes = {lang: load_toml(ROOT / "content" / "home" / f"{lang}.toml") for lang in ("es", "en")}
    legal = [parse_legal(path) for path in sorted((ROOT / "content" / "legal").rglob("*.md"))]

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        site=site,
        base_path=base_path,
        url=lambda path: base_path + path,
        absolute=lambda path: site["origin"] + path,
        year=date.today().year,
    )

    out.mkdir(parents=True, exist_ok=True)
    for child in out.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    shutil.copytree(ROOT / "static", out, dirs_exist_ok=True)

    home_template = env.get_template("home.html")
    for lang, page in homes.items():
        other = homes["en" if lang == "es" else "es"]
        values = {**site, **page["links"]}
        for item in page["faq"]["items"]:
            if "a_html" in item:
                item["a_html"] = Markup(item["a_html"].format(**{k: base_path + v if v.startswith("/") else v for k, v in values.items() if isinstance(v, str)}))
        write(out, page["path"], home_template.render(t=page, lang=lang, canonical=page["path"], alternate=other["path"], alternate_lang=other["lang"]))

    legal_template = env.get_template("legal.html")
    for page in legal:
        write(out, page.path, legal_template.render(page=page, t=homes[page.lang], lang=page.lang, canonical=page.path))

    write(out, "/download/", env.get_template("download.html").render(t=homes["en"], es=homes["es"], lang="en", canonical="/download/"))
    write(out, "/404.html", env.get_template("404.html").render(t=homes["en"], lang="en", canonical="/"))

    entries = [("/", "/en/"), ("/en/", "/")] + [(page.path, page.alternate) for page in legal] + [("/download/", None)]
    (out / "sitemap.xml").write_text(sitemap(site["origin"], entries), encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site['origin']}/sitemap.xml\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-path", default="")
    parser.add_argument("--out", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    build(args.base_path.rstrip("/"), args.out)


if __name__ == "__main__":
    main()
