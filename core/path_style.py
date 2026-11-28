"""Scoped Comic Neue styling for First board and light tournament cards for study tabs."""

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "assets" / "fonts"
_CSS = None


def _face(weight: int, filename: str) -> str:
    encoded = base64.b64encode((FONT_DIR / filename).read_bytes()).decode("ascii")
    return (
        "@font-face {"
        ' font-family: "Comic Neue";'
        f' src: url(data:font/woff2;base64,{encoded}) format("woff2");'
        f" font-weight: {weight}; font-style: normal; font-display: swap; }}"
    )


def path_css() -> str:
    global _CSS
    if _CSS is None:
        first_board = ".st-key-first_board"
        surfaces = ".st-key-first_board, .st-key-learn_board, .st-key-endgame_board, .st-key-today_board"
        _CSS = _face(400, "ComicNeue-Regular.woff2") + _face(700, "ComicNeue-Bold.woff2") + f"""
        {first_board},
        {first_board} :is(h1, h2, h3, p, li, label, button) {{
          font-family: "Comic Neue", ui-sans-serif, system-ui, sans-serif;
        }}
        {first_board} :is(h1, h2, h3) {{
          font-weight: 700;
          letter-spacing: 0;
        }}
        {surfaces} {{
          background: transparent;
          padding: 0.15rem 0 0.5rem;
        }}
        {surfaces} button {{
          border-radius: 7px;
          min-height: 38px;
          font-weight: 600;
          transition: background-color 140ms ease, border-color 140ms ease;
        }}
        {surfaces} button:focus-visible {{
          outline: 2px solid #1668b8;
          outline-offset: 2px;
        }}
        {surfaces} [class*="-chapter-"] button {{
          width: 44px;
          min-width: 44px;
          padding-left: 0;
          padding-right: 0;
          font-variant-numeric: tabular-nums;
        }}
        {surfaces} .cc-match button.stage {{
          background: transparent;
          border: 0;
          border-radius: 0;
          min-height: 0;
          padding: 0;
          width: 100%;
        }}
        @media (prefers-reduced-motion: reduce) {{
          {surfaces} button {{ transition: none; }}
        }}
        """
    return _CSS


def path_styles() -> None:
    import streamlit as st
    st.html(f"<style>{path_css()}</style>")
