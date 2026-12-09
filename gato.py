#Descripcion: Juego del gato con una IA invencible (minimax)
#Autor: Dr. Aldo Gonzalez Vazquez
#Version: 2.0
#Fecha: 20/02/2024
#Licencia: MIT

import sys

import pygame

# Constantes para el tamaño de la pantalla
WIDTH, HEIGHT = 600, 600
FPS = 60
LINE_WIDTH = 15
BOARD_ROWS = 3
BOARD_COLS = 3
SQUARE_SIZE = WIDTH // BOARD_COLS
CIRCLE_RADIUS = SQUARE_SIZE // 3
CIRCLE_WIDTH = 15
CROSS_WIDTH = 25
SPACE = SQUARE_SIZE // 4
AI_DELAY_MS = 400

# Colores
BG_COLOR = (0, 255, 255)
LINE_COLOR = (0, 0, 0)
CIRCLE_COLOR = (255, 255, 0)
CROSS_COLOR = (255, 0, 0)

# Estados de la partida
PLAYING = "playing"
HUMAN_WINS = "human_wins"
AI_WINS = "ai_wins"
DRAW = "draw"

# Pantalla (se crea en main para no abrir una ventana al importar el modulo)
screen = None

# Tablero (3x3): 0 = vacío, 1 = jugador, 2 = IA
board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
player_turn = 1
game_state = PLAYING
ai_turn_start = 0

# Todas las líneas ganadoras (filas, columnas y diagonales)
WINNING_LINES = []
for row_index in range(BOARD_ROWS):
    WINNING_LINES.append([(row_index, col) for col in range(BOARD_COLS)])
for col_index in range(BOARD_COLS):
    WINNING_LINES.append([(row, col_index) for row in range(BOARD_ROWS)])
WINNING_LINES.append([(i, i) for i in range(min(BOARD_ROWS, BOARD_COLS))])
WINNING_LINES.append([(i, BOARD_COLS - 1 - i) for i in range(min(BOARD_ROWS, BOARD_COLS))])


def winner_in(state):
    """Devuelve el número del jugador que gana en 'state', o 0 si nadie gana."""
    for line in WINNING_LINES:
        marks = [state[row][col] for row, col in line]
        if marks[0] != 0 and all(mark == marks[0] for mark in marks):
            return marks[0]
    return 0


def is_board_full(state):
    """Comprueba si no quedan casillas libres en 'state'."""
    return all(state[row][col] != 0 for row in range(BOARD_ROWS) for col in range(BOARD_COLS))


def empty_squares_in(state):
    """Devuelve las casillas libres de 'state' como tuplas (fila, columna)."""
    return [(row, col) for row in range(BOARD_ROWS) for col in range(BOARD_COLS) if state[row][col] == 0]


def draw_lines():
    """Dibuja la rejilla del tablero."""
    pygame.draw.line(screen, LINE_COLOR, (0, SQUARE_SIZE), (WIDTH, SQUARE_SIZE), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (0, 2 * SQUARE_SIZE), (WIDTH, 2 * SQUARE_SIZE), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (SQUARE_SIZE, 0), (SQUARE_SIZE, HEIGHT), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (2 * SQUARE_SIZE, 0), (2 * SQUARE_SIZE, HEIGHT), LINE_WIDTH)


