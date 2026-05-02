# -*- coding: utf-8 -*-
import pygame
import math
from config import *


class LightSystem:
    def __init__(self):
        self.dark_mode = False
        self.dark_surface = None
        self.light_sources = []
        self.player_visibility = 150
    
    def toggle_dark_mode(self, enable):
        self.dark_mode = enable
        if enable:
            self.dark_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            self.dark_surface.fill((0, 0, 0, DARK_ALPHA))
    
    def draw_darkness(self, screen, player, guards, game_map):
        if not self.dark_mode or self.dark_surface is None:
            return
        
        darkness = self.dark_surface.copy()
        
        self.draw_player_light(darkness, player)
        
        for guard in guards:
            self.draw_guard_vision_light(darkness, guard)
        
        self.draw_static_lights(darkness, game_map)
        
        screen.blit(darkness, (0, 0))
    
    def draw_player_light(self, darkness, player):
        light_radius = int(self.player_visibility)
        light_surface = pygame.Surface((light_radius * 2, light_radius * 2), pygame.SRCALPHA)
        
        for i in range(light_radius, 0, -1):
            alpha = int(255 * (1 - i / light_radius) * 0.8)
            pygame.draw.circle(light_surface, (0, 0, 0, alpha),
                             (light_radius, light_radius), i)
        
        darkness.blit(light_surface, 
                      (int(player.x - light_radius), int(player.y - light_radius)),
                      special_flags=pygame.BLEND_RGBA_SUB)
    
    def draw_guard_vision_light(self, darkness, guard):
        vision_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        half_angle = guard.vision_angle / 2
        num_rays = 30
        
        points = [(guard.x, guard.y)]
        
        for i in range(num_rays + 1):
            angle = guard.direction - half_angle + (i / num_rays) * guard.vision_angle
            rad = math.radians(angle)
            end_x = guard.x + math.cos(rad) * guard.vision_distance
            end_y = guard.y + math.sin(rad) * guard.vision_distance
            points.append((end_x, end_y))
        
        if len(points) >= 3:
            pygame.draw.polygon(vision_surface, (0, 0, 0, 200), points)
            darkness.blit(vision_surface, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
    
    def draw_static_lights(self, darkness, game_map):
        pass


class AlarmSystem:
    def __init__(self):
        self.is_triggered = False
        self.trigger_time = 0
        self.flash_timer = 0
        self.siren_sound = None
    
    def trigger(self):
        if not self.is_triggered:
            self.is_triggered = True
            self.trigger_time = pygame.time.get_ticks()
    
    def reset(self):
        self.is_triggered = False
        self.flash_timer = 0
    
    def update(self, dt):
        if self.is_triggered:
            self.flash_timer += dt
    
    def draw(self, screen):
        if not self.is_triggered:
            return
        
        flash_speed = 0.2
        flash_alpha = abs(math.sin(self.flash_timer * math.pi / flash_speed)) * 100
        
        flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        flash_surface.fill((255, 0, 0, int(flash_alpha)))
        screen.blit(flash_surface, (0, 0))
