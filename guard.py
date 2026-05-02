# -*- coding: utf-8 -*-
import pygame
import math
from config import *
from entities import MovingEntity


class Guard(MovingEntity):
    def __init__(self, x, y, patrol_points=None, speed=GUARD_SPEED):
        super().__init__(x, y, 32, GUARD_COLOR, speed)
        self.patrol_points = patrol_points if patrol_points else []
        self.current_patrol_index = 0
        self.vision_angle = VISION_ANGLE
        self.vision_distance = VISION_DISTANCE
        self.is_alert = False
        self.alert_timer = 0
        self.state = 'patrol'
        self.last_player_pos = None
    
    def update(self, dt, player, game_map, offset_x=0, offset_y=0):
        if self.state == 'patrol':
            self.patrol(dt, game_map, offset_x, offset_y)
        elif self.state == 'chase':
            self.chase(dt, player, game_map)
        elif self.state == 'alert':
            self.alert_timer -= dt
            if self.alert_timer <= 0:
                self.state = 'patrol'
        
        if self.is_alert:
            self.alert_timer -= dt
            if self.alert_timer <= 0:
                self.is_alert = False
        
        if self.check_vision(player, game_map):
            self.state = 'chase'
            self.last_player_pos = (player.x, player.y)
        
        if player.noise_level > NOISE_THRESHOLD:
            noise_distance = self.get_distance_to(player)
            if noise_distance < player.get_noise_radius() + 50:
                if not self.is_alert:
                    self.is_alert = True
                    self.alert_timer = 2
                    self.last_player_pos = (player.x, player.y)
    
    def patrol(self, dt, game_map, offset_x=0, offset_y=0):
        if not self.patrol_points:
            return
        
        target_x, target_y = self.patrol_points[self.current_patrol_index]
        target_x = target_x * TILE_SIZE + TILE_SIZE / 2 + offset_x
        target_y = target_y * TILE_SIZE + TILE_SIZE / 2 + offset_y
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 5:
            self.current_patrol_index = (self.current_patrol_index + 1) % len(self.patrol_points)
        else:
            move_speed = self.speed * 0.7 if self.is_alert else self.speed
            dx_normalized = dx / distance
            dy_normalized = dy / distance
            
            self.direction = math.degrees(math.atan2(dy_normalized, dx_normalized))
            self.move(dx_normalized * move_speed, dy_normalized * move_speed, game_map)
    
    def chase(self, dt, player, game_map):
        if self.last_player_pos is None:
            self.state = 'patrol'
            return
        
        target_x, target_y = self.last_player_pos
        
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance < 10:
            self.state = 'alert'
            self.alert_timer = 1
        else:
            dx_normalized = dx / distance
            dy_normalized = dy / distance
            
            self.direction = math.degrees(math.atan2(dy_normalized, dx_normalized))
            chase_speed = self.speed * 1.5
            self.move(dx_normalized * chase_speed, dy_normalized * chase_speed, game_map)
    
    def check_vision(self, player, game_map):
        distance = self.get_distance_to(player)
        if distance > self.vision_distance:
            return False
        
        angle_to_player = self.get_angle_to(player)
        angle_diff = abs(((angle_to_player - self.direction) + 180) % 360 - 180)
        
        if angle_diff > self.vision_angle / 2:
            return False
        
        steps = int(distance / 10)
        for i in range(steps):
            t = i / steps
            check_x = self.x + (player.x - self.x) * t
            check_y = self.y + (player.y - self.y) * t
            
            tile_x = int(check_x / TILE_SIZE)
            tile_y = int(check_y / TILE_SIZE)
            
            if game_map.is_wall(tile_x, tile_y):
                return False
        
        return True
    
    def draw(self, screen, dark_mode=False, draw_vision=True):
        if draw_vision and not dark_mode:
            self.draw_vision_cone(screen)
        
        rect = self.get_rect()
        color = (255, 100, 100) if self.is_alert else self.color
        color = (255, 50, 50) if self.state == 'chase' else color
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)
        
        arrow_length = 20
        end_x = self.x + math.cos(math.radians(self.direction)) * arrow_length
        end_y = self.y + math.sin(math.radians(self.direction)) * arrow_length
        pygame.draw.line(screen, WHITE, (self.x, self.y), (end_x, end_y), 3)
    
    def draw_vision_cone(self, screen):
        num_rays = 20
        half_angle = self.vision_angle / 2
        
        points = [(self.x, self.y)]
        
        for i in range(num_rays + 1):
            angle = self.direction - half_angle + (i / num_rays) * self.vision_angle
            rad = math.radians(angle)
            end_x = self.x + math.cos(rad) * self.vision_distance
            end_y = self.y + math.sin(rad) * self.vision_distance
            points.append((end_x, end_y))
        
        if len(points) >= 3:
            vision_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(vision_surface, VISION_COLOR, points)
            screen.blit(vision_surface, (0, 0))
