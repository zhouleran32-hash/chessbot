"""Marks, unlocks, and legal-move grading for First board."""

import unittest

import chess

from core.path import Choice, Grade, Level, grade_ask, grade_move, open_ids, star_label, stars_for


def move_level(solution="e4", traps=()):
    return Level(
        id="sample", title="Sample", kind="move", prompt="Play the move.",
        fen=chess.STARTING_FEN, bullets=("One.", "Two.", "Three."),
        solution=solution, right_reply="The pawn steps to e4.",
        wrong_reply="That is not the pawn step.", traps=traps,
    )


class RuleTests(unittest.TestCase):
    def test_solution_uses_the_right_reply(self):
        level = move_level()
        self.assertTrue(grade_move(level, "e4").correct)
        self.assertEqual(grade_move(level, "e4").reply, "The pawn steps to e4.")

    def test_named_trap_uses_its_own_reply(self):
        level = move_level(traps=(("e3", "e3 is one square short."),))
        result = grade_move(level, "e3")
        self.assertFalse(result.correct)
        self.assertEqual(result.reply, "e3 is one square short.")

    def test_other_legal_move_uses_the_fallback(self):
        result = grade_move(move_level(), "d4")
        self.assertEqual(result, Grade(False, "That is not the pawn step."))

    def test_illegal_move_raises(self):
        with self.assertRaises(ValueError):
            grade_move(move_level(), "e5")

    def test_question_grades_the_selected_key(self):
        level = Level(
            id="ask", title="Ask", kind="ask", prompt="Which file?",
            fen=chess.STARTING_FEN, bullets=("One.", "Two.", "Three."),
            choices=(
                Choice("e", "e-file", True, "Yes, e."),
                Choice("d", "d-file", False, "The pawn is on e."),
            ),
        )
        self.assertTrue(grade_ask(level, "e").correct)
        self.assertFalse(grade_ask(level, "d").correct)

    def test_marks(self):
        self.assertEqual(stars_for(correct=True, attempt=1, revealed=False), 3)
        self.assertEqual(stars_for(correct=True, attempt=2, revealed=False), 2)
        self.assertEqual(stars_for(correct=False, attempt=1, revealed=False), 0)
        self.assertEqual(stars_for(correct=True, attempt=1, revealed=True), 1)
        self.assertEqual(star_label(0), "Not cleared")
        self.assertEqual(star_label(3), "★★★  First try")
        self.assertEqual(star_label(2), "★★☆  Cleared")
        self.assertEqual(star_label(1), "★☆☆  Shown")

    def test_open_ids_stop_at_the_first_uncleared_level(self):
        catalog = (
            Level("one", "One", "ask", "Q?", chess.STARTING_FEN, ("One.", "Two.", "Three.")),
            Level("two", "Two", "ask", "Q?", chess.STARTING_FEN, ("One.", "Two.", "Three.")),
            Level("three", "Three", "ask", "Q?", chess.STARTING_FEN, ("One.", "Two.", "Three.")),
        )
        self.assertEqual(open_ids(catalog, {}), {"one"})
        self.assertEqual(open_ids(catalog, {"one": 1}), {"one", "two"})
        self.assertEqual(open_ids(catalog, {"one": 3, "two": 2}), {"one", "two", "three"})
        self.assertEqual(open_ids(catalog, {"two": 3}), {"one"})


from core.path import levels


class CatalogTests(unittest.TestCase):
    def test_catalog_matches_the_spec(self):
        catalog = levels()
        self.assertEqual([level.id for level in catalog], [
            "square-name", "rook-rank", "bishop-color", "queen-reach", "knight-jump",
            "king-step", "pawn-take", "pawn-queen", "loose-knight", "out-of-check",
            "what-is-mate", "morphy-rook", "what-is-stalemate", "leave-the-queen",
            "castle-kingside", "reti-bishop",
        ])
        for level in catalog:
            self.assertEqual(len(level.bullets), 3)
            for bullet in level.bullets:
                self.assertLessEqual(len(bullet.split()), 12, bullet)
            chess.Board(level.fen)
            for frame in level.frames:
                chess.Board(frame.fen)
            if level.kind == "move":
                self.assertTrue(grade_move(level, level.solution).correct)
                for san, reply in level.traps:
                    result = grade_move(level, san)
                    self.assertFalse(result.correct)
                    self.assertEqual(result.reply, reply)
            else:
                correct = [choice for choice in level.choices if choice.correct]
                self.assertEqual(len(correct), 1)
                self.assertEqual(len(level.choices), 3)

        by_id = {level.id: level for level in catalog}
        self.assertTrue(chess.Board(by_id["what-is-mate"].fen).is_checkmate())
        self.assertTrue(chess.Board(by_id["morphy-rook"].fen).is_checkmate())
        self.assertTrue(chess.Board(by_id["reti-bishop"].fen).is_checkmate())
        self.assertTrue(chess.Board(by_id["what-is-stalemate"].fen).is_stalemate())
        self.assertTrue(chess.Board(by_id["out-of-check"].fen).is_check())
        self.assertEqual(len(by_id["morphy-rook"].frames), 3)
        self.assertEqual(len(by_id["reti-bishop"].frames), 4)
        leave = chess.Board(by_id["leave-the-queen"].fen)
        mate = leave.copy()
        mate.push_san("Qa7#")
        draw = leave.copy()
        draw.push_san("Qxb1")
        self.assertTrue(mate.is_checkmate())
        self.assertTrue(draw.is_stalemate())
        queen = grade_move(by_id["pawn-queen"], "e8=Q+")
        self.assertTrue(queen.correct)
