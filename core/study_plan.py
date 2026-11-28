"""What a player is allowed to study, and what they should do today."""

from datetime import date, timedelta


def primer_chapters(rating: int) -> frozenset[int]:
    """Primer chapters for this rating. Chapter 1 is First board. The appendix is a shelf."""
    if rating < 1000:
        return frozenset({2, 3})
    if rating < 1400:
        return frozenset({2, 3, 7})
    if rating < 1800:
        return frozenset({2, 3, 4, 5, 6, 7})
    return frozenset({2, 3, 4, 5, 6, 7, 8, 9, 10})


def silman_parts(rating: int) -> frozenset[int]:
    """Silman parts for this rating. Part 9 stays shut until 2200."""
    if rating < 1000:
        cap = 1
    elif rating < 1200:
        cap = 2
    elif rating < 1400:
        cap = 3
    elif rating < 1600:
        cap = 4
    elif rating < 1800:
        cap = 5
    elif rating < 2000:
        cap = 6
    elif rating < 2200:
        cap = 7
    else:
        cap = 9
    return frozenset(range(1, cap + 1))


def primer_lock(chapter: int, rating: int) -> str | None:
    if chapter == 1 or chapter == 11:
        return None
    if chapter not in primer_chapters(rating):
        return "Later"
    return None


def silman_lock(part: int, rating: int, *, earlier_cleared: bool) -> str | None:
    if part not in silman_parts(rating):
        return "Later"
    if part > 1 and not earlier_cleared:
        return "Finish the previous part"
    return None


def choice_label(san: str) -> str:
    """Keep the move name and drop the mate or check mark."""
    return san.replace("#", "").replace("+", "")


def lesson_for_mistake(category: str, rating: int) -> tuple[str, str]:
    """Course and lesson id for a review category."""
    if category == "king_safety":
        return ("first", "castle-kingside")
    if category == "opening_principle_violation" and 7 in primer_chapters(rating):
        return ("primer", "ch7-tasks")
    if category == "opening_principle_violation":
        return ("first", "castle-kingside")
    if category == "tactical_oversight" and 3 in primer_chapters(rating):
        return ("primer", "pin")
    if category == "hanging_piece":
        return ("first", "loose-knight")
    return ("first", "loose-knight")


def next_study(
    *,
    rating: int,
    first_ids: tuple[str, ...],
    first_stars: dict[str, int],
    primer: tuple[tuple[str, int], ...],
    primer_passed: dict[str, set[str]],
    silman: tuple[tuple[str, int], ...],
    silman_passed: dict[str, set[str]],
) -> tuple[str, str] | None:
    """Next new board. First board, then the open Primer chapters, then Silman."""
    for level_id in first_ids:
        if first_stars.get(level_id, 0) < 1:
            return ("first", level_id)
    for lesson_id, chapter in primer:
        if chapter in {1, 11} or primer_lock(chapter, rating):
            continue
        if "board" not in primer_passed.get(lesson_id, set()):
            return ("primer", lesson_id)
    cleared_parts = set()
    for part in sorted({part for _lesson, part in silman}):
        ids = [lesson_id for lesson_id, item_part in silman if item_part == part]
        if ids and all("board" in silman_passed.get(lesson_id, set()) for lesson_id in ids):
            cleared_parts.add(part)
    for lesson_id, part in silman:
        if silman_lock(part, rating, earlier_cleared=(part - 1) in cleared_parts or part == 1):
            continue
        if "board" not in silman_passed.get(lesson_id, set()):
            return ("silman", lesson_id)
    return None


def advance_review(stage: int, today: date, *, correct: bool, first_clear: bool) -> tuple[int, date | None]:
    """Stage 1 is due the next day. Stage 2 is due in a week. A miss is due tomorrow."""
    if first_clear:
        return 1, today + timedelta(days=1)
    if not correct:
        return max(stage, 1), today + timedelta(days=1)
    if stage <= 1:
        return 2, today + timedelta(days=7)
    return 3, None
