"""One-board lesson screen shared by Learn chess and Endgames."""

import chess
import streamlit as st

from core.board_widget import board_state, chess_board, legal_destinations
from core.game_face import game_stages, mini_board
from core.path_style import path_styles
from core.primer import feedback_for_played_move, san_for_squares, step_svg
from core.primer_study import check_concept, concept_option_order, example_frames, required_checks
from core.study_plan import choice_label


def _key(prefix: str, name: str) -> str:
    return f"{prefix}_{name}"


def _reset_board(prefix: str) -> None:
    st.session_state[_key(prefix, "board_fen")] = None
    st.session_state[_key(prefix, "from")] = None
    st.session_state[_key(prefix, "promotion")] = None
    st.session_state[_key(prefix, "moved")] = None
    st.session_state[_key(prefix, "feedback")] = None
    st.session_state[_key(prefix, "peeked")] = False
    st.session_state[_key(prefix, "check_at")] = 0
    st.session_state[_key(prefix, "try")] = st.session_state.get(_key(prefix, "try"), 0) + 1


def _points(guide) -> tuple[str, ...]:
    lines = []
    for item in (guide or {}).get("recap", ()):
        text = " ".join(str(item).split())
        if not text:
            continue
        if len(text.split()) > 18:
            sentence = text.split(". ")[0].strip()
            if not sentence.endswith("."):
                sentence += "."
            words = sentence.split()
            if len(words) > 18:
                sentence = " ".join(words[:18]).rstrip(".,") + "."
            text = sentence
        lines.append(text)
        if len(lines) == 3:
            break
    return tuple(lines)


def _pending_checks(lesson, guide, passed, prefix: str) -> list[dict]:
    checks = list((guide or {}).get("checks", ()))
    done = passed.get(lesson.id, set())
    start = int(st.session_state.get(_key(prefix, "check_at"), 0))
    return [question for question in checks[start:] if f"concept:{question['id']}" not in done]


def render_course_screen(
    *,
    title: str,
    blurb: str,
    catalog,
    passed: dict,
    guide_for,
    record,
    bookmark,
    chapter_heading,
    prefix: str,
    group_for=None,
    container_key: str = "course_board",
    locked_reason=None,
) -> None:
    path_styles()
    by_id = {item.id: item for item in catalog}
    if st.session_state.get(_key(prefix, "lesson")) not in by_id:
        st.session_state[_key(prefix, "lesson")] = catalog[0].id
    current = by_id[st.session_state[_key(prefix, "lesson")]]
    if locked_reason and locked_reason(current) and st.session_state.get(_key(prefix, "screen")) == "play":
        st.session_state[_key(prefix, "screen")] = "map"
        st.session_state[_key(prefix, "chapter")] = current.chapter
    if _key(prefix, "screen") not in st.session_state:
        st.session_state[_key(prefix, "screen")] = "map"
    if _key(prefix, "chapter") not in st.session_state:
        st.session_state[_key(prefix, "chapter")] = by_id[st.session_state[_key(prefix, "lesson")]].chapter
    with st.container(key=container_key):
        if st.session_state[_key(prefix, "screen")] == "play":
            _lesson(catalog, by_id, passed, guide_for, record, bookmark, chapter_heading, prefix, group_for)
        else:
            _map(title, blurb, catalog, by_id, passed, bookmark, chapter_heading, prefix, group_for, locked_reason)


def _open(prefix, lesson, bookmark, group_for) -> None:
    st.session_state[_key(prefix, "lesson")] = lesson.id
    st.session_state[_key(prefix, "chapter")] = lesson.chapter
    st.session_state[_key(prefix, "screen")] = "play"
    st.session_state[_key(prefix, "show_guide")] = False
    if group_for:
        st.session_state[_key(prefix, "collection")] = group_for(lesson)
    _reset_board(prefix)
    bookmark(lesson.id)