def draw_figures():
    """Dibuja los círculos del jugador y las equis de la IA."""
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            center_x = int(col * SQUARE_SIZE + SQUARE_SIZE // 2)
            center_y = int(row * SQUARE_SIZE + SQUARE_SIZE // 2)
            if board[row][col] == 1:
                pygame.draw.circle(screen, CIRCLE_COLOR, (center_x, center_y), CIRCLE_RADIUS, CIRCLE_WIDTH)
            elif board[row][col] == 2:
                pygame.draw.line(
                    screen, CROSS_COLOR,
                    (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                    (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SPACE),
                    CROSS_WIDTH,
                )
                pygame.draw.line(
                    screen, CROSS_COLOR,
                    (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SPACE),
                    (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                    CROSS_WIDTH,
                )


def draw_result(current_state):
    """Muestra el resultado y cómo reiniciar cuando la partida ha terminado."""
    if current_state == PLAYING:
        return

    messages = {
        HUMAN_WINS: "¡Ganas!",
        AI_WINS: "Gana la IA",
        DRAW: "Empate",
    }
    panel_top = HEIGHT // 2 - 80
    pygame.draw.rect(screen, BG_COLOR, (0, panel_top, WIDTH, 160))

    result_font = pygame.font.SysFont("Arial", 56, bold=True)
    hint_font = pygame.font.SysFont("Arial", 26)
    result_text = result_font.render(messages[current_state], True, LINE_COLOR)
    hint_text = hint_font.render("Pulsa R para volver a jugar", True, LINE_COLOR)
    screen.blit(result_text, result_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 15)))
    screen.blit(hint_text, hint_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))


def draw_board(current_state):
    """Dibuja el estado completo de la pantalla."""
    screen.fill(BG_COLOR)
    draw_lines()
    draw_figures()
    draw_result(current_state)


def mark_square(row, col, player):
    board[row][col] = player


def check_win(player):
    """Comprueba si 'player' tiene tres marcas en línea en el tablero actual."""
    return winner_in(board) == player


def check_draw():
    """Comprueba si el tablero está lleno sin que nadie haya ganado."""
    return is_board_full(board) and winner_in(board) == 0


def check_empty_squares():
    return empty_squares_in(board)


def get_game_state():
    """Devuelve el estado actual de la partida."""
    winner = winner_in(board)
    if winner == 1:
        return HUMAN_WINS
    if winner == 2:
        return AI_WINS
    if is_board_full(board):
        return DRAW
    return PLAYING


def minimax(state, depth, is_maximizing):
    """Explora el árbol de jugadas: la IA maximiza y el jugador minimiza."""
    winner = winner_in(state)
    if winner == 2:
        return 10 - depth
    if winner == 1:
        return depth - 10
    if is_board_full(state):
        return 0

    if is_maximizing:
        best_score = -float("inf")
        for row, col in empty_squares_in(state):
            state[row][col] = 2
            score = minimax(state, depth + 1, False)
            state[row][col] = 0
            best_score = max(best_score, score)
        return best_score

    best_score = float("inf")
    for row, col in empty_squares_in(state):
        state[row][col] = 1
        score = minimax(state, depth + 1, True)
        state[row][col] = 0
        best_score = min(best_score, score)
    return best_score


def choose_ai_move():
    """Elige la mejor casilla posible para la IA usando minimax."""
    best_score = -float("inf")
    best_move = check_empty_squares()[0]
    for row, col in check_empty_squares():
        board[row][col] = 2
        score = minimax(board, 0, False)
        board[row][col] = 0
        if score > best_score:
            best_score = score
            best_move = (row, col)
    return best_move


def ai_move():
    """Hace jugar a la IA. Devuelve True si la jugada termina la partida."""
    empty_squares = check_empty_squares()
    if not empty_squares:
        return False
    row, col = choose_ai_move()
    mark_square(row, col, 2)
    return get_game_state() != PLAYING


def reset_game():
    """Reinicia el tablero y los turnos para empezar una partida nueva."""
    global board, player_turn, game_state, ai_turn_start
    board = [[0 for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
    player_turn = 1
    game_state = PLAYING
    ai_turn_start = 0


def main():
    """Bucle principal: eventos, turnos, dibujado y reinicio."""
    global board, player_turn, game_state, ai_turn_start, screen
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Juego del gato by Profe Aldo")
    clock = pygame.time.Clock()
    reset_game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                reset_game()
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and game_state == PLAYING
                and player_turn == 1
            ):
                clicked_row = int(event.pos[1] // SQUARE_SIZE)
                clicked_col = int(event.pos[0] // SQUARE_SIZE)

                if (
                    0 <= clicked_row < BOARD_ROWS
                    and 0 <= clicked_col < BOARD_COLS
                    and board[clicked_row][clicked_col] == 0
                ):
                    mark_square(clicked_row, clicked_col, 1)
                    game_state = get_game_state()
                    if game_state == PLAYING:
                        player_turn = 2
                        ai_turn_start = pygame.time.get_ticks()

        if (
            game_state == PLAYING
            and player_turn == 2
            and pygame.time.get_ticks() - ai_turn_start >= AI_DELAY_MS
        ):
            if ai_move():
                game_state = get_game_state()
            else:
                player_turn = 1

        draw_board(game_state)
        pygame.display.update()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
