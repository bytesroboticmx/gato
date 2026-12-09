#Descripcion: Snake 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import random
import sys

import pygame

# Constantes del tablero
CELL_SIZE = 24
COLS = 28
ROWS = 24
HUD_HEIGHT = 72
WIDTH = COLS * CELL_SIZE
HEIGHT = HUD_HEIGHT + ROWS * CELL_SIZE
FPS = 60

# Velocidad de la serpiente
START_MOVE_MS = 140
MIN_MOVE_MS = 70
SPEED_STEP_MS = 4

# Colores estilo 8 bits
BG_COLOR = (15, 15, 19)
GRID_COLOR = (32, 32, 42)
PANEL_COLOR = (24, 24, 34)
BORDER_COLOR = (92, 92, 120)
TEXT_COLOR = (232, 232, 216)
MUTED_COLOR = (168, 168, 152)
SNAKE_HEAD_COLOR = (88, 232, 88)
SNAKE_BODY_COLOR = (48, 176, 64)
SNAKE_SHADOW_COLOR = (24, 96, 40)
FOOD_COLOR = (232, 72, 72)
FOOD_SHINE_COLOR = (255, 160, 160)
GAME_OVER_BG = (0, 0, 0, 170)

# Direcciones
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class SnakeGame:
    """Estado de una partida de Snake: serpiente, comida, puntos y estado."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        center_x = COLS // 2
        center_y = ROWS // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y),
        ]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.food = self.spawn_food()
        self.score = 0
        self.move_ms = START_MOVE_MS
        self.elapsed_ms = 0
        self.game_over = False
        self.paused = False

    def spawn_food(self):
        """Coloca comida en una casilla libre aleatoria."""
        free_cells = [
            (x, y)
            for y in range(ROWS)
            for x in range(COLS)
            if (x, y) not in self.snake
        ]
        if not free_cells:
            return None
        return random.choice(free_cells)

    def set_direction(self, direction):
        """Cambia la direccion, evitando girar 180 grados en un solo paso."""
        opposite = (-self.direction[0], -self.direction[1])
        if direction != opposite:
            self.next_direction = direction

    def tick(self, delta_ms):
        """Avanza el tiempo y mueve la serpiente cuando toca."""
        if self.game_over or self.paused:
            return

        self.elapsed_ms += delta_ms
        while self.elapsed_ms >= self.move_ms:
            self.elapsed_ms -= self.move_ms
            self.step()
            if self.game_over:
                break

    def step(self):
        """Mueve la serpiente una casilla en la direccion actual."""
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # La cola se mueve en este mismo paso, asi que su casilla queda libre.
        if self.hits_wall(new_head) or new_head in self.snake[:-1]:
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 10
            self.move_ms = max(MIN_MOVE_MS, START_MOVE_MS - self.score // 10 * SPEED_STEP_MS)
            self.food = self.spawn_food()
            if self.food is None:
                self.game_over = True
        else:
            self.snake.pop()

    @staticmethod
    def hits_wall(cell):
        """Comprueba si una celda esta fuera del tablero."""
        x, y = cell
        return x < 0 or x >= COLS or y < 0 or y >= ROWS


def draw_cell(screen, cell, color, inner_color=None):
    """Dibuja una celda con borde para dar apariencia de bloque 8 bits."""
    x, y = cell
    rect = pygame.Rect(x * CELL_SIZE, HUD_HEIGHT + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(screen, color, rect)
    if inner_color is not None:
        inner = rect.inflate(-6, -6)
        pygame.draw.rect(screen, inner_color, inner)
    pygame.draw.rect(screen, BG_COLOR, rect, 1)


def draw_grid(screen):
    """Dibuja la cuadricula del area de juego."""
    for x in range(COLS):
        px = x * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (px, HUD_HEIGHT), (px, HEIGHT))
    for y in range(ROWS):
        py = HUD_HEIGHT + y * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (0, py), (WIDTH, py))


def draw_hud(screen, game, font, small_font):
    """Dibuja marcador y controles superiores."""
    pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WIDTH, HUD_HEIGHT))
    pygame.draw.line(screen, BORDER_COLOR, (0, HUD_HEIGHT - 2), (WIDTH, HUD_HEIGHT - 2), 2)

    title = font.render("SNAKE 8-BIT", True, TEXT_COLOR)
    score = font.render(f"PUNTOS: {game.score}", True, SNAKE_HEAD_COLOR)
    screen.blit(title, (16, 10))
    screen.blit(score, (WIDTH - score.get_width() - 16, 10))

    controls = "Flechas/WASD: mover  P: pausa  R: reiniciar  Esc: salir"
    controls_text = small_font.render(controls, True, MUTED_COLOR)
    screen.blit(controls_text, (16, 44))


def draw_food(screen, food):
    """Dibuja la comida como un bloque brillante."""
    if food is None:
        return
    x, y = food
    rect = pygame.Rect(x * CELL_SIZE + 3, HUD_HEIGHT + y * CELL_SIZE + 3, CELL_SIZE - 6, CELL_SIZE - 6)
    pygame.draw.rect(screen, FOOD_COLOR, rect)
    shine = pygame.Rect(rect.x + 3, rect.y + 3, 6, 6)
    pygame.draw.rect(screen, FOOD_SHINE_COLOR, shine)


def draw_snake(screen, snake):
    """Dibuja la serpiente con cabeza destacada."""
    for index, segment in enumerate(reversed(snake)):
        actual_index = len(snake) - 1 - index
        if actual_index == 0:
            draw_cell(screen, segment, SNAKE_HEAD_COLOR, SNAKE_BODY_COLOR)
        else:
            shade = SNAKE_SHADOW_COLOR if actual_index % 2 == 0 else SNAKE_BODY_COLOR
            draw_cell(screen, segment, shade, SNAKE_BODY_COLOR)


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra un mensaje centrado sobre el tablero."""
    overlay = pygame.Surface((WIDTH, ROWS * CELL_SIZE), pygame.SRCALPHA)
    overlay.fill(GAME_OVER_BG)
    screen.blit(overlay, (0, HUD_HEIGHT))

    title_text = font.render(title, True, TEXT_COLOR)
    subtitle_text = small_font.render(subtitle, True, MUTED_COLOR)
    center_x = WIDTH // 2
    center_y = HUD_HEIGHT + (ROWS * CELL_SIZE) // 2
    screen.blit(title_text, title_text.get_rect(center=(center_x, center_y - 18)))
    screen.blit(subtitle_text, subtitle_text.get_rect(center=(center_x, center_y + 24)))


