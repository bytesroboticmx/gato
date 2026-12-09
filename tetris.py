#Descripcion: Tetris 2D con piezas, rotacion, linea de fantasma y puntuacion
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import random
import sys

import pygame

# Constantes del tablero
ROWS = 20
COLS = 10
CELL_SIZE = 30
BOARD_X = 20
BOARD_Y = 20
SIDEBAR_X = BOARD_X + COLS * CELL_SIZE + 20
SIDEBAR_WIDTH = 200
WIDTH = SIDEBAR_X + SIDEBAR_WIDTH + 20
HEIGHT = BOARD_Y + ROWS * CELL_SIZE + 20
FPS = 60

# Velocidad y control
START_GRAVITY_MS = 500
MIN_GRAVITY_MS = 50
LEVEL_SPEED_MS = 50
LOCK_DELAY_MS = 500
MAX_LOCK_RESETS = 15
DAS_DELAY_MS = 170
ARR_MS = 60
SOFT_DROP_ARR_MS = 40

# Colores
BG_COLOR = (18, 18, 26)
BOARD_COLOR = (10, 10, 16)
GRID_COLOR = (35, 35, 48)
TEXT_COLOR = (235, 235, 245)
MUTED_COLOR = (150, 150, 170)
PANEL_COLOR = (28, 28, 40)

PIECE_COLORS = {
    "I": (0, 220, 230),
    "O": (245, 210, 40),
    "T": (170, 80, 235),
    "S": (70, 220, 100),
    "Z": (240, 70, 80),
    "J": (70, 120, 245),
    "L": (245, 145, 55),
}

