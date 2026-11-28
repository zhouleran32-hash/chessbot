"""Focused study home combining spaced repetition, next course board, and game mistakes."""

from datetime import date
import sqlite3

import chess
import chess.svg
import streamlit as st

from core.board_widget import board_state, chess_board, legal_destinations
from core.game_face import game_stages, mini_board
from core.path import levels
from core.path_progress import PathProgress
from core.path_style import path_styles
from core.primer import lessons as primer_lessons
from core.primer import san_for_squares
from core.primer_progress import LearningProgress
from core.review_schedule import ReviewSchedule
from core.silman import lessons as silman_lessons
from core.study_plan import lesson_for_mistake, next_study


def _player(config) -> str:
    name = st.session_state.get("username") or config.chess_com_username or "local-learner"
    return name.strip() or "local-learner"


def _sync_player(config) -> str:
    player = _player(config)
    identity = (str(config.sqlite_path.parent), player.casefold())
    previous = st.session_state.get("today_profile")
    if previous is not None and previous != identity:
        st.session_state.today_game = None
        st.session_state.today_game_reply = None
        st.session_state.today_game_promotion = None
        st.session_state.today_game_lesson = None
    st.session_state.today_profile = identity
    return player


def _passed(path, player) -> dict[str, set[str]]:
    try:
        return LearningProgress(path, player).all_passed()
    except (OSError, sqlite3.Error):
        return {}


def _game_position() -> dict | None:
    analyses = st.session_state.get("analyses", {})
    if not isinstance(analyses, dict):
        return None
    selected = st.session_state.get("selected_game")
    ordered = []
    if selected in analyses:
        ordered.append(analyses[selected])
    ordered.extend(record for url, record in analyses.items() if url != selected)
    for record in ordered:
        if not isinstance(record, dict) or record.get("error"):
            continue
        candidates = list(record.get("blunders") or [])
        if not candidates:
            candidates = [
                move for move in (record.get("moves") or [])
                if isinstance(move, dict)
                and (move.get("classification") or {}).get("key") in {"blunder", "mistake", "inaccuracy"}
            ]
        for mistake in candidates:
            if not isinstance(mistake, dict):
                continue
            fen = mistake.get("fen_before") or mistake.get("fen")
            best = mistake.get("best_move")
            if not isinstance(fen, str) or not isinstance(best, str) or not best:
                continue
            try:
                board = chess.Board(fen)
                if not board.is_valid():
                    continue
            except ValueError:
                continue
            return {
                "fen": fen,
                "best": best,
                "played": mistake.get("played_move") or "",
                "category": mistake.get("category") or "tactical_oversight",
                "orientation": "white" if board.turn == chess.WHITE else "black",
            }
    return None


def _leave_game_for_lesson(course: str, lesson_id: str) -> None:
    st.session_state.today_game = None
    st.session_state.today_game_reply = None
    st.session_state.today_game_promotion = None
    open_saved_lesson(course, lesson_id, recall=False)


def _go_to(target: str) -> None:
    st.session_state.nav_target = target


def open_saved_lesson(course: str, lesson_id: str, *, recall: bool = False) -> None:
    if course == "first":
        st.session_state.path_level = lesson_id
        st.session_state.path_recall = recall
        st.session_state.nav_target = "First board"
        return
    if course == "primer":
        chapter = next(item.chapter for item in primer_lessons() if item.id == lesson_id)
        st.session_state.primer_lesson = lesson_id
        st.session_state.primer_chapter = chapter
        st.session_state.primer_screen = "play"
        st.session_state.primer_recall = recall
        st.session_state.nav_target = "The Soviet Chess Primer"
        return
    chapter = next(item.chapter for item in silman_lessons() if item.id == lesson_id)
    st.session_state.silman_lesson = lesson_id
    st.session_state.silman_chapter = chapter
    st.session_state.silman_screen = "play"
    st.session_state.silman_recall = recall
    st.session_state.nav_target = "Silman's endgame course"


def _course_name(course: str) -> str:
    return {
        "first": "First board",
        "primer": "The Soviet Chess Primer",
        "silman": "Silman's endgame course",
    }[course]


def _prompt(course: str, lesson_id: str, primer, silman) -> str:
    if course == "first":
        return next(level.prompt for level in levels() if level.id == lesson_id)
    pool = primer if course == "primer" else silman
    return next(item.prompt for item in pool if item.id == lesson_id)


def _orientation(course: str, lesson_id: str, primer, silman) -> chess.Color:
    if course == "first":
        side = next(level.orientation for level in levels() if level.id == lesson_id)
    else:
        pool = primer if course == "primer" else silman
        side = next(item.orientation for item in pool if item.id == lesson_id)
    return chess.BLACK if side == "black" else chess.WHITE