def draw_game(screen, game, font, small_font):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    draw_hud(screen, game, font, small_font)
    play_area = pygame.Rect(0, HUD_HEIGHT, WIDTH, ROWS * CELL_SIZE)
    pygame.draw.rect(screen, BG_COLOR, play_area)
    draw_grid(screen)
    draw_food(screen, game.food)
    draw_snake(screen, game.snake)
    pygame.draw.rect(screen, BORDER_COLOR, play_area, 2)

    if game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.game_over:
        draw_overlay(screen, "GAME OVER", "Pulsa R para reiniciar", font, small_font)

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa una tecla pulsada."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
        return True
    if key == pygame.K_p and not game.game_over:
        game.paused = not game.paused
        return True
    if game.game_over or game.paused:
        return True

    directions = {
        pygame.K_UP: UP,
        pygame.K_w: UP,
        pygame.K_DOWN: DOWN,
        pygame.K_s: DOWN,
        pygame.K_LEFT: LEFT,
        pygame.K_a: LEFT,
        pygame.K_RIGHT: RIGHT,
        pygame.K_d: RIGHT,
    }
    direction = directions.get(key)
    if direction is not None:
        game.set_direction(direction)
    return True


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 28, bold=True)
    small_font = pygame.font.SysFont("couriernew", 18, bold=True)

    game = SnakeGame()
    running = True

    while running:
        delta_ms = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)

        game.tick(delta_ms)
        draw_game(screen, game, font, small_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
