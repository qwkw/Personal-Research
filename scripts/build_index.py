"""Build README.md, root index.html, and per-paper reader index.html from papers/.

Uses only Python's standard library so it runs both locally and in GitHub Actions.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = REPO_ROOT / "papers"

GITHUB_OWNER = "qwkw"
GITHUB_REPO = "Personal-Research"
GITHUB_URL = f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}"
PAGES_URL = f"https://{GITHUB_OWNER}.github.io/{GITHUB_REPO}"
AUTHOR_HANDLE = "@negvol"


class PaperHTMLParser(HTMLParser):
    """Extract title, subtitle, byline, note, abstract, and keywords from paper.html."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.title_tag = ""
        self.h1 = ""
        self.subtitle = ""
        self.byline = ""
        self.note = ""
        self.abstract_html = ""
        self.keywords = ""

        self._in_title = False
        self._in_h1 = False
        self._p_class: Optional[str] = None
        self._in_abstract = False
        self._abstract_depth = 0
        self._in_abs_p = False
        self._in_kw = False
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_map = dict(attrs)
        cls = (attr_map.get("class") or "").split()

        if tag == "title" and not self.title_tag:
            self._in_title = True
            self._buf = []
        elif tag == "h1" and not self.h1:
            self._in_h1 = True
            self._buf = []
        elif tag == "div" and "abstract" in cls:
            self._in_abstract = True
            self._abstract_depth = 1
        elif self._in_abstract:
            if tag == "div":
                self._abstract_depth += 1
            elif tag == "p" and "kw" in cls:
                self._in_kw = True
                self._buf = []
            elif tag == "p" and not self.abstract_html:
                self._in_abs_p = True
                self._buf = []
            elif self._in_abs_p:
                self._buf.append(self.get_starttag_text() or f"<{tag}>")
        elif tag == "p":
            for name in ("subtitle", "byline", "note"):
                if name in cls and not getattr(self, name):
                    self._p_class = name
                    self._buf = []
                    break

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self._in_title:
            self.title_tag = _clean_text("".join(self._buf))
            self._in_title = False
        elif tag == "h1" and self._in_h1:
            self.h1 = _clean_text("".join(self._buf))
            self._in_h1 = False
        elif self._in_abstract:
            if tag == "div":
                self._abstract_depth -= 1
                if self._abstract_depth <= 0:
                    self._in_abstract = False
            elif tag == "p" and self._in_kw:
                raw = _clean_text("".join(self._buf))
                self.keywords = re.sub(r"^Keywords:\s*", "", raw, flags=re.I)
                self._in_kw = False
            elif tag == "p" and self._in_abs_p:
                self.abstract_html = _clean_whitespace("".join(self._buf))
                self._in_abs_p = False
            elif self._in_abs_p:
                self._buf.append(f"</{tag}>")
        elif tag == "p" and self._p_class:
            setattr(self, self._p_class, _clean_text("".join(self._buf)))
            self._p_class = None

    def handle_data(self, data: str) -> None:
        if self._in_title or self._in_h1 or self._p_class or self._in_abs_p or self._in_kw:
            self._buf.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._in_abs_p:
            self._buf.append(f"&{name};")
        elif self._in_title or self._in_h1 or self._p_class or self._in_kw:
            self._buf.append(html.unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        if self._in_abs_p:
            self._buf.append(f"&#{name};")
        elif self._in_title or self._in_h1 or self._p_class or self._in_kw:
            self._buf.append(html.unescape(f"&#{name};"))


def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _clean_text(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return _clean_whitespace(html.unescape(text))


def _html_to_markdown(fragment: str) -> str:
    """Convert simple inline HTML + LaTeX math in abstracts to GitHub-flavored Markdown."""
    s = fragment
    s = re.sub(r"<i\b[^>]*>(.*?)</i>", r"*\1*", s, flags=re.S)
    s = re.sub(r"<em\b[^>]*>(.*?)</em>", r"*\1*", s, flags=re.S)
    s = re.sub(r"<b\b[^>]*>(.*?)</b>", r"**\1**", s, flags=re.S)
    s = re.sub(r"<strong\b[^>]*>(.*?)</strong>", r"**\1**", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    # Escape literal currency '$' before converting \(...\) math delimiters to $...$
    s = s.replace("$", r"\$")
    s = re.sub(r"\\\((.+?)\\\)(?=\w)", lambda m: f"${m.group(1).strip()}$ ", s)
    s = re.sub(r"\\\((.+?)\\\)", lambda m: f"${m.group(1).strip()}$", s)
    return _clean_whitespace(s)


def _display_byline(byline: str, date: str) -> str:
    """Avoid repeating the year when a full date is already shown beside the byline."""
    if not byline:
        return ""
    if date and len(date) >= 4:
        cleaned = re.sub(r"\s*[·•\-–—|]\s*20\d{2}\s*$", "", byline).strip()
        return cleaned or byline
    return byline


def _format_slug(slug: str) -> str:
    return " ".join(part.capitalize() for part in re.split(r"[_-]+", slug) if part)


def _git_last_date(path: Path) -> Optional[str]:
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", str(path.relative_to(REPO_ROOT))],
            cwd=REPO_ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or None
    except Exception:
        return None


def _format_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.1f} MB"
    return f"{max(1, round(num_bytes / 1024))} KB"


def _format_date_display(date_str: str) -> str:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%b %Y")
    return date_str


@dataclass
class Paper:
    slug: str
    title: str
    subtitle: str = ""
    byline: str = AUTHOR_HANDLE
    note: str = ""
    abstract_html: str = ""
    keywords: list[str] = field(default_factory=list)
    date: str = ""
    pdf_name: Optional[str] = None
    pdf_bytes: int = 0
    has_html: bool = False
    fig_count: int = 0

    @property
    def web_url(self) -> Optional[str]:
        if self.has_html:
            return f"{PAGES_URL}/papers/{self.slug}/"
        if self.pdf_name:
            return f"{PAGES_URL}/papers/{self.slug}/{self.pdf_name}"
        return None

    @property
    def rel_web_href(self) -> Optional[str]:
        if self.has_html:
            return f"papers/{self.slug}/"
        if self.pdf_name:
            return f"papers/{self.slug}/{self.pdf_name}"
        return None

    @property
    def rel_pdf_href(self) -> Optional[str]:
        return f"papers/{self.slug}/{self.pdf_name}" if self.pdf_name else None

    @property
    def github_pdf_url(self) -> Optional[str]:
        return f"{GITHUB_URL}/blob/main/papers/{self.slug}/{self.pdf_name}" if self.pdf_name else None

    @property
    def github_dir_url(self) -> str:
        return f"{GITHUB_URL}/tree/main/papers/{self.slug}"


def discover_papers() -> list[Paper]:
    if not PAPERS_DIR.exists():
        return []

    papers: list[Paper] = []
    for folder in sorted(p for p in PAPERS_DIR.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        slug = folder.name
        html_path = folder / "paper.html"
        pdfs = sorted(folder.glob("*.pdf"), key=lambda p: (p.stem != slug, p.name.lower()))
        pdf_path = pdfs[0] if pdfs else None

        if not html_path.exists() and pdf_path is None:
            continue

        meta: dict = {}
        meta_path = folder / "meta.json"
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:
                meta = {}

        parsed = PaperHTMLParser()
        if html_path.exists():
            parsed.feed(html_path.read_text(encoding="utf-8"))

        title = meta.get("title") or parsed.h1 or parsed.title_tag or _format_slug(slug)
        subtitle = meta.get("subtitle") or parsed.subtitle
        byline = meta.get("byline") or parsed.byline or AUTHOR_HANDLE
        note = meta.get("note") or parsed.note
        abstract_html = meta.get("abstract_html") or parsed.abstract_html

        raw_kw = meta.get("keywords") or parsed.keywords
        if isinstance(raw_kw, list):
            keywords = [str(k).strip() for k in raw_kw if str(k).strip()]
        else:
            keywords = [k.strip() for k in str(raw_kw).split(",") if k.strip()]

        date = meta.get("date") or _git_last_date(folder) or ""
        if not date:
            m = re.search(r"\b(20\d{2})\b", byline)
            if m:
                date = m.group(1)

        figs_dir = folder / "figs"
        fig_count = 0
        if figs_dir.is_dir():
            fig_count = sum(
                1 for f in figs_dir.iterdir()
                if f.is_file() and f.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg", ".webp", ".gif"}
            )

        papers.append(
            Paper(
                slug=slug,
                title=title,
                subtitle=subtitle,
                byline=byline,
                note=note,
                abstract_html=abstract_html,
                keywords=keywords,
                date=date,
                pdf_name=pdf_path.name if pdf_path else None,
                pdf_bytes=pdf_path.stat().st_size if pdf_path else 0,
                has_html=html_path.exists(),
                fig_count=fig_count,
            )
        )

    papers.sort(key=lambda p: (p.date or "0000-00-00", p.slug), reverse=True)
    return papers


READER_INJECT_CSS = """
  @media screen {
    body { padding: 0 18px 48px; }
    .pr-nav {
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 12px 0 10px; margin: 0 0 18px;
      border-bottom: 1px solid #e2e2e2;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13px; color: #555;
    }
    .pr-nav a { color: #23408f; text-decoration: none; }
    .pr-nav a:hover { text-decoration: underline; }
    .pr-nav-links { display: flex; align-items: center; gap: 14px; }
    .pr-pill {
      display: inline-block; padding: 3px 9px; border-radius: 4px;
      border: 1px solid #d0d7e2; background: #f6f8fb; color: #23408f;
      font-weight: 500;
    }
    .pr-pill:hover { background: #eaf0f9; text-decoration: none !important; }
  }
  @media print {
    .pr-nav { display: none !important; }
  }
"""


def build_paper_reader_pages(papers: list[Paper]) -> None:
    """Create papers/<slug>/index.html from paper.html with a screen-only nav bar."""
    for p in papers:
        if not p.has_html:
            continue
        folder = PAPERS_DIR / p.slug
        raw = (folder / "paper.html").read_text(encoding="utf-8")

        if '<meta name="viewport"' not in raw.lower():
            raw = raw.replace(
                '<meta charset="utf-8">',
                '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">',
                1,
            )

        style_block = f"<style>{READER_INJECT_CSS}</style>\n</head>"
        raw = raw.replace("</head>", style_block, 1)

        right_links = []
        if p.pdf_name:
            right_links.append(f'<a class="pr-pill" href="{html.escape(p.pdf_name)}">PDF ({_format_size(p.pdf_bytes)})</a>')
        right_links.append(f'<a href="{html.escape(p.github_dir_url)}">GitHub</a>')

        nav_html = (
            '<nav class="pr-nav" aria-label="Paper navigation">'
            '<a href="../../">&larr; Personal Research</a>'
            f'<div class="pr-nav-links">{" ".join(right_links)}</div>'
            "</nav>\n"
        )
        raw = re.sub(r"(<body\b[^>]*>)", r"\1\n" + nav_html, raw, count=1)
        (folder / "index.html").write_text(raw, encoding="utf-8", newline="\n")


def build_readme(papers: list[Paper]) -> str:
    lines: list[str] = [
        "# Personal Research",
        "",
        f"Working papers by **{AUTHOR_HANDLE}**.",
        "",
        f"**[Open the Web Index &rarr;]({PAGES_URL}/)** *(rendered HTML with math & figures, plus PDFs)*",
        "",
        "## Papers",
        "",
        "| Paper | Date | Open |",
        "|---|---|---|",
    ]

    for p in papers:
        title_cell = f"**{p.title}**"
        if p.subtitle:
            title_cell += f"<br>_{p.subtitle}_"
        date_cell = p.date or "—"

        links: list[str] = []
        if p.has_html and p.web_url:
            links.append(f"[Read Web]({p.web_url})")
        if p.rel_pdf_href:
            links.append(f"[PDF]({p.rel_pdf_href}) ({_format_size(p.pdf_bytes)})")
        open_cell = " · ".join(links) if links else f"[Folder](papers/{p.slug}/)"
        lines.append(f"| {title_cell} | {date_cell} | {open_cell} |")

    lines.extend(["", "## Abstracts", ""])
    for p in papers:
        header_links = []
        if p.has_html and p.web_url:
            header_links.append(f"[Read Web]({p.web_url})")
        if p.rel_pdf_href:
            header_links.append(f"[Open PDF]({p.rel_pdf_href})")
        link_str = f" — {' · '.join(header_links)}" if header_links else ""
        lines.append(f"### {p.title}")
        if p.subtitle:
            lines.append(f"*{p.subtitle}*")
            lines.append("")
        meta_parts = [part for part in (_display_byline(p.byline, p.date), p.date) if part]
        if p.fig_count:
            meta_parts.append(f"{p.fig_count} figures")
        lines.append(f"{' · '.join(meta_parts)}{link_str}")
        lines.append("")
        if p.note:
            lines.append(f"> {p.note}")
            lines.append("")
        if p.abstract_html:
            lines.append("<details>")
            lines.append("<summary>Abstract</summary>")
            lines.append("")
            lines.append(_html_to_markdown(p.abstract_html))
            if p.keywords:
                lines.append("")
                lines.append(f"**Keywords:** {', '.join(p.keywords)}")
            lines.append("")
            lines.append("</details>")
            lines.append("")

    lines.extend([
        "---",
        "",
        "<sub>This index (`README.md` and `index.html`) is generated automatically from `papers/` via `scripts/build_index.py` and GitHub Actions.</sub>",
        "",
    ])
    return "\n".join(lines)


def build_root_index_html(papers: list[Paper]) -> str:
    cards_html: list[str] = []
    for p in papers:
        primary_href = p.rel_web_href or p.rel_pdf_href or "#"
        search_blob = html.escape(
            " ".join([p.title, p.subtitle, p.note, _clean_text(p.abstract_html), " ".join(p.keywords)]).lower()
        )
        meta_bits: list[str] = []
        if p.date:
            meta_bits.append(f'<span class="meta-date">{html.escape(_format_date_display(p.date))}</span>')
        author_label = _display_byline(p.byline, p.date)
        if author_label:
            meta_bits.append(html.escape(author_label))
        if p.fig_count:
            meta_bits.append(f"{p.fig_count} figures")

        actions: list[str] = []
        if p.has_html and p.rel_web_href:
            actions.append(f'<a class="btn primary" href="{html.escape(p.rel_web_href)}">Read paper</a>')
        if p.rel_pdf_href:
            actions.append(
                f'<a class="btn" href="{html.escape(p.rel_pdf_href)}">PDF <span class="sz">({_format_size(p.pdf_bytes)})</span></a>'
            )
        actions.append(f'<a class="link-muted" href="{html.escape(p.github_dir_url)}">GitHub</a>')

        kw_html = ""
        if p.keywords:
            chips = "".join(f'<span class="kw-chip">{html.escape(k)}</span>' for k in p.keywords)
            kw_html = f'<div class="kw-row">{chips}</div>'

        abs_html = ""
        if p.abstract_html:
            abs_html = (
                "<details class=\"abs\">"
                "<summary>Abstract</summary>"
                f"<p>{p.abstract_html}</p>"
                f"{kw_html}"
                "</details>"
            )

        note_html = f'<p class="note">{html.escape(p.note)}</p>' if p.note else ""
        sub_html = f'<p class="subtitle">{html.escape(p.subtitle)}</p>' if p.subtitle else ""

        cards_html.append(
            f'<article class="paper" data-search="{search_blob}">\n'
            f'  <div class="meta">{" &middot; ".join(meta_bits)}</div>\n'
            f'  <h2><a href="{html.escape(primary_href)}">{html.escape(p.title)}</a></h2>\n'
            f'  {sub_html}\n'
            f'  {note_html}\n'
            f'  <div class="actions">{" ".join(actions)}</div>\n'
            f'  {abs_html}\n'
            f"</article>"
        )

    count = len(papers)
    count_label = f"{count} working paper" if count == 1 else f"{count} working papers"
    latest = max((p.date for p in papers if p.date), default="")
    updated_str = f" &middot; Latest: {html.escape(latest)}" if latest else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Personal Research — {html.escape(AUTHOR_HANDLE)}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}]}});"></script>
