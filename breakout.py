#Descripcion: Breakout 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import random
import sys

import pygame

# Constantes de pantalla
WIDTH = 800
HEIGHT = 560
HUD_HEIGHT = 64
PLAY_TOP = HUD_HEIGHT
FPS = 60

# Paleta y pelota
PADDLE_W = 112
PADDLE_H = 16
PADDLE_Y = HEIGHT - 48
PADDLE_SPEED = 8
BALL_SIZE = 12
BALL_SPEED = 6.0
MAX_BALL_SPEED = 10.5
BALL_SPEED_INC = 0.12

# Ladrillos
BRICK_COLS = 10
BRICK_ROWS = 6
BRICK_GAP = 4
BRICK_W = 72
BRICK_H = 24
BRICK_LEFT = (WIDTH - (BRICK_COLS * BRICK_W + (BRICK_COLS - 1) * BRICK_GAP)) // 2
BRICK_TOP = PLAY_TOP + 56

# Juego
LIVES = 3
SCORE_PER_ROW = (60, 50, 40, 30, 20, 10)

# Colores estilo 8 bits
BG_COLOR = (12, 14, 22)
PLAY_COLOR = (16, 18, 30)
BORDER_COLOR = (96, 104, 136)
TEXT_COLOR = (232, 232, 216)
MUTED_COLOR = (160, 160, 144)
PADDLE_COLOR = (88, 232, 136)
PADDLE_DARK = (40, 136, 72)
BALL_COLOR = (248, 232, 88)
BALL_DARK = (176, 152, 40)
OVERLAY_BG = (0, 0, 0, 170)
ROW_COLORS = [
    (232, 72, 72),
    (232, 136, 56),
    (232, 200, 56),
    (88, 232, 136),
    (72, 168, 232),
    (176, 112, 232),
]


