from dataclasses import dataclass, field
from typing import Tuple, Optional
import random
import curses
from .entity import Entity

@dataclass
class Enemy(Entity):
    enemy_type: str = "goblin"
    level: int = 1
    exp_reward: int = 50
    gold_reward: int = 10
    
    strength: int = 5
    defense: int = 2
    vision_range: int = 8
    
    is_aware: bool = False
    target_pos: Optional[Tuple[int, int]] = None
    
    def __init__(self, x: int, y: int, enemy_type: str = "goblin", level: int = 1):
        self.enemy_type = enemy_type
        self.level = level
        
        enemy_data = self._get_enemy_data(enemy_type, level)
        
        super().__init__(
            x=x,
            y=y,
            char=enemy_data["char"],
            color=enemy_data["color"],
            name=enemy_data["name"],
            hp=enemy_data["hp"],
            max_hp=enemy_data["hp"]
        )
        
        self.strength = enemy_data["strength"]
        self.defense = enemy_data["defense"]
        self.exp_reward = enemy_data["exp_reward"]
        self.gold_reward = enemy_data["gold_reward"]
        self.vision_range = enemy_data["vision_range"]
        
        self.is_aware = False
        self.target_pos = None
    
    @staticmethod
    def _get_enemy_data(enemy_type: str, level: int) -> dict:
        enemies = {
            "goblin": {
                "char": "g",
                "color": curses.COLOR_GREEN,
                "name": "Goblin",
                "hp": 5 + level * 2,
                "strength": 4 + level,
                "defense": 1 + level // 2,
                "exp_reward": 30 + level * 10,
                "gold_reward": 5 + level * 5,
                "vision_range": 7
            },
            "orc": {
                "char": "o",
                "color": curses.COLOR_RED,
                "name": "Orc",
                "hp": 12 + level * 3,
                "strength": 8 + level * 2,
                "defense": 3 + level,
                "exp_reward": 80 + level * 20,
                "gold_reward": 20 + level * 10,
                "vision_range": 8
            },
            "skeleton": {
                "char": "s",
                "color": curses.COLOR_WHITE,
                "name": "Skeleton",
                "hp": 8 + level * 2,
                "strength": 6 + level,
                "defense": 2 + level // 2,
                "exp_reward": 50 + level * 15,
                "gold_reward": 15 + level * 5,
                "vision_range": 9
            },
            "troll": {
                "char": "T",
                "color": curses.COLOR_YELLOW,
                "name": "Troll",
                "hp": 20 + level * 4,
                "strength": 10 + level * 2,
                "defense": 4 + level,
                "exp_reward": 150 + level * 30,
                "gold_reward": 50 + level * 20,
                "vision_range": 6
            }
        }
        
        return enemies.get(enemy_type, enemies["goblin"])
    
    def calculate_damage(self) -> int:
        return self.strength + random.randint(1, 4)
    
    def calculate_defense(self) -> int:
        return self.defense
    
    def can_see_target(self, player_x: int, player_y: int) -> bool:
        distance = abs(self.x - player_x) + abs(self.y - player_y)
        return distance <= self.vision_range
    
    def update_ai(self, player_x: int, player_y: int, obstacles: list) -> Tuple[int, int]:
        if self.can_see_target(player_x, player_y):
            self.is_aware = True
            self.target_pos = (player_x, player_y)
        else:
            self.is_aware = False
            self.target_pos = None
        
        if self.is_aware and self.target_pos:
            return self._move_towards(player_x, player_y, obstacles)
        else:
            return self._random_move(obstacles)
    
    def _move_towards(self, target_x: int, target_y: int, obstacles: list) -> Tuple[int, int]:
        possible_moves = []
        
        if self.x < target_x:
            possible_moves.append((1, 0))
        elif self.x > target_x:
            possible_moves.append((-1, 0))
        
        if self.y < target_y:
            possible_moves.append((0, 1))
        elif self.y > target_y:
            possible_moves.append((0, -1))
        
        if not possible_moves:
            return (0, 0)
        
        dx, dy = random.choice(possible_moves)
        
        new_x, new_y = self.x + dx, self.y + dy
        if (new_x, new_y) in obstacles:
            return (0, 0)
        
        return (dx, dy)
    
    def _random_move(self, obstacles: list) -> Tuple[int, int]:
        moves = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]
        random.shuffle(moves)
        
        for dx, dy in moves:
            new_x, new_y = self.x + dx, self.y + dy
            if (new_x, new_y) not in obstacles:
                return (dx, dy)
        
        return (0, 0)
    
    def get_stats(self) -> dict:
        return {
            "name": self.name,
            "type": self.enemy_type,
            "level": self.level,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "strength": self.strength,
            "defense": self.defense,
            "exp_reward": self.exp_reward,
            "gold_reward": self.gold_reward,
            "is_aware": self.is_aware
        }