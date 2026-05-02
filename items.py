# -*- coding: utf-8 -*-
import pygame
import math
from config import *
from entities import Entity


class Item(Entity):
    def __init__(self, x, y, size, color, item_type):
        super().__init__(x, y, size, color)
        self.item_type = item_type
        self.collected = False
        self.bob_offset = 0
    
    def update(self, dt):
        self.bob_offset = math.sin(pygame.time.get_ticks() * 0.005) * 3
    
    def check_collision(self, player):
        if self.collected:
            return False
        
        item_rect = self.get_rect()
        player_rect = player.get_rect()
        
        return item_rect.colliderect(player_rect)
    
    def draw(self, screen, dark_mode=False):
        if self.collected:
            return
        
        draw_y = self.y + self.bob_offset
        rect = pygame.Rect(self.x - self.size/2, draw_y - self.size/2, self.size, self.size)
        
        pygame.draw.ellipse(screen, self.color, rect)
        pygame.draw.ellipse(screen, WHITE, rect, 2)
        
        glow_radius = self.size * 0.8
        glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        for i in range(5):
            alpha = 30 - i * 5
            radius = int(glow_radius - i * 3)
            pygame.draw.circle(glow_surface, (*self.color[:3], alpha),
                             (int(glow_radius), int(glow_radius)), radius)
        screen.blit(glow_surface, (int(self.x - glow_radius), int(draw_y - glow_radius)))


class Treasure(Item):
    def __init__(self, x, y):
        super().__init__(x, y, 24, TREASURE_COLOR, 'treasure')


class Key(Item):
    def __init__(self, x, y):
        super().__init__(x, y, 20, KEY_COLOR, 'key')