def _play(prefix, lesson, move: chess.Move, record) -> None:
    board = chess.Board(lesson.quiz_fen)
    san = board.san(move)
    board.push(move)
    st.session_state[_key(prefix, "board_fen")] = board.fen()
    st.session_state[_key(prefix, "moved")] = (
        chess.square_name(move.from_square), chess.square_name(move.to_square), san,
    )
    st.session_state[_key(prefix, "from")] = None
    st.session_state[_key(prefix, "promotion")] = None
    result = feedback_for_played_move(lesson, san)
    st.session_state[_key(prefix, "feedback")] = (result.correct, result.explanation)
    record(lesson.id, "board", result.correct)


def _choose(prefix, lesson, square: str, record) -> None:
    if st.session_state.get(_key(prefix, "board_fen")):
        return
    st.session_state[_key(prefix, "promotion")] = None
    board = chess.Board(lesson.quiz_fen)
    origin = st.session_state.get(_key(prefix, "from"))
    target = chess.parse_square(square)
    if origin:
        moves = [
            move for move in board.legal_moves
            if chess.square_name(move.from_square) == origin and move.to_square == target
        ]
        if len(moves) > 1:
            st.session_state[_key(prefix, "promotion")] = (origin, square)
            return
        if len(moves) == 1:
            _play(prefix, lesson, moves[0], record)
            return
    piece = board.piece_at(target)
    if piece and piece.color == board.turn and any(move.from_square == target for move in board.legal_moves):
        st.session_state[_key(prefix, "from")] = square if origin != square else None
    else:
        st.session_state[_key(prefix, "from")] = None


def _drop(prefix, lesson, origin: str, target: str, record) -> None:
    if st.session_state.get(_key(prefix, "board_fen")):
        return
    st.session_state[_key(prefix, "promotion")] = None
    st.session_state[_key(prefix, "from")] = origin
    _choose(prefix, lesson, target, record)


def _map(title, blurb, catalog, by_id, passed, bookmark, chapter_heading, prefix, group_for, locked_reason) -> None:
    st.header(title)
    st.write(blurb)
    chapters = sorted({item.chapter for item in catalog})
    chapter = st.session_state[_key(prefix, "chapter")]
    with st.container(horizontal=True, gap="small"):
        for number in chapters:
            if st.button(
                "A" if number == 11 else str(number),
                key=f"{prefix}-chapter-{number}",
                type="primary" if number == chapter else "secondary",
                help=chapter_heading(number),
            ):
                st.session_state[_key(prefix, "chapter")] = number
                st.session_state[_key(prefix, "collection")] = None
                st.rerun()
    st.markdown(f"**{chapter_heading(chapter)}**")
    rows = [item for item in catalog if item.chapter == chapter]
    groups = [group_for(item) if group_for else None for item in rows]
    if any(groups):
        labels = list(dict.fromkeys(groups))
        selected = st.session_state.get(_key(prefix, "collection"))
        if selected not in labels:
            selected = labels[0]
            st.session_state[_key(prefix, "collection")] = selected
        with st.container(horizontal=True, gap="small"):
            for label in labels:
                if st.button(label, key=f"{prefix}-collection-{label}"):
                    st.session_state[_key(prefix, "collection")] = label
                    st.rerun()
        rows = [item for item, group in zip(rows, groups) if group == selected]
    st.caption(f"{len(rows)} boards")
    stages = []
    for lesson in rows:
        reason = locked_reason(lesson) if locked_reason else None
        cleared = "board" in passed.get(lesson.id, set())
        if reason:
            status, mark, pips = "locked", reason, 0
        elif cleared:
            status, mark, pips = "done", "Cleared", 3
        else:
            status, mark, pips = "play", "Your move", 0
        stages.append({
            "id": lesson.id, "kicker": mark, "title": lesson.title,
            "status": status, "pips": pips, "svg": mini_board(lesson.quiz_fen),
        })
    picked = game_stages(
        title="", lede="", stages=stages, wide=False, key=f"{prefix}-stages",
    )
    if picked:
        lesson = by_id.get(picked)
        if lesson and not (locked_reason and locked_reason(lesson)):
            st.session_state[_key(prefix, "recall")] = False
            _open(prefix, lesson, bookmark, group_for)
            st.rerun()


