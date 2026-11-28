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


def levels() -> tuple[Level, ...]:
    from core.path_levels import LEVELS
    return LEVELS
