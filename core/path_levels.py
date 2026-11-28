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