def _lesson(catalog, by_id, passed, guide_for, record, bookmark, chapter_heading, prefix, group_for) -> None:
    lesson = by_id[st.session_state[_key(prefix, "lesson")]]
    if st.session_state.get(_key(prefix, "shown")) != lesson.id:
        st.session_state[_key(prefix, "shown")] = lesson.id
        bookmark(lesson.id)
    if st.button("Map", key=f"{prefix}-map"):
        st.session_state[_key(prefix, "screen")] = "map"
        st.session_state[_key(prefix, "chapter")] = lesson.chapter
        st.rerun()
    dropped = st.session_state.pop(_key(prefix, "board_drop"), None)
    clicked = st.session_state.pop(_key(prefix, "square_click"), None)
    if isinstance(dropped, (list, tuple)) and len(dropped) == 2:
        _drop(prefix, lesson, dropped[0], dropped[1], record)
        st.rerun()
    if isinstance(clicked, str):
        _choose(prefix, lesson, clicked, record)
        st.rerun()
    guide = guide_for(lesson)
    st.header(lesson.title)
    st.caption(chapter_heading(lesson.chapter))
    if guide and guide.get("pages"):
        start, end = guide["pages"]
        st.caption(f"Book reference: printed pages {start}–{end}")
    index = [item.id for item in catalog].index(lesson.id)
    back, forward = st.columns(2, gap="small")
    back.button(
        "Previous lesson", key=f"{prefix}_previous_lesson", disabled=index == 0,
        icon=":material/chevron_left:", width="stretch",
        on_click=_go, args=(prefix, catalog[max(0, index - 1)].id, catalog, bookmark, group_for),
    )
    forward.button(
        "Next", key=f"{prefix}_next_lesson", disabled=index == len(catalog) - 1,
        icon=":material/chevron_right:", icon_position="right", width="stretch",
        on_click=_go, args=(prefix, catalog[min(index + 1, len(catalog) - 1)].id, catalog, bookmark, group_for),
    )
    board_col, task_col = st.columns([1.05, 1], gap="large")
    with board_col:
        _board_view(prefix, lesson, record)
    with task_col:
        with st.container(border=True):
            _board_controls(prefix, lesson, record)
            checks = _pending_checks(lesson, guide, passed, prefix)
            solved = bool(st.session_state.get(_key(prefix, "feedback")) and st.session_state[_key(prefix, "feedback")][0])
            feedback = st.session_state.get(_key(prefix, "feedback"))
            moved = st.session_state.get(_key(prefix, "moved"))
            if moved:
                st.caption(f"You played {moved[2]}.")
            if feedback:
                (st.success if feedback[0] else st.warning)(feedback[1])
            if solved and checks:
                _question(prefix, lesson, checks[0], record)
            elif solved:
                for line in _points(guide):
                    st.markdown(f"- {line}")
                required = required_checks(guide)
                completed = passed.get(lesson.id, set()) & required
                st.progress(len(completed) / len(required), text=f"{len(completed)} of {len(required)} practice checks completed")
    _guide_section(prefix, lesson, guide)


def _toggle_guide(prefix: str) -> None:
    key = _key(prefix, "show_guide")
    st.session_state[key] = not st.session_state.get(key, False)


def _step_example(position_key: str, direction: int, last_position: int) -> None:
    st.session_state[position_key] = max(0, min(st.session_state.get(position_key, 0) + direction, last_position))


