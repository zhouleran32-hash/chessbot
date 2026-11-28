# First board Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a 16-level path called First board, where each level is a board, one sentence, and a move or a question, with three bullets after the answer.

**Architecture:** New modules grade and store the path. The existing study board handles moves. Primer, Silman, and game review stay in place. The path is a radio destination in the normal app and a tab when review-only mode is off.

**Tech Stack:** Python, Streamlit, python-chess, the existing `chess_board` component, SQLite.

**Spec:** `docs/superpowers/specs/2026-10-25-first-board-design.md`

## Global Constraints

- No new runtime dependency. Fonts are files in the repo, not a CDN request.
- Comic Neue applies only inside the First board container. The study-room palette stays.
- A prompt is one sentence. A level has three bullets. Each bullet is at most 12 words.
- Path copy does not use "Let's", "Great job", "Awesome", "journey", or "unlock your potential".
- Marks: 3 on the first correct answer, 2 on a later correct answer, 1 when the answer is shown. The best mark is kept.
- Level 1 is open with an empty save. The next level opens when the current level has a mark of at least 1.
- Progress table `path_levels` lives in `config.sqlite_path.parent / "primer.sqlite3"`. Player names are stripped and casefolded.
- Do not rewrite Primer or Silman lessons, and do not change game-review grading.
- Skip every commit step unless the user has asked for a commit. The message under each commit step is the one to use when they have.

## File structure

- Create `core/path.py` — level types, move and question grading, marks, open levels.
- Create `core/path_levels.py` — the sixteen levels.
- Create `core/path_progress.py` — SQLite best-mark store.
- Create `core/path_style.py` — Comic Neue CSS for the path container.
- Create `core/path_ui.py` — map and level screen.
- Create `assets/fonts/ComicNeue-Regular.woff2`, `assets/fonts/ComicNeue-Bold.woff2`, `assets/fonts/OFL.txt`.
- Create `tests/test_path.py`, `tests/test_path_progress.py`, `tests/test_path_style.py`.
- Modify `app.py` — navigation, welcome card, tab.
- Modify `tests/test_app.py` — the path screen hides bullets until the answer.
- Modify `README.md` — one short mention of First board.

---

### Task 1: Grading and marks

**Files:**

- Create: `core/path.py`
- Test: `tests/test_path.py`

**Interfaces:**

- Consumes: nothing from later tasks.
- Produces: `Level`, `Choice`, `Frame`, `Grade`, `grade_move(level, san) -> Grade`, `grade_ask(level, key) -> Grade`, `stars_for(*, correct, attempt, revealed) -> int`, `star_label(stars) -> str`, `open_ids(catalog, earned) -> set[str]`.

- [ ] **Step 1: Write the failing test**

```python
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `work/verify-env/bin/python -m unittest tests.test_path -v`

Expected: FAIL because `core.path` does not exist. On a normal checkout, use the README virtualenv instead of `work/verify-env`.

- [ ] **Step 3: Write the implementation**

```python
"""Level rules for First board."""

from dataclasses import dataclass

import chess


@dataclass(frozen=True)
class Frame:
    fen: str
    caption: str


@dataclass(frozen=True)
class Choice:
    key: str
    label: str
    correct: bool
    reply: str


@dataclass(frozen=True)
class Level:
    id: str
    title: str
    kind: str
    prompt: str
    fen: str
    bullets: tuple[str, str, str]
    orientation: str = "white"
    solution: str | None = None
    right_reply: str = ""
    wrong_reply: str = ""
    traps: tuple[tuple[str, str], ...] = ()
    frames: tuple[Frame, ...] = ()
    choices: tuple[Choice, ...] = ()


@dataclass(frozen=True)
class Grade:
    correct: bool
    reply: str


def _move(board: chess.Board, san: str) -> chess.Move:
    try:
        move = board.parse_san(san)
    except ValueError as error:
        raise ValueError("That move is not legal in this position.") from error
    if move not in board.legal_moves:
        raise ValueError("That move is not legal in this position.")
    return move


def grade_move(level: Level, san: str) -> Grade:
    if level.kind != "move" or not level.solution:
        raise ValueError("This level asks a question.")
    board = chess.Board(level.fen)
    played = _move(board, san)
    if played == _move(board, level.solution):
        return Grade(True, level.right_reply)
    for trap, reply in level.traps:
        if played == _move(board, trap):
            return Grade(False, reply)
    return Grade(False, level.wrong_reply)


