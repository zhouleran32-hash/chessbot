# First board

A short playable path on the existing ChessBot Streamlit site. Sixteen levels. Each level is one board, one sentence, and either a move or a question. Three bullets show up after the answer.

The Soviet Chess Primer, Silman's endgame course, and Chess.com game review stay as they are.

## Decisions

- Build a new path beside the old courses. Do not turn Primer Chapter 1 into the map, and do not auto-cut the old paragraphs.
- The first world is about 16 levels: Chapter 1 ideas, two scenarios, and two master clips.
- The learner answers before the bullets. On a master clip, a few captioned boards come first, because the question is about that sequence. The bullets still wait.
- A wrong answer can be tried again. "Show the answer" clears the level with the lowest mark so a learner is never stuck.
- The path uses the study-room colors already in `.streamlit/config.toml`. Comic Neue is loaded from files in the repo and applies only inside the path. The rest of ChessBot keeps its current type.
- No streak counter, points shop, confetti, cream page, or cheerleading copy.

## What a visit looks like

The map is a single list. Each row has a small board, the level name, and a mark if it has been cleared. Locked rows are visible and have no Play button. The first level is open.

A level screen has:

- Map, to go back
- The title
- For a master clip, the earlier boards, each with one caption
- The exercise board
- One sentence
- A move on the board, or three answer buttons
- After a resolved answer, three bullets
- Show the answer, until the level is resolved
- Next, once this level is cleared and another level follows

Move levels use the existing study board. A pawn promotion asks for the piece before it is graded. Question levels leave the board still.

## Marks

Saved per player, best mark kept.

| Mark | When |
| --- | --- |
| First try | The first answer is right |
| Cleared | A later answer is right |
| Shown | Show the answer was used |

The next level opens when the current one has any saved mark. Replay can raise a mark. A worse replay does not lower it.

## The sixteen levels

