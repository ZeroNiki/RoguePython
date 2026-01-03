from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import random


class ItemType(Enum):
    TREASURE = "treasure"
    FOOD = "food"
    ELIXIR = "elixir"
    SCROLL = "scroll"
    WEAPON = "weapon"


class EnemyType(Enum):
    ZOMBIE = "zombie"
    VAMPIRE = "vampire"
    GHOST = "ghost"
    OGRE = "ogre"
    MAGE_SERPENT = "mage_serpent"


@dataclass
class Item:
    item_type: ItemType
    name: str = ""
    health: int = 0
    max_health: int = 0
    dexterity: int = 0
    strength: int = 0
    cost: int = 0
    
    def __post_init__(self):
        if not self.name:
            if self.item_type == ItemType.TREASURE:
                self.name = f"Gold ({self.cost})"
            elif self.item_type == ItemType.FOOD:
                self.name = f"Food (HP+{self.health})"
            elif self.item_type == ItemType.ELIXIR:
                self.name = "Elixir"
            elif self.item_type == ItemType.SCROLL:
                self.name = "Scroll"
            elif self.item_type == ItemType.WEAPON:
                self.name = f"Weapon (STR+{self.strength})"
    
    def to_dict(self) -> dict:
        return {
            'item_type': self.item_type.value,
            'name': self.name,
            'health': self.health,
            'max_health': self.max_health,
            'dexterity': self.dexterity,
            'strength': self.strength,
            'cost': self.cost,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            item_type=ItemType(data['item_type']),
            name=data['name'],
            health=data['health'],
            max_health=data['max_health'],
            dexterity=data['dexterity'],
            strength=data['strength'],
            cost=data['cost'],
        )


