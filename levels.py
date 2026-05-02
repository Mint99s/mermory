# -*- coding: utf-8 -*-
from config import TILE_SIZE


class LevelManager:
    @staticmethod
    def get_level(level_num):
        levels = [
            LevelManager._create_level_1(),
            LevelManager._create_level_2(),
            LevelManager._create_level_3(),
            LevelManager._create_level_4(),
            LevelManager._create_level_5(),
            LevelManager._create_level_6(),
        ]
        
        if 1 <= level_num <= len(levels):
            return levels[level_num - 1]
        return levels[-1]
    
    @staticmethod
    def get_total_levels():
        return 6
    
    @staticmethod
    def _create_level_1():
        map_width = 15
        map_height = 12
        
        walls = []
        for x in range(3, 7):
            walls.append((x, 4))
        for x in range(8, 12):
            walls.append((x, 7))
        for y in range(2, 5):
            walls.append((10, y))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [],
            'player_start': (2, 2),
            'treasure_pos': (12, 9),
            'key_pos': None,
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (7, 5),
                    'patrol_points': [(7, 2), (12, 2), (12, 5), (7, 5)]
                }
            ],
            'description': '第1关：入门训练'
        }
    
    @staticmethod
    def _create_level_2():
        map_width = 16
        map_height = 13
        
        walls = []
        for x in range(4, 8):
            walls.append((x, 3))
        for x in range(8, 12):
            walls.append((x, 6))
        for x in range(4, 10):
            walls.append((x, 9))
        for y in range(4, 8):
            walls.append((12, y))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [],
            'player_start': (2, 2),
            'treasure_pos': (13, 10),
            'key_pos': None,
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (6, 5),
                    'patrol_points': [(3, 5), (6, 5), (6, 8), (3, 8)]
                },
                {
                    'start_pos': (10, 4),
                    'patrol_points': [(10, 2), (10, 7), (14, 7), (14, 2)]
                }
            ],
            'description': '第2关：双重守卫'
        }
    
    @staticmethod
    def _create_level_3():
        map_width = 17
        map_height = 14
        
        walls = []
        for x in range(3, 8):
            walls.append((x, 4))
        for x in range(9, 14):
            walls.append((x, 4))
        for y in range(5, 9):
            walls.append((8, y))
        for x in range(3, 8):
            walls.append((x, 9))
        for x in range(9, 14):
            walls.append((x, 9))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [(8, 7, True)],
            'player_start': (2, 2),
            'treasure_pos': (14, 11),
            'key_pos': (5, 7),
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (5, 2),
                    'patrol_points': [(3, 2), (7, 2), (7, 3), (3, 3)]
                },
                {
                    'start_pos': (11, 6),
                    'patrol_points': [(10, 5), (14, 5), (14, 8), (10, 8)]
                },
                {
                    'start_pos': (5, 11),
                    'patrol_points': [(3, 10), (7, 10), (7, 12), (3, 12)]
                }
            ],
            'description': '第3关：钥匙与门'
        }
    
    @staticmethod
    def _create_level_4():
        map_width = 18
        map_height = 15
        
        walls = []
        for x in range(3, 10):
            walls.append((x, 3))
        for x in range(3, 6):
            walls.append((x, 6))
        for x in range(8, 15):
            walls.append((x, 6))
        for y in range(3, 7):
            walls.append((10, y))
        for y in range(7, 11):
            walls.append((6, y))
        for x in range(10, 15):
            walls.append((x, 10))
        for y in range(10, 13):
            walls.append((14, y))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [(6, 9, True), (10, 5, False)],
            'player_start': (2, 2),
            'treasure_pos': (15, 12),
            'key_pos': (12, 4),
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (7, 2),
                    'patrol_points': [(4, 2), (9, 2), (9, 2), (4, 2)]
                },
                {
                    'start_pos': (3, 8),
                    'patrol_points': [(2, 7), (5, 7), (5, 9), (2, 9)]
                },
                {
                    'start_pos': (12, 7),
                    'patrol_points': [(11, 7), (16, 7), (16, 9), (11, 9)]
                },
                {
                    'start_pos': (8, 12),
                    'patrol_points': [(7, 11), (13, 11), (13, 13), (7, 13)]
                }
            ],
            'description': '第4关：迷宫追踪'
        }
    
    @staticmethod
    def _create_level_5():
        map_width = 19
        map_height = 16
        
        walls = []
        for x in range(2, 7):
            walls.append((x, 3))
        for x in range(9, 14):
            walls.append((x, 3))
        for y in range(3, 7):
            walls.append((7, y))
        for y in range(3, 7):
            walls.append((14, y))
        for x in range(2, 7):
            walls.append((x, 7))
        for x in range(9, 14):
            walls.append((x, 7))
        for x in range(2, 7):
            walls.append((x, 10))
        for x in range(9, 17):
            walls.append((x, 10))
        for y in range(7, 11):
            walls.append((7, y))
        for y in range(10, 14):
            walls.append((14, y))
        for x in range(2, 14):
            walls.append((x, 13))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [(7, 6, True), (14, 9, True)],
            'player_start': (2, 2),
            'treasure_pos': (16, 14),
            'key_pos': (4, 5),
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (4, 2),
                    'patrol_points': [(3, 2), (6, 2), (6, 2), (3, 2)]
                },
                {
                    'start_pos': (11, 2),
                    'patrol_points': [(10, 2), (13, 2), (13, 2), (10, 2)]
                },
                {
                    'start_pos': (4, 5),
                    'patrol_points': [(3, 4), (6, 4), (6, 6), (3, 6)]
                },
                {
                    'start_pos': (11, 5),
                    'patrol_points': [(10, 4), (13, 4), (13, 6), (10, 6)]
                },
                {
                    'start_pos': (4, 8),
                    'patrol_points': [(3, 8), (6, 8), (6, 9), (3, 9)]
                },
                {
                    'start_pos': (11, 8),
                    'patrol_points': [(8, 8), (13, 8), (13, 9), (8, 9)]
                }
            ],
            'description': '第5关：重重包围'
        }
    
    @staticmethod
    def _create_level_6():
        map_width = 20
        map_height = 17
        
        walls = []
        for x in range(3, 8):
            walls.append((x, 3))
        for x in range(10, 17):
            walls.append((x, 3))
        for y in range(3, 7):
            walls.append((8, y))
        for y in range(3, 7):
            walls.append((17, y))
        for x in range(3, 8):
            walls.append((x, 7))
        for x in range(10, 17):
            walls.append((x, 7))
        for x in range(3, 6):
            walls.append((x, 10))
        for x in range(8, 17):
            walls.append((x, 10))
        for y in range(7, 11):
            walls.append((6, y))
        for y in range(10, 14):
            walls.append((17, y))
        for x in range(3, 8):
            walls.append((x, 13))
        for x in range(10, 17):
            walls.append((x, 13))
        for y in range(13, 15):
            walls.append((8, y))
        
        return {
            'map_width': map_width,
            'map_height': map_height,
            'walls': walls,
            'doors': [(8, 6, True), (6, 9, True), (17, 9, True), (8, 12, False)],
            'player_start': (2, 2),
            'treasure_pos': (17, 14),
            'key_pos': (4, 5),
            'exit_pos': (2, 2),
            'guards': [
                {
                    'start_pos': (5, 2),
                    'patrol_points': [(4, 2), (7, 2), (7, 2), (4, 2)]
                },
                {
                    'start_pos': (13, 2),
                    'patrol_points': [(11, 2), (16, 2), (16, 2), (11, 2)]
                },
                {
                    'start_pos': (5, 5),
                    'patrol_points': [(4, 4), (7, 4), (7, 6), (4, 6)]
                },
                {
                    'start_pos': (13, 5),
                    'patrol_points': [(11, 4), (16, 4), (16, 6), (11, 6)]
                },
                {
                    'start_pos': (4, 8),
                    'patrol_points': [(3, 8), (5, 8), (5, 9), (3, 9)]
                },
                {
                    'start_pos': (12, 8),
                    'patrol_points': [(9, 8), (16, 8), (16, 9), (9, 9)]
                },
                {
                    'start_pos': (5, 11),
                    'patrol_points': [(4, 11), (5, 11), (5, 12), (4, 12)]
                },
                {
                    'start_pos': (13, 11),
                    'patrol_points': [(11, 11), (16, 11), (16, 12), (11, 12)]
                }
            ],
            'description': '第6关：终极挑战'
        }
