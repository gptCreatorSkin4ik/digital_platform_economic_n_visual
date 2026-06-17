"""Dash multi-page application entrypoint."""

from __future__ import annotations

from pathlib import Path

from dash import Dash, html, page_container

from .components import control_panel

PAGES_DIR = Path(__file__).resolve().parent / "pages"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

app = Dash(
    __name__,
    use_pages=True,
    pages_folder=str(PAGES_DIR),
    assets_folder=str(ASSETS_DIR),
    suppress_callback_exceptions=True,
    title="Лаборатория экономики игр",
)
server = app.server

app.layout = html.Div(
    className="app-frame",
    children=[
        control_panel(),
        html.Main(className="content-frame", children=[page_container]),
    ],
)


def main() -> None:
    """CLI entrypoint."""
    app.run(debug=True)


if __name__ == "__main__":
    main()
