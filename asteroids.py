#Descripcion: Asteroids 2D con estetica retro de 8 bits
#Autor: Proyecto gato
#Version: 1.0
#Fecha: 27/11/2026
#Licencia: MIT

import math
import random
import sys

import pygame

# Pantalla
WIDTH = 800
HEIGHT = 600
HUD_HEIGHT = 56
FPS = 60

# Colores 8 bits
BG_COLOR = (10, 12, 20)
BORDER_COLOR = (88, 96, 128)
TEXT_COLOR = (232, 232, 216)
MUTED_COLOR = (152, 160, 152)
SHIP_COLOR = (88, 232, 136)
SHIP_DARK = (40, 136, 72)
BULLET_COLOR = (248, 248, 120)
ASTEROID_COLOR = (200, 200, 184)
ASTEROID_DARK = (120, 120, 112)
OVERLAY_BG = (0, 0, 0, 175)

# Nave
SHIP_RADIUS = 14
SHIP_TURN_SPEED = 0.075
SHIP_THRUST = 0.16
SHIP_FRICTION = 0.992
SHIP_MAX_SPEED = 8.0
SHIP_INVULN_MS = 2000
SHIP_BLINK_MS = 120

# Disparos
BULLET_SPEED = 9.0
BULLET_LIFE_MS = 850
BULLET_RADIUS = 2
SHOT_COOLDOWN_MS = 220
MAX_BULLETS = 6

# Asteroides
ASTEROID_SIZES = {
    3: {"radius": 44, "score": 20, "speed": 1.2},
    2: {"radius": 26, "score": 50, "speed": 1.8},
    1: {"radius": 14, "score": 100, "speed": 2.4},
}
START_WAVE = 4
WAVE_BONUS = 1
LIVES = 3


def wrap_position(x, y, margin=0):
    """Envuelve una posicion al salir de la pantalla."""
    if x < -margin:
        x = WIDTH + margin
    elif x > WIDTH + margin:
        x = -margin
    if y < HUD_HEIGHT - margin:
        y = HEIGHT + margin
    elif y > HEIGHT + margin:
        y = HUD_HEIGHT - margin
    return x, y


def distance_sq(ax, ay, bx, by):
    """Distancia al cuadrado entre dos puntos."""
    dx = ax - bx
    dy = ay - by
    return dx * dx + dy * dy


