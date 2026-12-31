import pygame

from engine import Chess

pygame.init()
screen = pygame.display.set_mode((800, 800))
pygame.display.set_caption("Chess Game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)

pieces = {p: pygame.image.load(f"chesspieces/b/{p}.png") for p in 'bknpqr'}
pieces.update({p: pygame.image.load(f"chesspieces/w/{p}.png") for p in 'BKNPQR'})

game = Chess()
selected_square = None  # (row, column)
legal_targets = set()  # squares the selected piece can move to
result = None
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and result is None:
            mouse_x, mouse_y = event.pos
            if 75 <= mouse_x < 715 and 75 <= mouse_y < 715:  # check if click in the board
                row = (mouse_y - 75) // 80
                column = (mouse_x - 75) // 80

                if selected_square == (row, column):  # selecting same square twice
                    selected_square = None
                elif game.get_color(row, column) == game.turn:  # select or reselect
                    selected_square = (row, column)
                elif selected_square is not None:
                    if game.play_move(*selected_square, row, column):
                        selected_square = None
                        result = game.game_result()

                legal_targets = {
                    (to_row, to_column)
                    for from_row, from_column, to_row, to_column in game.get_legal_moves(game.turn)
                    if (from_row, from_column) == selected_square
                }

    screen.fill((48, 46, 43))
    for row in range(8):
        for column in range(8):
            light = (row + column) % 2 == 0
            if selected_square == (row, column):
                color = (245, 246, 129) if light else (185, 202, 66)
            elif (row, column) in legal_targets:
                color = (247, 190, 120) if light else (214, 140, 70)
            else:
                color = (255, 255, 255) if light else (115, 149, 82)
            position = (column * 80 + 75, row * 80 + 75)
            pygame.draw.rect(screen, color, (*position, 80, 80))
            piece = game.board[row][column]
            if piece != '.':
                screen.blit(pieces[piece], position)

    if result:
        message = result
        if result == 'checkmate':
            winner = 'Black' if game.turn == 'white' else 'White'
            message = f'Checkmate, {winner} wins'
        text = font.render(message, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(395, 38)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
