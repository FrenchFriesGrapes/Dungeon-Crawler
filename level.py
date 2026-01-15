import pygame
import random
from tiles import Tile, TILE_SIZE
from enemy import Enemy

SCREEN_WIDTH_TILES = 25
SCREEN_HEIGHT_TILES = 20


class RandomLevel:
    def __init__(self, player, colors, wall_chance, depth):
        self.colors = colors
        self.width = SCREEN_WIDTH_TILES
        self.height = SCREEN_HEIGHT_TILES

        self.player = player
        self.grid = []
        self.enemies = []
        self.in_battle = False
        self.tile_rects = []
        self.depth = depth
        self.wall_chance = wall_chance

        for y in range(self.height):
            row = []
            rect_row = []
            for x in range(self.width):
                tile = Tile("f", colors)
                row.append(tile)
                rect_row.append(pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            self.grid.append(row)
            self.tile_rects.append(rect_row)

        self.start_pos = (random.randint(1, 3), random.randint(1, 3))
        sx, sy = self.start_pos
        self.grid[sy][sx] = Tile("s", colors, open_state=True)

        self.exit_pos = (
            random.randint(self.width - 4, self.width - 2),
            random.randint(self.height - 4, self.height - 2)
        )
        ex, ey = self.exit_pos
        self.grid[ey][ex] = Tile("e", colors, open_state=False)

        path_cells = set()
        x, y = sx, sy

        while x != ex:
            path_cells.add((x, y))
            x += 1 if ex > x else -1

        while y != ey:
            path_cells.add((x, y))
            y += 1 if ey > y else -1
        path_cells.add((ex, ey))

        for (px, py) in path_cells:
            if (px, py) not in [self.start_pos, self.exit_pos]:
                self.grid[py][px] = Tile("f", colors)

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in path_cells:
                    continue
                if (x, y) in [self.start_pos, self.exit_pos]:
                    continue
                is_border = (x == 0 or y == 0 or x == self.width - 1 or y == self.height - 1)
                if is_border or random.random() < wall_chance:
                    self.grid[y][x] = Tile("w", colors)

        num_enemies = 5 + depth * 2
        for _ in range(num_enemies):
            while True:
                gx = random.randint(1, self.width - 2)
                gy = random.randint(1, self.height - 2)
                if (not self.grid[gy][gx].solid() and
                        (gx, gy) != self.start_pos and
                        (gx, gy) != self.exit_pos):
                    break

            enemy_hp = 18 + depth * 3
            enemy_power = 4 + depth

            new_enemy = Enemy(
                gx * TILE_SIZE + TILE_SIZE // 4,
                gy * TILE_SIZE + TILE_SIZE // 4,
                hp=enemy_hp,
                attack_power=enemy_power
            )
            self.enemies.append(new_enemy)

        self.player.x = self.start_pos[0] * TILE_SIZE + (TILE_SIZE - self.player.w) // 2
        self.player.y = self.start_pos[1] * TILE_SIZE + (TILE_SIZE - self.player.h) // 2

    def is_wall(self, x, y, w, h):
        gx1 = x // TILE_SIZE
        gy1 = y // TILE_SIZE
        gx2 = (x + w - 1) // TILE_SIZE
        gy2 = (y + h - 1) // TILE_SIZE

        gx1 = max(0, min(self.width - 1, gx1))
        gx2 = max(0, min(self.width - 1, gx2))
        gy1 = max(0, min(self.height - 1, gy1))
        gy2 = max(0, min(self.height - 1, gy2))

        return (
            self.grid[gy1][gx1].solid() or
            self.grid[gy1][gx2].solid() or
            self.grid[gy2][gx1].solid() or
            self.grid[gy2][gx2].solid()
        )

    def update(self):
        if self.in_battle:
            return None

        collided_enemy = None
        for e in list(self.enemies):
            if not e.alive:
                continue
            e.update(self, self.player)
            if e.rect().colliderect(self.player.rect()):
                collided_enemy = e
                self.in_battle = True
                return collided_enemy

        player_rect = self.player.rect()
        px = player_rect.centerx // TILE_SIZE
        py = player_rect.centery // TILE_SIZE

        if 0 <= py < self.height and 0 <= px < self.width:
            tile = self.grid[py][px]
            if tile.type == 'e':
                if all(not e.alive for e in self.enemies):
                    tile.open = True
                    return "exit_ready"
            elif tile.type == 's':
                return "entrance"

        return collided_enemy

    def draw(self, screen):
        for y in range(self.height):
            for x in range(self.width):
                self.grid[y][x].draw(
                    screen,
                    self.tile_rects[y][x].x,
                    self.tile_rects[y][x].y
                )
        for e in self.enemies:
            e.draw(screen)
