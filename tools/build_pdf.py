"""Render the docs/ course site into one printable PDF with WeasyPrint.

    uv run --with weasyprint python tools/build_pdf.py

Sections are taken from docs/assets/nav.js, so a new section page is picked up
automatically. Cross-page links become in-document anchors, and the quiz (which
the site renders with JavaScript) is rebuilt as static questions plus an answer key.
"""
import re
from pathlib import Path

from weasyprint import HTML, CSS

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
OUT = REPO / "minicourse-multimodal.pdf"

# section order, taken from docs/assets/nav.js
nav = (DOCS / "assets/nav.js").read_text()
SECTIONS = re.findall(r'\{ id: "(\d+)", slug: "([^"]+)", title: "([^"]+)" \}', nav)
assert SECTIONS, "could not parse nav.js"


def main_of(path: Path) -> str:
    """The <main> body of a page, stripped of interactive scaffolding."""
    html = path.read_text()
    body = re.search(r"<main>(.*?)</main>", html, re.S).group(1)
    body = re.sub(r"<script.*?</script>", "", body, flags=re.S)
    body = body.replace('<div id="page-nav-root" class="page-nav"></div>', "")
    # the Colab badge image is remote; keep the link, drop the image
    body = re.sub(r'\s*<img src="https://colab\.research\.google\.com[^>]*>', "", body)
    return body


def fix_links(body: str, from_root: bool) -> str:
    """Point cross-section links at in-document anchors, and fix asset paths."""
    for sid, slug, _ in SECTIONS:
        body = body.replace(f'href="../{slug}/"', f'href="#sec-{sid}"')
        body = body.replace(f'href="{slug}/"', f'href="#sec-{sid}"')
    body = body.replace('href="./"', 'href="#sec-09"')
    if not from_root:
        body = body.replace('src="../assets/', 'src="assets/')
    return body


def quiz_static(path: Path) -> str:
    """The quiz page renders from JS; rebuild it as static HTML plus an answer key."""
    js = path.read_text()
    blocks = re.findall(
        r'\{\s*q:\s*"(.*?)",\s*opts:\s*\[(.*?)\],\s*correct:\s*(\d+),?\s*\}', js, re.S
    )
    letters = "ABCD"
    out, key = [], []
    for i, (q, opts_raw, correct) in enumerate(blocks, start=1):
        opts = re.findall(r'"((?:[^"\\]|\\.)*)"', opts_raw)
        items = "".join(
            f"<li>{letters[j]}. {o}</li>" for j, o in enumerate(opts)
        )
        out.append(
            f'<div class="quiz-q"><p class="question">{i}. {q}</p>'
            f'<ul class="quiz-opts-print">{items}</ul></div>'
        )
        key.append(f"{i}{letters[int(correct)]}")
    answers = " &nbsp; ".join(key)
    return (
        "".join(out)
        + f'<h2>Answer key</h2><p class="answer-key">{answers}</p>'
    )


parts = []

# ---- cover ----
parts.append(
    """
<section class="cover">
  <div class="cover-eyebrow">Minicourse</div>
  <h1 class="cover-title">A Practical Guide to Multimodal Learning<br>
  for Disease Classification &amp; Survival Prediction</h1>
  <p class="cover-sub">Whole-slide pathology + mpMRI + clinical records, fused three ways,
  to predict prostate cancer biochemical recurrence.</p>
  <p class="cover-meta">Course site: yws0322.github.io/minicourse-multimodal<br>
  Source and notebooks: github.com/yws0322/minicourse-multimodal</p>
  <div class="cover-toc">
    <div class="cover-toc-title">Contents</div>
    <ol>
"""
    + "".join(
        f'<li><a href="#sec-{sid}"><span class="n">{sid}</span> {title}</a></li>'
        for sid, _, title in SECTIONS
    )
    + """
    </ol>
  </div>
</section>
"""
)

# ---- home page (intro) ----
home = fix_links(main_of(DOCS / "index.html"), from_root=True)
home = home.replace('<div class="hero">', '<div class="hero print-intro">')
parts.append(f'<section id="sec-00" class="intro">{home}</section>')

# ---- course sections ----
for sid, slug, title in SECTIONS:
    page = DOCS / slug / "index.html"
    body = fix_links(main_of(page), from_root=False)
    if slug == "08-quiz":
        body = re.sub(
            r'<div id="quiz-score"></div>.*?<button id="quiz-reset".*?</button>',
            quiz_static(page),
            body,
            flags=re.S,
        )
    parts.append(f'<section id="sec-{sid}">{body}</section>')

doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>A Practical Guide to Multimodal Learning for Disease Classification and Survival Prediction</title>
</head><body>{"".join(parts)}</body></html>"""

PRINT_CSS = """
@page {
  size: A4;
  margin: 20mm 17mm 18mm 17mm;
  @bottom-center {
    content: counter(page);
    font-family: sans-serif; font-size: 8pt; color: #9a9a9a;
  }
}
@page :first { margin: 0; @bottom-center { content: none; } }

body { font-size: 9.5pt; line-height: 1.55; }
main, section { max-width: none; margin: 0; padding: 0; }
section { break-before: page; }
section.cover { break-before: auto; }

/* the site's fixed sidebar/header have no meaning on paper */
nav.drawer, header.site-header, #nav-root, footer.site-footer { display: none; }

h1 { font-size: 18pt; margin: 0 0 6pt; }
h2 { font-size: 13pt; margin: 20pt 0 8pt; break-after: avoid; }
h3 { font-size: 10.5pt; margin: 14pt 0 6pt; break-after: avoid; }
p, li { orphans: 2; widows: 2; }
.eyebrow { font-size: 7.5pt; }
.lede { font-size: 10pt; }

a { color: #2b6cb0; text-decoration: none; }

pre {
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 6.8pt;
  line-height: 1.45;
  padding: 8pt 10pt;
  break-inside: avoid;
}
:not(pre) > code { font-size: 8.4pt; background: #eef4fb; }
.code-caption { font-size: 7.5pt; }

.card, .callout { break-inside: avoid; padding: 10pt 12pt; margin: 10pt 0; }
.grid { gap: 10pt; }
.grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
table { font-size: 8.5pt; break-inside: avoid; }
th, td { padding: 4pt 6pt; }

figure.fig { break-inside: avoid; margin: 12pt 0; }
figure.fig img { width: 68%; }
figure.fig.fig-lg img { width: 78%; }
figure.fig.fig-full img { width: 100%; }
figure.fig.fig-sm img { width: 30%; }
figure.fig figcaption { font-size: 7.8pt; }

.colab-badge, .colab-badges { display: none; }
a.card { border: 1px solid #e6e6e6; }
.card-cta { display: none; }

/* cover */
section.cover {
  padding: 45mm 22mm 20mm;
  height: 100%;
}
.cover-eyebrow {
  font-size: 8pt; letter-spacing: 0.18em; text-transform: uppercase;
  color: #4FA3F0; font-weight: 700; margin-bottom: 10pt;
}
.cover-title { font-size: 24pt; line-height: 1.25; margin-bottom: 12pt; }
.cover-sub { font-size: 11pt; color: #6f6f6f; margin-bottom: 18pt; }
.cover-meta { font-size: 8.5pt; color: #8a8a8a; }
.cover-toc { margin-top: 22mm; border-top: 1px solid #e6e6e6; padding-top: 10pt; }
.cover-toc-title {
  font-size: 8pt; letter-spacing: 0.12em; text-transform: uppercase;
  color: #8a8a8a; margin-bottom: 8pt;
}
.cover-toc ol { list-style: none; padding: 0; }
.cover-toc li { margin-bottom: 5pt; font-size: 10pt; }
.cover-toc a { color: #4D4D4D; }
.cover-toc .n { color: #4FA3F0; font-weight: 700; margin-right: 8pt; }

/* intro page: the cover already carries the title, so drop the hero text */
.print-intro { display: none; }
section.intro > .fig:first-of-type { margin-top: 0; }
li { break-inside: avoid; }
.toc-list a { border: none; padding: 3pt 0; }
.toc-list .toc-body span { display: block; }

/* quiz, rendered statically */
.quiz-q { break-inside: avoid; margin-bottom: 12pt; }
.quiz-opts-print { list-style: none; padding-left: 12pt; }
.quiz-opts-print li { font-size: 9pt; margin-bottom: 2pt; }
.answer-key { font-family: monospace; font-size: 9.5pt; }
"""

HTML(string=doc, base_url=str(DOCS) + "/").write_pdf(
    OUT,
    stylesheets=[CSS(filename=str(DOCS / "assets/style.css")), CSS(string=PRINT_CSS)],
)
print("wrote", OUT)