def _guide_section(prefix: str, lesson, guide: dict | None) -> None:
    has_notes = bool(guide or lesson.steps or (lesson.explanation and lesson.explanation.strip()))
    if not has_notes:
        return
    opened = bool(st.session_state.get(_key(prefix, "show_guide"), False))
    label = "Hide study notes & worked examples" if opened else "Show study notes & worked examples"
    st.button(
        label,
        key=f"{prefix}_toggle_guide",
        icon=":material/menu_book:",
        on_click=_toggle_guide,
        args=(prefix,),
    )
    if not opened:
        return
    with st.container(border=True):
        if guide:
            st.markdown("**By the end of this lesson, you should be able to:**")
            for goal in guide["goals"]:
                st.markdown(f"- {goal}")
        if not guide or not any(section["body"].strip() == lesson.explanation.strip() for section in guide["sections"]):
            if lesson.explanation and lesson.explanation.strip():
                st.markdown(lesson.explanation)
        if guide:
            for section in guide["sections"]:
                st.markdown(f"#### {section['title']}")
                st.markdown(section["body"])
            st.markdown("#### Common mistakes to avoid")
            for misconception in guide["pitfalls"]:
                st.markdown(f"- {misconception}")
        if lesson.steps:
            with st.expander("Introductory diagrams", expanded=False):
                columns = st.columns(min(len(lesson.steps), 3))
                for index, step in enumerate(lesson.steps):
                    with columns[index % len(columns)]:
                        st.image(step_svg(step, lesson.orientation), width="stretch")
                        st.caption(step.caption)
        if guide and guide.get("examples"):
            examples = guide["examples"]
            choices = st.session_state.setdefault(_key(prefix, "example_choices"), {})
            example_index = 0
            if len(examples) > 1:
                selection_key = f"{prefix}_worked_{lesson.id}"
                if selection_key not in st.session_state:
                    st.session_state[selection_key] = max(0, min(choices.get(lesson.id, 0), len(examples) - 1))
                example_index = st.selectbox(
                    "Worked example",
                    list(range(len(examples))),
                    format_func=lambda index: examples[index]["title"],
                    key=selection_key,
                    filter_mode=None,
                )
            choices[lesson.id] = example_index
            example = examples[example_index]
            st.markdown(f"#### {example['title']}")
            frames = example_frames(example)
            position_key = f"{prefix}_example_{lesson.id}_{example_index}"
            move_index = max(0, min(st.session_state.get(position_key, 0), len(frames) - 1))
            st.session_state[position_key] = move_index
            frame = frames[move_index]
            board_column, explanation_column = st.columns([1, 1], gap="medium")
            with board_column:
                position = chess.Board(frame.fen)
                state = board_state(position)
                chess_board(
                    fen=frame.fen,
                    orientation=lesson.orientation,
                    turn=state["turn"],
                    check=state["check"],
                    last_move=list(frame.arrow) if frame.arrow else None,
                    arrows=[{"from": frame.arrow[0], "to": frame.arrow[1], "brush": "green"}] if frame.arrow else [],
                    key=f"{prefix}-example-board-{lesson.id}-{example_index}",
                )
                previous, following = st.columns(2, gap="small", wrap=False)
                previous.button(
                    "Previous",
                    key=f"{prefix}_example_previous_{lesson.id}_{example_index}",
                    help="Previous move",
                    disabled=move_index == 0,
                    width="stretch",
                    icon=":material/chevron_left:",
                    on_click=_step_example,
                    args=(position_key, -1, len(frames) - 1),
                )
                following.button(
                    "Forward",
                    key=f"{prefix}_example_next_{lesson.id}_{example_index}",
                    help="Next move",
                    disabled=move_index == len(frames) - 1,
                    width="stretch",
                    icon=":material/chevron_right:",
                    icon_position="right",
                    on_click=_step_example,
                    args=(position_key, 1, len(frames) - 1),
                )
            with explanation_column:
                st.markdown(f"**{frame.move_label}**")
                st.markdown(frame.note)
                st.caption(f"Position {move_index + 1} of {len(frames)}. Step one move at a time and say what changed before you read on.")
                st.markdown("**The complete line**")
                st.write(" · ".join(item.move_label for item in frames[1:]))


def _go(prefix, lesson_id, catalog, bookmark, group_for) -> None:
    lesson = next(item for item in catalog if item.id == lesson_id)
    _open(prefix, lesson, bookmark, group_for)


