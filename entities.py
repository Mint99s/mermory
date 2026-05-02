# -*- coding: utf-8 -*-
import pygame
import math
from config import *


class Entity:
    def __init__(self, x, y, size, color):
        self.x = x
        self.y = y
        self.size = size
        self.color = color
        self.rect = pygame.Rect(x, y, size, size)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size/2, self.y - self.size/2, self.size, self.size)
    
    def draw(self, screen):
        rect = self.get_rect()
        pygame.draw.rect(screen, self.color, rect)


class MovingEntity(Entity):
    def __init__(self, x, y, size, color, speed):
        super().__init__(x, y, size, color)
        self.speed = speed
        self.direction = 0
        self.velocity_x = 0
        self.velocity_y = 0
    
    def move(self, dx, dy, game_map):
        new_x = self.x + dx
        new_y = self.y + dy
        
        if not self.check_collision(new_x, self.y, game_map):
            self.x = new_x
        if not self.check_collision(self.x, new_y, game_map):
            self.y = new_y
    
    def check_collision(self, x, y, game_map):
        rect = pygame.Rect(x - self.size/2, y - self.size/2, self.size, self.size)
        
        tile_x1 = int(rect.left / TILE_SIZE)
        tile_y1 = int(rect.top / TILE_SIZE)
        tile_x2 = int(rect.right / TILE_SIZE)
        tile_y2 = int(rect.bottom / TILE_SIZE)
        
        for ty in range(tile_y1, tile_y2 + 1):
            for tx in range(tile_x1, tile_x2 + 1):
                if game_map.is_wall(tx, ty):
                    return True
        return False
    
    def get_distance_to(self, other):
        dx = other.x - self.x
        dy = other.y - self.y
        return math.sqrt(dx * dx + dy * dy)
    
    def get_angle_to(self, other):
        dx = other.x - self.x
        dy = other.y - self.y
        return math.degrees(math.atan2(dy, dx))
