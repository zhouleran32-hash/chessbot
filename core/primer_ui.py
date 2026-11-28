"""Learn chess, shown as one board at a time."""

from datetime import date
import sqlite3

import streamlit as st

from core.course_screen import render_course_screen
from core.primer import chapter_label, lessons
from core.primer_progress import LearningProgress
from core.primer_study import guide_for
from core.review_schedule import ReviewSchedule
from core.study_plan import primer_lock


def _reset_quiz_position() -> None:
    st.session_state.primer_board_fen = None
    st.session_state.primer_from = None
    st.session_state.primer_promotion = None
    st.session_state.primer_moved = None
    st.session_state.primer_feedback = None
    st.session_state.primer_peeked = False
    st.session_state.primer_show_guide = False
    st.session_state.primer_check_at = 0
    st.session_state.primer_try = st.session_state.get("primer_try", 0) + 1


def _appendix_collection(lesson_id: str) -> str:
    for prefix, label in (
        ("app-two-", "Two-move problems"),
        ("app-three-", "Three-move problems"),
        ("app-more-", "Longer problems"),
        ("app-win-", "Winning studies"),
        ("app-draw-", "Drawing studies"),
    ):
        if lesson_id.startswith(prefix):
            return label
    return "Getting started"


def _prepare_progress(config) -> dict[str, set[str]]:
    player = (st.session_state.get("username") or config.chess_com_username or "local-learner").strip() or "local-learner"
    path = config.sqlite_path.parent / "primer.sqlite3"
    identity = (str(path), player.casefold())
    if st.session_state.get("primer_profile") != identity:
        st.session_state.primer_profile = identity
        st.session_state.primer_passed = {}
        for key in list(st.session_state):
            if key in {
                "primer_lesson", "primer_chapter", "primer_collection", "primer_shown", "primer_screen",
                "primer_example_choices",
            } or key.startswith(("concept_choice_", "concept_check_", "worked_", "example_", "primer_worked_", "primer_example_")):
                del st.session_state[key]
        _reset_quiz_position()
        try:
            store = LearningProgress(path, player)
            st.session_state.primer_progress_store = store
            st.session_state.primer_db = path
            st.session_state.primer_passed = store.all_passed()
            saved = store.last_lesson()
            if saved and any(item.id == saved for item in lessons()):
                st.session_state.primer_lesson = saved
                st.session_state.primer_screen = "play"
        except (OSError, sqlite3.Error):
            st.session_state.primer_progress_store = None
            st.warning("Lessons work, but progress could not be saved locally. Check the data/cache folder permissions.")
    return st.session_state.primer_passed


def _record_result(lesson_id: str, exercise: str, correct: bool) -> None:
    if correct:
        st.session_state.primer_passed.setdefault(lesson_id, set()).add(exercise)
    store = st.session_state.get("primer_progress_store")
    if store:
        try:
            store.record(lesson_id, exercise, correct)
        except (OSError, sqlite3.Error):
            st.warning("Your answer was checked, but progress could not be saved to disk.")
    if exercise == "board" and store and st.session_state.get("primer_db"):
        try:
            schedule = ReviewSchedule(st.session_state.primer_db, store.player)
            today = date.today()
            peeked = st.session_state.pop("primer_peeked", False)
            if st.session_state.get("primer_recall"):
                schedule.reviewed("primer", lesson_id, correct and not peeked, today)
            elif correct or peeked:
                schedule.cleared("primer", lesson_id, today)
        except (OSError, sqlite3.Error):
            st.warning("Your answer was checked, but your review schedule could not be saved to disk.")


def _bookmark(lesson_id: str) -> None:
    store = st.session_state.get("primer_progress_store")
    if store:
        try:
            store.bookmark(lesson_id)
        except (OSError, sqlite3.Error):
            st.warning("Your place in the course could not be saved to disk.")


def _group(lesson) -> str | None:
    if lesson.chapter == 11:
        return _appendix_collection(lesson.id)
    return None


def render_primer(config) -> None:
    catalog = lessons()
    passed = _prepare_progress(config)
    render_course_screen(
        title="Learn chess",
        blurb="Chapters 1–10 and the appendix. One board, then the point.",
        catalog=catalog,
        passed=passed,
        guide_for=lambda lesson: guide_for(lesson.id, lesson.chapter),
        record=_record_result,
        bookmark=_bookmark,
        chapter_heading=chapter_label,
        prefix="primer",
        group_for=_group,
        container_key="learn_board",
        locked_reason=lambda lesson: primer_lock(lesson.chapter, int(st.session_state.get("user_rating", 700))),
    )
