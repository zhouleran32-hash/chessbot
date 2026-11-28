"""Stage cards for Today and the lesson paths.

The layout follows the idea in Lichess Learn (lichess-org/lila, ui/learn):
categories of stages, a picture on each card, and a clear current stage.
The drawing, type, and colors are ChessBot's own.
"""

from functools import lru_cache

import chess
import chess.svg
import streamlit as st


@lru_cache(maxsize=512)
def mini_board(fen: str) -> str:
    return chess.svg.board(
        chess.Board(fen),
        size=160,
        coordinates=False,
        colors={"square light": "#F0D9B5", "square dark": "#B58863"},
    )


_HTML = """
<div class="cc-match">
  <h2 id="title"></h2>
  <p id="lede"></p>
  <div id="stages" class="stages"></div>
</div>
"""

_CSS = """
.cc-match {
  color: #262421;
  font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.cc-match h2 { margin: 0 0 .25rem; font-size: 1.3rem; font-weight: 650; letter-spacing: -0.015em; color: #262421; }
.cc-match #lede { margin: 0 0 .8rem; max-width: 42rem; font-size: 0.92rem; line-height: 1.45; color: #6b6760; }
.stages { display: grid; gap: 14px; padding: 4px 2px 12px; }
.stage {
  display: flex; flex-direction: column; gap: 6px; align-items: stretch;
  text-align: left; color: inherit; background: #ffffff; border: 1px solid #dddad3;
  border-radius: 8px; min-height: 0; padding: 10px; cursor: pointer; width: 100%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  transition: transform 140ms ease, border-color 140ms ease, box-shadow 140ms ease, background-color 140ms ease;
}
.stage:not(:disabled):hover {
  transform: translateY(-2px);
  border-color: #1668b8;
  box-shadow: 0 6px 14px rgba(0, 0, 0, 0.08);
}
.stage.play {
  border-color: #1668b8;
  background: #f5f9fe;
  box-shadow: 0 2px 8px rgba(22, 104, 184, 0.12);
}
.stage.done {
  border-color: #bfd4a6;
  background: #fafcf7;
}
.boardwrap {
  position: relative;
  border-radius: 5px;
  overflow: hidden;
  border: 1px solid #d5d1c8;
}
.stage.play .boardwrap { border-color: #8cb8e5; }
.stage.done .boardwrap { border-color: #b4cf96; }
.stage .board svg, .stage .board.empty { width: 100%; display: block; background: #f0d9b5; }
.stage .board.empty {
  aspect-ratio: 1;
  background: conic-gradient(#b58863 25%, #f0d9b5 0 50%, #b58863 0 75%, #f0d9b5 0);
  background-size: 25% 25%;
}
.num {
  position: absolute; left: 6px; top: 6px; min-width: 24px; height: 24px; padding: 0 5px;
  display: grid; place-items: center; border-radius: 5px;
  background: rgba(38, 36, 33, 0.86); color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.22);
  font-size: 0.78rem; font-weight: 600; font-variant-numeric: tabular-nums;
}
.stage.locked, .stage.wait { opacity: .60; cursor: default; background: #f7f6f3; }
.stage strong { font-size: 0.95rem; font-weight: 650; line-height: 1.3; color: #262421; }
.kicker { color: #6b6760; font-size: 0.82rem; font-weight: 500; }
.stage.play .kicker { color: #1668b8; font-weight: 600; }
.stage.done .kicker { color: #3d6b14; }
.pips { display: flex; gap: 4px; min-height: 6px; margin-top: 4px; }
.pips i {
  width: 16px; height: 5px; border-radius: 3px; display: block; box-sizing: border-box;
  background: #e4e1d9; border: 0;
}
.pips i.on { background: #d58812; }
.stage:focus-visible { outline: 2px solid #1668b8; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  .stage { transition: none; }
  .stage:not(:disabled):hover { transform: none; }
}
"""

_JS = """
export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const root = parentElement.querySelector("#stages");
  const title = parentElement.querySelector("#title");
  const lede = parentElement.querySelector("#lede");
  if (!root || !title || !lede) return;
  title.textContent = data.title || "";
  lede.textContent = data.lede || "";
  title.hidden = !data.title;
  lede.hidden = !data.lede;
  const stages = data.stages || [];
  const cols = data.wide ? Math.max(stages.length, 1) : (window.matchMedia("(max-width: 700px)").matches ? 2 : 4);
  root.style.gridTemplateColumns = "repeat(" + cols + ", minmax(0, 1fr))";
  const stamp = JSON.stringify(stages.map((stage) => [
    stage.id, stage.status, stage.kicker || "", Number(stage.pips) || 0, stage.mark || "", stage.title || "", stage.svg ? 1 : 0
  ])) + ":" + cols;
  if (root.dataset.stamp === stamp) return;
  root.dataset.stamp = stamp;
  root.replaceChildren();
  let crowned = false;
  stages.forEach((stage, index) => {
    let status = stage.status || "open";
    if (status === "play") {
      status = crowned ? "open" : "play";
      crowned = true;
    }
    const row = Math.floor(index / cols);
    const column = index % cols;
    const visual = data.wide || row % 2 === 0 ? column : cols - 1 - column;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "stage " + status;
    button.style.gridColumn = String(visual + 1);
    button.style.gridRow = String(row + 1);
    button.disabled = status === "locked" || status === "wait";
    button.setAttribute("aria-label", (stage.title || "Board") + (stage.kicker ? ", " + stage.kicker : ""));
    const wrap = document.createElement("span");
    wrap.className = "boardwrap";
    const number = document.createElement("span");
    number.className = "num";
    number.textContent = String(index + 1);
    const board = document.createElement("span");
    board.className = stage.svg ? "board" : "board empty";
    if (stage.svg) board.innerHTML = stage.svg;
    wrap.append(number, board);
    const pips = document.createElement("span");
    pips.className = "pips";
    const filled = Math.max(0, Math.min(3, Number(stage.pips) || 0));
    for (let pip = 0; pip < 3; pip += 1) {
      const mark = document.createElement("i");
      if (pip < filled) mark.className = "on";
      pips.appendChild(mark);
    }
    const kicker = document.createElement("span");
    kicker.className = "kicker";
    kicker.textContent = stage.kicker || "";
    const heading = document.createElement("strong");
    heading.textContent = stage.title || "";
    button.append(wrap, pips, heading, kicker);
    if (!button.disabled) {
      button.addEventListener("click", () => setTriggerValue("pick", { id: stage.id, n: Date.now() }));
    }
    root.appendChild(button);
  });
}
"""

_FACE = None


def _component():
    global _FACE
    if _FACE is None:
        _FACE = st.components.v2.component(
            "game_stages", html=_HTML, css=_CSS, js=_JS, isolate_styles=False,
        )
    return _FACE


def game_stages(*, title: str, lede: str, stages: list[dict], wide: bool, key: str) -> str | None:
    """Draw stage cards. Return a newly clicked stage id."""
    result = _component()(
        key=key,
        data={"title": title, "lede": lede, "wide": wide, "stages": stages},
        on_pick_change=lambda: None,
        width="stretch",
        height="content",
    )
    pick = getattr(result, "pick", None)
    if not isinstance(pick, dict) or not pick.get("id"):
        return None
    seen = f"{key}_pick"
    if st.session_state.get(seen) == pick.get("n"):
        return None
    st.session_state[seen] = pick.get("n")
    return str(pick["id"])