class AsteroidsGame:
    """Estado de una partida de Asteroids."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Inicia una partida nueva."""
        self.score = 0
        self.lives = LIVES
        self.wave = 1
        self.paused = False
        self.game_over = False
        self.win = False
        self.bullets = []
        self.asteroids = []
        self.shot_elapsed = SHOT_COOLDOWN_MS
        self.spawn_ship()
        self.spawn_wave()

    def spawn_ship(self):
        """Coloca la nave en el centro, detenida e invulnerable."""
        self.ship_x = WIDTH / 2
        self.ship_y = HUD_HEIGHT + (HEIGHT - HUD_HEIGHT) / 2
        self.ship_vx = 0.0
        self.ship_vy = 0.0
        self.ship_angle = -math.pi / 2  # apuntando arriba
        self.invulnerable_ms = SHIP_INVULN_MS

    def spawn_wave(self):
        """Genera una oleada de asteroides grandes alejados de la nave."""
        self.asteroids = []
        count = START_WAVE + (self.wave - 1) * WAVE_BONUS
        for _ in range(count):
            self.asteroids.append(self.create_asteroid(size=3, avoid_ship=True))

    def create_asteroid(self, size, x=None, y=None, avoid_ship=False):
        """Crea un asteroide con forma irregular y velocidad aleatoria."""
        info = ASTEROID_SIZES[size]
        radius = info["radius"]

        if x is None or y is None:
            for _ in range(100):
                x = random.uniform(radius, WIDTH - radius)
                y = random.uniform(HUD_HEIGHT + radius, HEIGHT - radius)
                if not avoid_ship or distance_sq(x, y, self.ship_x, self.ship_y) > (140 * 140):
                    break

        angle = random.uniform(0, math.tau)
        speed = info["speed"] * random.uniform(0.7, 1.3) * (1 + (self.wave - 1) * 0.05)
        points = []
        point_count = random.randint(8, 12)
        for i in range(point_count):
            theta = math.tau * i / point_count
            offset = radius * random.uniform(0.65, 1.0)
            points.append((math.cos(theta) * offset, math.sin(theta) * offset))

        return {
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "size": size,
            "radius": radius,
            "score": info["score"],
            "points": points,
        }

    def shoot(self):
        """Dispara una bala desde la punta de la nave."""
        if self.paused or self.game_over or self.win:
            return
        if self.shot_elapsed < SHOT_COOLDOWN_MS or len(self.bullets) >= MAX_BULLETS:
            return
        tip_x = self.ship_x + math.cos(self.ship_angle) * SHIP_RADIUS
        tip_y = self.ship_y + math.sin(self.ship_angle) * SHIP_RADIUS
        self.bullets.append(
            {
                "x": tip_x,
                "y": tip_y,
                "vx": math.cos(self.ship_angle) * BULLET_SPEED + self.ship_vx * 0.2,
                "vy": math.sin(self.ship_angle) * BULLET_SPEED + self.ship_vy * 0.2,
                "life": BULLET_LIFE_MS,
            }
        )
        self.shot_elapsed = 0

    def tick(self, delta_ms, keys):
        """Actualiza el estado del juego."""
        if self.paused or self.game_over or self.win:
            return

        self.shot_elapsed += delta_ms
        if self.invulnerable_ms > 0:
            self.invulnerable_ms = max(0, self.invulnerable_ms - delta_ms)

        self.update_ship(keys)
        self.update_bullets(delta_ms)
        self.update_asteroids()
        self.handle_collisions()

        if not self.asteroids:
            self.wave += 1
            self.spawn_wave()
            self.invulnerable_ms = max(self.invulnerable_ms, 800)

    def update_ship(self, keys):
        """Aplica rotacion, empuje e inercia a la nave."""
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.ship_angle -= SHIP_TURN_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.ship_angle += SHIP_TURN_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.ship_vx += math.cos(self.ship_angle) * SHIP_THRUST
            self.ship_vy += math.sin(self.ship_angle) * SHIP_THRUST

        speed = math.hypot(self.ship_vx, self.ship_vy)
        if speed > SHIP_MAX_SPEED:
            scale = SHIP_MAX_SPEED / speed
            self.ship_vx *= scale
            self.ship_vy *= scale

        self.ship_vx *= SHIP_FRICTION
        self.ship_vy *= SHIP_FRICTION
        self.ship_x += self.ship_vx
        self.ship_y += self.ship_vy
        self.ship_x, self.ship_y = wrap_position(self.ship_x, self.ship_y, margin=SHIP_RADIUS)

    def update_bullets(self, delta_ms):
        """Mueve balas y elimina las que expiran."""
        remaining = []
        for bullet in self.bullets:
            bullet["life"] -= delta_ms
            if bullet["life"] <= 0:
                continue
            bullet["x"] += bullet["vx"]
            bullet["y"] += bullet["vy"]
            bullet["x"], bullet["y"] = wrap_position(bullet["x"], bullet["y"], margin=4)
            remaining.append(bullet)
        self.bullets = remaining

    def update_asteroids(self):
        """Mueve asteroides con envoltura de pantalla."""
        for asteroid in self.asteroids:
            asteroid["x"] += asteroid["vx"]
            asteroid["y"] += asteroid["vy"]
            asteroid["x"], asteroid["y"] = wrap_position(
                asteroid["x"], asteroid["y"], margin=asteroid["radius"]
            )

    def handle_collisions(self):
        """Resuelve colisiones bala-asteroide y nave-asteroide."""
        # Balas vs asteroides
        new_asteroids = []
        for asteroid in self.asteroids:
            hit = False
            for bullet in self.bullets:
                r = asteroid["radius"] + BULLET_RADIUS
                if distance_sq(asteroid["x"], asteroid["y"], bullet["x"], bullet["y"]) <= r * r:
                    bullet["life"] = 0
                    hit = True
                    break
            if hit:
                self.score += asteroid["score"]
                if asteroid["size"] > 1:
                    for _ in range(2):
                        new_asteroids.append(
                            self.create_asteroid(
                                asteroid["size"] - 1,
                                x=asteroid["x"],
                                y=asteroid["y"],
                            )
                        )
            else:
                new_asteroids.append(asteroid)

        self.asteroids = new_asteroids
        self.bullets = [b for b in self.bullets if b["life"] > 0]

        # Nave vs asteroides
        if self.invulnerable_ms > 0:
            return
        for asteroid in self.asteroids:
            r = asteroid["radius"] + SHIP_RADIUS * 0.8
            if distance_sq(asteroid["x"], asteroid["y"], self.ship_x, self.ship_y) <= r * r:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                else:
                    self.spawn_ship()
                    self.bullets.clear()
                return