def render_today(config) -> None:
    path_styles()
    player = _sync_player(config)
    with st.container(key="today_board"):
        if st.session_state.get("today_game"):
            _own_game()
            return
        rating = int(st.session_state.get("user_rating", config.user_rating))
        database = config.sqlite_path.parent / "primer.sqlite3"
        silman_db = config.sqlite_path.parent / "silman.sqlite3"
        first_catalog = levels()
        primer = primer_lessons()
        silman = silman_lessons()
        primer_passed = _passed(database, player)
        silman_passed = _passed(silman_db, player)
        try:
            stars = PathProgress(database, player).earned()
        except (OSError, sqlite3.Error):
            stars = {}
        try:
            due = ReviewSchedule(database, player).due(date.today())
        except (OSError, sqlite3.Error):
            due = []
        coming = next_study(
            rating=rating,
            first_ids=tuple(level.id for level in first_catalog),
            first_stars=stars,
            primer=tuple((item.id, item.chapter) for item in primer),
            primer_passed=primer_passed,
            silman=tuple((item.id, item.chapter) for item in silman),
            silman_passed=silman_passed,
        )

        first_done = sum(1 for level in first_catalog if stars.get(level.id, 0) > 0)
        primer_done = sum(1 for item in primer if "board" in primer_passed.get(item.id, set()))
        silman_done = sum(1 for item in silman if "board" in silman_passed.get(item.id, set()))

        focus_col, queue_col = st.columns([1.08, 1], gap="large")
        with focus_col:
            with st.container(border=True):
                if due:
                    course, lesson_id = due[0]
                    is_recall = True
                    heading = "Due for recall"
                elif coming:
                    course, lesson_id = coming
                    is_recall = False
                    heading = "Up next"
                else:
                    course, lesson_id, is_recall = None, None, False
                    heading = "Open boards completed"

                st.subheader(heading)
                if course and lesson_id:
                    title = _title(course, lesson_id, primer, silman)
                    fen = _fen(course, lesson_id, primer, silman)
                    st.markdown(f"**{title}** · {_course_name(course)}")
                    st.write(_prompt(course, lesson_id, primer, silman))
                    board_svg = chess.svg.board(
                        chess.Board(fen),
                        orientation=_orientation(course, lesson_id, primer, silman),
                        size=340,
                        colors={"square light": "#F0D9B5", "square dark": "#B58863"},
                    )
                    st.image(board_svg, width=340, alt=f"Preview position for {title}")
                    st.button(
                        "Practice this board" if is_recall else "Start this board",
                        key="today_focus_open",
                        type="primary",
                        width="stretch",
                        icon=":material/play_arrow:",
                        on_click=open_saved_lesson,
                        args=(course, lesson_id),
                        kwargs={"recall": is_recall},
                    )
                else:
                    st.write("You have cleared every open lesson board for your current rating band.")
                    st.button(
                        "Review a game",
                        key="today_done_games",
                        type="primary",
                        width="stretch",
                        on_click=_go_to,
                        args=("Your games",),
                    )

        with queue_col:
            with st.container(border=True):
                st.subheader("Study progress")
                c1, c2, c3 = st.columns(3)
                c1.metric("First board", f"{first_done}/{len(first_catalog)}")
                c2.metric("Primer", f"{primer_done}/{len(primer)}")
                c3.metric("Endgames", f"{silman_done}/{len(silman)}")
                b1, b2, b3 = st.columns(3, gap="small")
                b1.button("First board", key="today_nav_first", width="stretch", on_click=_go_to, args=("First board",))
                b2.button("Learn chess", key="today_nav_primer", width="stretch", on_click=_go_to, args=("The Soviet Chess Primer",))
                b3.button("Endgames", key="today_nav_silman", width="stretch", on_click=_go_to, args=("Silman's endgame course",))

            extra_due = due[1:4] if due else []
            if extra_due:
                stages = [
                    {
                        "id": f"{course}:{lesson_id}",
                        "kicker": _course_name(course),
                        "title": _title(course, lesson_id, primer, silman),
                        "status": "play",
                        "pips": 2,
                        "svg": mini_board(_fen(course, lesson_id, primer, silman)),
                    }
                    for course, lesson_id in extra_due
                ]
                picked = game_stages(title="More due today", lede="", stages=stages, wide=True, key="today-due")
                if picked and ":" in picked:
                    c, lid = picked.split(":", 1)
                    open_saved_lesson(c, lid, recall=True)
                    st.rerun()
            else:
                st.html(
                    '<div class="cc-today-card">'
                    "<h4>Spaced review queue</h4>"
                    "<p>Cleared boards automatically return 1 day and 7 days later so key motifs stick.</p>"
                    "</div>"
                )

            game = _game_position()
            with st.container(border=True):
                st.markdown("#### From your games")
                if game:
                    st.write(f"After `{game['played']}` you had a stronger move in this position.")
                    st.image(mini_board(game["fen"]), width=180, alt="Mistake position from your reviewed game")
                    if st.button("Solve your game position", key="today_open_own_game", type="primary", width="stretch"):
                        course, lesson_id = lesson_for_mistake(str(game["category"]), rating)
                        st.session_state.today_game = game
                        st.session_state.today_game_reply = None
                        st.session_state.today_game_promotion = None
                        st.session_state.today_game_lesson = (course, lesson_id)
                        st.rerun()
                else:
                    st.write("Analyze a Chess.com game or paste a PGN to turn your own mistakes into drills here.")
                    st.button(
                        "Open Your games",
                        key="today_open_games",
                        width="stretch",
                        icon=":material/analytics:",
                        on_click=_go_to,
                        args=("Your games",),
                    )


