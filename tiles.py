import pygame

TILE_SIZE = 32

class Tile:
    def __init__(self, ttype, colors, open_state=False):
        self.type = ttype
        self.colors = colors
        self.open = open_state

    def draw(self, screen, x, y):
        color_def = self.colors[self.type]
        c = color_def if isinstance(color_def, tuple) else color_def[self.open]
        pygame.draw.rect(screen, c, (x, y, TILE_SIZE, TILE_SIZE))

    def solid(self):
        return self.type == "w"