#Descripcion: Flappy Bird 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import math
import random
import sys

import pygame

# Pantalla
WIDTH = 480
HEIGHT = 640
FPS = 60

# Colores 8 bits
SKY_COLOR = (92, 148, 252)
CLOUD_COLOR = (236, 236, 236)
GROUND_COLOR = (222, 216, 128)
GROUND_DARK = (200, 160, 72)
GROUND_STRIPE = (180, 140, 60)
PIPE_COLOR = (88, 216, 84)
PIPE_DARK = (56, 152, 56)
PIPE_LIGHT = (152, 248, 140)
BIRD_COLOR = (248, 232, 88)
BIRD_DARK = (216, 168, 40)
BIRD_EYE = (32, 32, 32)
BIRD_BEAK = (232, 120, 56)
TEXT_COLOR = (248, 248, 248)
SHADOW_COLOR = (40, 40, 40)
OVERLAY_BG = (0, 0, 0, 140)

# Mundo
GROUND_H = 80
GROUND_Y = HEIGHT - GROUND_H
SCROLL_SPEED = 3.2

# Pajaro
BIRD_X = 110
BIRD_SIZE = 28
GRAVITY = 0.45
FLAP_VELOCITY = -8.2
MAX_FALL_SPEED = 10.0

# Tuberias
PIPE_W = 72
PIPE_GAP = 160
PIPE_INTERVAL_MS = 1450
PIPE_MIN_TOP = 80
PIPE_MIN_BOTTOM = 80