# Formas en su estado inicial (matrices de 4x4)
SHAPES = {
    "I": [
        [0, 0, 0, 0],
        [1, 1, 1, 1],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "O": [
        [0, 1, 1, 0],
        [0, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "T": [
        [0, 1, 0, 0],
        [1, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "S": [
        [0, 1, 1, 0],
        [1, 1, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "Z": [
        [1, 1, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "J": [
        [1, 0, 0, 0],
        [1, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "L": [
        [0, 0, 1, 0],
        [1, 1, 1, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
}

# Desplazamientos probados al rotar para evitar paredes y bloques
KICKS = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0)]

LINE_SCORES = (0, 100, 300, 500, 800)


def copy_matrix(matrix):
    """Devuelve una copia independiente de una matriz de pieza."""
    return [row[:] for row in matrix]


def rotate_matrix(matrix, direction):
    """Rota una matriz 90 grados en sentido horario (1) o antihorario (-1)."""
    if direction == 1:
        return [list(row) for row in zip(*matrix[::-1])]
    return [list(row) for row in zip(*matrix)][::-1]


def matrix_cells(matrix):
    """Devuelve las celdas ocupadas de una matriz como tuplas (fila, columna)."""
    return [
        (row, col)
        for row, line in enumerate(matrix)
        for col, value in enumerate(line)
        if value
    ]


class Tetris:
    """Estado completo de una partida: tablero, pieza actual y puntuacion."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.bag = []
        self.queue = [self.take_from_bag() for _ in range(4)]
        self.hold = None
        self.can_hold = True
        self.score = 0
        self.lines = 0
        self.level = 1
        self.gravity_ms = 0
        self.lock_elapsed = 0
        self.lock_resets = 0
        self.game_over = False
        self.paused = False
        self.piece = None
        self.spawn_piece()

    def take_from_bag(self):
        """Entrega piezas sin repetir hasta agotar el 'saco' de las siete."""
        if not self.bag:
            self.bag = list(SHAPES)
            random.shuffle(self.bag)
        return self.bag.pop()

    def spawn_piece(self):
        """Coloca la siguiente pieza en la parte superior del tablero."""
        shape = self.queue.pop(0)
        self.queue.append(self.take_from_bag())
        self.piece = {
            "shape": shape,
            "matrix": copy_matrix(SHAPES[shape]),
            "row": 0,
            "col": 3,
        }
        self.gravity_ms = 0
        self.lock_elapsed = 0
        self.lock_resets = 0
        self.can_hold = True
        if self.collides(self.piece["matrix"], self.piece["row"], self.piece["col"]):
            self.game_over = True

    def collides(self, matrix, row, col):
        """Comprueba si la pieza sale por los lados o toca otra pieza."""
        for dr, dc in matrix_cells(matrix):
            new_row, new_col = row + dr, col + dc
            if new_col < 0 or new_col >= COLS or new_row >= ROWS:
                return True
            if new_row >= 0 and self.board[new_row][new_col] is not None:
                return True
        return False

    def is_grounded(self):
        """Indica si la pieza no puede bajar un paso mas."""
        piece = self.piece
        return self.collides(piece["matrix"], piece["row"] + 1, piece["col"])

    def reset_lock(self):
        """Reinicia el contador de bloqueo tras un movimiento util."""
        if self.lock_resets < MAX_LOCK_RESETS:
            self.lock_elapsed = 0
            self.lock_resets += 1

    def move(self, dx):
        """Mueve la pieza hacia los lados."""
        piece = self.piece
        if not self.collides(piece["matrix"], piece["row"], piece["col"] + dx):
            piece["col"] += dx
            self.reset_lock()

    def rotate(self, direction):
        """Rota la pieza probando distintos desplazamientos de correccion."""
        piece = self.piece
        rotated = rotate_matrix(piece["matrix"], direction)
        for dr, dc in KICKS:
            if not self.collides(rotated, piece["row"] + dr, piece["col"] + dc):
                piece["matrix"] = rotated
                piece["row"] += dr
                piece["col"] += dc
                self.reset_lock()
                return

    def step_down(self):
        """Baja la pieza un paso por gravedad, si es posible."""
        piece = self.piece
        if not self.collides(piece["matrix"], piece["row"] + 1, piece["col"]):
            piece["row"] += 1

    def soft_drop(self):
        """Baja la pieza un paso y suma un punto."""
        piece = self.piece
        if not self.collides(piece["matrix"], piece["row"] + 1, piece["col"]):
            piece["row"] += 1
            self.score += 1

    def hard_drop(self):
        """Deja caer la pieza hasta el fondo y la bloquea de inmediato."""
        piece = self.piece
        while not self.collides(piece["matrix"], piece["row"] + 1, piece["col"]):
            piece["row"] += 1
            self.score += 2
        self.lock_piece()

    def ghost_row(self):
        """Fila donde caeria la pieza actual si no se moviera mas."""
        piece = self.piece
        row = piece["row"]
        while not self.collides(piece["matrix"], row + 1, piece["col"]):
            row += 1
        return row

    def lock_piece(self):
        """Fija la pieza en el tablero, limpia lineas y genera la siguiente."""
        piece = self.piece
        for dr, dc in matrix_cells(piece["matrix"]):
            row = piece["row"] + dr
            if row < 0:
                self.game_over = True
                return
            self.board[row][piece["col"] + dc] = piece["shape"]
        self.clear_lines()
        self.spawn_piece()

    def clear_lines(self):
        """Elimina las filas completas y actualiza puntos, lineas y nivel."""
        completed = [
            row for row in range(ROWS) if all(cell is not None for cell in self.board[row])
        ]
        if not completed:
            return

        for row in completed:
            del self.board[row]
            self.board.insert(0, [None for _ in range(COLS)])

        self.lines += len(completed)
        self.score += LINE_SCORES[min(len(completed), 4)] * self.level
        self.level = 1 + self.lines // 10

    def hold_piece(self):
        """Guarda la pieza actual o la intercambia con la guardada."""
        if not self.can_hold:
            return
        current = self.piece["shape"]
        if self.hold is None:
            self.hold = current
            self.spawn_piece()
        else:
            self.hold, shape = current, self.hold
            self.piece = {
                "shape": shape,
                "matrix": copy_matrix(SHAPES[shape]),
                "row": 0,
                "col": 3,
            }
            self.lock_elapsed = 0
            self.lock_resets = 0
            if self.collides(self.piece["matrix"], 0, 3):
                self.game_over = True
        self.can_hold = False

    def gravity_interval(self):
        """Tiempo entre bajadas automaticas segun el nivel."""
        return max(MIN_GRAVITY_MS, START_GRAVITY_MS - (self.level - 1) * LEVEL_SPEED_MS)

    def tick(self, delta_ms):
        """Avanza gravedad y bloqueo; no hace nada en pausa o fin de juego."""
        if self.game_over or self.paused:
            return

        self.gravity_ms += delta_ms
        if self.gravity_ms >= self.gravity_interval():
            self.gravity_ms = 0
            self.step_down()

        if self.is_grounded():
            self.lock_elapsed += delta_ms
            if self.lock_elapsed >= LOCK_DELAY_MS:
                self.lock_piece()
        else:
            self.lock_elapsed = 0


def draw_cell(surface, x, y, color, ghost=False):
    """Dibuja una casilla de pieza, o solo su contorno si es fantasma."""
    rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
    if ghost:
        pygame.draw.rect(surface, color, rect, 2)
    else:
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, (255, 255, 255, 40), rect, 1)


def draw_matrix(surface, matrix, origin_x, origin_y, shape, ghost=False):
    """Dibuja todas las celdas de una matriz con un color dado."""
    color = PIECE_COLORS[shape]
    for dr, dc in matrix_cells(matrix):
        draw_cell(surface, origin_x + dc * CELL_SIZE, origin_y + dr * CELL_SIZE, color, ghost)


def draw_board(screen, game):
    """Dibuja el tablero, las piezas fijas, el fantasma y la pieza actual."""
    pygame.draw.rect(
        screen,
        BOARD_COLOR,
        (BOARD_X, BOARD_Y, COLS * CELL_SIZE, ROWS * CELL_SIZE),
    )
    for col in range(COLS + 1):
        x = BOARD_X + col * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (x, BOARD_Y), (x, BOARD_Y + ROWS * CELL_SIZE))
    for row in range(ROWS + 1):
        y = BOARD_Y + row * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (BOARD_X, y), (BOARD_X + COLS * CELL_SIZE, y))

    for row in range(ROWS):
        for col in range(COLS):
            shape = game.board[row][col]
            if shape is not None:
                draw_cell(
                    screen,
                    BOARD_X + col * CELL_SIZE,
                    BOARD_Y + row * CELL_SIZE,
                    PIECE_COLORS[shape],
                )

    if game.piece is not None and not game.game_over:
        piece = game.piece
        ghost_matrix = copy_matrix(piece["matrix"])
        draw_matrix(
            screen,
            ghost_matrix,
            BOARD_X + piece["col"] * CELL_SIZE,
            BOARD_Y + game.ghost_row() * CELL_SIZE,
            piece["shape"],
            ghost=True,
        )
        draw_matrix(
            screen,
            piece["matrix"],
            BOARD_X + piece["col"] * CELL_SIZE,
            BOARD_Y + piece["row"] * CELL_SIZE,
            piece["shape"],
        )


def draw_preview(screen, shape, center_x, top):
    """Dibuja una pieza pequena centrada en un panel."""
    if shape is None:
        return
    matrix = SHAPES[shape]
    cells = matrix_cells(matrix)
    min_col = min(col for _, col in cells)
    max_col = max(col for _, col in cells)
    min_row = min(row for row, _ in cells)
    max_row = max(row for row, _ in cells)
    preview_size = 18
    width = (max_col - min_col + 1) * preview_size
    start_x = center_x - width // 2 - min_col * preview_size
    for row, col in cells:
        rect = pygame.Rect(
            start_x + col * preview_size,
            top + (row - min_row) * preview_size,
            preview_size - 2,
            preview_size - 2,
        )
        pygame.draw.rect(screen, PIECE_COLORS[shape], rect)


def draw_panel(screen, title, top, height):
    """Dibuja un panel lateral con titulo."""
    pygame.draw.rect(screen, PANEL_COLOR, (SIDEBAR_X, top, SIDEBAR_WIDTH, height), border_radius=6)
    font = pygame.font.SysFont("Arial", 20, bold=True)
    text = font.render(title, True, TEXT_COLOR)
    screen.blit(text, (SIDEBAR_X + 12, top + 10))


def draw_sidebar(screen, game):
    """Dibuja reserva, siguientes piezas, estadisticas y controles."""
    font = pygame.font.SysFont("Arial", 20)
    small_font = pygame.font.SysFont("Arial", 16)

    draw_panel(screen, "SIGUIENTE", BOARD_Y, 190)
    for index, shape in enumerate(game.queue[:3]):
        draw_preview(screen, shape, SIDEBAR_X + SIDEBAR_WIDTH // 2, BOARD_Y + 42 + index * 48)

    draw_panel(screen, "GUARDADA (C)", BOARD_Y + 205, 100)
    draw_preview(screen, game.hold, SIDEBAR_X + SIDEBAR_WIDTH // 2, BOARD_Y + 247)

    draw_panel(screen, "PARTIDA", BOARD_Y + 320, 120)
    for index, (label, value) in enumerate(
        (("Puntos", game.score), ("Lineas", game.lines), ("Nivel", game.level))
    ):
        y = BOARD_Y + 348 + index * 28
        screen.blit(font.render(label, True, MUTED_COLOR), (SIDEBAR_X + 12, y))
        screen.blit(
            font.render(str(value), True, TEXT_COLOR),
            (SIDEBAR_X + SIDEBAR_WIDTH - 12 - font.size(str(value))[0], y),
        )

    draw_panel(screen, "CONTROLES", BOARD_Y + 455, 145)
    hints = [
        "Izq./Der.: mover",
        "Abajo: bajar",
        "Arriba/X: girar",
        "Z: girar al reves",
        "Espacio: soltar",
        "C: guardar  P: pausa",
        "R: reiniciar",
    ]
    for index, hint in enumerate(hints):
        screen.blit(small_font.render(hint, True, MUTED_COLOR), (SIDEBAR_X + 12, BOARD_Y + 485 + index * 16))


def draw_overlay(screen, game):
    """Muestra el mensaje de pausa o de fin de partida."""
    if not game.paused and not game.game_over:
        return

    shade = pygame.Surface((COLS * CELL_SIZE, ROWS * CELL_SIZE), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 180))
    screen.blit(shade, (BOARD_X, BOARD_Y))

    title_font = pygame.font.SysFont("Arial", 40, bold=True)
    hint_font = pygame.font.SysFont("Arial", 22)
    title = "PAUSA" if game.paused else "JUEGO TERMINADO"
    hint = "Pulsa P para continuar" if game.paused else "Pulsa R para volver a jugar"
    title_text = title_font.render(title, True, TEXT_COLOR)
    hint_text = hint_font.render(hint, True, TEXT_COLOR)
    center_x = BOARD_X + COLS * CELL_SIZE // 2
    center_y = BOARD_Y + ROWS * CELL_SIZE // 2
    screen.blit(title_text, title_text.get_rect(center=(center_x, center_y - 25)))
    screen.blit(hint_text, hint_text.get_rect(center=(center_x, center_y + 30)))


def draw_game(screen, game):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    draw_board(screen, game)
    draw_sidebar(screen, game)
    draw_overlay(screen, game)
    pygame.display.update()


def handle_key(game, key, held, key_timers, now):
    """Procesa una tecla recien pulsada y devuelve False si hay que salir."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and not game.game_over:
        game.paused = not game.paused
    elif game.game_over or game.paused:
        return True
    elif key == pygame.K_LEFT:
        game.move(-1)
        held.add(pygame.K_LEFT)
        key_timers[pygame.K_LEFT] = now + DAS_DELAY_MS
    elif key == pygame.K_RIGHT:
        game.move(1)
        held.add(pygame.K_RIGHT)
        key_timers[pygame.K_RIGHT] = now + DAS_DELAY_MS
    elif key == pygame.K_DOWN:
        game.soft_drop()
        held.add(pygame.K_DOWN)
        key_timers[pygame.K_DOWN] = now + DAS_DELAY_MS
    elif key in (pygame.K_UP, pygame.K_x):
        game.rotate(1)
    elif key == pygame.K_z:
        game.rotate(-1)
    elif key == pygame.K_SPACE:
        game.hard_drop()
    elif key == pygame.K_c:
        game.hold_piece()
    return True


def handle_held_keys(game, held, key_timers, now):
    """Repite automaticamente las teclas de movimiento mantenidas pulsadas."""
    for key, action in (
        (pygame.K_LEFT, lambda: game.move(-1)),
        (pygame.K_RIGHT, lambda: game.move(1)),
        (pygame.K_DOWN, game.soft_drop),
    ):
        if key in held and now >= key_timers.get(key, 0):
            action()
            interval = SOFT_DROP_ARR_MS if key == pygame.K_DOWN else ARR_MS
            key_timers[key] = now + interval


def main():
    """Bucle principal: eventos, actualizacion, dibujado y salida."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris 2D")
    clock = pygame.time.Clock()
    game = Tetris()
    held = set()
    key_timers = {}
    running = True

    while running:
        now = pygame.time.get_ticks()
        delta_ms = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_key(game, event.key, held, key_timers, now)
            elif event.type == pygame.KEYUP and event.key in held:
                held.discard(event.key)
                key_timers.pop(event.key, None)

        handle_held_keys(game, held, key_timers, now)
        game.tick(delta_ms)
        draw_game(screen, game)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