Moves were checked with python-chess. The two games are the Opera game (Morphy, Paris 1858, ending 17. Rd8#) and Réti–Tartakower, Vienna 1910 (ending 11. Bd8#).

Bullets are hidden until the level is resolved. Each bullet is at most 12 words.

| # | Id | Title | Kind | Ask | Answer |
| --- | --- | --- | --- | --- | --- |
| 1 | `square-name` | Name the square | Ask | Which square is the white pawn on? | e4 |
| 2 | `rook-rank` | The rook | Move | Take the knight with the rook. | Rxh4 |
| 3 | `bishop-color` | The bishop | Move | Take the pawn the bishop can reach. | Bxg5 |
| 4 | `queen-reach` | The queen | Move | Take the bishop with the queen. | Qxh5 |
| 5 | `knight-jump` | The knight | Move | Take the pawn a knight can reach. | Nxc3 |
| 6 | `king-step` | The king | Move | Take the pawn the king can reach. | Kxe5 |
| 7 | `pawn-take` | The pawn | Move | Take the black pawn. | exd5 |
| 8 | `pawn-queen` | Promotion | Move | Advance the pawn and make a queen. | e8=Q |
| 9 | `loose-knight` | The loose knight | Move | Take the piece that has no defender. | Qxa4 |
| 10 | `out-of-check` | Check | Ask | How does the king get out of check? | Leave the e-file |
| 11 | `what-is-mate` | Checkmate | Ask | What is this position? | Checkmate |
| 12 | `morphy-rook` | Morphy's rook | Ask | The rook has landed on d8. What is it? | Checkmate |
| 13 | `what-is-stalemate` | Stalemate | Ask | Black has no move, and is not in check. What is this? | Stalemate |
| 14 | `leave-the-queen` | Leave the queen | Move | Find checkmate. Leave the queen on b1. | Qa7# |
| 15 | `castle-kingside` | Castle king's side | Move | Castle on the king's side. | O-O |
| 16 | `reti-bishop` | Réti's bishop | Ask | Which white piece gives checkmate? | The bishop on d8 |

### Positions

| Id | FEN |
| --- | --- |
| `square-name` | `8/8/8/8/4P3/8/8/8 w - - 0 1` |
| `rook-rank` | `8/8/8/8/R6n/8/8/8 w - - 0 1` |
| `bishop-color` | `8/8/8/2p3p1/8/8/8/2B5 w - - 0 1` |
| `queen-reach` | `8/8/8/7b/8/8/8/3Q4 w - - 0 1` |
| `knight-jump` | `8/8/8/8/8/1pp5/8/1N6 w - - 0 1` |
| `king-step` | `8/8/4p3/4p3/4K3/8/8/8 w - - 0 1` |
| `pawn-take` | `8/8/8/3p4/4P3/8/8/8 w - - 0 1` |
| `pawn-queen` | `k7/4P3/8/8/8/8/8/7K w - - 0 1` |
| `loose-knight` | `8/8/1p6/8/n7/8/8/3QK3 w - - 0 1` |
| `out-of-check` | `4r3/8/8/8/8/8/8/4K3 w - - 0 1` |
| `what-is-mate` | `6k1/6Q1/6K1/8/8/8/8/8 b - - 0 1` |
| `morphy-rook` | `1n1Rkb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2K5 b k - 1 17` |
| `what-is-stalemate` | `k7/8/K7/8/8/8/8/1Q6 b - - 0 1` |
| `leave-the-queen` | `k7/8/K7/8/8/8/8/1q4Q1 w - - 0 1` |
| `castle-kingside` | `r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1` |
| `reti-bishop` | `rnbB1b1r/ppk2ppp/2p5/4q3/4n3/8/PPP2PPP/2KR1BNR b - - 3 11` |

`what-is-mate` is checkmate. `what-is-stalemate` is stalemate. `leave-the-queen` has one mating move, `Qa7#`, and `Qxb1` is stalemate. `pawn-take` also allows `e5`, which is the trap. `out-of-check` is check, and the legal king moves are Kd1, Kd2, Kf1, and Kf2.

### Morphy frames

Shown before the question, in this order.

| Caption | FEN |
| --- | --- |
| White to play | `4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16` |
| Queen checks from b8 | `1Q2kb1r/p2n1ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 b k - 1 16` |
| Knight takes the queen | `1n2kb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2KR4 w k - 0 17` |

### Réti frames

| Caption | FEN |
| --- | --- |
| Queen checks on d8 | `rnbQkb1r/pp3ppp/2p5/4q3/4n3/8/PPPB1PPP/2KR1BNR b kq - 1 9` |
| King takes the queen | `rnbk1b1r/pp3ppp/2p5/4q3/4n3/8/PPPB1PPP/2KR1BNR w - - 0 10` |
| Bishop checks from g5 | `rnbk1b1r/pp3ppp/2p5/4q1B1/4n3/8/PPP2PPP/2KR1BNR b - - 1 10` |
| King steps to c7 | `rnb2b1r/ppk2ppp/2p5/4q1B1/4n3/8/PPP2PPP/2KR1BNR w - - 2 11` |

### Bullets

`square-name`

- Files run from a to h, left to right.
- Ranks run from 1 to 8, nearest to farthest.
- This pawn is on the e-file and rank 4.

`rook-rank`

- A rook moves any distance on an empty rank or file.
- It cannot jump.
- The knight on h4 shares the rook's rank.

`bishop-color`

- A bishop stays on squares of one color.
- It moves diagonally through empty squares.
- g5 is on the bishop's diagonal. c5 is not.

`queen-reach`

- A queen moves like a rook or a bishop.
- The path has to be clear.
- The bishop on h5 sits on the queen's diagonal.

`knight-jump`

- A knight jumps in an L: two squares, then one.
- Pieces in the way do not block it.
- c3 is an L from b1. b3 is not.

`king-step`

- A king moves one square, in any direction.
- e5 is one step forward.
- e6 is two steps away.

`pawn-take`

- A pawn steps forward.
- It captures one square diagonally forward.
- The black pawn is on d5, beside the pawn's next square.

`pawn-queen`

- A pawn on the last rank promotes.
- It can become a queen, rook, bishop, or knight.
- The queen is the piece that reaches farthest.

`loose-knight`

- Look for a defender before you take.
- The knight on a4 has no defender.
- The pawn on b6 does not guard a4.

`out-of-check`

- A check has to be answered on this move.
- The rook checks straight down the e-file.
- The king must step off that file.

`what-is-mate`

- Checkmate means check, with no way out.
- The queen on g7 is defended by the king on g6.
- Black cannot capture, block, or flee.

`morphy-rook`

- Morphy vs the Duke and the Count, Paris 1858.
- The rook on d8 is defended by the bishop on g5.
- Black has no capture, block, or flight.

`what-is-stalemate`

- Stalemate is no legal move, and no check.
- The king on a8 cannot reach a free square.
- White's queen on b1 covers b7 and b8.

`leave-the-queen`

- Stalemate is no legal move, and no check.
- Taking the queen on b1 leaves the king with nothing.
- Qa7 is check, and the king cannot escape.

`castle-kingside`

- Castling moves the king two squares and the rook jumps over.
- King's side puts the king on g1 and the rook on f1.
- The other way goes toward c1.

`reti-bishop`

- Réti vs Tartakower, Vienna 1910.
- White gave the queen on d8.
- The rook on d1 defends the bishop.

### Replies

The correct choice is listed first here. Buttons on the screen use a different order, so the right answer is not always the top button.

`square-name`: e4 "The pawn is on e4." / e5 "e5 is one rank farther up. The pawn is still on rank 4." / d4 "d4 is the next file to the left. This pawn is on the e-file."

`out-of-check`: Leave the e-file "Kd1, Kd2, Kf1, and Kf2 all step off the file." / Move the king to e2 "e2 is still on the file, so the rook still checks." / Capture the rook "Nothing on this board attacks the rook on e8."

`what-is-mate`: Checkmate "The king is in check from the queen, and every escape square is covered." / Stalemate "The king is in check, so this cannot be stalemate." / The king can take the queen "The queen on g7 is defended by the king on g6."

`morphy-rook`: Checkmate "The king is in check from the rook, and there is no way out." / The king can take the rook "The bishop on g5 defends the rook on d8." / Black can block the check "The rook is beside the king. There is no square between them."

`what-is-stalemate`: Stalemate "No check, and Black has no legal move. The game is drawn." / Checkmate "The king is not in check. Checkmate needs a check." / White is in check "It is Black to move, and the white king is not in check."

`reti-bishop`: The bishop on d8 "That bishop checks the king on c7. The rook on d1 defends the bishop." / The rook on d1 "The bishop on d8 stands between that rook and the king." / The queen "The queen was taken on d8. She is not on the board."

Move levels. The right reply is shown for the solution. A named trap gets its own reply. Any other legal move gets the fallback.

| Id | Right | Trap | Fallback |
| --- | --- | --- | --- |
| `rook-rank` | The rook takes the knight on h4. | Ra8: a8 is empty. The knight is on h4. | The knight is on h4, on the same rank. |
| `bishop-color` | The bishop takes the pawn on g5. | Ba3: That misses the pawn. The bishop takes on g5. | g5 is on the diagonal from c1. |
| `queen-reach` | The queen takes the bishop on h5. | Qd8: d8 is empty. The bishop is on h5. | The bishop is on h5. The queen can reach it. |
| `knight-jump` | The knight jumps to c3 and takes the pawn. | Na3: Na3 takes nothing. The pawn is on c3. | c3 is the L from b1. |
| `king-step` | The king takes the pawn on e5. | Kd3: Kd3 steps aside. The pawn the king can take is on e5. | The king only moves one square. e5 is in reach. |
| `pawn-take` | The pawn takes on d5. | e5: e5 walks past the pawn. A pawn captures diagonally, onto d5. | Take on d5. |
| `pawn-queen` | The pawn becomes a queen. | e8=R, e8=B, e8=N: each says that piece promotes legally, and the queen reaches farther. | Push the pawn to e8 and choose a queen. |
| `loose-knight` | The queen takes the knight. Nothing was defending it. | Qd8: The loose piece is the knight on a4. | The knight on a4 has no defender. Take it. |
| `leave-the-queen` | Qa7 is checkmate. The queen on b1 stays. | Qxb1: Qxb1 is stalemate. The black king is not in check and has no move. | Look for a queen check on a7. |
| `castle-kingside` | King to g1, rook to f1. | O-O-O: That is queen's side. King's side leaves the king on g1. | Castle king's side. The king moves two squares toward h1. |

## Look

Keep the dark green study room. Do not invent a second palette.

Comic Neue regular and bold, Latin woff2, stored in `assets/fonts/`. The license file sits beside them. The page does not request a font from a CDN. CSS applies the face to text inside the First board container, including its buttons and headings. Letter-spacing on those headings is 0, so the face stays round.

The map rows are not cards. The current level is the row with a Play or Replay button. Stars are the characters ★ and ☆ plus one word: First try, Cleared, or Shown. A locked row says Locked.

Copy rules for this path:

- A prompt is one sentence.
- A bullet is at most 12 words. A level has three.
- A reply names the square, the piece, or the result.
- Do not use "Let's", "Great job", "Awesome", "journey", or "unlock your potential".

## Where it sits

`review_only` navigation, which is the normal app:

Your games, First board, The Soviet Chess Primer, Silman's endgame course.

Your games stays the default radio value. The welcome card on an empty game list points at First board, and still has buttons for the Primer and the endgame course.

The older tab layout, used when review-only mode is off, gains a First board tab between Improvement plan and the Primer.

Progress uses the same SQLite file as the Primer, `primer.sqlite3` next to the games cache. New table `path_levels`. Player names are stripped and casefolded, matching `LearningProgress`. One row per player and level stores the best star count and how many times the level was resolved.

## Code boundaries

| Module | Job |
| --- | --- |
| `core/path.py` | Level, grading, marks, which ids are open |
| `core/path_levels.py` | The sixteen levels |
| `core/path_progress.py` | SQLite read and write |
| `core/path_style.py` | Font CSS for the path container |
| `core/path_ui.py` | Map and level screen |
| `app.py` | Radio, welcome card, tab |

`path_ui.py` may call `san_for_squares` from `core/primer.py` for drags and promotions. It does not grade through Primer lessons.

## Out of scope

- Rewriting Primer or Silman pages
- A review schedule, or levels built from the learner's own games
- En passant, writing notation, or draws other than this stalemate
- A separate website
- New runtime dependencies

## Test

- Every solution and trap is legal. Every question has one correct choice.
- Mate, stalemate, and check flags match the positions named above.
- Master frames parse, and the exercise FEN is the final one in the spec.
- Each level has three bullets, none over 12 words.
- Marks follow the table. The best mark is kept. Level 1 is open on an empty save. Level 2 opens only after level 1 has a mark.
- The First board screen shows the square question, and hides its bullets until an answer.
