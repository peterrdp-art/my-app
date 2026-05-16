import pygame

from . import settings as S


class Player(pygame.sprite.Sprite):
    W, H = 28, 36

    def __init__(self, x: float, y: float):
        super().__init__()
        self.image = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = False
        self.facing = 1
        self.alive = True
        self.invincible = 0
        self.anim = 0

    def handle_input(self, keys: pygame.key.ScancodeWrapper) -> None:
        if not self.alive:
            return
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x -= S.MOVE_ACCEL
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x += S.MOVE_ACCEL
            self.facing = 1
        jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump and self.on_ground:
            self.vel_y = S.JUMP_VEL
            self.on_ground = False
        elif not jump and self.vel_y < 0:
            self.vel_y *= S.JUMP_CUT

    def apply_gravity(self) -> None:
        self.vel_y += S.GRAVITY
        if self.vel_y > S.MAX_FALL:
            self.vel_y = S.MAX_FALL

    def apply_friction(self) -> None:
        self.vel_x *= S.FRICTION
        if abs(self.vel_x) < 0.15:
            self.vel_x = 0
        if abs(self.vel_x) > S.MAX_SPEED:
            self.vel_x = S.MAX_SPEED if self.vel_x > 0 else -S.MAX_SPEED

    def move_x(self, solids: list[pygame.Rect]) -> None:
        self.rect.x += int(self.vel_x)
        for tile in solids:
            if self.rect.colliderect(tile):
                if self.vel_x > 0:
                    self.rect.right = tile.left
                elif self.vel_x < 0:
                    self.rect.left = tile.right
                self.vel_x = 0

    def move_y(self, solids: list[pygame.Rect]) -> None:
        self.on_ground = False
        self.rect.y += int(self.vel_y)
        for tile in solids:
            if self.rect.colliderect(tile):
                if self.vel_y > 0:
                    self.rect.bottom = tile.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.bottom
                    self.vel_y = 0

    def update(self, keys, solids) -> None:
        if self.invincible > 0:
            self.invincible -= 1
        if self.alive:
            self.handle_input(keys)
            self.apply_gravity()
            self.apply_friction()
            self.move_x(solids)
            self.move_y(solids)
        self.anim += 1
        self._draw_sprite()

    def _draw_sprite(self) -> None:
        surf = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        if self.invincible > 0 and (self.anim // 4) % 2:
            self.image = surf
            return
        pygame.draw.rect(surf, S.MARIO_RED, (4, 0, 20, 10))
        pygame.draw.rect(surf, S.MARIO_SKIN, (6, 8, 16, 8))
        pygame.draw.rect(surf, S.MARIO_BLUE, (2, 16, 24, 12))
        leg_off = 2 if self.on_ground and abs(self.vel_x) > 0.5 and (self.anim // 8) % 2 else 0
        pygame.draw.rect(surf, S.MARIO_BLUE, (4 + leg_off, 28, 8, 8))
        pygame.draw.rect(surf, S.MARIO_BLUE, (16 - leg_off, 28, 8, 8))
        if self.facing < 0:
            surf = pygame.transform.flip(surf, True, False)
        self.image = surf