def draw_ship(screen, game):
    """Dibuja la nave como un triangulo retro."""
    if game.invulnerable_ms > 0:
        if (game.invulnerable_ms // SHIP_BLINK_MS) % 2 == 0:
            return

    angle = game.ship_angle
    x, y = game.ship_x, game.ship_y
    tip = (x + math.cos(angle) * SHIP_RADIUS, y + math.sin(angle) * SHIP_RADIUS)
    left = (
        x + math.cos(angle + 2.5) * SHIP_RADIUS,
        y + math.sin(angle + 2.5) * SHIP_RADIUS,
    )
    right = (
        x + math.cos(angle - 2.5) * SHIP_RADIUS,
        y + math.sin(angle - 2.5) * SHIP_RADIUS,
    )
    back = (x - math.cos(angle) * SHIP_RADIUS * 0.5, y - math.sin(angle) * SHIP_RADIUS * 0.5)
    pygame.draw.polygon(screen, SHIP_COLOR, [tip, left, back, right])
    pygame.draw.polygon(screen, SHIP_DARK, [tip, left, back, right], 2)


def draw_asteroid(screen, asteroid):
    """Dibuja un asteroide con contorno pixelado."""
    points = [
        (asteroid["x"] + px, asteroid["y"] + py) for px, py in asteroid["points"]
    ]
    pygame.draw.polygon(screen, ASTEROID_DARK, points)
    pygame.draw.polygon(screen, ASTEROID_COLOR, points, 2)


def draw_hud(screen, game, font, small_font):
    """Dibuja puntuacion, vidas y oleada."""
    pygame.draw.rect(screen, (20, 22, 34), (0, 0, WIDTH, HUD_HEIGHT))
    pygame.draw.line(screen, BORDER_COLOR, (0, HUD_HEIGHT - 2), (WIDTH, HUD_HEIGHT - 2), 2)

    score = font.render(f"PUNTOS {game.score}", True, TEXT_COLOR)
    lives = font.render(f"VIDAS {game.lives}", True, SHIP_COLOR)
    wave = small_font.render(f"OLEADA {game.wave}", True, MUTED_COLOR)
    controls = small_font.render(
        "Flechas/WASD: mover  Espacio: disparar  P: pausa  R: reiniciar",
        True,
        MUTED_COLOR,
    )
    screen.blit(score, (16, 14))
    screen.blit(wave, wave.get_rect(center=(WIDTH // 2, 16)))
    screen.blit(controls, controls.get_rect(center=(WIDTH // 2, 38)))
    screen.blit(lives, (WIDTH - lives.get_width() - 16, 14))


def draw_overlay(screen, title, subtitle, font, small_font):
    """Muestra un mensaje centrado."""
    overlay = pygame.Surface((WIDTH, HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    screen.blit(overlay, (0, HUD_HEIGHT))
    cx = WIDTH // 2
    cy = HUD_HEIGHT + (HEIGHT - HUD_HEIGHT) // 2
    t = font.render(title, True, TEXT_COLOR)
    s = small_font.render(subtitle, True, MUTED_COLOR)
    screen.blit(t, t.get_rect(center=(cx, cy - 18)))
    screen.blit(s, s.get_rect(center=(cx, cy + 24)))


def draw_game(screen, game, font, small_font):
    """Dibuja la pantalla completa."""
    screen.fill(BG_COLOR)
    draw_hud(screen, game, font, small_font)

    for asteroid in game.asteroids:
        draw_asteroid(screen, asteroid)
    for bullet in game.bullets:
        pygame.draw.circle(screen, BULLET_COLOR, (int(bullet["x"]), int(bullet["y"])), BULLET_RADIUS)
    draw_ship(screen, game)

    pygame.draw.rect(screen, BORDER_COLOR, (0, HUD_HEIGHT, WIDTH, HEIGHT - HUD_HEIGHT), 2)

    if game.paused:
        draw_overlay(screen, "PAUSA", "Pulsa P para continuar", font, small_font)
    elif game.game_over:
        draw_overlay(screen, "GAME OVER", "Pulsa R para reiniciar", font, small_font)

    pygame.display.flip()


def handle_keydown(game, key):
    """Procesa teclas de control."""
    if key == pygame.K_ESCAPE:
        return False
    if key == pygame.K_r:
        game.reset()
    elif key == pygame.K_p and not game.game_over:
        game.paused = not game.paused
    elif key == pygame.K_SPACE:
        game.shoot()
    return True


def main():
    """Bucle principal del juego."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Asteroids 8-Bit")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew", 28, bold=True)
    small_font = pygame.font.SysFont("couriernew", 18, bold=True)

    game = AsteroidsGame()
    running = True

    while running:
        delta_ms = clock.tick(FPS)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                running = handle_keydown(game, event.key)

        game.tick(delta_ms, keys)
        draw_game(screen, game, font, small_font)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