@dataclass
class Backpack:
    treasures: int = 0
    food: List[Item] = field(default_factory=list)
    elixirs: List[Item] = field(default_factory=list)
    scrolls: List[Item] = field(default_factory=list)
    weapons: List[Item] = field(default_factory=list)
    
    MAX_ITEMS_PER_TYPE = 9
    
    def add_item(self, item: Item) -> bool:
        if item.item_type == ItemType.TREASURE:
            self.treasures += item.cost
            return True
        elif item.item_type == ItemType.FOOD and len(self.food) < self.MAX_ITEMS_PER_TYPE:
            self.food.append(item)
            return True
        elif item.item_type == ItemType.ELIXIR and len(self.elixirs) < self.MAX_ITEMS_PER_TYPE:
            self.elixirs.append(item)
            return True
        elif item.item_type == ItemType.SCROLL and len(self.scrolls) < self.MAX_ITEMS_PER_TYPE:
            self.scrolls.append(item)
            return True
        elif item.item_type == ItemType.WEAPON and len(self.weapons) < self.MAX_ITEMS_PER_TYPE:
            self.weapons.append(item)
            return True
        return False
    
    def get_items_by_type(self, item_type: ItemType) -> List[Item]:
        if item_type == ItemType.FOOD:
            return self.food
        elif item_type == ItemType.ELIXIR:
            return self.elixirs
        elif item_type == ItemType.SCROLL:
            return self.scrolls
        elif item_type == ItemType.WEAPON:
            return self.weapons
        return []
    
    def to_dict(self) -> dict:
        return {
            'treasures': self.treasures,
            'food': [item.to_dict() for item in self.food],
            'elixirs': [item.to_dict() for item in self.elixirs],
            'scrolls': [item.to_dict() for item in self.scrolls],
            'weapons': [item.to_dict() for item in self.weapons],
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        backpack = cls(treasures=data['treasures'])
        backpack.food = [Item.from_dict(d) for d in data.get('food', [])]
        backpack.elixirs = [Item.from_dict(d) for d in data.get('elixirs', [])]
        backpack.scrolls = [Item.from_dict(d) for d in data.get('scrolls', [])]
        backpack.weapons = [Item.from_dict(d) for d in data.get('weapons', [])]
        return backpack


@dataclass
class Character:
    max_health: int = 100
    health: int = 100
    dexterity: int = 10
    strength: int = 10
    current_weapon: Optional[Item] = None
    backpack: Backpack = field(default_factory=Backpack)
    x: int = 0
    y: int = 0
    
    def take_damage(self, damage: int):
        self.health = max(0, self.health - damage)
    
    def heal(self, amount: int):
        self.health = min(self.max_health, self.health + amount)
    
    def increase_max_health(self, amount: int):
        self.max_health += amount
        self.health += amount
    
    def is_alive(self) -> bool:
        return self.health > 0
    
    def to_dict(self) -> dict:
        return {
            'max_health': self.max_health,
            'health': self.health,
            'dexterity': self.dexterity,
            'strength': self.strength,
            'current_weapon': self.current_weapon.to_dict() if self.current_weapon else None,
            'backpack': self.backpack.to_dict(),
            'x': self.x,
            'y': self.y,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        char = cls(
            max_health=data['max_health'],
            health=data['health'],
            dexterity=data['dexterity'],
            strength=data['strength'],
            x=data['x'],
            y=data['y'],
        )
        if data['current_weapon']:
            char.current_weapon = Item.from_dict(data['current_weapon'])
        char.backpack = Backpack.from_dict(data['backpack'])
        return char


@dataclass
class Enemy:
    enemy_type: EnemyType
    health: int
    max_health: int
    dexterity: int
    strength: int
    hostility: int
    x: int = 0
    y: int = 0
    is_pursuing: bool = False
    
    def take_damage(self, damage: int):
        self.health = max(0, self.health - damage)
    
    def is_alive(self) -> bool:
        return self.health > 0
    
    def to_dict(self) -> dict:
        return {
            'enemy_type': self.enemy_type.value,
            'health': self.health,
            'max_health': self.max_health,
            'dexterity': self.dexterity,
            'strength': self.strength,
            'hostility': self.hostility,
            'x': self.x,
            'y': self.y,
            'is_pursuing': self.is_pursuing,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            enemy_type=EnemyType(data['enemy_type']),
            health=data['health'],
            max_health=data['max_health'],
            dexterity=data['dexterity'],
            strength=data['strength'],
            hostility=data['hostility'],
            x=data['x'],
            y=data['y'],
            is_pursuing=data['is_pursuing'],
        )


@dataclass
class Room:
    x: int
    y: int
    width: int
    height: int
    is_start: bool = False
    is_end: bool = False
    visited: bool = False
    enemies: List[Enemy] = field(default_factory=list)
    items: List[Tuple[int, int, Item]] = field(default_factory=list)
    
    def contains_position(self, x: int, y: int) -> bool:
        return self.x <= x < self.x + self.width and self.y <= y < self.y + self.height
    
    def get_center(self) -> Tuple[int, int]:
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    def to_dict(self) -> dict:
        return {
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'is_start': self.is_start,
            'is_end': self.is_end,
            'visited': self.visited,
            'enemies': [enemy.to_dict() for enemy in self.enemies],
            'items': [(x, y, item.to_dict()) for x, y, item in self.items],
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        room = cls(
            x=data['x'],
            y=data['y'],
            width=data['width'],
            height=data['height'],
            is_start=data['is_start'],
            is_end=data['is_end'],
            visited=data['visited'],
        )
        room.enemies = [Enemy.from_dict(e) for e in data['enemies']]
        room.items = [(x, y, Item.from_dict(item)) for x, y, item in data['items']]
        return room


@dataclass
class GameSession:
    level: int = 1
    treasure_collected: int = 0
    enemies_defeated: int = 0
    food_eaten: int = 0
    elixirs_used: int = 0
    scrolls_read: int = 0
    hits_made: int = 0
    hits_missed: int = 0
    cells_traveled: int = 0
    
    character: Character = field(default_factory=Character)
    current_level_rooms: List[Room] = field(default_factory=list)
    current_level_map: List[List[int]] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            'level': self.level,
            'treasure_collected': self.treasure_collected,
            'enemies_defeated': self.enemies_defeated,
            'food_eaten': self.food_eaten,
            'elixirs_used': self.elixirs_used,
            'scrolls_read': self.scrolls_read,
            'hits_made': self.hits_made,
            'hits_missed': self.hits_missed,
            'cells_traveled': self.cells_traveled,
            'character': self.character.to_dict(),
            'current_level_rooms': [room.to_dict() for room in self.current_level_rooms],
            'current_level_map': self.current_level_map,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        session = cls(
            level=data['level'],
            treasure_collected=data['treasure_collected'],
            enemies_defeated=data['enemies_defeated'],
            food_eaten=data['food_eaten'],
            elixirs_used=data['elixirs_used'],
            scrolls_read=data['scrolls_read'],
            hits_made=data['hits_made'],
            hits_missed=data['hits_missed'],
            cells_traveled=data['cells_traveled'],
        )
        session.character = Character.from_dict(data['character'])
        session.current_level_rooms = [Room.from_dict(r) for r in data['current_level_rooms']]
        session.current_level_map = data['current_level_map']
        return session