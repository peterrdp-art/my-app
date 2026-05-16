import pygame

from . import settings as S
from .enemy import Goomba
from .level import COIN_POSITIONS, build_level, draw_level
from .player import Player


class Coin(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int):
        super().__init__()
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.anim = 0

    def update(self) -> None:
        self.anim += 1
        self.image.fill((0, 0, 0, 0))
        r = 6 + int(2 * abs((self.anim % 30) - 15) / 15)
        pygame.draw.circle(self.image, S.COIN, (8, 8), r)
        pygame.draw.circle(self.image, (220, 160, 20), (8, 8), r, 2)


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(S.TITLE)
        self.screen = pygame.display.set_mode((S.SCREEN_W, S.SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 22, bold=True)
        self.big_font = pygame.font.SysFont("consolas", 36, bold=True)
        self.reset()

    def reset(self) -> None:
        self.solids, self.bricks, self.flag_rect, self.world_w = build_level()
        self.player = Player(80, 200)
        self.enemies = pygame.sprite.Group(
            Goomba(520, 0, 480, 640),
            Goomba(900, 0, 860, 1020),
            Goomba(1400, 0, 1360, 1520),
        )
        for g in self.enemies:
            g.rect.bottom = self._ground_y_at(g.rect.centerx)
        self.coins = pygame.sprite.Group(Coin(x, y) for x, y in COIN_POSITIONS)
        self.camera_x = 0
        self.score = 0
        self.lives = 3
        self.state = "playing"  # playing | win | dead | gameover
        self.death_timer = 0
        self.win_timer = 0

    def _ground_y_at(self, x: int) -> int:
        for tile in self.solids:
            if tile.left <= x <= tile.right and tile.width == S.TILE:
                return tile.top
        return S.SCREEN_H - S.TILE * 2

    def _update_camera(self) -> None:
        target = self.player.rect.centerx - S.SCREEN_W // 3
        target = max(0, min(target, self.world_w - S.SCREEN_W))
        self.camera_x += (target - self.camera_x) * 0.12

    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_r and self.state in ("dead", "gameover", "win"):
                    self.reset()
        return True

    def _check_enemies(self) -> None:
        if not self.player.alive or self.player.invincible:
            return
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            if not self.player.rect.colliderect(enemy.rect):
                continue
            # Stomp: falling and above enemy
            if self.player.vel_y > 0 and self.player.rect.bottom <= enemy.rect.centery + 8:
                enemy.stomp()
                self.player.vel_y = S.JUMP_VEL * 0.55
                self.score += 100
            else:
                self._hurt_player()

    def _hurt_player(self) -> None:
        if self.player.invincible:
            return
        self.lives -= 1
        if self.lives <= 0:
            self.state = "gameover"
            self.player.alive = False
        else:
            self.state = "dead"
            self.death_timer = 90
            self.player.alive = False
            self.player.vel_x = 0
            self.player.vel_y = -8

    def _check_flag(self) -> None:
        touched = self.player.rect.colliderect(self.flag_rect)
        passed = self.player.rect.right >= self.flag_rect.left and self.player.on_ground
        if touched or passed:
            self.state = "win"
            self.win_timer = 180

    def update(self) -> None:
        keys = pygame.key.get_pressed()
        if self.state == "playing":
            self.player.update(keys, self.solids)
            self.enemies.update(self.solids)
            self.coins.update()
            hit = pygame.sprite.spritecollide(self.player, self.coins, dokill=True)
            self.score += len(hit) * 50
            self._check_enemies()
            self._check_flag()
            if self.player.rect.top > S.SCREEN_H + 40:
                self._hurt_player()
        elif self.state == "dead":
            self.death_timer -= 1
            self.player.rect.y += int(self.player.vel_y)
            self.player.vel_y += S.GRAVITY
            if self.death_timer <= 0:
                self.state = "playing"
                self.player = Player(80, 200)
                self.player.invincible = 120
                self.camera_x = 0
        elif self.state == "win":
            self.win_timer -= 1
            self.player.vel_x = 2
            self.player.rect.x += 2
        self._update_camera()

    def draw_clouds(self) -> None:
        for cx, cy, w in [(120, 60, 60), (400, 90, 80), (700, 50, 70), (1100, 70, 90)]:
            x = cx - int(self.camera_x * 0.3) % (self.world_w + 200)
            pygame.draw.ellipse(self.screen, S.CLOUD, (x, cy, w, 28))
            pygame.draw.ellipse(self.screen, S.CLOUD, (x + w * 0.3, cy - 10, w * 0.7, 32))

    def draw_hud(self) -> None:
        hud = self.font.render(f"SCORE {self.score:06d}   LIVES x{self.lives}", True, S.HUD)
        self.screen.blit(hud, (16, 12))
        hint = self.font.render("Arrows/WASD move  Space jump  R restart  Esc quit", True, (240, 240, 255))
        self.screen.blit(hint, (16, S.SCREEN_H - 32))

    def draw_overlay(self) -> None:
        if self.state == "win":
            t = self.big_font.render("YOU WIN!", True, (255, 240, 80))
            self.screen.blit(t, t.get_rect(center=(S.SCREEN_W // 2, S.SCREEN_H // 2)))
        elif self.state == "gameover":
            t = self.big_font.render("GAME OVER", True, (255, 80, 80))
            self.screen.blit(t, t.get_rect(center=(S.SCREEN_W // 2, S.SCREEN_H // 2)))
            s = self.font.render("Press R to retry", True, S.HUD)
            self.screen.blit(s, s.get_rect(center=(S.SCREEN_W // 2, S.SCREEN_H // 2 + 40)))

    def draw(self) -> None:
        self.screen.fill(S.SKY)
        self.draw_clouds()
        draw_level(self.screen, int(self.camera_x))
        cam = int(self.camera_x)

        for sprite in self.coins:
            self.screen.blit(sprite.image, (sprite.rect.x - cam, sprite.rect.y))
        for enemy in self.enemies:
            self.screen.blit(enemy.image, (enemy.rect.x - cam, enemy.rect.y))
        self.screen.blit(self.player.image, (self.player.rect.x - cam, self.player.rect.y))
        self.draw_hud()
        self.draw_overlay()
        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            running = self._handle_events()
            self.update()
            self.draw()
            self.clock.tick(S.FPS)
        pygame.quit()