class BreakoutGame:
    """Estado de una partida de Breakout: paleta, pelota, ladrillos y marcador."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.paddle_x = (WIDTH - PADDLE_W) / 2
        self.score = 0
        self.lives = LIVES
        self.paused = False
        self.game_over = False
        self.win = False
        self.ball_attached = True
        self.bricks = self.create_bricks()
        self.reset_ball()

    def create_bricks(self):
        """Crea la grilla de ladrillos con puntaje por fila."""
        bricks = []
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = BRICK_LEFT + col * (BRICK_W + BRICK_GAP)
                y = BRICK_TOP + row * (BRICK_H + BRICK_GAP)
                bricks.append(
                    {
                        "rect": pygame.Rect(x, y, BRICK_W, BRICK_H),
                        "color": ROW_COLORS[row % len(ROW_COLORS)],
                        "score": SCORE_PER_ROW[row % len(SCORE_PER_ROW)],
                        "alive": True,
                    }
                )
        return bricks

    def reset_ball(self):
        """Coloca la pelota sobre la paleta, lista para lanzar."""
        self.ball_attached = True
        self.ball_x = self.paddle_x + (PADDLE_W - BALL_SIZE) / 2
        self.ball_y = PADDLE_Y - BALL_SIZE - 2
        self.ball_vx = 0.0
        self.ball_vy = 0.0

    def launch_ball(self):
        """Lanza la pelota desde la paleta con un angulo inicial aleatorio."""
        if not self.ball_attached or self.game_over or self.win:
            return
        direction = random.choice((-1, 1))
        self.ball_vx = direction * BALL_SPEED * random.uniform(0.55, 0.85)
        self.ball_vy = -BALL_SPEED
        self.ball_attached = False

    def move_paddle(self, delta):
        """Mueve la paleta dentro de los limites horizontales."""
        self.paddle_x = max(0, min(WIDTH - PADDLE_W, self.paddle_x + delta))
        if self.ball_attached:
            self.ball_x = self.paddle_x + (PADDLE_W - BALL_SIZE) / 2

    def tick(self):
        """Actualiza pelota, colisiones y estado de la partida."""
        if self.paused or self.game_over or self.win:
            return
        if self.ball_attached:
            self.ball_x = self.paddle_x + (PADDLE_W - BALL_SIZE) / 2
            self.ball_y = PADDLE_Y - BALL_SIZE - 2
            return

        self.ball_x += self.ball_vx
        self.ball_y += self.ball_vy

        if self.ball_x <= 0:
            self.ball_x = 0
            self.ball_vx *= -1
        elif self.ball_x + BALL_SIZE >= WIDTH:
            self.ball_x = WIDTH - BALL_SIZE
            self.ball_vx *= -1

        if self.ball_y <= PLAY_TOP:
            self.ball_y = PLAY_TOP
            self.ball_vy *= -1

        if self.ball_y > HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.reset_ball()
            return

        ball_rect = pygame.Rect(int(self.ball_x), int(self.ball_y), BALL_SIZE, BALL_SIZE)
        paddle_rect = pygame.Rect(int(self.paddle_x), PADDLE_Y, PADDLE_W, PADDLE_H)

        if ball_rect.colliderect(paddle_rect) and self.ball_vy > 0:
            self.bounce_from_paddle(paddle_rect)

        self.handle_brick_collisions(ball_rect)

        if all(not brick["alive"] for brick in self.bricks):
            self.win = True

    def bounce_from_paddle(self, paddle_rect):
        """Rebota la pelota en la paleta variando angulo segun el impacto."""
        self.ball_y = paddle_rect.top - BALL_SIZE
        paddle_center = paddle_rect.centerx
        ball_center = self.ball_x + BALL_SIZE / 2
        offset = (ball_center - paddle_center) / (PADDLE_W / 2)
        offset = max(-1.0, min(1.0, offset))

        speed = min(MAX_BALL_SPEED, (self.ball_vx ** 2 + self.ball_vy ** 2) ** 0.5 + BALL_SPEED_INC)
        self.ball_vx = offset * speed * 0.95
        # Garantiza componente vertical suficiente para evitar trayectorias planas.
        min_vy = speed * 0.45
        vy = (speed ** 2 - self.ball_vx ** 2) ** 0.5
        self.ball_vy = -max(min_vy, vy)

    def handle_brick_collisions(self, ball_rect):
        """Detecta colision con ladrillos, los destruye y rebota la pelota."""
        for brick in self.bricks:
            if not brick["alive"]:
                continue
            rect = brick["rect"]
            if not ball_rect.colliderect(rect):
                continue

            brick["alive"] = False
            self.score += brick["score"]

            overlap_left = ball_rect.right - rect.left
            overlap_right = rect.right - ball_rect.left
            overlap_top = ball_rect.bottom - rect.top
            overlap_bottom = rect.bottom - ball_rect.top
            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

            if min_overlap in (overlap_left, overlap_right):
                self.ball_vx *= -1
                if min_overlap == overlap_left:
                    self.ball_x = rect.left - BALL_SIZE
                else:
                    self.ball_x = rect.right
            else:
                self.ball_vy *= -1
                if min_overlap == overlap_top:
                    self.ball_y = rect.top - BALL_SIZE
                else:
                    self.ball_y = rect.bottom
            break


def draw_block(screen, rect, color, dark=None, border=1):
    """Dibuja un bloque con relleno interior para look 8 bits."""
    pygame.draw.rect(screen, color, rect)
    if dark is not None:
        inner = rect.inflate(-6, -6)
        if inner.width > 0 and inner.height > 0:
            pygame.draw.rect(screen, dark, inner)
    pygame.draw.rect(screen, BG_COLOR, rect, border)


def draw_hud(screen, game, font, small_font):
    """Dibuja marcador, vidas y controles."""
    pygame.draw.rect(screen, (22, 24, 36), (0, 0, WIDTH, HUD_HEIGHT))
    pygame.draw.line(screen, BORDER_COLOR, (0, HUD_HEIGHT - 2), (WIDTH, HUD_HEIGHT - 2), 2)

    title = small_font.render("BREAKOUT 8-BIT", True, MUTED_COLOR)
    score = font.render(f"PUNTOS {game.score}", True, TEXT_COLOR)
    lives = font.render(f"VIDAS {game.lives}", True, PADDLE_COLOR)
    screen.blit(title, (16, 8))
    screen.blit(score, (16, 32))
    screen.blit(lives, (WIDTH - lives.get_width() - 16, 32))

    controls = small_font.render("Flechas/A-D: mover  Espacio: lanzar  P: pausa  R: reiniciar", True, MUTED_COLOR)
    screen.blit(controls, controls.get_rect(center=(WIDTH // 2, 18)))


def draw_bricks(screen, game):
    """Dibuja los ladrillos activos."""
    for brick in game.bricks:
        if not brick["alive"]:
            continue
        rect = brick["rect"]
        color = brick["color"]
        dark = tuple(max(0, c - 60) for c in color)
        draw_block(screen, rect, color, dark)


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra un mensaje centrado sobre el area de juego."""
    overlay = pygame.Surface((WIDTH, HEIGHT - PLAY_TOP), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    screen.blit(overlay, (0, PLAY_TOP))

    center_x = WIDTH // 2
    center_y = PLAY_TOP + (HEIGHT - PLAY_TOP) // 2
    title_text = font.render(title, True, TEXT_COLOR)
    subtitle_text = small_font.render(subtitle, True, MUTED_COLOR)
    screen.blit(title_text, title_text.get_rect(center=(center_x, center_y - 18)))
    screen.blit(subtitle_text, subtitle_text.get_rect(center=(center_x, center_y + 24)))


def draw_game(screen, game, font, small_font):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, PLAY_COLOR, (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP))
    draw_hud(screen, game, font, small_font)
    draw_bricks(screen, game)

    paddle_rect = pygame.Rect(int(game.paddle_x), PADDLE_Y, PADDLE_W, PADDLE_H)
    ball_rect = pygame.Rect(int(game.ball_x), int(game.ball_y), BALL_SIZE, BALL_SIZE)
    draw_block(screen, paddle_rect, PADDLE_COLOR, PADDLE_DARK)
    draw_block(screen, ball_rect, BALL_COLOR, BALL_DARK)

    pygame.draw.rect(screen, BORDER_COLOR, (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP), 2)

    if game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.game_over:
        draw_overlay(screen, "GAME OVER", "Pulsa R para reiniciar", font, small_font)
    elif game.win:
        draw_overlay(screen, "GANASTE", "Pulsa R para jugar otra vez", font, small_font)
    elif game.ball_attached:
        draw_overlay(screen, "LISTO", "Pulsa Espacio para lanzar", font, small_font)

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa teclas de control."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and not game.game_over and not game.win:
        game.paused = not game.paused
    elif key == pygame.K_SPACE:
        game.launch_ball()
    return True


def handle_input(game):
    """Lee teclas mantenidas para mover la paleta."""
    if game.paused or game.game_over or game.win:
        return
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        game.move_paddle(-PADDLE_SPEED)
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        game.move_paddle(PADDLE_SPEED)


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Breakout 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 28, bold=True)
    small_font = pygame.font.SysFont("couriernew", 18, bold=True)

    game = BreakoutGame()
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)

        handle_input(game)
        game.tick()
        draw_game(screen, game, font, small_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
