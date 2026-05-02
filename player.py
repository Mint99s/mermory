# -*- coding: utf-8 -*-
import pygame
import math
from config import *
from entities import MovingEntity


class Player(MovingEntity):
    def __init__(self, x, y):
        super().__init__(x, y, 30, PLAYER_COLOR, PLAYER_SPEED)
        self.has_treasure = False
        self.has_key = False
        self.noise_level = 0
        self.is_hidden = False
    
    def handle_input(self, keys, game_map, dt):
        dx = 0
        dy = 0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -self.speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = self.speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = self.speed
        
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707
        
        if dx != 0 or dy != 0:
            self.direction = math.degrees(math.atan2(dy, dx))
            self.noise_level = min(100, self.noise_level + 2)
        else:
            self.noise_level = max(0, self.noise_level - 1)
        
        self.move(dx, dy, game_map)
    
    def get_noise_radius(self):
        return (self.noise_level / 100) * 80
    
    def draw(self, screen, dark_mode=False, draw_noise=True):
        if draw_noise and self.noise_level > 10:
            noise_radius = self.get_noise_radius()
            if noise_radius > 0:
                noise_surface = pygame.Surface((noise_radius * 2, noise_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(noise_surface, NOISE_RADIUS_COLOR, 
                                 (int(noise_radius), int(noise_radius)), int(noise_radius))
                screen.blit(noise_surface, (int(self.x - noise_radius), int(self.y - noise_radius)))
        
        rect = self.get_rect()
        pygame.draw.rect(screen, self.color, rect)
        
        arrow_length = 20
        end_x = self.x + math.cos(math.radians(self.direction)) * arrow_length
        end_y = self.y + math.sin(math.radians(self.direction)) * arrow_length
        pygame.draw.line(screen, WHITE, (self.x, self.y), (end_x, end_y), 3)
        
        indicator_y = rect.top - 25
        if self.has_key:
            pygame.draw.circle(screen, KEY_COLOR, (int(rect.left - 10), int(indicator_y)), 6)
        if self.has_treasure:
            pygame.draw.circle(screen, TREASURE_COLOR, (int(rect.right + 10), int(indicator_y)), 6)
