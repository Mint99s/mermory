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
        self.treasure_visibility = 80
        self.key_visibility = 80
    
    def toggle_dark_mode(self, enable):
        self.dark_mode = enable
        if enable:
            self.dark_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            self.dark_surface.fill((0, 0, 0, DARK_ALPHA))
    
    def create_visibility_mask(self, player, guards, treasure, key_item, game_map):
        if not self.dark_mode:
            return None
        
        mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        mask.fill((0, 0, 0, 255))
        
        self.draw_player_visibility(mask, player)
        
        if treasure and not treasure.collected:
            self.draw_item_visibility(mask, treasure, self.treasure_visibility)
        if key_item and not key_item.collected:
            self.draw_item_visibility(mask, key_item, self.key_visibility)
        
        return mask
    
    def draw_player_visibility(self, mask, player):
        light_radius = int(self.player_visibility)
        
        for i in range(light_radius, 0, -3):
            alpha = int(255 * (i / light_radius))
            pygame.draw.circle(mask, (0, 0, 0, alpha),
                             (int(player.x), int(player.y)), i)
        
        pygame.draw.circle(mask, (0, 0, 0, 0),
                         (int(player.x), int(player.y)), light_radius)
    
    def draw_item_visibility(self, mask, item, visibility_radius):
        light_radius = int(visibility_radius)
        
        for i in range(light_radius, 0, -3):
            alpha = int(255 * (i / light_radius))
            pygame.draw.circle(mask, (0, 0, 0, alpha),
                             (int(item.x), int(item.y)), i)
        
        pygame.draw.circle(mask, (0, 0, 0, 0),
                         (int(item.x), int(item.y)), light_radius)
    
    def apply_darkness(self, screen, game_surface, mask):
        if not self.dark_mode or mask is None:
            screen.blit(game_surface, (0, 0))
            return
        
        dark_surface = game_surface.copy()
        dark_surface.blit(self.dark_surface, (0, 0))
        
        visible_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        visible_surface.blit(game_surface, (0, 0))
        visible_surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        
        dark_surface.blit(visible_surface, (0, 0))
        
        screen.blit(dark_surface, (0, 0))
    
    def draw_darkness(self, screen, player, guards, game_map):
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