def grade_ask(level: Level, key: str) -> Grade:
    if level.kind != "ask":
        raise ValueError("This level wants a move.")
    for choice in level.choices:
        if choice.key == key:
            return Grade(choice.correct, choice.reply)
    raise ValueError("That answer is not one of the choices.")


def stars_for(*, correct: bool, attempt: int, revealed: bool) -> int:
    if revealed:
        return 1
    if correct and attempt == 1:
        return 3
    if correct:
        return 2
    return 0


def star_label(stars: int) -> str:
    if stars <= 0:
        return "Not cleared"
    name = {1: "Shown", 2: "Cleared", 3: "First try"}[stars]
    return f"{'★' * stars}{'☆' * (3 - stars)}  {name}"


def open_ids(catalog: tuple[Level, ...], earned: dict[str, int]) -> set[str]:
    opened = set()
    for index, level in enumerate(catalog):
        if index and earned.get(catalog[index - 1].id, 0) < 1:
            break
        opened.add(level.id)
    return opened
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `work/verify-env/bin/python -m unittest tests.test_path -v`

Expected: PASS

- [ ] **Step 5: Commit**

Skip unless the user asked for a commit.

```bash
git add core/path.py tests/test_path.py
git commit -m "$(cat <<'EOF'
Add First board grading and level marks.

EOF
)"
```

---

### Task 2: The sixteen levels

**Files:**

- Create: `core/path_levels.py`
- Modify: `core/path.py`
- Test: `tests/test_path.py`

**Interfaces:**

- Consumes: `Level`, `Choice`, `Frame` from `core/path.py`.
- Produces: `LEVELS` in `core/path_levels.py`, and `levels() -> tuple[Level, ...]` in `core/path.py`.

- [ ] **Step 1: Append the failing catalog test**

Append this class to `tests/test_path.py`:

```python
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
            board = chess.Board(level.fen)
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
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `work/verify-env/bin/python -m unittest tests.test_path.CatalogTests -v`

Expected: FAIL because `levels` is not defined.

- [ ] **Step 3: Add `levels()` and the catalog**

Append to `core/path.py`:

```python
def levels() -> tuple[Level, ...]:
    from core.path_levels import LEVELS
    return LEVELS
```

Create `core/path_levels.py` with exactly this module:

```python
"""Sixteen First board levels. Copy and positions come from the design spec."""

from core.path import Choice, Frame, Level


def _move(id, title, prompt, fen, bullets, solution, right, wrong, traps=()):
    return Level(
        id=id, title=title, kind="move", prompt=prompt, fen=fen, bullets=bullets,
        solution=solution, right_reply=right, wrong_reply=wrong, traps=traps,
    )


def _ask(id, title, prompt, fen, bullets, choices, frames=()):
    return Level(
        id=id, title=title, kind="ask", prompt=prompt, fen=fen, bullets=bullets,
        choices=choices, frames=frames,
    )


