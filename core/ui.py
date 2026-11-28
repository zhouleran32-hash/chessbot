"""Lichess & En Croissant inspired Light Tournament theme styles for ChessBot."""

import html
import streamlit as st


def study_room_styles() -> None:
    """Apply clean tournament-stone surfaces, cobalt accents, and tabular chess typography."""
    st.html("""<style>
      :root {
        --cc-bg-page: #edece9;
        --cc-bg-card: #ffffff;
        --cc-bg-subtle: #f5f4f0;
        --cc-bg-rail: #e3e1dc;
        --cc-border: #dddad3;
        --cc-border-strong: #c9c4ba;
        --cc-ink: #262421;
        --cc-ink-body: #3d3a35;
        --cc-ink-muted: #6b6760;
        --cc-primary: #1668b8;
        --cc-primary-hover: #125699;
        --cc-good: #4f8519;
      }

      ::selection {
        background: rgba(22, 104, 184, 0.20);
        color: #262421;
      }
      ::-webkit-scrollbar { width: 8px; height: 8px; }
      ::-webkit-scrollbar-track { background: #edece9; }
      ::-webkit-scrollbar-thumb {
        background: #c7c3ba;
        border-radius: 999px;
      }
      ::-webkit-scrollbar-thumb:hover { background: #a8a399; }

      .block-container {
        max-width: 1240px;
      }
      h1, h2, h3, h4 {
        color: var(--cc-ink);
        letter-spacing: -0.015em;
        line-height: 1.25;
      }
      p, li {
        line-height: 1.55;
      }
      code {
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.9em;
      }
      [data-testid="stCaptionContainer"] {
        color: var(--cc-ink-muted);
      }
      [data-testid="stMetricValue"],
      [data-testid="stDataFrame"] td,
      [data-testid="stDataFrame"] th {
        font-variant-numeric: tabular-nums;
      }

      /* Top bar & rating pill (inspired by Lichess & En Croissant TopBar) */
      .st-key-study_header {
        padding-bottom: 0.1rem;
      }
      .st-key-study_header h1 {
        margin: 0;
        padding: 0;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.025em;
      }
      .cc-rating-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.34rem 0.78rem;
        border-radius: 6px;
        border: 1px solid #d5d2ca;
        background: #ffffff;
        color: #262421;
        font-size: 0.84rem;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
      }
      .cc-rating-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #629924;
        display: inline-block;
      }

      /* Clean Lichess-style underline / pill segmented navigation */
      .st-key-primary_navigation {
        margin-top: 0.2rem;
        margin-bottom: 1.15rem;
        border-bottom: 1px solid #d8d4cc;
        padding-bottom: 0.55rem;
      }
      .st-key-primary_navigation [role="radiogroup"] {
        display: inline-flex;
        flex-wrap: wrap;
        gap: 0.3rem;
        padding: 0.25rem;
        border: 1px solid #d6d2ca;
        border-radius: 9px;
        background: #e3e1dc;
        max-width: 100%;
      }
      .st-key-primary_navigation [data-testid="stRadioOption"] {
        padding: 0.45rem 0.95rem;
        margin: 0;
        border-radius: 7px;
        min-height: 38px;
        color: #4f4c46;
        font-weight: 500;
        transition: background-color 140ms ease, color 140ms ease, box-shadow 140ms ease;
      }
      .st-key-primary_navigation [data-testid="stRadioOption"]:hover {
        background: rgba(255, 255, 255, 0.65);
        color: #262421;
      }
      .st-key-primary_navigation [data-testid="stRadioOption"][data-selected="true"] {
        background: #ffffff;
        color: #1668b8;
        font-weight: 650;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), inset 0 -2px 0 #1668b8;
      }
      .st-key-primary_navigation [data-testid="stRadioOption"]:focus-within {
        outline: 2px solid #1668b8;
        outline-offset: 2px;
      }
      .st-key-primary_navigation [data-testid="stRadioOption"] > div > div:first-child {
        display: none;
      }

      /* Card elevation & interactive controls */
      [data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border-color: #dddad3;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
      }
      button[kind="primary"],
      button[kind="primaryFormSubmit"],
      button[data-testid="stBaseButton-primary"],
      button[data-testid="stBaseButton-primaryFormSubmit"],
      button[kind="secondary"],
      button[kind="secondaryFormSubmit"],
      button[data-testid="stBaseButton-secondary"],
      button[data-testid="stBaseButton-secondaryFormSubmit"],
      button[kind="tertiary"],
      button[kind="tertiaryFormSubmit"],
      button[data-testid="stBaseButton-tertiary"],
      button[data-testid="stBaseButton-tertiaryFormSubmit"] {
        border-radius: 7px;
        font-weight: 600;
        transition: background-color 140ms ease, border-color 140ms ease, box-shadow 140ms ease;
      }
      button[kind="primary"],
      button[kind="primaryFormSubmit"],
      button[data-testid="stBaseButton-primary"],
      button[data-testid="stBaseButton-primaryFormSubmit"] {
        background: var(--cc-primary);
        border-color: #135aa0;
        color: #ffffff;
      }
      button[kind="primary"] :is(p, span),
      button[kind="primaryFormSubmit"] :is(p, span),
      button[data-testid="stBaseButton-primary"] :is(p, span),
      button[data-testid="stBaseButton-primaryFormSubmit"] :is(p, span) {
        color: #ffffff !important;
      }
      button[kind="primary"]:hover:not(:disabled),
      button[kind="primaryFormSubmit"]:hover:not(:disabled),
      button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
      button[data-testid="stBaseButton-primaryFormSubmit"]:hover:not(:disabled) {
        background: var(--cc-primary-hover);
        border-color: #0f4a85;
        color: #ffffff;
      }
      button[kind="primary"]:disabled,
      button[kind="primaryFormSubmit"]:disabled,
      button[data-testid="stBaseButton-primary"]:disabled,
      button[data-testid="stBaseButton-primaryFormSubmit"]:disabled {
        background: #8bb4dc;
        border-color: #8bb4dc;
        color: #ffffff;
        opacity: 1;
      }
      button[kind="secondary"],
      button[kind="secondaryFormSubmit"],
      button[data-testid="stBaseButton-secondary"],
      button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background: #ffffff;
        border-color: #d2cec5;
        color: var(--cc-ink);
      }
      button[kind="secondary"] :is(p, span),
      button[kind="secondaryFormSubmit"] :is(p, span),
      button[data-testid="stBaseButton-secondary"] :is(p, span),
      button[data-testid="stBaseButton-secondaryFormSubmit"] :is(p, span) {
        color: var(--cc-ink) !important;
      }
      button[kind="secondary"]:hover:not(:disabled),
      button[kind="secondaryFormSubmit"]:hover:not(:disabled),
      button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
      button[data-testid="stBaseButton-secondaryFormSubmit"]:hover:not(:disabled) {
        background: #f5f4f0;
        border-color: #b9b4a8;
      }
      button[kind="secondary"]:disabled :is(p, span),
      button[kind="secondaryFormSubmit"]:disabled :is(p, span),
      button[data-testid="stBaseButton-secondary"]:disabled :is(p, span),
      button[data-testid="stBaseButton-secondaryFormSubmit"]:disabled :is(p, span) {
        color: var(--cc-ink-muted) !important;
      }
      button[kind="tertiary"],
      button[kind="tertiaryFormSubmit"],
      button[data-testid="stBaseButton-tertiary"],
      button[data-testid="stBaseButton-tertiaryFormSubmit"] {
        color: var(--cc-primary-hover);
      }
      button[kind="tertiary"] :is(p, span),
      button[kind="tertiaryFormSubmit"] :is(p, span),
      button[data-testid="stBaseButton-tertiary"] :is(p, span),
      button[data-testid="stBaseButton-tertiaryFormSubmit"] :is(p, span) {
        color: var(--cc-primary-hover) !important;
      }
      button:focus-visible,
      a:focus-visible,
      [tabindex]:focus-visible {
        outline: 2px solid #1668b8;
        outline-offset: 2px;
      }

      /* Welcome preview board */
      .st-key-welcome_primer [data-testid="stImage"] {
        max-width: 240px;
        margin: 0.35rem auto 0.75rem;
        border-radius: 6px;
        overflow: hidden;
        border: 1px solid #d4d0c7;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
      }

      /* Semantic assessment pills & compact callouts */
      .cc-quality-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.22rem 0.65rem;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 650;
        border: 1px solid currentColor;
        background: rgba(255, 255, 255, 0.85);
      }
      .cc-today-card {
        padding: 0.85rem 1rem;
        border-radius: 10px;
        border: 1px solid #dddad3;
        background: #ffffff;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        margin-bottom: 0.65rem;
      }
      .cc-today-card h4 {
        margin: 0 0 0.2rem;
        font-size: 0.98rem;
        color: #262421;
      }
      .cc-today-card p {
        margin: 0;
        font-size: 0.88rem;
        color: #6b6760;
      }

      @media (max-width: 640px) {
        .st-key-primary_navigation [data-testid="stRadioOption"] {
          padding: 0.4rem 0.7rem;
          font-size: 0.9rem;
        }
        .st-key-study_header h1 { font-size: 1.55rem; }
      }
      @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
          transition-duration: 0.01ms !important;
          animation-duration: 0.01ms !important;
        }
      }
    </style>""")


def quality_badge_html(label: str, color: str, *, bg: str = "#f7f6f3") -> str:
    """Render a high-contrast inline move-assessment pill."""
    safe_label = html.escape(label)
    safe_color = html.escape(color)
    safe_bg = html.escape(bg)
    return (
        f'<span class="cc-quality-pill" style="color: {safe_color}; background: {safe_bg};">'
        f"{safe_label}</span>"
    )
