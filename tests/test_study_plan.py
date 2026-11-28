"""Bands, the next board, and review dates."""

from datetime import date
import unittest

from core.review_schedule import ReviewSchedule
from core.study_plan import (
    advance_review, choice_label, lesson_for_mistake, next_study, primer_chapters, primer_lock,
    silman_lock, silman_parts,
)


class StudyPlanTests(unittest.TestCase):
    def test_rating_bands_keep_later_material_shut(self):
        self.assertEqual(primer_chapters(579), frozenset({2, 3}))
        self.assertEqual(silman_parts(579), frozenset({1}))
        self.assertIn(7, primer_chapters(1200))
        self.assertEqual(silman_parts(1500), frozenset({1, 2, 3, 4}))
        self.assertNotIn(9, silman_parts(2000))
        self.assertIn(9, silman_parts(2300))
        self.assertEqual(primer_lock(1, 579), None)
        self.assertEqual(primer_lock(11, 579), None)
        self.assertEqual(primer_lock(7, 579), "Later")
        self.assertEqual(silman_lock(2, 579, earlier_cleared=True), "Later")
        self.assertEqual(silman_lock(2, 1200, earlier_cleared=False), "Finish the previous part")
        self.assertIsNone(silman_lock(2, 1200, earlier_cleared=True))

    def test_labels_drop_mate_and_check_marks(self):
        self.assertEqual(choice_label("Rh8#"), "Rh8")
        self.assertEqual(choice_label("Qxf7+"), "Qxf7")
        self.assertEqual(choice_label("e4"), "e4")

    def test_mistakes_open_a_matching_board(self):
        self.assertEqual(lesson_for_mistake("hanging_piece", 579), ("first", "loose-knight"))
        self.assertEqual(lesson_for_mistake("king_safety", 579), ("first", "castle-kingside"))
        self.assertEqual(lesson_for_mistake("opening_principle_violation", 579), ("first", "castle-kingside"))
        self.assertEqual(lesson_for_mistake("opening_principle_violation", 1300), ("primer", "ch7-tasks"))
        self.assertEqual(lesson_for_mistake("tactical_oversight", 579), ("primer", "pin"))

    def test_next_board_finishes_first_board_before_the_primer(self):
        nxt = next_study(
            rating=579, first_ids=("square-name", "rook-rank"), first_stars={"square-name": 3},
            primer=(("plan", 3), ("ch7-tasks", 7)), primer_passed={},
            silman=(("end-staircase", 1),), silman_passed={},
        )
        self.assertEqual(nxt, ("first", "rook-rank"))
        done = next_study(
            rating=579, first_ids=("square-name",), first_stars={"square-name": 1},
            primer=(("board-setup", 1), ("plan", 3)), primer_passed={},
            silman=(("end-staircase", 1),), silman_passed={},
        )
        self.assertEqual(done, ("primer", "plan"))

    def test_review_comes_back_tomorrow_then_in_a_week(self):
        today = date(2026, 10, 25)
        stage, due = advance_review(0, today, correct=True, first_clear=True)
        self.assertEqual((stage, due), (1, date(2026, 10, 26)))
        stage, due = advance_review(stage, due, correct=True, first_clear=False)
        self.assertEqual((stage, due), (2, date(2026, 11, 2)))
        stage, due = advance_review(1, today, correct=False, first_clear=False)
        self.assertEqual(due, date(2026, 10, 26))

    def test_schedule_returns_only_what_is_due(self):
        from pathlib import Path
        import tempfile
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "primer.sqlite3"
        schedule = ReviewSchedule(path, "Alice")
        schedule.cleared("primer", "plan", date(2026, 10, 25))
        self.assertEqual(schedule.due(date(2026, 10, 25)), [])
        self.assertEqual(schedule.due(date(2026, 10, 26)), [("primer", "plan")])
        schedule.reviewed("primer", "plan", False, date(2026, 10, 26))
        self.assertEqual(schedule.due(date(2026, 10, 27)), [("primer", "plan")])
        schedule.reviewed("primer", "plan", True, date(2026, 10, 27))
        self.assertEqual(schedule.due(date(2026, 10, 28)), [])
        self.assertEqual(ReviewSchedule(path, "alice").due(date(2026, 11, 3)), [("primer", "plan")])


if __name__ == "__main__":
    unittest.main()
