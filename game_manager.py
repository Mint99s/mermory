# -*- coding: utf-8 -*-
import pygame
import math
from config import *
from map_generator import MapGenerator, GameMap
from player import Player
from guard import Guard
from items import Treasure, Key
from light_sound import LightSystem, AlarmSystem
from levels import LevelManager


class GameState:
    MENU = 'menu'
    OBSERVATION = 'observation'
    PLAYING = 'playing'
    WIN = 'win'
    LOSE = 'lose'
    PAUSED = 'paused'
    LEVEL_COMPLETE = 'level_complete'


class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.state = GameState.MENU
        self.current_level = 1
        self.total_levels = LevelManager.get_total_levels()
        
        self.game_map = None
        self.player = None
        self.guards = []
        self.treasure = None
        self.key = None
        
        self.light_system = LightSystem()
        self.alarm_system = AlarmSystem()
        
        self.observation_timer = 0
        self.observation_remaining = OBSERVATION_TIME
        
        self.menu_selection = 0
        self.menu_options = ['开始游戏', '退出游戏']
        
        self.tutorial_shown = False
    
    def load_level(self, level_num):
        level_data = LevelManager.get_level(level_num)
        
        offset_x = (SCREEN_WIDTH - level_data['map_width'] * TILE_SIZE) // 2
        offset_y = (SCREEN_HEIGHT - level_data['map_height'] * TILE_SIZE) // 2
        self.map_offset = (offset_x, offset_y)
        
        self.game_map = MapGenerator.generate_level(level_data)
        
        px, py = level_data['player_start']
        player_x = px * TILE_SIZE + TILE_SIZE / 2 + offset_x
        player_y = py * TILE_SIZE + TILE_SIZE / 2 + offset_y
        self.player = Player(player_x, player_y)
        
        tx, ty = level_data['treasure_pos']
        treasure_x = tx * TILE_SIZE + TILE_SIZE / 2 + offset_x
        treasure_y = ty * TILE_SIZE + TILE_SIZE / 2 + offset_y
        self.treasure = Treasure(treasure_x, treasure_y)
        
        if level_data['key_pos']:
            kx, ky = level_data['key_pos']
            key_x = kx * TILE_SIZE + TILE_SIZE / 2 + offset_x
            key_y = ky * TILE_SIZE + TILE_SIZE / 2 + offset_y
            self.key = Key(key_x, key_y)
        else:
            self.key = None
        
        self.guards = []
        for guard_data in level_data['guards']:
            gx, gy = guard_data['start_pos']
            guard_x = gx * TILE_SIZE + TILE_SIZE / 2 + offset_x
            guard_y = gy * TILE_SIZE + TILE_SIZE / 2 + offset_y
            
            patrol_points = []
            for px, py in guard_data['patrol_points']:
                patrol_points.append((px, py))
            
            guard = Guard(guard_x, guard_y, patrol_points)
            self.guards.append(guard)
        
        self.light_system = LightSystem()
        self.alarm_system = AlarmSystem()
        
        self.observation_timer = 0
        self.observation_remaining = OBSERVATION_TIME
    
    def start_observation_phase(self):
        self.state = GameState.OBSERVATION
        self.observation_timer = 0
        self.observation_remaining = OBSERVATION_TIME
        self.light_system.toggle_dark_mode(False)
    
    def start_playing_phase(self):
        self.state = GameState.PLAYING
        self.light_system.toggle_dark_mode(True)
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == GameState.MENU:
                self.handle_menu_input(event.key)
            elif self.state == GameState.OBSERVATION:
                if event.key == pygame.K_SPACE:
                    self.start_playing_phase()
            elif self.state == GameState.PLAYING:
                if event.key == pygame.K_ESCAPE:
                    self.state = GameState.PAUSED
            elif self.state == GameState.PAUSED:
                if event.key == pygame.K_ESCAPE:
                    self.state = GameState.PLAYING
            elif self.state == GameState.WIN or self.state == GameState.LOSE:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self.state = GameState.MENU
            elif self.state == GameState.LEVEL_COMPLETE:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self.current_level < self.total_levels:
                        self.current_level += 1
                        self.load_level(self.current_level)
                        self.start_observation_phase()
                    else:
                        self.state = GameState.WIN
    
    def handle_menu_input(self, key):
        if key == pygame.K_UP:
            self.menu_selection = (self.menu_selection - 1) % len(self.menu_options)
        elif key == pygame.K_DOWN:
            self.menu_selection = (self.menu_selection + 1) % len(self.menu_options)
        elif key == pygame.K_RETURN:
            if self.menu_selection == 0:
                self.current_level = 1
                self.load_level(self.current_level)
                self.start_observation_phase()
            else:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def update(self, dt):
        if self.state == GameState.OBSERVATION:
            offset_x, offset_y = self.map_offset
            self.observation_timer += dt
            self.observation_remaining = max(0, OBSERVATION_TIME - self.observation_timer)
            
            for guard in self.guards:
                guard.update(dt, self.player, self, offset_x, offset_y)
            
            if self.observation_timer >= OBSERVATION_TIME:
                self.start_playing_phase()
        
        elif self.state == GameState.PLAYING:
            offset_x, offset_y = self.map_offset
            keys = pygame.key.get_pressed()
            self.player.handle_input(keys, self, dt)
            
            if self.treasure and self.treasure.check_collision(self.player):
                self.treasure.collected = True
                self.player.has_treasure = True
            
            if self.key and self.key.check_collision(self.player):
                self.key.collected = True
                self.player.has_key = True
            
            self.check_doors()
            self.check_exit()
            
            for guard in self.guards:
                guard.update(dt, self.player, self, offset_x, offset_y)
                
                if guard.check_vision(self.player, self):
                    self.alarm_system.trigger()
                
                if self.player.get_distance_to(guard) < 25:
                    self.state = GameState.LOSE
            
            self.alarm_system.update(dt)
            
            if self.treasure:
                self.treasure.update(dt)
            if self.key:
                self.key.update(dt)
        
        elif self.state == GameState.PAUSED:
            pass
    
    def check_doors(self):
        player_tile_x = int((self.player.x - self.map_offset[0]) / TILE_SIZE)
        player_tile_y = int((self.player.y - self.map_offset[1]) / TILE_SIZE)
        
        for door in self.game_map.doors:
            if door.x == player_tile_x and door.y == player_tile_y:
                if door.is_locked:
                    if self.player.has_key:
                        door.is_locked = False
                        door.is_open = True
                        self.player.has_key = False
                else:
                    door.is_open = True
    
    def check_exit(self):
        if not self.player.has_treasure:
            return
        
        if self.game_map.exit_pos:
            exit_x, exit_y = self.game_map.exit_pos
            player_tile_x = int((self.player.x - self.map_offset[0]) / TILE_SIZE)
            player_tile_y = int((self.player.y - self.map_offset[1]) / TILE_SIZE)
            
            if player_tile_x == exit_x and player_tile_y == exit_y:
                if self.current_level >= self.total_levels:
                    self.state = GameState.WIN
                else:
                    self.state = GameState.LEVEL_COMPLETE
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state in [GameState.OBSERVATION, GameState.PLAYING, GameState.PAUSED]:
            self.draw_game()
        elif self.state == GameState.WIN:
            self.draw_win()
        elif self.state == GameState.LOSE:
            self.draw_lose()
        elif self.state == GameState.LEVEL_COMPLETE:
            self.draw_level_complete()
    
    def draw_menu(self):
        title_text = TITLE_FONT.render("潜入盗宝", True, YELLOW)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = INFO_FONT.render("Memory Heist", True, GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 60))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        for i, option in enumerate(self.menu_options):
            color = YELLOW if i == self.menu_selection else WHITE
            text = MENU_FONT.render(option, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + i * 60))
            self.screen.blit(text, text_rect)
            
            if i == self.menu_selection:
                indicator = MENU_FONT.render(">", True, YELLOW)
                self.screen.blit(indicator, (text_rect.left - 40, text_rect.top))
        
        instructions = [
            "操作说明：",
            "WASD / 方向键 - 移动",
            "空格键 - 观察阶段跳过",
            "ESC - 暂停"
        ]
        for i, instr in enumerate(instructions):
            text = SMALL_FONT.render(instr, True, GRAY)
            self.screen.blit(text, (20, SCREEN_HEIGHT - 100 + i * 25))
    
    def draw_game(self):
        is_observation = self.state == GameState.OBSERVATION
        is_playing = self.state == GameState.PLAYING
        draw_guard_vision = is_observation
        draw_noise = not is_observation
        
        offset_x, offset_y = self.map_offset
        
        if is_observation:
            self.screen.fill(BLACK)
            
            self.game_map.draw(self.screen, offset_x, offset_y, dark_mode=False)
            
            if self.treasure:
                self.treasure.draw(self.screen, dark_mode=False)
            if self.key:
                self.key.draw(self.screen, dark_mode=False)
            
            for guard in self.guards:
                guard.draw(self.screen, dark_mode=False, draw_vision=draw_guard_vision)
            
            self.player.draw(self.screen, dark_mode=False, draw_noise=draw_noise)
        
        elif is_playing:
            map_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            map_surface.fill((0, 0, 0, 0))
            self.game_map.draw(map_surface, offset_x, offset_y, dark_mode=True)
            
            entity_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            entity_surface.fill((0, 0, 0, 0))
            
            if self.treasure:
                self.treasure.draw(entity_surface, dark_mode=True)
            if self.key:
                self.key.draw(entity_surface, dark_mode=True)
            
            self.player.draw(entity_surface, dark_mode=True, draw_noise=draw_noise)
            
            self.screen.fill(BLACK)
            
            mask = self.light_system.create_visibility_mask(
                self.player, self.guards, self.treasure, self.key, self
            )
            
            if mask:
                visible_entity_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                visible_entity_surface.fill((0, 0, 0, 0))
                visible_entity_surface.blit(entity_surface, (0, 0))
                visible_entity_surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                
                dark_map = map_surface.copy()
                dark_map.blit(self.light_system.dark_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                
                self.screen.blit(dark_map, (0, 0))
                self.screen.blit(visible_entity_surface, (0, 0))
            else:
                self.screen.blit(map_surface, (0, 0))
                self.screen.blit(entity_surface, (0, 0))
        
        else:
            self.screen.fill(BLACK)
            
            self.game_map.draw(self.screen, offset_x, offset_y, dark_mode=False)
            
            if self.treasure:
                self.treasure.draw(self.screen, dark_mode=False)
            if self.key:
                self.key.draw(self.screen, dark_mode=False)
            
            for guard in self.guards:
                guard.draw(self.screen, dark_mode=False, draw_vision=draw_guard_vision)
            
            self.player.draw(self.screen, dark_mode=False, draw_noise=draw_noise)
        
        self.alarm_system.draw(self.screen)
        
        self.draw_hud()
        
        if self.state == GameState.PAUSED:
            self.draw_pause_overlay()
    
    def draw_hud(self):
        level_data = LevelManager.get_level(self.current_level)
        level_text = INFO_FONT.render(level_data['description'], True, WHITE)
        self.screen.blit(level_text, (10, 10))
        
        if self.state == GameState.OBSERVATION:
            obs_text = TITLE_FONT.render(f"观察阶段: {int(self.observation_remaining) + 1}秒", True, YELLOW)
            obs_rect = obs_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
            self.screen.blit(obs_text, obs_rect)
            
            hint_text = INFO_FONT.render("记住守卫的巡逻路线！按空格键跳过", True, GRAY)
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, 90))
            self.screen.blit(hint_text, hint_rect)
        
        status_items = []
        if self.player.has_key:
            status_items.append(("钥匙", KEY_COLOR))
        if self.player.has_treasure:
            status_items.append(("宝物", TREASURE_COLOR))
        
        for i, (text, color) in enumerate(status_items):
            item_text = SMALL_FONT.render(text, True, color)
            self.screen.blit(item_text, (10, 40 + i * 20))
        
        if self.state == GameState.PLAYING and not self.player.has_treasure:
            hint = INFO_FONT.render("找到宝物后返回起点逃离！", True, GRAY)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
            self.screen.blit(hint, hint_rect)
        
        if self.state == GameState.PLAYING and self.player.has_treasure:
            hint = INFO_FONT.render("带着宝物返回绿色起点！", True, GREEN)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
            self.screen.blit(hint, hint_rect)
    
    def draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = TITLE_FONT.render("游戏暂停", True, YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
        hint_text = INFO_FONT.render("按 ESC 继续游戏", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(hint_text, hint_rect)
    
    def draw_win(self):
        self.screen.fill(BLACK)
        
        win_text = TITLE_FONT.render("恭喜通关！", True, GREEN)
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(win_text, win_rect)
        
        sub_text = MENU_FONT.render("你成功完成了所有关卡！", True, YELLOW)
        sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(sub_text, sub_rect)
        
        hint_text = INFO_FONT.render("按 回车 或 空格 返回菜单", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(hint_text, hint_rect)
    
    def draw_lose(self):
        self.screen.fill(BLACK)
        
        lose_text = TITLE_FONT.render("被发现了！", True, RED)
        lose_rect = lose_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(lose_text, lose_rect)
        
        sub_text = MENU_FONT.render("任务失败", True, GRAY)
        sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(sub_text, sub_rect)
        
        hint_text = INFO_FONT.render("按 回车 或 空格 返回菜单", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(hint_text, hint_rect)
    
    def draw_level_complete(self):
        self.screen.fill(BLACK)
        
        complete_text = TITLE_FONT.render(f"关卡 {self.current_level} 完成！", True, GREEN)
        complete_rect = complete_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(complete_text, complete_rect)
        
        sub_text = MENU_FONT.render(f"还剩 {self.total_levels - self.current_level} 关", True, YELLOW)
        sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(sub_text, sub_rect)
        
        hint_text = INFO_FONT.render("按 回车 或 空格 进入下一关", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(hint_text, hint_rect)
    
    def is_wall(self, x, y):
        tile_x = int((x - self.map_offset[0]) / TILE_SIZE)
        tile_y = int((y - self.map_offset[1]) / TILE_SIZE)
        
        for door in self.game_map.doors:
            if door.x == tile_x and door.y == tile_y:
                if door.is_locked and not door.is_open:
                    return True
        
        return self.game_map.is_wall(tile_x, tile_y)