LEVELS = (
    _ask(
        "square-name", "Name the square", "Which square is the white pawn on?",
        "8/8/8/8/4P3/8/8/8 w - - 0 1",
        ("Files run from a to h, left to right.", "Ranks run from 1 to 8, nearest to farthest.", "This pawn is on the e-file and rank 4."),
        (
            Choice("e5", "e5", False, "e5 is one rank farther up. The pawn is still on rank 4."),
            Choice("e4", "e4", True, "The pawn is on e4."),
            Choice("d4", "d4", False, "d4 is the next file to the left. This pawn is on the e-file."),
        ),
    ),
    _move(
        "rook-rank", "The rook", "Take the knight with the rook.",
        "8/8/8/8/R6n/8/8/8 w - - 0 1",
        ("A rook moves any distance on an empty rank or file.", "It cannot jump.", "The knight on h4 shares the rook's rank."),
        "Rxh4", "The rook takes the knight on h4.", "The knight is on h4, on the same rank.",
        (("Ra8", "a8 is empty. The knight is on h4."),),
    ),
    _move(
        "bishop-color", "The bishop", "Take the pawn the bishop can reach.",
        "8/8/8/2p3p1/8/8/8/2B5 w - - 0 1",
        ("A bishop stays on squares of one color.", "It moves diagonally through empty squares.", "g5 is on the bishop's diagonal. c5 is not."),
        "Bxg5", "The bishop takes the pawn on g5.", "g5 is on the diagonal from c1.",
        (("Ba3", "That misses the pawn. The bishop takes on g5."),),
    ),
    _move(
        "queen-reach", "The queen", "Take the bishop with the queen.",
        "8/8/8/7b/8/8/8/3Q4 w - - 0 1",
        ("A queen moves like a rook or a bishop.", "The path has to be clear.", "The bishop on h5 sits on the queen's diagonal."),
        "Qxh5", "The queen takes the bishop on h5.", "The bishop is on h5. The queen can reach it.",
        (("Qd8", "d8 is empty. The bishop is on h5."),),
    ),
    _move(
        "knight-jump", "The knight", "Take the pawn a knight can reach.",
        "8/8/8/8/8/1pp5/8/1N6 w - - 0 1",
        ("A knight jumps in an L: two squares, then one.", "Pieces in the way do not block it.", "c3 is an L from b1. b3 is not."),
        "Nxc3", "The knight jumps to c3 and takes the pawn.", "c3 is the L from b1.",
        (("Na3", "Na3 takes nothing. The pawn is on c3."),),
    ),
    _move(
        "king-step", "The king", "Take the pawn the king can reach.",
        "8/8/4p3/4p3/4K3/8/8/8 w - - 0 1",
        ("A king moves one square, in any direction.", "e5 is one step forward.", "e6 is two steps away."),
        "Kxe5", "The king takes the pawn on e5.", "The king only moves one square. e5 is in reach.",
        (("Kd3", "Kd3 steps aside. The pawn the king can take is on e5."),),
    ),
    _move(
        "pawn-take", "The pawn", "Take the black pawn.",
        "8/8/8/3p4/4P3/8/8/8 w - - 0 1",
        ("A pawn steps forward.", "It captures one square diagonally forward.", "The black pawn is on d5, beside the pawn's next square."),
        "exd5", "The pawn takes on d5.", "Take on d5.",
        (("e5", "e5 walks past the pawn. A pawn captures diagonally, onto d5."),),
    ),
    _move(
        "pawn-queen", "Promotion", "Advance the pawn and make a queen.",
        "k7/4P3/8/8/8/8/8/7K w - - 0 1",
        ("A pawn on the last rank promotes.", "It can become a queen, rook, bishop, or knight.", "The queen is the piece that reaches farthest."),
        "e8=Q", "The pawn becomes a queen.", "Push the pawn to e8 and choose a queen.",
        (
            ("e8=R", "A rook promotes legally. The queen reaches farther."),
            ("e8=B", "A bishop promotes legally. The queen reaches farther."),
            ("e8=N", "A knight promotes legally. The queen reaches farther."),
        ),
    ),
    _move(
        "loose-knight", "The loose knight", "Take the piece that has no defender.",
        "8/8/1p6/8/n7/8/8/3QK3 w - - 0 1",
        ("Look for a defender before you take.", "The knight on a4 has no defender.", "The pawn on b6 does not guard a4."),
        "Qxa4", "The queen takes the knight. Nothing was defending it.", "The knight on a4 has no defender. Take it.",
        (("Qd8", "The loose piece is the knight on a4."),),
    ),
    _ask(
        "out-of-check", "Check", "How does the king get out of check?",
        "4r3/8/8/8/8/8/8/4K3 w - - 0 1",
        ("A check has to be answered on this move.", "The rook checks straight down the e-file.", "The king must step off that file."),
        (
            Choice("e2", "Move the king to e2", False, "e2 is still on the file, so the rook still checks."),
            Choice("off", "Leave the e-file", True, "Kd1, Kd2, Kf1, and Kf2 all step off the file."),
            Choice("take", "Capture the rook", False, "Nothing on this board attacks the rook on e8."),
        ),
    ),
    _ask(
        "what-is-mate", "Checkmate", "What is this position?",
        "6k1/6Q1/6K1/8/8/8/8/8 b - - 0 1",
        ("Checkmate means check, with no way out.", "The queen on g7 is defended by the king on g6.", "Black cannot capture, block, or flee."),
        (
            Choice("stale", "Stalemate", False, "The king is in check, so this cannot be stalemate."),
            Choice("mate", "Checkmate", True, "The king is in check from the queen, and every escape square is covered."),
            Choice("take", "The king can take the queen", False, "The queen on g7 is defended by the king on g6."),
        ),
    ),
    _ask(
        "morphy-rook", "Morphy's rook", "The rook has landed on d8. What is it?",
        "1n1Rkb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2K5 b k - 1 17",
        ("Morphy vs the Duke and the Count, Paris 1858.", "The rook on d8 is defended by the bishop on g5.", "Black has no capture, block, or flight."),
        (
            Choice("take", "The king can take the rook", False, "The bishop on g5 defends the rook on d8."),
            Choice("block", "Black can block the check", False, "The rook is beside the king. There is no square between them."),
            Choice("mate", "Checkmate", True, "The king is in check from the rook, and there is no way out."),
        ),
        (
            Frame("4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16", "White to play"),
            Frame("1Q2kb1r/p2n1ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 b k - 1 16", "Queen checks from b8"),
            Frame("1n2kb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 w k - 0 17", "Knight takes the queen"),
        ),
    ),
    _ask(
        "what-is-stalemate", "Stalemate", "Black has no move, and is not in check. What is this?",
        "k7/8/K7/8/8/8/8/1Q6 b - - 0 1",
        ("Stalemate is no legal move, and no check.", "The king on a8 cannot reach a free square.", "White's queen on b1 covers b7 and b8."),
        (
            Choice("mate", "Checkmate", False, "The king is not in check. Checkmate needs a check."),
            Choice("stale", "Stalemate", True, "No check, and Black has no legal move. The game is drawn."),
            Choice("white", "White is in check", False, "It is Black to move, and the white king is not in check."),
        ),
    ),
    _move(
        "leave-the-queen", "Leave the queen", "Find checkmate. Leave the queen on b1.",
        "k7/8/K7/8/8/8/8/1q4Q1 w - - 0 1",
        ("Stalemate is no legal move, and no check.", "Taking the queen on b1 leaves the king with nothing.", "Qa7 is check, and the king cannot escape."),
        "Qa7#", "Qa7 is checkmate. The queen on b1 stays.", "Look for a queen check on a7.",
        (("Qxb1", "Qxb1 is stalemate. The black king is not in check and has no move."),),
    ),
    _move(
        "castle-kingside", "Castle king's side", "Castle on the king's side.",
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
        ("Castling moves the king two squares and the rook jumps over.", "King's side puts the king on g1 and the rook on f1.", "The other way goes toward c1."),
        "O-O", "King to g1, rook to f1.", "Castle king's side. The king moves two squares toward h1.",
        (("O-O-O", "That is queen's side. King's side leaves the king on g1."),),
    ),
    _ask(
        "reti-bishop", "Réti's bishop", "Which white piece gives checkmate?",
        "rnbB1b1r/ppk2ppp/2p5/4q3/4n3/8/PPP2PPP/2KR1BNR b - - 3 11",
        ("Réti vs Tartakower, Vienna 1910.", "White gave the queen on d8.", "The rook on d1 defends the bishop."),
        (
            Choice("rook", "The rook on d1", False, "The bishop on d8 stands between that rook and the king."),
            Choice("bishop", "The bishop on d8", True, "That bishop checks the king on c7. The rook on d1 defends the bishop."),
            Choice("queen", "The queen", False, "The queen was taken on d8. She is not on the board."),
        ),
        (
            Frame("rnbQkb1r/pp3ppp/2p5/4q3/4n3/8/PPPB1PPP/2KR1BNR b kq - 1 9", "Queen checks on d8"),
            Frame("rnbk1b1r/pp3ppp/2p5/4q3/4n3/8/PPPB1PPP/2KR1BNR w - - 0 10", "King takes the queen"),
            Frame("rnbk1b1r/pp3ppp/2p5/4q1B1/4n3/8/PPP2PPP/2KR1BNR b - - 1 10", "Bishop checks from g5"),
            Frame("rnb2b1r/ppk2ppp/2p5/4q1B1/4n3/8/PPP2PPP/2KR1BNR w - - 2 11", "King steps to c7"),
        ),
    ),
)
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `work/verify-env/bin/python -m unittest tests.test_path -v`