class FlappyGame:
    """Estado de una partida de Flappy Bird."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.bird_y = HEIGHT * 0.38
        self.bird_vy = 0.0
        self.score = 0
        self.best = getattr(self, "best", 0)
        self.pipes = []
        self.spawn_elapsed = 0
        self.ground_offset = 0
        self.started = False
        self.paused = False
        self.game_over = False

    def flap(self):
        """Hace saltar al pajaro."""
        if self.game_over or self.paused:
            return
        self.started = True
        self.bird_vy = FLAP_VELOCITY

    def spawn_pipe(self):
        """Crea un par de tuberias con hueco aleatorio."""
        max_top = GROUND_Y - PIPE_MIN_BOTTOM - PIPE_GAP
        top_h = random.randint(PIPE_MIN_TOP, max_top)
        self.pipes.append(
            {
                "x": float(WIDTH + 20),
                "top_h": top_h,
                "passed": False,
            }
        )

    def bird_rect(self):
        """Rectangulo de colision del pajaro."""
        return pygame.Rect(int(BIRD_X), int(self.bird_y), BIRD_SIZE, BIRD_SIZE)

    def tick(self, delta_ms):
        """Actualiza la fisica y colisiones."""
        if self.paused:
            return

        # Suelo se mueve siempre para dar vida.
        self.ground_offset = (self.ground_offset + SCROLL_SPEED) % 32

        if not self.started or self.game_over:
            if not self.started and not self.game_over:
                # Flotacion suave en pantalla inicial.
                self.bird_y = HEIGHT * 0.38 + math.sin(pygame.time.get_ticks() * 0.005) * 6
            return

        self.bird_vy = min(MAX_FALL_SPEED, self.bird_vy + GRAVITY)
        self.bird_y += self.bird_vy

        self.spawn_elapsed += delta_ms
        if self.spawn_elapsed >= PIPE_INTERVAL_MS:
            self.spawn_elapsed = 0
            self.spawn_pipe()

        bird = self.bird_rect()
        for pipe in self.pipes:
            pipe["x"] -= SCROLL_SPEED
            top_rect = pygame.Rect(int(pipe["x"]), 0, PIPE_W, pipe["top_h"])
            bottom_y = pipe["top_h"] + PIPE_GAP
            bottom_rect = pygame.Rect(int(pipe["x"]), bottom_y, PIPE_W, GROUND_Y - bottom_y)

            if bird.colliderect(top_rect) or bird.colliderect(bottom_rect):
                self.trigger_game_over()
                break

            if not pipe["passed"] and pipe["x"] + PIPE_W < BIRD_X:
                pipe["passed"] = True
                self.score += 1
                self.best = max(self.best, self.score)

        self.pipes = [p for p in self.pipes if p["x"] + PIPE_W > -10]

        if bird.top <= 0:
            self.bird_y = 0
            self.bird_vy = 0
            self.trigger_game_over()
        if bird.bottom >= GROUND_Y:
            self.bird_y = GROUND_Y - BIRD_SIZE
            self.trigger_game_over()

    def trigger_game_over(self):
        """Marca fin de partida."""
        if not self.game_over:
            self.game_over = True
            self.best = max(self.best, self.score)


def draw_background(screen):
    """Dibuja cielo y nubes simples."""
    screen.fill(SKY_COLOR)
    cloud_positions = [(40, 90), (140, 140), (260, 70), (360, 120), (430, 80)]
    for x, y in cloud_positions:
        pygame.draw.rect(screen, CLOUD_COLOR, (x, y, 48, 16))
        pygame.draw.rect(screen, CLOUD_COLOR, (x + 8, y - 8, 24, 16))
        pygame.draw.rect(screen, CLOUD_COLOR, (x + 28, y - 6, 20, 14))


def draw_pipe_pair(screen, pipe):
    """Dibuja una tuberia superior e inferior con estilo 8 bits."""
    x = int(pipe["x"])
    top_h = pipe["top_h"]
    bottom_y = top_h + PIPE_GAP
    bottom_h = GROUND_Y - bottom_y

    def draw_pipe(rect, cap_bottom=True):
        pygame.draw.rect(screen, PIPE_COLOR, rect)
        shade = pygame.Rect(rect.x + rect.width - 14, rect.y, 14, rect.height)
        light = pygame.Rect(rect.x + 6, rect.y, 10, rect.height)
        pygame.draw.rect(screen, PIPE_DARK, shade)
        pygame.draw.rect(screen, PIPE_LIGHT, light)
        pygame.draw.rect(screen, SHADOW_COLOR, rect, 2)

        cap_h = 24
        if cap_bottom:
            cap = pygame.Rect(rect.x - 4, rect.bottom - cap_h, rect.width + 8, cap_h)
        else:
            cap = pygame.Rect(rect.x - 4, rect.top, rect.width + 8, cap_h)
        pygame.draw.rect(screen, PIPE_COLOR, cap)
        pygame.draw.rect(screen, PIPE_DARK, (cap.right - 14, cap.y, 14, cap.height))
        pygame.draw.rect(screen, PIPE_LIGHT, (cap.x + 6, cap.y, 10, cap.height))
        pygame.draw.rect(screen, SHADOW_COLOR, cap, 2)

    top_rect = pygame.Rect(x, 0, PIPE_W, top_h)
    bottom_rect = pygame.Rect(x, bottom_y, PIPE_W, bottom_h)
    if top_h > 0:
        draw_pipe(top_rect, cap_bottom=True)
    if bottom_h > 0:
        draw_pipe(bottom_rect, cap_bottom=False)


def draw_ground(screen, offset):
    """Dibuja el suelo con franjas en movimiento."""
    pygame.draw.rect(screen, GROUND_COLOR, (0, GROUND_Y, WIDTH, GROUND_H))
    pygame.draw.rect(screen, GROUND_DARK, (0, GROUND_Y, WIDTH, 8))
    for x in range(-32, WIDTH + 32, 32):
        stripe_x = x - int(offset)
        pygame.draw.rect(screen, GROUND_STRIPE, (stripe_x, GROUND_Y + 18, 16, 10))
        pygame.draw.rect(screen, GROUND_STRIPE, (stripe_x + 8, GROUND_Y + 40, 16, 10))
    pygame.draw.rect(screen, SHADOW_COLOR, (0, GROUND_Y, WIDTH, 2))


def draw_bird(screen, game):
    """Dibuja el pajaro como un bloque con ojo y pico."""
    rect = game.bird_rect()
    pygame.draw.rect(screen, BIRD_COLOR, rect)
    pygame.draw.rect(screen, BIRD_DARK, (rect.x, rect.bottom - 8, rect.width, 8))
    eye = pygame.Rect(rect.right - 10, rect.y + 6, 5, 5)
    pygame.draw.rect(screen, TEXT_COLOR, eye)
    pygame.draw.rect(screen, BIRD_EYE, (eye.x + 2, eye.y + 2, 2, 2))
    beak = pygame.Rect(rect.right, rect.y + 12, 8, 6)
    pygame.draw.rect(screen, BIRD_BEAK, beak)
    wing_y = rect.y + 14 + (2 if int(pygame.time.get_ticks() / 120) % 2 == 0 else -1)
    pygame.draw.rect(screen, BIRD_DARK, (rect.x + 4, wing_y, 10, 6))
    pygame.draw.rect(screen, SHADOW_COLOR, rect, 2)


def draw_text_center(screen, text, font, y, color=TEXT_COLOR):
    """Dibuja texto centrado con sombra simple."""
    shadow = font.render(text, True, SHADOW_COLOR)
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, y))
    screen.blit(shadow, (rect.x + 2, rect.y + 2))
    screen.blit(surf, rect)


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra overlay semitransparente."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    screen.blit(overlay, (0, 0))
    draw_text_center(screen, title, font, HEIGHT // 2 - 30)
    draw_text_center(screen, subtitle, small_font, HEIGHT // 2 + 20)


def draw_game(screen, game, font, small_font, score_font):
    """Dibuja la pantalla completa."""
    draw_background(screen)
    for pipe in game.pipes:
        draw_pipe_pair(screen, pipe)
    draw_ground(screen, game.ground_offset)
    draw_bird(screen, game)

    draw_text_center(screen, str(game.score), score_font, 70)
    best_text = small_font.render(f"MEJOR {game.best}", True, TEXT_COLOR)
    screen.blit(best_text, (10, 10))

    if not game.started and not game.game_over:
        draw_overlay(screen, "FLAPPY 8-BIT", "Espacio/clic para volar", font, small_font)
    elif game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.game_over:
        draw_overlay(screen, "GAME OVER", "R reiniciar  Esc salir", font, small_font)

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa entrada de teclado."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and game.started and not game.game_over:
        game.paused = not game.paused
    elif key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
        game.flap()
    return True


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Flappy 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 42, bold=True)
    small_font = pygame.font.SysFont("couriernew", 22, bold=True)
    score_font = pygame.font.SysFont("couriernew", 56, bold=True)

    game = FlappyGame()
    running = True

    while running:
        delta_ms = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.flap()

        game.tick(delta_ms)
        draw_game(screen, game, font, small_font, score_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
