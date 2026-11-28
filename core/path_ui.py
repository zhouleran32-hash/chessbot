"""Map and one-screen levels for First board."""

from datetime import date
import sqlite3

import chess
import chess.svg
import streamlit as st

from core.board_widget import board_state, chess_board, legal_destinations
from core.game_face import game_stages, mini_board
from core.path import grade_ask, grade_move, levels, open_ids, star_label, stars_for
from core.path_progress import PathProgress
from core.path_style import path_styles
from core.primer import san_for_squares
from core.review_schedule import ReviewSchedule


def _player(config) -> str:
    name = st.session_state.get("username") or config.chess_com_username or "local-learner"
    return name.strip() or "local-learner"


def _sync_player(config) -> str:
    player = _player(config)
    identity = (str(config.sqlite_path.parent / "primer.sqlite3"), player.casefold())
    previous = st.session_state.get("path_profile")
    if previous is not None and previous != identity:
        _enter(None)
        st.session_state.path_recall = False
    st.session_state.path_profile = identity
    return player


def _store(config) -> PathProgress:
    return PathProgress(config.sqlite_path.parent / "primer.sqlite3", _player(config))


def _earned(config) -> dict[str, int]:
    try:
        return _store(config).earned()
    except (OSError, sqlite3.Error):
        return {}


def _enter(level_id: str | None) -> None:
    st.session_state.path_level = level_id
    st.session_state.path_attempt = 0
    st.session_state.path_resolved = False
    st.session_state.path_revealed = False
    st.session_state.path_reply = None
    st.session_state.path_fen = None
    st.session_state.path_last = None
    st.session_state.path_promotion = None


def _resolve(config, level, *, correct: bool, reply: str, fen: str | None, last, revealed: bool) -> None:
    st.session_state.path_promotion = None
    attempt = int(st.session_state.get("path_attempt", 0))
    if not revealed:
        attempt += 1
        st.session_state.path_attempt = attempt
    st.session_state.path_reply = (correct, reply)
    if not correct:
        return
    st.session_state.path_resolved = True
    st.session_state.path_revealed = revealed
    st.session_state.path_fen = fen
    st.session_state.path_last = last
    try:
        _store(config).record(level.id, stars_for(correct=True, attempt=attempt, revealed=revealed))
        schedule = ReviewSchedule(config.sqlite_path.parent / "primer.sqlite3", _player(config))
        if st.session_state.get("path_recall"):
            schedule.reviewed("first", level.id, correct and not revealed, date.today())
        else:
            schedule.cleared("first", level.id, date.today())
    except (OSError, sqlite3.Error):
        st.warning("Your answer was checked, but progress could not be saved to disk.")


def _play(config, level, san: str) -> None:
    if st.session_state.get("path_resolved"):
        return
    try:
        result = grade_move(level, san)
    except ValueError as error:
        st.session_state.path_reply = (False, str(error))
        return
    board = chess.Board(level.fen)
    move = board.parse_san(san)
    board.push(move)
    squares = [chess.square_name(move.from_square), chess.square_name(move.to_square)]
    _resolve(
        config, level, correct=result.correct, reply=result.reply,
        fen=board.fen() if result.correct else None,
        last=squares if result.correct else None, revealed=False,
    )


def _reveal(config, level) -> None:
    if st.session_state.get("path_resolved"):
        return
    if level.kind == "move":
        board = chess.Board(level.fen)
        move = board.parse_san(level.solution)
        board.push(move)
        _resolve(
            config, level, correct=True, reply=level.right_reply, fen=board.fen(),
            last=[chess.square_name(move.from_square), chess.square_name(move.to_square)],
            revealed=True,
        )
        return
    choice = next(item for item in level.choices if item.correct)
    _resolve(config, level, correct=True, reply=choice.reply, fen=None, last=None, revealed=True)


def _map(config, catalog) -> None:
    earned = _earned(config)
    opened = open_ids(catalog, earned)
    st.header("First board")
    st.markdown(
        "Sixteen short boards.\n\n"
        "- Pieces and how they capture\n"
        "- Mate, stalemate, castling\n"
        "- Two real games, one question each"
    )
    cleared = sum(1 for level in catalog if earned.get(level.id, 0))
    st.caption(f"{cleared} of {len(catalog)} cleared")
    stages = []
    for level in catalog:
        pips = 0
        if level.id not in opened:
            status, mark = "locked", "Locked"
        elif earned.get(level.id, 0):
            status, mark = "done", star_label(earned[level.id]).split("  ")[-1]
            pips = earned[level.id]
        else:
            status, mark, pips = "play", "Your move", 0
        stages.append({
            "id": level.id, "kicker": mark, "title": level.title,
            "status": status, "pips": pips, "svg": mini_board(level.fen),
        })
    picked = game_stages(title="", lede="", stages=stages, wide=False, key="path-stages")
    if picked and picked in opened:
        st.session_state.path_recall = False
        _enter(picked)
        st.rerun()


