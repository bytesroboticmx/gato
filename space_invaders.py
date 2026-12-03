#Descripcion: Space Invaders 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import random
import sys

import pygame

# Pantalla
WIDTH = 800
HEIGHT = 600
HUD_HEIGHT = 64
PLAY_TOP = HUD_HEIGHT
FPS = 60

# Jugador
PLAYER_W = 44
PLAYER_H = 24
PLAYER_Y = HEIGHT - 56
PLAYER_SPEED = 6
PLAYER_COOLDOWN_MS = 350
LIVES = 3

# Disparos
PLAYER_BULLET_W = 4
PLAYER_BULLET_H = 14
PLAYER_BULLET_SPEED = 9
ALIEN_BULLET_W = 4
ALIEN_BULLET_H = 12
ALIEN_BULLET_SPEED = 5
ALIEN_SHOT_MS = 700

# Invasores
ALIEN_COLS = 10
ALIEN_ROWS = 5
ALIEN_W = 36
ALIEN_H = 24
ALIEN_GAP_X = 16
ALIEN_GAP_Y = 14
ALIEN_START_X = 80
ALIEN_START_Y = PLAY_TOP + 48
ALIEN_STEP_X = 18
ALIEN_STEP_Y = 20
ALIEN_MOVE_MS = 650
ALIEN_MOVE_MIN_MS = 90

# Escudos
SHIELD_BLOCK = 8
SHIELD_W = 10  # bloques
SHIELD_H = 5
SHIELD_COUNT = 4
SHIELD_Y = HEIGHT - 140

# Colores 8 bits
BG_COLOR = (10, 12, 20)
PLAY_COLOR = (14, 16, 28)
BORDER_COLOR = (88, 96, 128)
TEXT_COLOR = (232, 232, 216)
MUTED_COLOR = (152, 160, 152)
PLAYER_COLOR = (88, 232, 136)
PLAYER_DARK = (40, 136, 72)
PLAYER_BULLET_COLOR = (248, 248, 120)
ALIEN_BULLET_COLOR = (255, 120, 120)
SHIELD_COLOR = (80, 216, 232)
SHIELD_DARK = (40, 128, 152)
OVERLAY_BG = (0, 0, 0, 175)

ALIEN_ROWS_DATA = [
    {"color": (232, 88, 88), "score": 30},
    {"color": (232, 152, 72), "score": 20},
    {"color": (232, 216, 88), "score": 20},
    {"color": (120, 200, 232), "score": 10},
    {"color": (176, 120, 232), "score": 10},
]


