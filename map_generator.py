# -*- coding: utf-8 -*-
import pygame
import random
from config import *


class GameMap:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.tiles = [[0 for _ in range(width)] for _ in range(height)]
        self.doors = []
        self.exit_pos = None
    
    def is_wall(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return True
        return self.tiles[y][x] == 1
    
    def is_floor(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        return self.tiles[y][x] == 0
    
    def get_tile(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return 1
        return self.tiles[y][x]
    
    def draw(self, screen, offset_x=0, offset_y=0, dark_mode=False):
        for y in range(self.height):
            for x in range(self.width):
                rect = pygame.Rect(
                    x * TILE_SIZE + offset_x, 
                    y * TILE_SIZE + offset_y, 
                    TILE_SIZE, TILE_SIZE
                )
                if self.tiles[y][x] == 1:
                    pygame.draw.rect(screen, WALL_COLOR, rect)
                else:
                    pygame.draw.rect(screen, FLOOR_COLOR, rect)
                pygame.draw.rect(screen, DARK_GRAY, rect, 1)
        
        for door in self.doors:
            door.draw(screen, offset_x, offset_y, dark_mode)
        
        if self.exit_pos:
            exit_rect = pygame.Rect(
                self.exit_pos[0] * TILE_SIZE + offset_x,
                self.exit_pos[1] * TILE_SIZE + offset_y,
                TILE_SIZE, TILE_SIZE
            )
            pygame.draw.rect(screen, EXIT_COLOR, exit_rect)
            pygame.draw.rect(screen, WHITE, exit_rect, 2)


class Door:
    def __init__(self, x, y, requires_key=True):
        self.x = x
        self.y = y
        self.requires_key = requires_key
        self.is_locked = requires_key
        self.is_open = False
    
    def get_rect(self, offset_x=0, offset_y=0):
        return pygame.Rect(
            self.x * TILE_SIZE + offset_x, 
            self.y * TILE_SIZE + offset_y, 
            TILE_SIZE, TILE_SIZE
        )
    
    def draw(self, screen, offset_x=0, offset_y=0, dark_mode=False):
        rect = self.get_rect(offset_x, offset_y)
        if self.is_locked and not self.is_open:
            pygame.draw.rect(screen, DOOR_COLOR, rect)
            key_indicator = pygame.Rect(
                rect.centerx - 5, rect.centery - 5, 10, 10
            )
            pygame.draw.rect(screen, KEY_COLOR, key_indicator)
        elif self.is_open:
            pygame.draw.rect(screen, FLOOR_COLOR, rect)
        else:
            pygame.draw.rect(screen, (100, 70, 30), rect)
        pygame.draw.rect(screen, BLACK, rect, 1)


class MapGenerator:
    @staticmethod
    def generate_level(level_data):
        map_width = level_data['map_width']
        map_height = level_data['map_height']
        
        game_map = GameMap(map_width, map_height)
        
        for y in range(map_height):
            for x in range(map_width):
                if x == 0 or x == map_width - 1 or y == 0 or y == map_height - 1:
                    game_map.tiles[y][x] = 1
        
        walls = level_data.get('walls', [])
        for wall in walls:
            x, y = wall
            if 0 < x < map_width - 1 and 0 < y < map_height - 1:
                game_map.tiles[y][x] = 1
        
        for door_data in level_data.get('doors', []):
            x, y, requires_key = door_data
            door = Door(x, y, requires_key)
            game_map.doors.append(door)
            game_map.tiles[y][x] = 2
        
        game_map.exit_pos = level_data.get('exit_pos')
        
        return game_map