<style>
  :root {{
    --ink: #111111;
    --ink2: #383838;
    --muted: #666666;
    --line: #e4e4e4;
    --accent: #23408f;
    --accent-bg: #f3f6fc;
    --bg: #ffffff;
  }}
  * {{ box-sizing: border-box; }}
  html {{ background: var(--bg); color: var(--ink); }}
  body {{
    font-family: Cambria, "Times New Roman", Georgia, serif;
    font-size: 16px;
    line-height: 1.5;
    max-width: 780px;
    margin: 0 auto;
    padding: 40px 22px 64px;
  }}
  header {{
    border-bottom: 1.5px solid var(--ink);
    padding-bottom: 16px;
    margin-bottom: 26px;
  }}
  .top-row {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }}
  h1 {{
    font-size: 28px;
    font-weight: 600;
    margin: 0;
    letter-spacing: -0.01em;
  }}
  .repo-link {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
    color: var(--accent);
    text-decoration: none;
  }}
  .repo-link:hover {{ text-decoration: underline; }}
  .lead {{
    margin: 6px 0 0;
    color: var(--muted);
    font-size: 14.5px;
  }}
  .toolbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 22px;
    flex-wrap: wrap;
  }}
  .search {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13.5px;
    padding: 7px 11px;
    border: 1px solid #d4d4d4;
    border-radius: 5px;
    width: 280px;
    max-width: 100%;
    color: var(--ink);
  }}
  .search:focus {{ outline: none; border-color: var(--accent); }}
  .count {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
    color: var(--muted);
  }}
  .paper {{
    padding: 20px 0 22px;
    border-bottom: 1px solid var(--line);
  }}
  .paper:first-of-type {{ padding-top: 4px; }}
  .meta {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 12.5px;
    color: var(--muted);
    margin-bottom: 4px;
  }}
  .meta-date {{ color: var(--ink2); font-weight: 500; }}
  .paper h2 {{
    font-size: 21px;
    font-weight: 600;
    margin: 0 0 4px;
    line-height: 1.25;
  }}
  .paper h2 a {{ color: var(--ink); text-decoration: none; }}
  .paper h2 a:hover {{ color: var(--accent); text-decoration: underline; }}
  .subtitle {{
    font-style: italic;
    color: var(--ink2);
    margin: 0 0 8px;
    font-size: 15.5px;
  }}
  .note {{
    margin: 0 0 12px;
    font-size: 13.5px;
    color: var(--muted);
    line-height: 1.45;
  }}
  .actions {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
  }}
  .btn {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 4px;
    border: 1px solid #cfd6e3;
    background: #fafafa;
    color: var(--ink);
    text-decoration: none;
    font-weight: 500;
  }}
  .btn:hover {{ background: #f0f3f8; border-color: #b4c2dc; }}
  .btn.primary {{
    background: var(--accent);
    border-color: var(--accent);
    color: #ffffff;
  }}
  .btn.primary:hover {{ background: #1a3273; }}
  .sz {{ font-weight: 400; opacity: 0.78; }}
  .link-muted {{
    color: var(--muted);
    text-decoration: none;
    margin-left: 4px;
  }}
  .link-muted:hover {{ color: var(--accent); text-decoration: underline; }}
  details.abs {{
    margin-top: 12px;
  }}
  details.abs summary {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 12.5px;
    color: var(--accent);
    cursor: pointer;
    user-select: none;
  }}
  details.abs p {{
    margin: 8px 0 6px;
    font-size: 14.5px;
    line-height: 1.5;
    color: var(--ink2);
    text-align: justify;
  }}
  .kw-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 8px;
  }}
  .kw-chip {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 11.5px;
    color: var(--muted);
    background: #f5f5f5;
    border: 1px solid #e6e6e6;
    border-radius: 3px;
    padding: 1px 6px;
  }}
  .empty {{
    display: none;
    padding: 28px 0;
    color: var(--muted);
    font-style: italic;
  }}
  footer {{
    margin-top: 36px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 12.5px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }}
  footer a {{ color: var(--accent); text-decoration: none; }}
  footer a:hover {{ text-decoration: underline; }}
  .katex {{ font-size: 1.0em; }}