Expected: PASS

- [ ] **Step 5: Commit**

Skip unless the user asked for a commit.

```bash
git add core/path.py core/path_levels.py tests/test_path.py
git commit -m "$(cat <<'EOF'
Add the sixteen First board levels.

EOF
)"
```

---

### Task 3: Saved marks

**Files:**

- Create: `core/path_progress.py`
- Test: `tests/test_path_progress.py`

**Interfaces:**

- Consumes: the player string rule from `LearningProgress`: strip, casefold, empty becomes `local-learner`.
- Produces: `PathProgress(path, player)` with `record(level: str, stars: int) -> None` and `earned() -> dict[str, int]`.

- [ ] **Step 1: Write the failing test**

```python
"""Best mark per player for First board."""

from pathlib import Path
import tempfile
import unittest

from core.path_progress import PathProgress


class PathProgressTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "cache" / "primer.sqlite3"

    def test_best_mark_survives_and_stays_with_one_player(self):
        progress = PathProgress(self.path, "Alice")
        progress.record("square-name", 1)
        progress.record("square-name", 3)
        progress.record("square-name", 2)
        reopened = PathProgress(self.path, "alice")
        self.assertEqual(reopened.earned(), {"square-name": 3})
        self.assertEqual(PathProgress(self.path, "bob").earned(), {})

    def test_attempts_count_resolutions_and_reject_a_zero(self):
        from contextlib import closing
        import sqlite3

        progress = PathProgress(self.path, "local-learner")
        progress.record("rook-rank", 2)
        progress.record("rook-rank", 2)
        with closing(sqlite3.connect(self.path)) as connection:
            attempts = connection.execute(
                "SELECT attempts FROM path_levels WHERE player=? AND level=?",
                ("local-learner", "rook-rank"),
            ).fetchone()[0]
        self.assertEqual(attempts, 2)
        with self.assertRaises(ValueError):
            progress.record("rook-rank", 0)
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `work/verify-env/bin/python -m unittest tests.test_path_progress -v`

Expected: FAIL because `core.path_progress` does not exist.

- [ ] **Step 3: Write the implementation**

```python
"""Best First board mark for one player, stored beside Primer progress."""

