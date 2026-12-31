"""Tests for your chess engine.

Save your engine as engine.py, put this file in the same folder,
then run:  python test_engine.py
"""
import engine
from engine import Chess

START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
CORNERS = 'r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1'
failed = []


def report(name, got, expected):
    if got != expected:
        failed.append(name)
        print(f'FAIL {name} | got: {got} | expected: {expected}')


def load(fen):
    chess = Chess()
    chess.load_fen(fen)
    return chess


def sq(name):
    return Chess.string_to_coordinate(name)


def play(chess, move):
    """move looks like 'e2e4', or 'a7a8n' for a promotion."""
    return chess.play_move(*sq(move[:2]), *sq(move[2:4]), *move[4:])


# ---- legal moves, checkmate, stalemate: (fen, moves, mate, stalemate)
positions = [
    (START, 20, False, False),
    ('4r1k1/8/8/8/8/8/4B3/4K3 w - - 0 1', 4, False, False),
    ('rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3', 0, True, False),
    ('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1', 0, False, True),
    ('4r2k/8/8/8/8/3n4/3Q4/4K3 w - - 0 1', 2, False, False),
    ('4r1k1/8/8/8/8/8/4R3/4K3 w - - 0 1', 10, False, False),
    ('6k1/8/8/8/8/8/1B3PPP/r5K1 w - - 0 1', 2, False, False),
    ('6k1/8/8/8/8/8/5PPP/r5K1 w - - 0 1', 0, True, False),
    ('6rk/5Npp/8/8/8/8/8/6K1 b - - 0 1', 0, True, False),
    ('7k/6Q1/5K2/8/8/8/8/8 b - - 0 1', 0, True, False),
    ('7k/6Q1/8/8/8/8/8/K7 b - - 0 1', 1, False, False),
    ('kb5R/8/1K6/8/8/8/8/8 b - - 0 1', 0, False, True),
    ('7k/8/8/KPp4r/8/8/8/8 w - c6 0 2', 4, False, False),
    ('8/8/8/2k5/3Pp3/8/8/4K2B b - d3 0 1', 9, False, False),
    # castling
    (CORNERS, 26, False, False),
    ('r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1', 24, False, False),
    ('4k3/8/8/8/8/5r2/8/R3K2R w KQ - 0 1', 23, False, False),
    ('4k3/8/8/8/8/8/6p1/R3K2R w KQ - 0 1', 24, False, False),
    ('4k3/8/8/8/8/8/8/RN2K2R w KQ - 0 1', 25, False, False),
]
for fen, count, mate, stalemate in positions:
    chess = load(fen)
    color = chess.turn
    got = (len(chess.get_legal_moves(color)),
           chess.is_checkmate(color),
           chess.is_stalemate(color))
    report(f'position {fen}', got, (count, mate, stalemate))
    report(f'board unchanged {fen}', chess.fen(), fen)

# ---- en passant legality: (fen, move, legal)
for fen, move, legal in [
    ('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2', 'e5d6', True),
    ('4k3/8/8/8/3Pp3/8/8/4K3 b - d3 0 1', 'e4d3', True),
    ('7k/8/8/KPp4r/8/8/8/8 w - c6 0 2', 'b5c6', False),
    ('8/8/8/8/kpP4R/8/8/7K b - c3 0 1', 'b4c3', False),
    ('4k2b/8/8/3pP3/8/8/8/K7 w - d6 0 2', 'e5d6', False),
    ('8/8/8/2k5/3Pp3/8/8/4K2B b - d3 0 1', 'e4d3', True),
    ('4k2b/8/8/4Pp2/4K3/8/8/8 w - f6 0 2', 'e5f6', True),
]:
    chess = load(fen)
    report(f'en passant {move} {fen}', chess.is_legal(*sq(move[:2]), *sq(move[2:])), legal)
    report(f'en passant restore {fen}', chess.fen(), fen)

# ---- play_move basics
chess = Chess()
for move, expected in [('e7e5', False), ('a1a5', False), ('e2e4', True), ('e7e5', True)]:
    report(f'play_move {move}', play(chess, move), expected)

# ---- full FEN after moves: (start fen, moves, expected fen)
for fen, moves, expected in [
    (START, 'e2e4', 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1'),
    (START, 'e2e4 c7c5', 'rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2'),
    (START, 'e2e4 c7c5 g1f3', 'rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2'),
    ('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2', 'e5d6', '4k3/8/3P4/8/8/8/8/4K3 b - - 0 2'),
    ('4k3/8/8/3n4/8/2N5/8/4K3 w - - 7 20', 'c3d5', '4k3/8/8/3N4/8/8/8/4K3 b - - 0 20'),
]:
    chess = load(fen)
    for move in moves.split():
        play(chess, move)
    report(f'fen after {moves}', chess.fen(), expected)

# ---- castling moves the rook
for moves, board in [
    ('e1g1', 'r3k2r/8/8/8/8/8/8/R4RK1'),
    ('e1g1 e8c8', '2kr3r/8/8/8/8/8/8/R4RK1'),
    ('e1c1', 'r3k2r/8/8/8/8/8/8/2KR3R'),
    ('e1c1 e8g8', 'r4rk1/8/8/8/8/8/8/2KR3R'),
]:
    chess = load(CORNERS)
    for move in moves.split():
        play(chess, move)
    report(f'castle {moves}', chess.fen().split()[0], board)

# ---- castling rights
for fen, moves, rights in [
    (CORNERS, 'e1e2', 'kq'),
    (CORNERS, 'h1h2', 'Qkq'),
    (CORNERS, 'a1a8', 'Kk'),
    (CORNERS, 'e1e2 a8b8 e2e1', 'k'),
    ('4k3/8/8/8/R7/8/8/R3K2R w KQ - 0 1', 'a4b4', 'KQ'),
]:
    chess = load(fen)
    for move in moves.split():
        report(f'rights: {move} allowed', play(chess, move), True)
    report(f'rights after {moves}', chess.fen().split()[2], rights)

# ---- promotion
white = '1r2k3/P7/8/8/8/8/8/4K3 w - - 0 1'
black = '4k3/8/8/8/8/8/p7/4K3 b - - 0 1'
for fen, move, board in [
    (white, 'a7a8q', 'Qr2k3/8/8/8/8/8/8/4K3'),
    (white, 'a7a8n', 'Nr2k3/8/8/8/8/8/8/4K3'),
    (white, 'a7b8r', '1R2k3/8/8/8/8/8/8/4K3'),
    (black, 'a2a1q', '4k3/8/8/8/8/8/8/q3K3'),
]:
    chess = load(fen)
    play(chess, move)
    report(f'promotion {move}', chess.fen().split()[0], board)

chess = load(white)
report('invalid promotion', play(chess, 'a7a8k'), False)
report('invalid promotion leaves board', chess.fen(), white)

# ---- perft (runs once you've written perft(chess, depth) in engine.py)
MAX_DEPTH = 3  # change to 3 when depths 1 and 2 pass (slow)

if not hasattr(engine, 'perft'):
    print('perft not written yet, skipping')
else:
    for name, fen, counts in [
        ('start', START, [20, 400, 8902]),
        ('kiwipete', 'r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1',
         [48, 2039, 97862]),
        ('endgame', '8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1', [14, 191, 2812]),
    ]:
        for depth in range(1, MAX_DEPTH + 1):
            report(f'perft {name} depth {depth}', engine.perft(load(fen), depth), counts[depth - 1])

print(f'{len(failed)} failed' if failed else 'ALL TESTS PASSED')