def _fen(course: str, lesson_id: str, primer, silman) -> str:
    if course == "first":
        return next(level.fen for level in levels() if level.id == lesson_id)
    pool = primer if course == "primer" else silman
    return next(item.quiz_fen for item in pool if item.id == lesson_id)


def _title(course: str, lesson_id: str, primer, silman) -> str:
    if course == "first":
        return next(level.title for level in levels() if level.id == lesson_id)
    pool = primer if course == "primer" else silman
    return next(item.title for item in pool if item.id == lesson_id)


def _own_game() -> None:
    game = st.session_state.today_game
    if st.button("Back", key="today-game-back", icon=":material/arrow_back:"):
        st.session_state.today_game = None
        st.session_state.today_game_reply = None
        st.session_state.today_game_promotion = None
        st.rerun()
    st.header("Your position")
    st.write("Find a better move than the one you played.")
    board = chess.Board(game["fen"])
    orientation = game.get("orientation") or ("white" if board.turn == chess.WHITE else "black")
    reply = st.session_state.get("today_game_reply")
    display_board = board.copy()
    last_move = None
    if reply:
        try:
            played_move = display_board.parse_san(reply)
            last_move = [chess.square_name(played_move.from_square), chess.square_name(played_move.to_square)]
            display_board.push(played_move)
        except ValueError:
            pass
    state = board_state(display_board)
    result = chess_board(
        fen=display_board.fen(),
        orientation=orientation,
        interactive=not reply,
        dests=legal_destinations(game["fen"]) if not reply else {},
        turn=state["turn"],
        check=state["check"],
        last_move=last_move,
        key="today-own-board",
    )
    move = getattr(result, "move", None)
    if isinstance(move, dict) and move.get("from") and move.get("to") and not reply:
        san = san_for_squares(game["fen"], move["from"], move["to"], promotion=move.get("promotion"))
        if san is None:
            st.session_state.today_game_promotion = (move["from"], move["to"])
        else:
            st.session_state.today_game_promotion = None
            st.session_state.today_game_reply = san
        st.rerun()
    promotion = st.session_state.get("today_game_promotion")
    if promotion and not reply:
        st.caption("Choose the piece this pawn becomes.")
        with st.container(horizontal=True, gap="xsmall"):
            for name, symbol in (("Queen", "q"), ("Rook", "r"), ("Bishop", "b"), ("Knight", "n")):
                if st.button(name, key=f"today-promo-{symbol}"):
                    san = san_for_squares(game["fen"], promotion[0], promotion[1], promotion=symbol)
                    if san:
                        st.session_state.today_game_promotion = None
                        st.session_state.today_game_reply = san
                    st.rerun()
    if reply:
        try:
            same = board.parse_san(reply) == board.parse_san(game["best"])
        except ValueError:
            same = reply.replace("#", "").replace("+", "") == game["best"].replace("#", "").replace("+", "")
        st.caption(f"You played {reply}.")
        st.write("That is the better move." if same else f"The better move is {game['best']}.")
        if st.button("Try again", key="today-game-retry"):
            st.session_state.today_game_reply = None
            st.session_state.today_game_promotion = None
            st.rerun()
        course, lesson_id = st.session_state.get("today_game_lesson", ("first", "loose-knight"))
        st.button(
            "Practice this idea", key="today-game-lesson",
            on_click=_leave_game_for_lesson, args=(course, lesson_id),
        )
