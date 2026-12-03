#Descripcion: Pong 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import random
import sys

import pygame

# Constantes de pantalla
WIDTH = 800
HEIGHT = 480
HUD_HEIGHT = 64
PLAY_TOP = HUD_HEIGHT
PLAY_HEIGHT = HEIGHT - HUD_HEIGHT
FPS = 60

# Objetos de juego
PADDLE_W = 16
PADDLE_H = 96
BALL_SIZE = 14
PLAYER_X = 28
CPU_X = WIDTH - 28 - PADDLE_W
PADDLE_SPEED = 7
CPU_SPEED = 5
BALL_SPEED = 6.0
BALL_SPEED_INC = 0.35
MAX_BALL_SPEED = 12.0
WIN_SCORE = 7

# Colores estilo 8 bits
BG_COLOR = (12, 16, 20)
PLAY_COLOR = (16, 20, 28)
GRID_COLOR = (36, 44, 56)
BORDER_COLOR = (96, 112, 136)
TEXT_COLOR = (232, 240, 232)
MUTED_COLOR = (152, 168, 152)
PLAYER_COLOR = (88, 232, 136)
PLAYER_DARK = (40, 136, 72)
CPU_COLOR = (232, 96, 96)
CPU_DARK = (144, 48, 48)
BALL_COLOR = (248, 232, 88)
BALL_DARK = (184, 160, 40)
OVERLAY_BG = (0, 0, 0, 170)