def _question(prefix, lesson, question, record) -> None:
    st.write(question["prompt"])
    order = concept_option_order(lesson.id, question)
    for option_index in order:
        option = question["options"][option_index]
        if st.button(option["text"], key=f"{prefix}-check-{lesson.id}-{question['id']}-{option_index}"):
            result = check_concept({"checks": (question,)}, question["id"], option_index)
            st.session_state[_key(prefix, "feedback")] = (result.correct, result.explanation)
            if result.correct:
                record(lesson.id, f"concept:{question['id']}", True)
                st.session_state[_key(prefix, "check_at")] = int(st.session_state.get(_key(prefix, "check_at"), 0)) + 1
            st.rerun()
    feedback = st.session_state.get(_key(prefix, "feedback"))
    if feedback:
        st.write(feedback[1])


def _board_view(prefix, lesson, record) -> None:
    display = st.session_state.get(_key(prefix, "board_fen")) or lesson.quiz_fen
    position = chess.Board(display)
    state = board_state(position)
    interactive = not st.session_state.get(_key(prefix, "board_fen"))
    result = chess_board(
        fen=display, orientation=lesson.orientation, interactive=interactive,
        dests=legal_destinations(display) if interactive else {},
        turn=state["turn"], check=state["check"],
        last_move=list(st.session_state.get(_key(prefix, "moved")) or ())[:2] or None,
        key=f"{prefix}-board-{lesson.id}-{st.session_state.get(_key(prefix, 'try'), 0)}",
    )
    move = getattr(result, "move", None)
    if interactive and isinstance(move, dict) and move.get("from") and move.get("to"):
        san = san_for_squares(lesson.quiz_fen, move["from"], move["to"])
        if san is None:
            st.session_state[_key(prefix, "promotion")] = (move["from"], move["to"])
        else:
            _play(prefix, lesson, chess.Board(lesson.quiz_fen).parse_san(san), record)
        st.rerun()


def _board_controls(prefix, lesson, record) -> None:
    interactive = not st.session_state.get(_key(prefix, "board_fen"))
    st.write(lesson.prompt)
    promotion = st.session_state.get(_key(prefix, "promotion"))
    if promotion and interactive:
        st.caption("Choose the piece this pawn becomes.")
        with st.container(horizontal=True, gap="xsmall"):
            for name, symbol in (("Queen", "q"), ("Rook", "r"), ("Bishop", "b"), ("Knight", "n")):
                if st.button(name, key=f"promo-{lesson.id}-{symbol}"):
                    san = san_for_squares(lesson.quiz_fen, promotion[0], promotion[1], promotion=symbol)
                    if san:
                        _play(prefix, lesson, chess.Board(lesson.quiz_fen).parse_san(san), record)
                    st.rerun()
    recall = bool(st.session_state.get(_key(prefix, "recall")))
    if interactive and not recall and lesson.choices:
        st.caption("Choose a move on the board or select a candidate:")
        with st.container(horizontal=True, gap="small"):
            for choice in lesson.choices:
                if st.button(choice_label(choice.san), key=f"{prefix}-choice-{lesson.id}-{choice.san}"):
                    _play(prefix, lesson, chess.Board(lesson.quiz_fen).parse_san(choice.san), record)
                    st.rerun()
    feedback = st.session_state.get(_key(prefix, "feedback"))
    if st.session_state.get(_key(prefix, "board_fen")):
        with st.container(horizontal=True, gap="small"):
            if feedback and not feedback[0]:
                correct = next((choice for choice in lesson.choices if choice.correct), None)
                if correct and st.button("Show the answer", key=f"{prefix}-show-{lesson.id}"):
                    st.session_state[_key(prefix, "peeked")] = True
                    _play(prefix, lesson, chess.Board(lesson.quiz_fen).parse_san(correct.san), record)
                    st.rerun()
            if st.button("Try again", key=f"{prefix}_try_again", icon=":material/replay:"):
                _reset_board(prefix)
                st.rerun()
