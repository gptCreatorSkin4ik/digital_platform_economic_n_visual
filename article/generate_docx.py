"""Generate a Word article from markdown content and figure placeholders."""

from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

from .export_figures import export_figures

ARTICLE_DIR = Path(__file__).resolve().parent
CONTENT_PATH = ARTICLE_DIR / "article_content.md"
MANIFEST_PATH = ARTICLE_DIR / "figure_manifest.json"
SOURCES_PATH = ARTICLE_DIR / "sources.json"
FIGURES_DIR = ARTICLE_DIR / "figures"
OUTPUT_PATH = ARTICLE_DIR / "article.docx"
PLACEHOLDER_RE = re.compile(r"^\[(.+)\]$")


def load_json(path: Path) -> object:
    """Read JSON from disk."""
    return json.loads(path.read_text(encoding="utf-8"))


def add_styled_paragraph(document: Document, line: str) -> None:
    """Map basic markdown to Word paragraph styles."""
    stripped = line.strip()
    if not stripped:
        document.add_paragraph("")
        return

    if stripped.startswith("### "):
        document.add_paragraph(stripped[4:], style="Heading 3")
        return
    if stripped.startswith("## "):
        document.add_paragraph(stripped[3:], style="Heading 2")
        return
    if stripped.startswith("# "):
        document.add_paragraph(stripped[2:], style="Heading 1")
        return
    if stripped.startswith("- "):
        document.add_paragraph(stripped[2:], style="List Bullet")
        return

    document.add_paragraph(stripped, style="Normal")


def insert_figure_or_placeholder(
    document: Document, token: str, manifest: dict[str, dict[str, str]]
) -> None:
    """Insert a figure if available, otherwise leave a marker paragraph."""
    meta = manifest.get(token)
    if not meta:
        document.add_paragraph(f"ВСТАВИТЬ ОБЪЕКТ {token}", style="Normal")
        return

    figure_path = FIGURES_DIR / meta["filename"]
    if figure_path.exists():
        document.add_picture(str(figure_path), width=Inches(6.5))
        caption = document.add_paragraph(meta["caption"], style="Normal")
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        document.add_paragraph(f"ВСТАВИТЬ РИСУНОК {meta['caption']}", style="Normal")


def append_sources(document: Document, sources: list[dict[str, str]]) -> None:
    """Append the bibliography section."""
    document.add_paragraph("Список источников", style="Heading 1")
    for index, item in enumerate(sources, start=1):
        document.add_paragraph(
            f"{index}. {item['title']}. {item['note']} URL: {item['url']}",
            style="Normal",
        )


def generate_docx() -> Path:
    """Build the Word document."""
    export_figures()
    content = CONTENT_PATH.read_text(encoding="utf-8").splitlines()
    manifest = load_json(MANIFEST_PATH)
    sources = load_json(SOURCES_PATH)

    document = Document()
    for line in content:
        stripped = line.strip()
        match = PLACEHOLDER_RE.match(stripped)
        if match:
            insert_figure_or_placeholder(document, stripped, manifest)
        elif stripped == "## Список источников":
            continue
        elif "Список литературы и документации" in stripped:
            continue
        else:
            add_styled_paragraph(document, line)

    append_sources(document, sources)
    document.save(OUTPUT_PATH)
    return OUTPUT_PATH


def main() -> None:
    """CLI entrypoint."""
    output = generate_docx()
    print(f"Word document generated at {output}")


if __name__ == "__main__":
    main()