def _level(config, catalog, level) -> None:
    if st.button("Map", key="path-map", icon=":material/arrow_back:"):
        st.session_state.path_level = None
        st.rerun()
    st.header(level.title)
    if level.frames:
        frame_cols = st.columns(min(len(level.frames), 4), gap="small")
        for idx, frame in enumerate(level.frames):
            with frame_cols[idx % len(frame_cols)]:
                st.image(
                    chess.svg.board(
                        chess.Board(frame.fen),
                        size=220,
                        coordinates=False,
                        colors={"square light": "#F0D9B5", "square dark": "#B58863"},
                    ),
                    width="stretch",
                )
                st.caption(frame.caption)
    board_col, task_col = st.columns([1.05, 1], gap="large")
    display = st.session_state.get("path_fen") or level.fen
    position = chess.Board(display)
    state = board_state(position)
    interactive = level.kind == "move" and not st.session_state.get("path_resolved")
    with board_col:
        result = chess_board(
            fen=display, orientation=level.orientation, interactive=interactive,
            dests=legal_destinations(display) if interactive else {},
            turn=state["turn"], check=state["check"],
            last_move=st.session_state.get("path_last"),
            key=f"path-board-{level.id}",
        )
    dropped = getattr(result, "move", None)
    if interactive and isinstance(dropped, dict) and dropped.get("from") and dropped.get("to"):
        san = san_for_squares(level.fen, dropped["from"], dropped["to"])
        if san is None:
            st.session_state.path_promotion = (dropped["from"], dropped["to"])
        else:
            _play(config, level, san)
        st.rerun()
    with task_col:
        with st.container(border=True):
            st.write(level.prompt)
            promotion = st.session_state.get("path_promotion")
            if promotion and interactive:
                st.caption("Choose the piece this pawn becomes.")
                with st.container(horizontal=True, gap="xsmall"):
                    for name, symbol in (("Queen", "q"), ("Rook", "r"), ("Bishop", "b"), ("Knight", "n")):
                        if st.button(name, key=f"path-promo-{level.id}-{symbol}"):
                            san = san_for_squares(level.fen, promotion[0], promotion[1], promotion=symbol)
                            if san:
                                _play(config, level, san)
                            st.rerun()
            if level.kind == "ask" and not st.session_state.get("path_resolved"):
                for choice in level.choices:
                    if st.button(choice.label, key=f"path-choice-{level.id}-{choice.key}", width="stretch"):
                        graded = grade_ask(level, choice.key)
                        _resolve(
                            config, level, correct=graded.correct, reply=graded.reply,
                            fen=None, last=None, revealed=False,
                        )
                        st.rerun()
            reply = st.session_state.get("path_reply")
            if reply:
                (st.success if reply[0] else st.warning)(reply[1])
            if st.session_state.get("path_resolved"):
                earned = _earned(config).get(level.id, 0)
                st.caption(star_label(earned))
                for line in level.bullets:
                    st.markdown(f"- {line}")
                index = [item.id for item in catalog].index(level.id)
                if index + 1 < len(catalog):
                    if st.button("Next", key="path-next", type="primary", icon=":material/arrow_forward:", icon_position="right"):
                        _enter(catalog[index + 1].id)
                        st.rerun()
            elif st.session_state.get("path_attempt", 0) >= 1 and st.button("Show the answer", key=f"path-show-{level.id}"):
                _reveal(config, level)
                st.rerun()


def render_path(config) -> None:
    path_styles()
    _sync_player(config)
    with st.container(key="first_board"):
        catalog = levels()
        selected = st.session_state.get("path_level")
        level = next((item for item in catalog if item.id == selected), None)
        earned = _earned(config)
        if level is None or level.id not in open_ids(catalog, earned):
            st.session_state.path_level = None
            _map(config, catalog)
            return
        _level(config, catalog, level)