class SpaceInvadersGame:
    """Estado de una partida de Space Invaders."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.player_x = (WIDTH - PLAYER_W) / 2
        self.lives = LIVES
        self.score = 0
        self.paused = False
        self.game_over = False
        self.win = False
        self.player_bullet = None
        self.alien_bullets = []
        self.alien_dir = 1
        self.alien_move_elapsed = 0
        self.alien_shot_elapsed = 0
        self.player_shot_elapsed = PLAYER_COOLDOWN_MS
        self.aliens = self.create_aliens()
        self.shields = self.create_shields()

    def create_aliens(self):
        """Crea la formacion inicial de invasores."""
        aliens = []
        total_w = ALIEN_COLS * ALIEN_W + (ALIEN_COLS - 1) * ALIEN_GAP_X
        start_x = (WIDTH - total_w) // 2
        for row in range(ALIEN_ROWS):
            data = ALIEN_ROWS_DATA[row % len(ALIEN_ROWS_DATA)]
            for col in range(ALIEN_COLS):
                x = start_x + col * (ALIEN_W + ALIEN_GAP_X)
                y = ALIEN_START_Y + row * (ALIEN_H + ALIEN_GAP_Y)
                aliens.append(
                    {
                        "rect": pygame.Rect(x, y, ALIEN_W, ALIEN_H),
                        "alive": True,
                        "color": data["color"],
                        "score": data["score"],
                    }
                )
        return aliens

    def create_shields(self):
        """Crea escudos como bloques destructibles."""
        shields = []
        spacing = WIDTH // (SHIELD_COUNT + 1)
        for i in range(SHIELD_COUNT):
            cx = spacing * (i + 1)
            left = cx - (SHIELD_W * SHIELD_BLOCK) // 2
            for row in range(SHIELD_H):
                for col in range(SHIELD_W):
                    # Hueco inferior central para forma clasica simple.
                    if row >= SHIELD_H - 2 and SHIELD_W // 2 - 1 <= col <= SHIELD_W // 2:
                        continue
                    rect = pygame.Rect(
                        left + col * SHIELD_BLOCK,
                        SHIELD_Y + row * SHIELD_BLOCK,
                        SHIELD_BLOCK,
                        SHIELD_BLOCK,
                    )
                    shields.append({"rect": rect, "alive": True})
        return shields

    def alive_aliens(self):
        """Devuelve los invasores vivos."""
        return [alien for alien in self.aliens if alien["alive"]]

    def current_move_delay(self):
        """Calcula el retraso de movimiento segun invasores restantes."""
        alive = len(self.alive_aliens())
        total = ALIEN_COLS * ALIEN_ROWS
        if total == 0:
            return ALIEN_MOVE_MS
        ratio = alive / total
        return int(ALIEN_MOVE_MIN_MS + (ALIEN_MOVE_MS - ALIEN_MOVE_MIN_MS) * ratio)

    def move_player(self, delta):
        """Mueve la nave del jugador dentro de la pantalla."""
        self.player_x = max(8, min(WIDTH - PLAYER_W - 8, self.player_x + delta))

    def shoot(self):
        """Dispara una bala del jugador si no hay otra activa."""
        if self.player_bullet is not None or self.paused or self.game_over or self.win:
            return
        if self.player_shot_elapsed < PLAYER_COOLDOWN_MS:
            return
        x = self.player_x + PLAYER_W // 2 - PLAYER_BULLET_W // 2
        y = PLAYER_Y - PLAYER_BULLET_H
        self.player_bullet = pygame.Rect(x, y, PLAYER_BULLET_W, PLAYER_BULLET_H)
        self.player_shot_elapsed = 0

    def tick(self, delta_ms):
        """Actualiza la logica del juego."""
        if self.paused or self.game_over or self.win:
            return

        self.player_shot_elapsed += delta_ms
        self.alien_move_elapsed += delta_ms
        self.alien_shot_elapsed += delta_ms

        self.update_player_bullet()
        self.update_alien_bullets()
        self.update_aliens()
        self.update_alien_shots()

        if not self.alive_aliens():
            self.win = True

    def update_player_bullet(self):
        """Mueve la bala del jugador y resuelve colisiones."""
        if self.player_bullet is None:
            return
        self.player_bullet.y -= PLAYER_BULLET_SPEED
        if self.player_bullet.bottom < PLAY_TOP:
            self.player_bullet = None
            return

        for alien in self.aliens:
            if alien["alive"] and self.player_bullet.colliderect(alien["rect"]):
                alien["alive"] = False
                self.score += alien["score"]
                self.player_bullet = None
                return

        if self.hit_shields(self.player_bullet):
            self.player_bullet = None

    def update_alien_bullets(self):
        """Mueve balas enemigas y comprueba impacto con jugador o escudos."""
        player_rect = pygame.Rect(int(self.player_x), PLAYER_Y, PLAYER_W, PLAYER_H)
        remaining = []
        for bullet in self.alien_bullets:
            bullet.y += ALIEN_BULLET_SPEED
            if bullet.top > HEIGHT:
                continue
            if self.hit_shields(bullet):
                continue
            if bullet.colliderect(player_rect):
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                continue
            remaining.append(bullet)
        self.alien_bullets = remaining

    def hit_shields(self, bullet):
        """Destruye un bloque de escudo si la bala lo golpea."""
        for block in self.shields:
            if block["alive"] and bullet.colliderect(block["rect"]):
                block["alive"] = False
                return True
        return False

    def update_aliens(self):
        """Mueve la formacion de invasores con el ritmo actual."""
        if self.alien_move_elapsed < self.current_move_delay():
            return
        self.alien_move_elapsed = 0

        alive = self.alive_aliens()
        if not alive:
            return

        left = min(a["rect"].left for a in alive)
        right = max(a["rect"].right for a in alive)
        move_down = False
        if self.alien_dir > 0 and right + ALIEN_STEP_X >= WIDTH - 8:
            move_down = True
        elif self.alien_dir < 0 and left - ALIEN_STEP_X <= 8:
            move_down = True

        if move_down:
            self.alien_dir *= -1
            for alien in alive:
                alien["rect"].y += ALIEN_STEP_Y
                if alien["rect"].bottom >= PLAYER_Y:
                    self.game_over = True
        else:
            for alien in alive:
                alien["rect"].x += ALIEN_STEP_X * self.alien_dir

    def update_alien_shots(self):
        """Hace que un invasor aleatorio dispare periodicamente."""
        if self.alien_shot_elapsed < ALIEN_SHOT_MS:
            return
        self.alien_shot_elapsed = 0

        alive = self.alive_aliens()
        if not alive:
            return

        # Dispara desde los invasores mas bajos de columnas aleatorias.
        columns = {}
        for alien in alive:
            col = alien["rect"].centerx // 20
            current = columns.get(col)
            if current is None or alien["rect"].bottom > current["rect"].bottom:
                columns[col] = alien
        shooter = random.choice(list(columns.values()))
        bullet = pygame.Rect(
            shooter["rect"].centerx - ALIEN_BULLET_W // 2,
            shooter["rect"].bottom,
            ALIEN_BULLET_W,
            ALIEN_BULLET_H,
        )
        self.alien_bullets.append(bullet)


def draw_pixel_block(screen, rect, color, dark=None):
    """Dibuja un bloque con estilo 8 bits."""
    pygame.draw.rect(screen, color, rect)
    if dark is not None:
        inner = rect.inflate(-6, -6)
        if inner.width > 0 and inner.height > 0:
            pygame.draw.rect(screen, dark, inner)
    pygame.draw.rect(screen, BG_COLOR, rect, 1)


def draw_player(screen, x):
    """Dibuja la nave del jugador con rectangulos."""
    base = pygame.Rect(int(x), PLAYER_Y, PLAYER_W, PLAYER_H)
    pygame.draw.rect(screen, PLAYER_COLOR, base)
    cockpit = pygame.Rect(base.centerx - 6, base.top - 8, 12, 10)
    cannon = pygame.Rect(base.centerx - 3, base.top - 14, 6, 8)
    pygame.draw.rect(screen, PLAYER_COLOR, cockpit)
    pygame.draw.rect(screen, PLAYER_DARK, cannon)
    pygame.draw.rect(screen, BG_COLOR, base, 1)


def draw_alien(screen, alien):
    """Dibuja un invasor como bloque pixelado."""
    rect = alien["rect"]
    color = alien["color"]
    dark = tuple(max(0, c - 65) for c in color)
    pygame.draw.rect(screen, color, rect)
    eye_w = 6
    eye_h = 6
    eye_y = rect.y + 7
    pygame.draw.rect(screen, BG_COLOR, (rect.x + 8, eye_y, eye_w, eye_h))
    pygame.draw.rect(screen, BG_COLOR, (rect.right - 14, eye_y, eye_w, eye_h))
    feet_y = rect.bottom - 6
    for fx in range(rect.x + 4, rect.right - 4, 8):
        pygame.draw.rect(screen, dark, (fx, feet_y, 4, 4))
    pygame.draw.rect(screen, BG_COLOR, rect, 1)


def draw_hud(screen, game, font, small_font):
    """Dibuja puntuacion, vidas y controles."""
    pygame.draw.rect(screen, (20, 22, 34), (0, 0, WIDTH, HUD_HEIGHT))
    pygame.draw.line(screen, BORDER_COLOR, (0, HUD_HEIGHT - 2), (WIDTH, HUD_HEIGHT - 2), 2)

    title = small_font.render("SPACE INVADERS 8-BIT", True, MUTED_COLOR)
    score = font.render(f"PUNTOS {game.score}", True, TEXT_COLOR)
    lives = font.render(f"VIDAS {game.lives}", True, PLAYER_COLOR)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 16)))
    screen.blit(score, (16, 30))
    screen.blit(lives, (WIDTH - lives.get_width() - 16, 30))

    controls = small_font.render("Flechas/A-D: mover  Espacio: disparar  P: pausa  R: reiniciar", True, MUTED_COLOR)
    screen.blit(controls, controls.get_rect(center=(WIDTH // 2, HUD_HEIGHT - 10)))


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra mensaje centrado sobre el area de juego."""
    overlay = pygame.Surface((WIDTH, HEIGHT - PLAY_TOP), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    screen.blit(overlay, (0, PLAY_TOP))
    cx = WIDTH // 2
    cy = PLAY_TOP + (HEIGHT - PLAY_TOP) // 2
    t = font.render(title, True, TEXT_COLOR)
    s = small_font.render(subtitle, True, MUTED_COLOR)
    screen.blit(t, t.get_rect(center=(cx, cy - 18)))
    screen.blit(s, s.get_rect(center=(cx, cy + 24)))


def draw_game(screen, game, font, small_font):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, PLAY_COLOR, (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP))
    draw_hud(screen, game, font, small_font)

    for block in game.shields:
        if block["alive"]:
            draw_pixel_block(screen, block["rect"], SHIELD_COLOR, SHIELD_DARK)

    for alien in game.aliens:
        if alien["alive"]:
            draw_alien(screen, alien)

    draw_player(screen, game.player_x)

    if game.player_bullet is not None:
        pygame.draw.rect(screen, PLAYER_BULLET_COLOR, game.player_bullet)
    for bullet in game.alien_bullets:
        pygame.draw.rect(screen, ALIEN_BULLET_COLOR, bullet)

    pygame.draw.rect(screen, BORDER_COLOR, (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP), 2)

    if game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.game_over:
        draw_overlay(screen, "GAME OVER", "Pulsa R para reiniciar", font, small_font)
    elif game.win:
        draw_overlay(screen, "VICTORIA", "Pulsa R para jugar otra vez", font, small_font)

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa controles de teclado."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and not game.game_over and not game.win:
        game.paused = not game.paused
    elif key == pygame.K_SPACE:
        game.shoot()
    return True


def handle_input(game):
    """Lee teclas mantenidas para movimiento continuo."""
    if game.paused or game.game_over or game.win:
        return
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        game.move_player(-PLAYER_SPEED)
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        game.move_player(PLAYER_SPEED)


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Invaders 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 28, bold=True)
    small_font = pygame.font.SysFont("couriernew", 18, bold=True)

    game = SpaceInvadersGame()
    running = True

    while running:
        delta_ms = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)

        handle_input(game)
        game.tick(delta_ms)
        draw_game(screen, game, font, small_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
