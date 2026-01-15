import pygame
import random
from math import hypot

TILE_SIZE = 32

class Enemy:
    def __init__(self, x, y, hp=18, attack_power=4):
        self.x = x
        self.y = y
        self.w = 16
        self.h = 16
        self.color = (180, 40, 40)
        self.speed = 1
        self.wander_timer = 0
        self.dx = 0
        self.dy = 0
        self.hp = hp
        self.alive = True
        self.chasing = False
        self.detect_radius = TILE_SIZE * 5
        self._attack_power = attack_power
        
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        
    def update(self, level, player):
        if not self.alive:
            return
        if getattr(level, "in_battle", False):
            return
            
        px = player.x + player.w / 2
        py = player.y + player.h / 2
        ex = self.x + self.w / 2
        ey = self.y + self.h / 2
        dist = hypot(px - ex, py - ey)
        
        if dist <= self.detect_radius and self.hp > 0:
            self.chasing = True
        
        if self.chasing:
            if dist > self.detect_radius * 1.2 or self.hp <= 2:
                self.chasing = False
            else:
                angle_x = px - ex
                angle_y = py - ey
                if abs(angle_x) > abs(angle_y):
                    self.dx = 1 if angle_x > 0 else -1
                    self.dy = 0
                else:
                    self.dy = 1 if angle_y > 0 else -1
                    self.dx = 0
                    
                nx = self.x + self.dx * self.speed
                ny = self.y + self.dy * self.speed
                
                if not level.is_wall(int(nx), int(self.y), self.w, self.h):
                    self.x = nx
                if not level.is_wall(int(self.x), int(ny), self.w, self.h):
                    self.y = ny
                return
                
        self.wander_timer += 1
        if self.wander_timer > random.randint(20, 60):
            self.wander_timer = 0
            choice = random.choice([(1,0),(-1,0),(0,1),(0,-1),(0,0)])
            self.dx, self.dy = choice
            
        nx = self.x + self.dx * self.speed
        ny = self.y + self.dy * self.speed
        
        if not level.is_wall(int(nx), int(self.y), self.w, self.h):
            self.x = nx
        else:
            self.dx = 0
            
        if not level.is_wall(int(self.x), int(ny), self.w, self.h):
            self.y = ny
        else:
            self.dy = 0
            
    def draw(self, screen):
        if not self.alive:
            return
        pygame.draw.rect(screen, self.color, self.rect())
        
    def take_damage(self, amt):
        self.hp -= amt
        if self.hp <= 0:
            self.alive = False
            
    def attack_power(self):
        return self._attack_power