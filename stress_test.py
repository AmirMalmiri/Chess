"""Plays many random games and compares engine.py with python-chess after every move.

    pip install chess
    python stress_test.py          # 200 games
    python stress_test.py 2000     # more games
"""
import random
import sys

import chess

from engine import Chess

GAMES = int(sys.argv[1]) if len(sys.argv) > 1 else 200
STARTS = [
    chess.STARTING_FEN,
    'r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1',  # castling, pins
    '8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1',  # en passant
    'r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1',  # promotions
    'n1n5/PPPk4/8/8/8/8/4Kppp/5N1N b - - 0 1',  # more promotions
    'r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1',
]
seen = dict.fromkeys(['positions', 'castle', 'en passant', 'promotion', 'checkmate',
                      'stalemate', 'threefold repetition', 'fifty-move rule',
                      'insufficient material'], 0)


def coords(square):
    return 7 - chess.square_rank(square), chess.square_file(square)


def expected_result(board):
    """Same order and same rules as your game_result()."""
    if board.is_checkmate():
        return 'checkmate'
    if board.is_stalemate():
        return 'stalemate'
    if board.is_repetition(3):
        return 'threefold repetition'
    if board.halfmove_clock >= 100:
        return 'fifty-move rule'
    others = [p for p in board.piece_map().values() if p.piece_type != chess.KING]
    if not others or (len(others) == 1 and others[0].piece_type in (chess.KNIGHT, chess.BISHOP)):
        return 'insufficient material'
    return None


def check(label, mine, expected, board, start):
    if mine != expected:
        print(f'\nFAIL: {label}')
        print('  yours:   ', mine)
        print('  expected:', expected)
        print('  position:', board.fen(en_passant='fen'))
        print('  start:   ', start)
        print('  moves:   ', ' '.join(m.uci() for m in board.move_stack))
        sys.exit(1)


for game in range(GAMES):
    rng = random.Random(game)  # same game number = same game
    start = STARTS[game % len(STARTS)]
    board = chess.Board(start)
    mine = Chess()
    mine.load_fen(start)
    # half of the games shuffle pieces back and forth, to reach repetitions
    shuffler = game % 2 == 1

    for ply in range(400):
        seen['positions'] += 1
        fen = board.fen(en_passant='fen')
        check('fen', mine.fen(), fen, board, start)

        legal = list(board.legal_moves)
        my_moves = sorted((a, b, c, d) for a, b, c, d in mine.get_legal_moves(mine.turn))
        real_moves = sorted({coords(m.from_square) + coords(m.to_square) for m in legal})
        check('legal moves (from_x, from_y, to_x, to_y)', my_moves, real_moves, board, start)
        check('board changed by get_legal_moves', mine.fen(), fen, board, start)

        result = expected_result(board)
        check('game_result', mine.game_result(), result, board, start)
        if result:
            seen[result] += 1
            break

        # load_fen should give the same moves as playing to the position
        if ply % 10 == 0:
            loaded = Chess()
            loaded.load_fen(fen)
            check('moves after load_fen', sorted(loaded.get_legal_moves(loaded.turn)),
                  real_moves, board, start)

        # an illegal move must be refused and change nothing
        a, b = rng.sample(range(64), 2)
        if (coords(a) + coords(b)) not in real_moves:
            check(f'illegal move {chess.square_name(a)}{chess.square_name(b)} accepted',
                  mine.play_move(*coords(a), *coords(b)), False, board, start)
            check('board changed by illegal move', mine.fen(), fen, board, start)

        special = [m for m in legal
                   if m.promotion or board.is_castling(m) or board.is_en_passant(m)]
        back = None
        if shuffler and len(board.move_stack) >= 2:
            last = board.move_stack[-2]
            back = chess.Move(last.to_square, last.from_square)

        if back in legal and rng.random() < 0.7:
            move = back
        elif special and rng.random() < 0.5:
            move = rng.choice(special)
        else:
            move = rng.choice(legal)

        seen['castle'] += board.is_castling(move)
        seen['en passant'] += board.is_en_passant(move)
        seen['promotion'] += bool(move.promotion)

        letter = chess.piece_symbol(move.promotion) if move.promotion else 'q'
        moved = mine.play_move(*coords(move.from_square), *coords(move.to_square), letter)
        board.push(move)
        check(f'play_move {move.uci()} refused', moved, True, board, start)

    if (game + 1) % 10 == 0:
        print(f'{game + 1}/{GAMES} games, {seen["positions"]} positions OK', flush=True)

print('\nALL PASSED')
for name, count in seen.items():
    print(f'  {name}: {count}')