</style>
</head>
<body>
<header>
  <div class="top-row">
    <h1>Personal Research</h1>
    <a class="repo-link" href="{html.escape(GITHUB_URL)}">github.com/{html.escape(GITHUB_OWNER)}/{html.escape(GITHUB_REPO)} &rarr;</a>
  </div>
  <p class="lead">Working papers by {html.escape(AUTHOR_HANDLE)}.</p>
</header>

<div class="toolbar">
  <span class="count" id="paper-count">{count_label}{updated_str}</span>
  <input class="search" id="search" type="search" placeholder="Filter by title, topic, or keyword&hellip;" aria-label="Filter papers">
</div>

<main id="paper-list">
{chr(10).join(cards_html)}
<p class="empty" id="empty-msg">No papers match that filter.</p>
</main>

<footer>
  <span>{html.escape(AUTHOR_HANDLE)} &middot; Personal Research</span>
  <span><a href="{html.escape(GITHUB_URL)}">Repository</a></span>
</footer>

<script>
(function() {{
  var input = document.getElementById('search');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.paper'));
  var empty = document.getElementById('empty-msg');
  var count = document.getElementById('paper-count');
  var total = cards.length;
  var baseText = count.textContent;
  input.addEventListener('input', function() {{
    var q = input.value.trim().toLowerCase();
    var shown = 0;
    cards.forEach(function(el) {{
      var hit = !q || el.getAttribute('data-search').indexOf(q) !== -1;
      el.style.display = hit ? '' : 'none';
      if (hit) shown++;
    }});
    empty.style.display = shown === 0 ? 'block' : 'none';
    count.textContent = q ? (shown + ' of ' + total + ' papers') : baseText;
  }});
}})();
</script>
</body>
</html>
"""


def main() -> None:
    papers = discover_papers()
    build_paper_reader_pages(papers)
    (REPO_ROOT / "README.md").write_text(build_readme(papers), encoding="utf-8", newline="\n")
    (REPO_ROOT / "index.html").write_text(build_root_index_html(papers), encoding="utf-8", newline="\n")
    print(f"Indexed {len(papers)} paper(s): {', '.join(p.slug for p in papers)}")


if __name__ == "__main__":
    main()