from contextlib import closing
from pathlib import Path
import sqlite3


class PathProgress:
    def __init__(self, path: str | Path, player: str):
        self.path = Path(path)
        self.player = player.strip().casefold() or "local-learner"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS path_levels (
                    player TEXT NOT NULL,
                    level TEXT NOT NULL,
                    stars INTEGER NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (player, level)
                )
            """)

    def record(self, level: str, stars: int) -> None:
        if stars not in {1, 2, 3}:
            raise ValueError("Stars are 1, 2, or 3.")
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            with connection:
                connection.execute("""
                    INSERT INTO path_levels (player, level, stars, attempts)
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(player, level) DO UPDATE SET
                        stars = MAX(path_levels.stars, excluded.stars),
                        attempts = path_levels.attempts + 1
                """, (self.player, level, stars))

    def earned(self) -> dict[str, int]:
        with closing(sqlite3.connect(self.path, timeout=10)) as connection:
            rows = connection.execute(
                "SELECT level, stars FROM path_levels WHERE player=?",
                (self.player,),
            )
            return {level: stars for level, stars in rows}
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `work/verify-env/bin/python -m unittest tests.test_path_progress -v`

Expected: PASS

- [ ] **Step 5: Commit**

Skip unless the user asked for a commit.

```bash
git add core/path_progress.py tests/test_path_progress.py
git commit -m "$(cat <<'EOF'
Save the best First board mark per player.

EOF
)"
```

---

### Task 4: Path font

**Files:**

- Create: `assets/fonts/ComicNeue-Regular.woff2`
- Create: `assets/fonts/ComicNeue-Bold.woff2`
- Create: `assets/fonts/OFL.txt`
- Create: `core/path_style.py`
- Test: `tests/test_path_style.py`

**Interfaces:**

- Consumes: nothing.
- Produces: `path_css() -> str`, `path_styles() -> None`.

- [ ] **Step 1: Write the failing test**

```python
"""First board loads a local face and does not call a font CDN."""

import unittest

from core.path_style import path_css


class PathStyleTests(unittest.TestCase):
    def test_css_embeds_comic_neue_without_a_cdn(self):
        css = path_css()
        self.assertIn("Comic Neue", css)
        self.assertIn(".st-key-first_board", css)
        self.assertNotIn("fonts.googleapis.com", css)
        self.assertNotIn("cdn.jsdelivr.net", css)
        self.assertGreater(len(css), 20000)
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `work/verify-env/bin/python -m unittest tests.test_path_style -v`

Expected: FAIL because `core.path_style` does not exist.

- [ ] **Step 3: Vendor the font and write the CSS helper**

Comic Neue is under the SIL Open Font License. Download the Latin woff2 files and the license. Do not link these URLs from the app.

```bash
mkdir -p assets/fonts
curl -fsSL -o assets/fonts/ComicNeue-Regular.woff2 \
  https://cdn.jsdelivr.net/fontsource/fonts/comic-neue@5.2.5/latin-400-normal.woff2
curl -fsSL -o assets/fonts/ComicNeue-Bold.woff2 \
  https://cdn.jsdelivr.net/fontsource/fonts/comic-neue@5.2.5/latin-700-normal.woff2
curl -fsSL -o assets/fonts/OFL.txt \
  https://raw.githubusercontent.com/google/fonts/main/ofl/comicneue/OFL.txt
```

Create `core/path_style.py`:

```python
"""Comic Neue for the First board container."""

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
        _CSS = _face(400, "ComicNeue-Regular.woff2") + _face(700, "ComicNeue-Bold.woff2") + """
        .st-key-first_board, .st-key-first_board h1, .st-key-first_board h2,
        .st-key-first_board h3, .st-key-first_board p, .st-key-first_board li,
        .st-key-first_board label, .st-key-first_board button {
          font-family: "Comic Neue", "Segoe UI", sans-serif;
        }
        .st-key-first_board h1, .st-key-first_board h2, .st-key-first_board h3 {
          font-weight: 700; letter-spacing: 0;
        }
        """
    return _CSS


def path_styles() -> None:
    import streamlit as st
    st.html(f"<style>{path_css()}</style>")
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `work/verify-env/bin/python -m unittest tests.test_path_style -v`

Expected: PASS

- [ ] **Step 5: Commit**

Skip unless the user asked for a commit.

```bash
git add assets/fonts core/path_style.py tests/test_path_style.py
git commit -m "$(cat <<'EOF'
Use a local Comic Neue face on First board.

EOF
)"
```

---

### Task 5: Map and level screen

**Files:**

- Create: `core/path_ui.py`

**Interfaces:**

- Consumes: `levels`, `open_ids`, `star_label`, `stars_for`, `grade_move`, `grade_ask`, `PathProgress.record`, `PathProgress.earned`, `path_styles`, `chess_board`, `legal_destinations`, `board_state`, `san_for_squares`.
- Produces: `render_path(config) -> None`. Session keys: `path_level`, `path_attempt`, `path_resolved`, `path_revealed`, `path_reply`, `path_fen`, `path_last`, `path_promotion`.

There is no small unit test for this module. Task 6 loads it through the app and checks the visible copy.

- [ ] **Step 1: Write the screen**

Create `core/path_ui.py`:

```python
"""Map and one-screen levels for First board."""

import chess
import chess.svg
import streamlit as st

from core.board_widget import board_state, chess_board, legal_destinations
from core.path import grade_ask, grade_move, levels, open_ids, star_label, stars_for
from core.path_progress import PathProgress
from core.path_style import path_styles
from core.primer import san_for_squares


def _player(config) -> str:
    name = st.session_state.get("username") or config.chess_com_username or "local-learner"
    return name.strip() or "local-learner"


def _store(config) -> PathProgress:
    return PathProgress(config.sqlite_path.parent / "primer.sqlite3", _player(config))


def _enter(level_id: str) -> None:
    st.session_state.path_level = level_id
    st.session_state.path_attempt = 0
    st.session_state.path_resolved = False
    st.session_state.path_revealed = False
    st.session_state.path_reply = None
    st.session_state.path_fen = None
    st.session_state.path_last = None
    st.session_state.path_promotion = None


def _resolve(config, level, *, correct: bool, reply: str, fen: str | None, last, revealed: bool) -> None:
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
    st.session_state.path_promotion = None
    _store(config).record(level.id, stars_for(correct=True, attempt=attempt, revealed=revealed))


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
    earned = _store(config).earned()
    opened = open_ids(catalog, earned)
    st.header("First board")
    st.markdown(
        "Sixteen short boards.\n\n"
        "- Pieces and how they capture\n"
        "- Mate, stalemate, castling\n"
        "- Two real games, one question each"
    )
    for level in catalog:
        picture, words, action = st.columns([1, 4, 1], vertical_alignment="center")
        with picture:
            st.image(
                chess.svg.board(chess.Board(level.fen), size=96, coordinates=False),
                width=96,
            )
        with words:
            st.markdown(f"**{level.title}**")
            if level.id in opened:
                st.caption(star_label(earned.get(level.id, 0)))
            else:
                st.caption("Locked")
        with action:
            if level.id not in opened:
                continue
            label = "Replay" if earned.get(level.id, 0) else "Play"
            if st.button(label, key=f"path-open-{level.id}"):
                _enter(level.id)
                st.rerun()


def _level(config, catalog, level) -> None:
    if st.button("Map", key="path-map"):
        st.session_state.path_level = None
        st.rerun()
    st.header(level.title)
    for frame in level.frames:
        st.image(chess.svg.board(chess.Board(frame.fen), size=220, coordinates=False), width=220)
        st.caption(frame.caption)
    display = st.session_state.get("path_fen") or level.fen
    position = chess.Board(display)
    state = board_state(position)
    interactive = level.kind == "move" and not st.session_state.get("path_resolved")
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
    st.write(level.prompt)
    promotion = st.session_state.get("path_promotion")
    if promotion and interactive:
        st.caption("Choose the piece this pawn becomes.")
        for name, symbol in (("Queen", "q"), ("Rook", "r"), ("Bishop", "b"), ("Knight", "n")):
            if st.button(name, key=f"path-promo-{level.id}-{symbol}"):
                san = san_for_squares(level.fen, promotion[0], promotion[1], promotion=symbol)
                if san:
                    _play(config, level, san)
                st.rerun()
    if level.kind == "ask" and not st.session_state.get("path_resolved"):
        for choice in level.choices:
            if st.button(choice.label, key=f"path-choice-{level.id}-{choice.key}"):
                graded = grade_ask(level, choice.key)
                _resolve(
                    config, level, correct=graded.correct, reply=graded.reply,
                    fen=None, last=None, revealed=False,
                )
                st.rerun()
    reply = st.session_state.get("path_reply")
    if reply:
        st.write(reply[1])
    if st.session_state.get("path_resolved"):
        earned = _store(config).earned().get(level.id, 0)
        st.caption(star_label(earned))
        for line in level.bullets:
            st.markdown(f"- {line}")
        index = [item.id for item in catalog].index(level.id)
        if index + 1 < len(catalog):
            if st.button("Next", key="path-next"):
                _enter(catalog[index + 1].id)
                st.rerun()
        return
    if st.button("Show the answer", key=f"path-show-{level.id}"):
        _reveal(config, level)
        st.rerun()


def render_path(config) -> None:
    path_styles()
    with st.container(key="first_board"):
        catalog = levels()
        selected = st.session_state.get("path_level")
        level = next((item for item in catalog if item.id == selected), None)
        earned = _store(config).earned()
        if level is None or level.id not in open_ids(catalog, earned):
            st.session_state.path_level = None
            _map(config, catalog)
            return
        _level(config, catalog, level)
```

- [ ] **Step 2: Import check**

Run: `work/verify-env/bin/python -c "from core.path_ui import render_path"`

Expected: no output and exit code 0.

- [ ] **Step 3: Commit**

Skip unless the user asked for a commit.

```bash
git add core/path_ui.py
git commit -m "$(cat <<'EOF'
Add the First board map and level screen.

EOF
)"
```

---

### Task 6: Put the path in the app

**Files:**

- Modify: `app.py`
- Modify: `tests/test_app.py`
- Modify: `README.md`

**Interfaces:**

- Consumes: `render_path(config)`.
- Produces: radio value `First board`, welcome button `Play First board`, and a `First board` tab when review-only mode is off.

- [ ] **Step 1: Write the failing app test**

Add this method to `DashboardTests` in `tests/test_app.py`:

```python
def test_first_board_hides_bullets_until_the_square_is_named(self):
    self.config = replace(self.config, review_only=True, chess_com_username="player")
    self.run_app()
    self.app.radio(key="main_section").set_value("First board")
    self.run_app()
    self.assertIn("Name the square", self.text())
    self.assertNotIn("Which square is the white pawn on?", self.text())
    self.button("Play").click()
    self.run_app()
    self.assertIn("Which square is the white pawn on?", self.text())
    self.assertNotIn("Files run from a to h, left to right.", self.text())
    self.button("e4").click()
    self.run_app()
    self.assertIn("The pawn is on e4.", self.text())
    self.assertIn("Files run from a to h, left to right.", self.text())
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `work/verify-env/bin/python -m unittest tests.test_app.DashboardTests.test_first_board_hides_bullets_until_the_square_is_named -v`

Expected: FAIL because the radio has no `First board` value.

- [ ] **Step 3: Wire navigation**

In `app.py`, import `render_path` from `core.path_ui`.

Add this callback beside `_open_primer`:

```python
def _open_path() -> None:
    st.session_state.main_section = "First board"
```

In `_welcome`, replace the Primer card body. Keep the existing `st.image(...)` call. The card becomes:

```python
with st.container(border=True, key="welcome_primer"):
    st.subheader("Play a short board.")
    st.image(
        chess.svg.board(
            chess.Board(), size=260, coordinates=False,
            colors={"square light": "#E6E4D5", "square dark": "#73866B"},
        ),
        width="stretch", alt="Starting chess position, previewing the lesson boards",
    )
    st.markdown("- One picture\n- One question, or one move\n- Three lines after you answer")
    if config.review_only:
        st.button(
            "Play First board", key="start_path", width="stretch",
            icon=":material/chess_pawn:", on_click=_open_path,
        )
        st.button("Open the Primer", key="start_primer", width="stretch", icon=":material/menu_book:", on_click=_open_primer)
        st.button("Open endgames", key="start_silman", width="stretch", icon=":material/school:", on_click=_open_silman)
    else:
        st.caption("Open First board, the Primer, or endgames from the tabs above.")
    st.caption("Sixteen boards in First board. The Primer and Silman stay in the menu.")
```

In `main`, when `config.review_only` is true, change the radio options to:

```python
["Your games", "First board", "The Soviet Chess Primer", "Silman's endgame course"]
```

Add `"First board": "First board"` to the `format_func` dict. After the radio, before the Primer branch:

```python
if section == "First board":
    render_path(config)
    return
```

When review-only mode is off, change the tab unpacking to:

```python
review_tab, plan_tab, path_tab, primer_tab, silman_tab = st.tabs(
    ["Game review", "Improvement plan", "First board", "The Soviet Chess Primer", "Silman's endgame course"]
)
```

Render `render_path(config)` inside `path_tab`, and leave the other tab bodies as they are.

In `README.md`, after the paragraph that points at `UI_UPDATE.md`, add:

```markdown
First board is a separate 16-level path. Each level shows a board and one sentence, then a move or a question. Three short lines appear after the answer. The Primer and the endgame course are unchanged.
```

- [ ] **Step 4: Run the tests**

Run:

```bash
work/verify-env/bin/python -m unittest tests.test_path tests.test_path_progress tests.test_path_style tests.test_app.DashboardTests.test_first_board_hides_bullets_until_the_square_is_named -v
work/verify-env/bin/python -m unittest discover -s tests -v
```

Expected: the new tests PASS. The full discovery run stays green. Existing Primer radio tests still select `The Soviet Chess Primer`.

- [ ] **Step 5: Commit**

Skip unless the user asked for a commit.

```bash
git add app.py tests/test_app.py README.md
git commit -m "$(cat <<'EOF'
Open First board from the study room.

EOF
)"
```

---

## Self-review

Spec coverage:

- Sixteen levels, attempt before bullets, master frames, scenarios, and both games are Task 2 and Task 5.
- Marks, unlocks, and replay keeping the best mark are Tasks 1, 3, and 5.
- Comic Neue, local files, and the existing palette are Task 4 and the container key in Task 5.
- Old courses and game review stay put. Task 6 only adds a destination.
- The app test checks that the square bullets are absent until `e4` is chosen.

No separate plan is needed. The path is one screen, one store, and one catalog.
