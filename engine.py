import copy


def perft(chess, depth):
    if depth == 0:
        return 1

    total = 0
    for first_x, first_y, second_x, second_y in chess.get_legal_moves(chess.turn):
        piece = chess.get_piece(first_x, first_y)
        is_promotion = piece in ('P', 'p') and second_x in (0, 7)
        choices = 'qrbn' if is_promotion else 'q'

        for promotion in choices:
            clone = copy.deepcopy(chess)
            clone.play_move(first_x, first_y, second_x, second_y, promotion)
            total += perft(clone, depth - 1)

    return total


class Chess:
    def __init__(self):
        self.board = [
            ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],
            ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],
            ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R'],
        ]
        self.turn = 'white'
        self.white_king_side_castle = True
        self.white_queen_side_castle = True
        self.black_king_side_castle = True
        self.black_queen_side_castle = True
        self.en_passant_target = None
        self.half_move_clock = 0
        self.full_move_number = 1
        self.history = [self.position_key()]

    def fen(self):
        board = ''
        for row in self.board:
            string = ''
            number = 0
            turn = 0
            for square in row:
                turn += 1
                if square != '.':
                    if number > 0:
                        string += str(number)
                        number = 0
                    string += square
                else:
                    number += 1
                    if turn == 8:
                        string += str(number)
            string += '/'
            board += string

        pice_placement = board[:-1]
        active_color = 'w' if self.turn == 'white' else 'b'

        castling_rights = ''
        if self.white_king_side_castle:
            castling_rights += 'K'
        if self.white_queen_side_castle:
            castling_rights += 'Q'
        if self.black_king_side_castle:
            castling_rights += 'k'
        if self.black_queen_side_castle:
            castling_rights += 'q'
        if not castling_rights:
            castling_rights = '-'

        en_passant_target = self.en_passant_target if self.en_passant_target else '-'
        return f"{pice_placement} {active_color} {castling_rights} {en_passant_target} {self.half_move_clock} {self.full_move_number}"

    def load_fen(self, fen: str):
        pice_placement, turn, castling_rights, en_passant_target, half_move, full_move = fen.split(' ')
        raw_board = pice_placement.split('/')
        board = []
        for row in raw_board:
            row_string = []
            for string in row:
                if not string.isdigit():
                    row_string.append(string)
                else:
                    for i in range(int(string)):
                        row_string.append('.')
            board.append(row_string)
        self.board = board
        self.turn = 'white' if turn == 'w' else 'black'
        self.white_king_side_castle = 'K' in castling_rights
        self.white_queen_side_castle = 'Q' in castling_rights
        self.black_king_side_castle = 'k' in castling_rights
        self.black_queen_side_castle = 'q' in castling_rights
        self.en_passant_target = None if en_passant_target == '-' else en_passant_target
        self.half_move_clock = int(half_move)
        self.full_move_number = int(full_move)
        self.history = [self.position_key()]

    def get_piece(self, x: int, y: int) -> str | None:
        piece = self.board[x][y]
        return None if piece == '.' else piece

    def set_piece(self, x, y, piece):
        self.board[x][y] = piece

    def get_color(self, x, y):
        piece = self.get_piece(x, y)
        if piece is None:
            return None
        return 'white' if piece.isupper() else 'black'

    def move_piece(self, first_x, first_y, second_x, second_y):
        piece = self.get_piece(first_x, first_y)
        if piece is None:
            return 'No piece in starting square'
        self.set_piece(first_x, first_y, '.')
        self.set_piece(second_x, second_y, piece)
        return f'{piece} moved to {second_x}, {second_y}'

    @staticmethod
    def coordinate_to_string(x, y):
        colum = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
        row = ['8', '7', '6', '5', '4', '3', '2', '1']
        return colum[y] + row[x]

    @staticmethod
    def string_to_coordinate(string):
        colum = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'h': 7}
        row = {'8': 0, '7': 1, '6': 2, '5': 3, '4': 4, '3': 5, '2': 6, '1': 7}
        return row[string[1]], colum[string[0]]

    def get_pawn_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []

        if color == 'white':
            first_move = x == 6

            if first_move:
                piece = self.get_piece(x - 1, y)
                if piece is None:
                    moves.append((x - 1, y))
                    piece = self.get_piece(x - 2, y)
                    if piece is None:
                        moves.append((x - 2, y))

            else:
                if x > 0:
                    piece = self.get_piece(x - 1, y)
                    if piece is None:
                        moves.append((x - 1, y))

            # capture
            if y > 0 and x > 0:
                piece = self.get_piece(x - 1, y - 1)
                if not piece is None:
                    piece_color = self.get_color(x - 1, y - 1)
                    if piece_color == 'black':
                        moves.append((x - 1, y - 1))

            # capture
            if y < 7 and x > 0:
                piece = self.get_piece(x - 1, y + 1)
                if not piece is None:
                    piece_color = self.get_color(x - 1, y + 1)
                    if piece_color == 'black':
                        moves.append((x - 1, y + 1))

            # en_passant
            if not self.en_passant_target is None:
                en_passant_target = self.string_to_coordinate(self.en_passant_target)
                if (x - 1, y - 1) == en_passant_target:
                    moves.append((x - 1, y - 1))
                if (x - 1, y + 1) == en_passant_target:
                    moves.append((x - 1, y + 1))

        else:
            first_move = x == 1

            if first_move:
                piece = self.get_piece(x + 1, y)
                if piece is None:
                    moves.append((x + 1, y))
                    piece = self.get_piece(x + 2, y)
                    if piece is None:
                        moves.append((x + 2, y))

            else:
                if x < 7:
                    piece = self.get_piece(x + 1, y)
                    if piece is None:
                        moves.append((x + 1, y))
            # capture
            if y > 0 and x < 7:
                piece = self.get_piece(x + 1, y - 1)
                if not piece is None:
                    piece_color = self.get_color(x + 1, y - 1)
                    if piece_color == 'white':
                        moves.append((x + 1, y - 1))

            # capture
            if y < 7 and x < 7:
                piece = self.get_piece(x + 1, y + 1)
                if not piece is None:
                    piece_color = self.get_color(x + 1, y + 1)
                    if piece_color == 'white':
                        moves.append((x + 1, y + 1))

            # en_passant
            if not self.en_passant_target is None:
                en_passant_target = self.string_to_coordinate(self.en_passant_target)
                if (x + 1, y - 1) == en_passant_target:
                    moves.append((x + 1, y - 1))
                if (x + 1, y + 1) == en_passant_target:
                    moves.append((x + 1, y + 1))

        return moves

    def get_pawn_attacks(self, x, y):
        color = self.get_color(x, y)
        moves = []

        if color == 'white':
            # capture
            if y > 0 and x > 0:
                piece = self.get_piece(x - 1, y - 1)
                if piece is None:
                    moves.append((x - 1, y - 1))

                else:
                    piece_color = self.get_color(x - 1, y - 1)
                    if piece_color == 'black':
                        moves.append((x - 1, y - 1))

            # capture
            if y < 7 and x > 0:
                piece = self.get_piece(x - 1, y + 1)
                if piece is None:
                    moves.append((x - 1, y + 1))

                else:
                    piece_color = self.get_color(x - 1, y + 1)
                    if piece_color == 'black':
                        moves.append((x - 1, y + 1))

        else:
            # capture
            if y > 0 and x < 7:
                piece = self.get_piece(x + 1, y - 1)
                if piece is None:
                    moves.append((x + 1, y - 1))

                else:
                    piece_color = self.get_color(x + 1, y - 1)
                    if piece_color == 'white':
                        moves.append((x + 1, y - 1))

            # capture
            if y < 7 and x < 7:
                piece = self.get_piece(x + 1, y + 1)
                if piece is None:
                    moves.append((x + 1, y + 1))

                else:
                    piece_color = self.get_color(x + 1, y + 1)
                    if piece_color == 'white':
                        moves.append((x + 1, y + 1))
        return moves

    def get_knight_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []
        offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
        for offset in offsets:
            new_x = x + offset[0]
            new_y = y + offset[1]

            if 0 <= new_x <= 7 and 0 <= new_y <= 7:
                piece = self.get_piece(new_x, new_y)
                if not piece is None:
                    piece_color = self.get_color(new_x, new_y)
                    if piece_color != color:
                        moves.append((new_x, new_y))
                else:
                    moves.append((new_x, new_y))
        return moves

    def get_bishop_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []
        directions = [(1, -1), (-1, 1), (-1, -1), (1, 1)]

        for direction in directions:
            new_x = x + direction[0]
            new_y = y + direction[1]

            while 0 <= new_x <= 7 and 0 <= new_y <= 7:
                piece_color = self.get_color(new_x, new_y)
                if piece_color is None:
                    moves.append((new_x, new_y))
                    new_x += direction[0]
                    new_y += direction[1]
                else:
                    if piece_color != color:
                        moves.append((new_x, new_y))
                    break
        return moves

    def get_rook_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        for direction in directions:
            new_x = x + direction[0]
            new_y = y + direction[1]
            while 0 <= new_x <= 7 and 0 <= new_y <= 7:
                piece_color = self.get_color(new_x, new_y)
                if piece_color is None:
                    moves.append((new_x, new_y))
                    new_x += direction[0]
                    new_y += direction[1]
                else:
                    if piece_color != color:
                        moves.append((new_x, new_y))
                    break
        return moves

    def get_queen_moves(self, x, y):
        return self.get_bishop_moves(x, y) + self.get_rook_moves(x, y)

    def get_king_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []
        offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

        for offset in offsets:
            new_x = x + offset[0]
            new_y = y + offset[1]

            if 0 <= new_x <= 7 and 0 <= new_y <= 7:
                piece = self.get_piece(new_x, new_y)
                if not piece is None:
                    piece_color = self.get_color(new_x, new_y)
                    if piece_color != color:
                        moves.append((new_x, new_y))
                else:
                    moves.append((new_x, new_y))
        return moves

    def get_piece_attacks(self, x, y):
        piece = self.get_piece(x, y)
        pieces = {
            'p': self.get_pawn_attacks,
            'b': self.get_bishop_moves,
            'n': self.get_knight_moves,
            'r': self.get_rook_moves,
            'k': self.get_king_moves,
            'q': self.get_queen_moves,
        }
        if not piece is None:
            return pieces[piece.lower()](x, y)
        return []

    def get_piece_moves(self, x, y):
        piece = self.get_piece(x, y)
        pieces = {
            'p': self.get_pawn_moves,
            'b': self.get_bishop_moves,
            'n': self.get_knight_moves,
            'r': self.get_rook_moves,
            'q': self.get_queen_moves,
        }
        if piece is None:
            return []

        if piece.lower() == 'k':
            return self.get_king_moves(x, y) + self.get_castling_moves(x, y)

        return pieces[piece.lower()](x, y)

    def is_square_attacked(self, x, y, attacker_color):
        for row in range(8):
            for col in range(8):
                if self.get_color(row, col) == attacker_color:
                    if (x, y) in self.get_piece_attacks(row, col):
                        return True
        return False

    def get_castling_moves(self, x, y):
        color = self.get_color(x, y)
        moves = []
        if color == 'white':
            attacker_color = 'black'
            if self.white_king_side_castle:
                # check if squares are empty
                if not self.get_piece(7, 5) and not self.get_piece(7, 6):
                    # check if squares are not attacked
                    e1_square_attacked = self.is_square_attacked(7, 4, attacker_color)
                    f1_square_attacked = self.is_square_attacked(7, 5, attacker_color)
                    g1_square_attacked = self.is_square_attacked(7, 6, attacker_color)
                    if not e1_square_attacked and not f1_square_attacked and not g1_square_attacked:
                        moves.append((7, 6))

            if self.white_queen_side_castle:
                # check if squares are empty
                if not self.get_piece(7, 3) and not self.get_piece(7, 2) and not self.get_piece(7, 1):
                    # check if squares are not attacked ,and we don't need b1 check cause
                    # for castling it's ok that square being attacked
                    e1_square_attacked = self.is_square_attacked(7, 4, attacker_color)
                    d1_square_attacked = self.is_square_attacked(7, 3, attacker_color)
                    c1_square_attacked = self.is_square_attacked(7, 2, attacker_color)
                    if not e1_square_attacked and not d1_square_attacked and not c1_square_attacked:
                        moves.append((7, 2))

        elif color == 'black':
            attacker_color = 'white'
            if self.black_king_side_castle:
                # check if squares are empty
                if not self.get_piece(0, 5) and not self.get_piece(0, 6):
                    # check if squares are not attacked
                    e8_square_attacked = self.is_square_attacked(0, 4, attacker_color)
                    f8_square_attacked = self.is_square_attacked(0, 5, attacker_color)
                    g8_square_attacked = self.is_square_attacked(0, 6, attacker_color)
                    if not e8_square_attacked and not g8_square_attacked and not f8_square_attacked:
                        moves.append((0, 6))

            if self.black_queen_side_castle:
                if not self.get_piece(0, 3) and not self.get_piece(0, 2) and not self.get_piece(0, 1):
                    e8_square_attacked = self.is_square_attacked(0, 4, attacker_color)
                    d8_square_attacked = self.is_square_attacked(0, 3, attacker_color)
                    c8_square_attacked = self.is_square_attacked(0, 2, attacker_color)
                    if not e8_square_attacked and not d8_square_attacked and not c8_square_attacked:
                        moves.append((0, 2))

        return moves

    def get_legal_moves(self, color):
        moves = []
        for row in range(8):
            for colum in range(8):
                if self.get_color(row, colum) == color:
                    piece_moves = self.get_piece_moves(row, colum)
                    for move in piece_moves:
                        if self.is_legal(row, colum, move[0], move[1]):
                            moves.append((row, colum, move[0], move[1]))
        return moves

    def is_in_check(self, color):
        king = 'K' if color == 'white' else 'k'
        king_square = None

        for row in range(8):
            for colum in range(8):
                if self.get_piece(row, colum) == king:
                    king_square = row, colum

        enemies_coordinates = []
        for row in range(8):
            for colum in range(8):
                if not self.get_color(row, colum) is None and self.get_color(row, colum) != color:
                    enemies_coordinates.append((row, colum))

        for coordinates in enemies_coordinates:
            if king_square in self.get_piece_attacks(*coordinates):
                return True
        return False

    def make_move(self, first_x, first_y, second_x, second_y):
        return self.move_piece(first_x, first_y, second_x, second_y)

    def undo_move(self, first_x, first_y, second_x, second_y, captured_piece):
        second_piece = self.get_piece(first_x, first_y)
        if second_piece is None:
            print('Something went wrong')
        else:
            self.board[second_x][second_y] = second_piece
            self.board[first_x][first_y] = captured_piece

    def is_legal(self, first_x, fist_y, second_x, second_y):
        is_legal = True

        # check if en_passant occurred
        if self.en_passant_target == self.coordinate_to_string(second_x, second_y):
            piece_color = self.get_color(first_x, fist_y)
            piece = self.get_piece(first_x, fist_y)

            if piece_color == 'white' and piece == 'P':
                self.make_move(first_x, fist_y, second_x, second_y)
                self.set_piece(second_x + 1, second_y, '.')
                if self.is_in_check(piece_color):
                    is_legal = False
                self.set_piece(second_x, second_y, '.')
                self.set_piece(second_x + 1, second_y, 'p')
                self.set_piece(first_x, fist_y, 'P')
                return is_legal

            if piece_color == 'black' and piece == 'p':
                self.make_move(first_x, fist_y, second_x, second_y)
                self.set_piece(second_x - 1, second_y, '.')
                if self.is_in_check(piece_color):
                    is_legal = False
                self.set_piece(second_x, second_y, '.')
                self.set_piece(second_x - 1, second_y, 'P')
                self.set_piece(first_x, fist_y, 'p')
                return is_legal

        captured_piece = self.get_piece(second_x, second_y)
        if captured_piece is None:
            captured_piece = '.'
        self.make_move(first_x, fist_y, second_x, second_y)
        piece_color = self.get_color(second_x, second_y)

        if self.is_in_check(piece_color):
            is_legal = False
        self.undo_move(second_x, second_y, first_x, fist_y, captured_piece)
        return is_legal

    def is_checkmate(self, color):
        if not self.is_in_check(color):
            return False
        if self.get_legal_moves(color):
            return False
        return True

    def is_stalemate(self, color):
        if self.is_in_check(color):
            return False
        if self.get_legal_moves(color):
            return False
        return True

    def print_board(self):
        board = ''
        for row in range(8):
            string = ''
            for column in range(8):
                string += self.board[row][column] + ' '
            string += '\n'
            board += string

        print(board)

    def position_key(self):
        parts = self.fen().split(' ')

        if parts[3] != '-':
            target_row, target_column = self.string_to_coordinate(parts[3])

            # where a capturing pawn would have to stand
            pawn_row, pawn = (3, 'P') if target_row == 2 else (4, 'p')

            can_capture = False
            for column in (target_column - 1, target_column + 1):
                if 0 <= column <= 7 and self.board[pawn_row][column] == pawn:
                    if self.is_legal(pawn_row, column, target_row, target_column):
                        can_capture = True

            if not can_capture:
                parts[3] = '-'

        return ' '.join(parts[:4])

    def is_insufficient_material(self):
        pieces = []
        for row in self.board:
            for square in row:
                if square not in ['.', 'k', 'K']:
                    pieces.append(square)
        if len(pieces) == 0:
            return True

        if len(pieces) == 1:
            if pieces[0].lower() in ['n', 'b']:
                return True

        return False

    def game_result(self):
        if self.is_checkmate(self.turn):
            return 'checkmate'

        if self.is_stalemate(self.turn):
            return 'stalemate'

        if self.history.count(self.history[-1]) >= 3:
            return 'threefold repetition'

        if self.half_move_clock >= 100:
            return 'fifty-move rule'

        if self.is_insufficient_material():
            return 'insufficient material'

        return None

    def play_move(self, first_x, first_y, second_x, second_y, promotion='q'):
        piece = self.get_piece(first_x, first_y)
        color = self.get_color(first_x, first_y)
        en_passant_target = None
        half_move_clock = self.half_move_clock + 1

        if piece is None:
            return False

        if color != self.turn:
            return False

        if not (second_x, second_y) in self.get_piece_moves(first_x, first_y):
            return False

        if not self.is_legal(first_x, first_y, second_x, second_y):
            return False

        # check if promotion condition failed
        if piece == 'p' and 7 == second_x:  # black
            if promotion not in ['n', 'b', 'r', 'q']:
                return False

        if piece == 'P' and 0 == second_x:  # white
            if promotion not in ['n', 'b', 'r', 'q']:
                return False

        # check if en-passant capture occurred
        if self.en_passant_target == self.coordinate_to_string(second_x, second_y) and piece.lower() == 'p':
            pawn_x = second_x + 1 if color == 'white' else second_x - 1
            self.set_piece(pawn_x, second_y, '.')

        # check if new en-passant target was made
        if piece.lower() == 'p' and (abs(second_x - first_x) == 2):
            pawn_x = first_x - 1 if color == 'white' else first_x + 1
            en_passant_target = self.coordinate_to_string(pawn_x, first_y)

        # calculate half_move_clock before making the move because we need to check if a piece captured
        if piece.lower() == 'p' or self.get_piece(second_x, second_y):
            half_move_clock = 0
        self.half_move_clock = half_move_clock

        # check if castling happened and move the rook too
        if piece.lower() == 'k' and abs(second_y - first_y) == 2:
            if second_y == 2:
                # move the rook
                self.make_move(first_x, 0, second_x, 3)
            elif second_y == 6:
                # move the rook
                self.make_move(first_x, 7, second_x, 5)

        # do the move when it's right
        self.make_move(first_x, first_y, second_x, second_y)

        # replace the pawn after promotion
        if piece == 'p' and 7 == second_x:  # black
            self.set_piece(second_x, second_y, promotion)

        if piece == 'P' and 0 == second_x:  # white
            self.set_piece(second_x, second_y, promotion.upper())

        # update castling right
        if piece == 'K':  # white king moved
            self.white_king_side_castle = False
            self.white_queen_side_castle = False

        if piece == 'k':  # black king moved
            self.black_king_side_castle = False
            self.black_queen_side_castle = False

        if first_x == 7:  # white rook moved
            if 0 == first_y:
                self.white_queen_side_castle = False
            if 7 == first_y:
                self.white_king_side_castle = False

        if 0 == first_x:  # black rook moved
            if 0 == first_y:
                self.black_queen_side_castle = False
            if 7 == first_y:
                self.black_king_side_castle = False

        if second_x == 7:  # white rook taken
            if 0 == second_y:
                self.white_queen_side_castle = False
            if 7 == second_y:
                self.white_king_side_castle = False

        if 0 == second_x:  # black rook taken
            if 0 == second_y:
                self.black_queen_side_castle = False
            if 7 == second_y:
                self.black_king_side_castle = False

        # switch turn after a successful move
        self.turn = 'white' if color == 'black' else 'black'

        # clear en_passant_target or set the new one if it was occurred
        self.en_passant_target = en_passant_target

        # increase full_move_number when the move done by black
        if self.turn == 'white':
            self.full_move_number += 1

        # update history
        self.history.append(self.position_key())

        return True


if __name__ == '__main__':
    chess = Chess()
    print(len(chess.history))  # 1
    chess.play_move(7, 6, 5, 5)  # g1f3
    print(len(chess.history))  # 2
