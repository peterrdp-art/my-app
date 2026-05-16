import pygame

from . import settings as S


class Goomba(pygame.sprite.Sprite):
    W, H = 32, 28

    def __init__(self, x: float, y: float, patrol_left: int, patrol_right: int):
        super().__init__()
        self.image = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.rect = self.image.get_rect(bottomleft=(x, y))
        self.vel_x = -1.2
        self.alive = True
        self.stomped_timer = 0
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.anim = 0
        self._draw()

    def _draw(self) -> None:
        self.image.fill((0, 0, 0, 0))
        if not self.alive:
            pygame.draw.ellipse(self.image, S.GOOMBA_DARK, (2, 18, 28, 8))
            return
        pygame.draw.ellipse(self.image, S.GOOMBA, (0, 6, 32, 20))
        pygame.draw.rect(self.image, S.GOOMBA_DARK, (4, 20, 8, 8))
        pygame.draw.rect(self.image, S.GOOMBA_DARK, (20, 20, 8, 8))
        eye = 10 if self.vel_x < 0 else 18
        pygame.draw.rect(self.image, (20, 20, 20), (eye, 10, 4, 6))

    def update(self, solids: list[pygame.Rect]) -> None:
        self.anim += 1
        if not self.alive:
            self.stomped_timer += 1
            if self.stomped_timer > 20:
                self.kill()
            self._draw()
            return
        self.rect.x += int(self.vel_x)
        if self.rect.left <= self.patrol_left or self.rect.right >= self.patrol_right:
            self.vel_x *= -1
        for tile in solids:
            if self.rect.colliderect(tile):
                if self.vel_x > 0:
                    self.rect.right = tile.left
                    self.vel_x *= -1
                else:
                    self.rect.left = tile.right
                    self.vel_x *= -1
        self._draw()

    def stomp(self) -> None:
        self.alive = False
        self.vel_x = 0
        self.rect.height = 12
        self._draw()
