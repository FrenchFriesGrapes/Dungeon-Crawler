import pygame

TILE_SIZE = 32

class Player:
    def __init__(self, x, y, color=(255,255,0), size=(16,16), **kwargs):
        self.x = x
        self.y = y
        self.w, self.h = size
        self.color = color
        self.speed = 2
        self.level = None
        self._rect = pygame.Rect(self.x, self.y, self.w, self.h)
        self.max_hp = kwargs.get('max_hp', 100)
        self.hp = kwargs.get('hp', self.max_hp)
        self.base_attack = kwargs.get('base_attack', 8)
        self.player_level = kwargs.get('player_level', 1)
        self.exp = kwargs.get('exp', 0)
        self.exp_to_next_level = kwargs.get('exp_to_next_level', 100)

    def rect(self):
        self._rect.x = int(self.x)
        self._rect.y = int(self.y)
        return self._rect

    def damage(self, amt):
        self.hp -= amt
        if self.hp < 0:
            self.hp = 0

    def gain_exp(self, amount):
        self.exp += amount
        message = ""
        while self.exp >= self.exp_to_next_level:
            self.exp -= self.exp_to_next_level
            self.player_level_up()
            message += f"***You leveled up to {self.player_level}!*** "
        return message

    def player_level_up(self):
        self.player_level += 1
        self.exp_to_next_level = int(100 * (self.player_level ** 1.5))
        self.max_hp += 15
        self.hp = self.max_hp
        self.base_attack += 3

    def update(self, level, keys):
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed

        nx = self.x + dx
        ny = self.y + dy

        if level and not level.is_wall(int(nx), int(self.y), self.w, self.h):
            self.x = nx
        if level and not level.is_wall(int(self.x), int(ny), self.w, self.h):
            self.y = ny

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect())

    def attack_power(self):
        return self.base_attack

    def get_save_data(self):
        return {
            'x': self.x,
            'y': self.y,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'player_level': self.player_level,
            'exp': self.exp,
            'exp_to_next_level': self.exp_to_next_level,
            'base_attack': self.base_attack,
        }
