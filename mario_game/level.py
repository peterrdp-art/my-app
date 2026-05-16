"""Tile map: # ground, B brick, ? question, P pipe, F flag, C coin spawn."""

import pygame

from . import settings as S

# Level is list of equal-width rows
LEVEL_MAP = [
    "                                                                                                    ",
    "                                                                                                    ",
    "                                                                                                    ",
    "                              ???                                                                   ",
    "                         BBBBBBBBBBB                                                                ",
    "                    BBB         BBB                                                                 ",
    "               BBB                    BBB                                                           ",
    "          BBB                              BBB                                                      ",
    "     BBB                                        BBB                                                 ",
    "BBBBB                                              BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    "BBBBB  C    C      C    C    C      C    C      C    C    C      C    C      C    C    C      C  BBBBB",
    "#######################################################################################F#PP#########",
]




COIN_POSITIONS = []
for row_i, row in enumerate(LEVEL_MAP):
    for col_i, ch in enumerate(row):
        if ch == "C":
            COIN_POSITIONS.append((col_i * S.TILE + 12, row_i * S.TILE + 8))


def build_level() -> tuple[list[pygame.Rect], list[pygame.Rect], pygame.Rect, int]:
    solids: list[pygame.Rect] = []
    bricks: list[pygame.Rect] = []
    flag_rect = pygame.Rect(0, 0, 8, 8)
    world_w = 0

    for row_i, row in enumerate(LEVEL_MAP):
        world_w = max(world_w, len(row) * S.TILE)
        for col_i, ch in enumerate(row):
            x, y = col_i * S.TILE, row_i * S.TILE
            if ch in "#BP":
                solids.append(pygame.Rect(x, y, S.TILE, S.TILE))
            elif ch == "B":
                r = pygame.Rect(x, y, S.TILE, S.TILE)
                solids.append(r)
                bricks.append(r)
            elif ch == "?":
                solids.append(pygame.Rect(x, y, S.TILE, S.TILE))
            elif ch == "F":
                solids.append(pygame.Rect(x, y, S.TILE, S.TILE))
                # Win zone at pole base — reachable while standing on ground
                flag_rect = pygame.Rect(x - 8, y - S.TILE * 2, S.TILE * 3, S.TILE * 3)
            elif ch == "|":
                pass  # decoration only, not solid

    return solids, bricks, flag_rect, world_w


def draw_level(surface: pygame.Surface, camera_x: int) -> None:
    for row_i, row in enumerate(LEVEL_MAP):
        for col_i, ch in enumerate(row):
            x = col_i * S.TILE - camera_x
            y = row_i * S.TILE
            if x < -S.TILE or x > S.SCREEN_W + S.TILE:
                continue
            if ch == "#":
                pygame.draw.rect(surface, S.GROUND, (x, y, S.TILE, S.TILE))
                pygame.draw.rect(surface, (150, 80, 30), (x, y, S.TILE, S.TILE), 2)
            elif ch == "B":
                pygame.draw.rect(surface, S.BRICK, (x, y, S.TILE, S.TILE))
                pygame.draw.line(surface, (120, 50, 20), (x, y + 20), (x + S.TILE, y + 20), 2)
            elif ch == "?":
                pygame.draw.rect(surface, S.BLOCK, (x, y, S.TILE, S.TILE))
                pygame.draw.rect(surface, (255, 230, 120), (x + 12, y + 12, 16, 16), 2)
            elif ch in "P":
                pygame.draw.rect(surface, S.PIPE, (x, y, S.TILE, S.TILE))
                pygame.draw.rect(surface, S.PIPE_DARK, (x + 4, y + 4, S.TILE - 8, S.TILE - 8))
            elif ch == "F":
                pole_top = y - S.TILE * 4
                pygame.draw.rect(surface, S.FLAG_POLE, (x + 16, pole_top, 4, y - pole_top))
                pygame.draw.polygon(
                    surface,
                    S.FLAG,
                    [(x + 20, pole_top + 6), (x + 48, pole_top + 18), (x + 20, pole_top + 30)],
                )