class PongGame:
    """Estado de una partida de Pong: paletas, pelota, marcador y estado."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.player_y = PLAY_TOP + (PLAY_HEIGHT - PADDLE_H) / 2
        self.cpu_y = PLAY_TOP + (PLAY_HEIGHT - PADDLE_H) / 2
        self.player_score = 0
        self.cpu_score = 0
        self.paused = False
        self.winner = None
        self.reset_ball(random.choice((-1, 1)))

    def reset_ball(self, direction):
        """Coloca la pelota en el centro y la lanza hacia un lado."""
        self.ball_x = (WIDTH - BALL_SIZE) / 2
        self.ball_y = PLAY_TOP + (PLAY_HEIGHT - BALL_SIZE) / 2
        angle = random.uniform(-0.75, 0.75)
        self.ball_vx = direction * BALL_SPEED
        self.ball_vy = BALL_SPEED * angle

    def move_player(self, delta):
        """Mueve la paleta del jugador dentro del area de juego."""
        self.player_y = max(PLAY_TOP, min(PLAY_TOP + PLAY_HEIGHT - PADDLE_H, self.player_y + delta))

    def update_cpu(self):
        """Mueve la paleta de la CPU siguiendo la pelota con limite de velocidad."""
        paddle_center = self.cpu_y + PADDLE_H / 2
        ball_center = self.ball_y + BALL_SIZE / 2
        dead_zone = 10

        if ball_center < paddle_center - dead_zone:
            self.cpu_y -= CPU_SPEED
        elif ball_center > paddle_center + dead_zone:
            self.cpu_y += CPU_SPEED

        self.cpu_y = max(PLAY_TOP, min(PLAY_TOP + PLAY_HEIGHT - PADDLE_H, self.cpu_y))

    def tick(self):
        """Actualiza la pelota, colisiones y marcador."""
        if self.paused or self.winner is not None:
            return

        self.update_cpu()
        self.ball_x += self.ball_vx
        self.ball_y += self.ball_vy

        if self.ball_y <= PLAY_TOP:
            self.ball_y = PLAY_TOP
            self.ball_vy *= -1
        elif self.ball_y + BALL_SIZE >= HEIGHT:
            self.ball_y = HEIGHT - BALL_SIZE
            self.ball_vy *= -1

        ball_rect = pygame.Rect(int(self.ball_x), int(self.ball_y), BALL_SIZE, BALL_SIZE)
        player_rect = pygame.Rect(PLAYER_X, int(self.player_y), PADDLE_W, PADDLE_H)
        cpu_rect = pygame.Rect(CPU_X, int(self.cpu_y), PADDLE_W, PADDLE_H)

        if ball_rect.colliderect(player_rect) and self.ball_vx < 0:
            self.bounce_from_paddle(player_rect, 1)
        elif ball_rect.colliderect(cpu_rect) and self.ball_vx > 0:
            self.bounce_from_paddle(cpu_rect, -1)

        if self.ball_x + BALL_SIZE < 0:
            self.cpu_score += 1
            self.check_winner() or self.reset_ball(1)
        elif self.ball_x > WIDTH:
            self.player_score += 1
            self.check_winner() or self.reset_ball(-1)

    def bounce_from_paddle(self, paddle_rect, direction):
        """Rebota la pelota en una paleta ajustando el angulo segun el impacto."""
        if direction > 0:
            self.ball_x = paddle_rect.right
        else:
            self.ball_x = paddle_rect.left - BALL_SIZE

        paddle_center = paddle_rect.centery
        ball_center = self.ball_y + BALL_SIZE / 2
        offset = (ball_center - paddle_center) / (PADDLE_H / 2)
        offset = max(-1.0, min(1.0, offset))

        speed = min(MAX_BALL_SPEED, abs(self.ball_vx) + BALL_SPEED_INC)
        self.ball_vx = direction * speed
        self.ball_vy = offset * speed * 0.9

    def check_winner(self):
        """Comprueba si algun jugador alcanzo el puntaje ganador."""
        if self.player_score >= WIN_SCORE:
            self.winner = "JUGADOR"
            return True
        if self.cpu_score >= WIN_SCORE:
            self.winner = "CPU"
            return True
        return False


def draw_block(screen, rect, color, dark_color):
    """Dibuja un bloque rectangular con sombra para estilo 8 bits."""
    pygame.draw.rect(screen, color, rect)
    inner = rect.inflate(-6, -6)
    if inner.width > 0 and inner.height > 0:
        pygame.draw.rect(screen, dark_color, inner)
    pygame.draw.rect(screen, BG_COLOR, rect, 1)


def draw_center_line(screen):
    """Dibuja la linea central discontinua del campo."""
    segment_h = 18
    gap = 14
    x = WIDTH // 2 - 3
    y = PLAY_TOP + 10
    while y < HEIGHT - 10:
        pygame.draw.rect(screen, GRID_COLOR, (x, y, 6, segment_h))
        y += segment_h + gap


def draw_hud(screen, game, font, small_font):
    """Dibuja el marcador y los controles."""
    pygame.draw.rect(screen, (20, 24, 32), (0, 0, WIDTH, HUD_HEIGHT))
    pygame.draw.line(screen, BORDER_COLOR, (0, HUD_HEIGHT - 2), (WIDTH, HUD_HEIGHT - 2), 2)

    title = small_font.render("PONG 8-BIT", True, MUTED_COLOR)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 16)))

    score_text = font.render(f"{game.player_score}   {game.cpu_score}", True, TEXT_COLOR)
    screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, 42)))

    controls = small_font.render("W/S o Flechas: mover  P: pausa  R: reiniciar  Esc: salir", True, MUTED_COLOR)
    screen.blit(controls, controls.get_rect(center=(WIDTH // 2, HUD_HEIGHT - 12)))


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra un mensaje centrado sobre el campo."""
    overlay = pygame.Surface((WIDTH, PLAY_HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    screen.blit(overlay, (0, PLAY_TOP))

    title_text = font.render(title, True, TEXT_COLOR)
    subtitle_text = small_font.render(subtitle, True, MUTED_COLOR)
    center_x = WIDTH // 2
    center_y = PLAY_TOP + PLAY_HEIGHT // 2
    screen.blit(title_text, title_text.get_rect(center=(center_x, center_y - 18)))
    screen.blit(subtitle_text, subtitle_text.get_rect(center=(center_x, center_y + 24)))


def draw_game(screen, game, font, small_font):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, PLAY_COLOR, (0, PLAY_TOP, WIDTH, PLAY_HEIGHT))
    draw_hud(screen, game, font, small_font)
    draw_center_line(screen)

    player_rect = pygame.Rect(PLAYER_X, int(game.player_y), PADDLE_W, PADDLE_H)
    cpu_rect = pygame.Rect(CPU_X, int(game.cpu_y), PADDLE_W, PADDLE_H)
    ball_rect = pygame.Rect(int(game.ball_x), int(game.ball_y), BALL_SIZE, BALL_SIZE)

    draw_block(screen, player_rect, PLAYER_COLOR, PLAYER_DARK)
    draw_block(screen, cpu_rect, CPU_COLOR, CPU_DARK)
    draw_block(screen, ball_rect, BALL_COLOR, BALL_DARK)

    pygame.draw.rect(screen, BORDER_COLOR, (0, PLAY_TOP, WIDTH, PLAY_HEIGHT), 2)

    if game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.winner is not None:
        draw_overlay(
            screen,
            f"GANA {game.winner}",
            "Pulsa R para volver a jugar",
            font,
            small_font,
        )

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa teclas de control general."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and game.winner is None:
        game.paused = not game.paused
    return True


def handle_player_input(game):
    """Lee teclas mantenidas para mover la paleta del jugador."""
    if game.paused or game.winner is not None:
        return
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        game.move_player(-PADDLE_SPEED)
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        game.move_player(PADDLE_SPEED)


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 36, bold=True)
    small_font = pygame.font.SysFont("couriernew", 18, bold=True)

    game = PongGame()
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)

        handle_player_input(game)
        game.tick()
        draw_game(screen, game, font, small_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
