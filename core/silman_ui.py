"""Endgames, shown as one board at a time."""

from datetime import date
import sqlite3

import streamlit as st

from core.course_screen import render_course_screen
from core.primer_progress import LearningProgress
from core.review_schedule import ReviewSchedule
from core.silman import lessons, part_label
from core.silman_study import guide_for
from core.study_plan import silman_lock


def _reset_quiz() -> None:
    st.session_state.silman_board_fen = None
    st.session_state.silman_from = None
    st.session_state.silman_promotion = None
    st.session_state.silman_moved = None
    st.session_state.silman_feedback = None
    st.session_state.silman_peeked = False
    st.session_state.silman_show_guide = False
    st.session_state.silman_check_at = 0
    st.session_state.silman_try = st.session_state.get("silman_try", 0) + 1


def _prepare(config) -> dict[str, set[str]]:
    player = (st.session_state.get("username") or config.chess_com_username or "local-learner").strip() or "local-learner"
    path = config.sqlite_path.parent / "silman.sqlite3"
    identity = (str(path), player.casefold())
    if st.session_state.get("silman_profile") != identity:
        st.session_state.silman_profile = identity
        st.session_state.silman_passed = {}
        for key in list(st.session_state):
            if key in {"silman_lesson", "silman_part", "silman_shown", "silman_screen", "silman_chapter", "silman_example_choices"} or key.startswith(("silman_worked_", "silman_example_")):
                del st.session_state[key]
        _reset_quiz()
        try:
            store = LearningProgress(path, player)
            st.session_state.silman_progress_store = store
            st.session_state.silman_db = path
            st.session_state.silman_passed = store.all_passed()
            saved = store.last_lesson()
            if saved and any(item.id == saved for item in lessons()):
                st.session_state.silman_lesson = saved
                st.session_state.silman_screen = "play"
        except (OSError, sqlite3.Error):
            st.session_state.silman_progress_store = None
            st.warning("Lessons work, but progress could not be saved locally. Check the data/cache folder permissions.")
    return st.session_state.silman_passed


def _record(lesson_id: str, exercise: str, correct: bool) -> None:
    if correct:
        st.session_state.silman_passed.setdefault(lesson_id, set()).add(exercise)
    store = st.session_state.get("silman_progress_store")
    if store:
        try:
            store.record(lesson_id, exercise, correct)
        except (OSError, sqlite3.Error):
            st.warning("Your answer was checked, but progress could not be saved to disk.")
    if exercise == "board" and store and st.session_state.get("silman_db"):
        try:
            schedule = ReviewSchedule(st.session_state.silman_db, store.player)
            today = date.today()
            peeked = st.session_state.pop("silman_peeked", False)
            if st.session_state.get("silman_recall"):
                schedule.reviewed("silman", lesson_id, correct and not peeked, today)
            elif correct or peeked:
                schedule.cleared("silman", lesson_id, today)
        except (OSError, sqlite3.Error):
            st.warning("Your answer was checked, but your review schedule could not be saved to disk.")


def _bookmark(lesson_id: str) -> None:
    store = st.session_state.get("silman_progress_store")
    if store:
        try:
            store.bookmark(lesson_id)
        except (OSError, sqlite3.Error):
            st.warning("Your place in the course could not be saved to disk.")


def _silman_reason(lesson, catalog, passed) -> str | None:
    rating = int(st.session_state.get("user_rating", 700))
    earlier = [item for item in catalog if item.chapter == lesson.chapter - 1]
    cleared = not earlier or all("board" in passed.get(item.id, set()) for item in earlier)
    return silman_lock(lesson.chapter, rating, earlier_cleared=cleared or lesson.chapter == 1)


def render_silman(config) -> None:
    catalog = lessons()
    passed = _prepare(config)
    render_course_screen(
        title="Endgames",
        blurb="One board, then the point.",
        catalog=catalog,
        passed=passed,
        guide_for=lambda lesson: guide_for(lesson.id),
        record=_record,
        bookmark=_bookmark,
        chapter_heading=part_label,
        prefix="silman",
        container_key="endgame_board",
        locked_reason=lambda lesson: _silman_reason(lesson, catalog, passed),
    )
