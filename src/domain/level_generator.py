import random
from typing import List, Tuple
from .entities import Room, Enemy, Item, ItemType, EnemyType


class LevelGenerator:
    GRID_COLS = 3
    GRID_ROWS = 3
    CELL_WIDTH = 50
    CELL_HEIGHT = 40
    
    MIN_ROOM_WIDTH = 5
    MIN_ROOM_HEIGHT = 5
    MAX_ROOM_WIDTH = 12
    MAX_ROOM_HEIGHT = 12
    
    LEVEL_WIDTH = 200
    LEVEL_HEIGHT = 150
    
    def __init__(self, level_index: int):
        self.level_index = level_index
        self.difficulty_multiplier = 1.0 + (level_index - 1) * 0.15
    
    def generate_level(self) -> Tuple[List[Room], List[List[int]]]:
        rooms = self._generate_rooms()
        level_map = self._create_level_map(rooms)
        
        rooms[0].is_start = True
        rooms[-1].is_end = True
        
        self._populate_rooms(rooms)
        
        return rooms, level_map
    
    def _generate_rooms(self) -> List[Room]:
        rooms = []
        
        for grid_y in range(self.GRID_ROWS):
            for grid_x in range(self.GRID_COLS):
                room_width = random.randint(
                    self.MIN_ROOM_WIDTH,
                    self.MAX_ROOM_WIDTH
                )
                room_height = random.randint(
                    self.MIN_ROOM_HEIGHT,
                    self.MAX_ROOM_HEIGHT
                )
                
                cell_x = grid_x * self.CELL_WIDTH
                cell_y = grid_y * self.CELL_HEIGHT
                
                room_x = cell_x + random.randint(0, max(0, self.CELL_WIDTH - room_width))
                room_y = cell_y + random.randint(0, max(0, self.CELL_HEIGHT - room_height))
                
                room_x = min(room_x, self.LEVEL_WIDTH - room_width)
                room_y = min(room_y, self.LEVEL_HEIGHT - room_height)
                
                room = Room(
                    x=room_x,
                    y=room_y,
                    width=room_width,
                    height=room_height
                )
                rooms.append(room)
        
        return rooms
    
    def _create_level_map(self, rooms: List[Room]) -> List[List[int]]:
        level_map = [[0] * self.LEVEL_WIDTH for _ in range(self.LEVEL_HEIGHT)]
        
        for room in rooms:
            for y in range(room.y, min(room.y + room.height, self.LEVEL_HEIGHT)):
                for x in range(room.x, min(room.x + room.width, self.LEVEL_WIDTH)):
                    level_map[y][x] = 1
        
        for i in range(len(rooms) - 1):
            self._create_corridor(rooms[i], rooms[i + 1], level_map)
        
        return level_map
    
    def _create_corridor(self, room1: Room, room2: Room, level_map: List[List[int]]):
        x1, y1 = room1.get_center()
        x2, y2 = room2.get_center()
        
        start_x = min(x1, x2)
        end_x = max(x1, x2)
        for x in range(start_x, end_x + 1):
            if 0 <= x < self.LEVEL_WIDTH and 0 <= y1 < self.LEVEL_HEIGHT:
                level_map[y1][x] = 2
        
        start_y = min(y1, y2)
        end_y = max(y1, y2)
        for y in range(start_y, end_y + 1):
            if 0 <= x2 < self.LEVEL_WIDTH and 0 <= y < self.LEVEL_HEIGHT:
                level_map[y][x2] = 2
    
    def _populate_rooms(self, rooms: List[Room]):
        for room in rooms:
            if room.is_start or room.is_end:
                continue
            
            self._add_enemies_to_room(room)
            self._add_items_to_room(room)
    
    def _add_enemies_to_room(self, room: Room):
        enemy_count = int(1 + self.level_index * 0.3 + random.randint(0, 2))
        
        for _ in range(enemy_count):
            enemy = self._create_random_enemy()
            enemy.x = random.randint(room.x + 1, room.x + room.width - 2)
            enemy.y = random.randint(room.y + 1, room.y + room.height - 2)
            room.enemies.append(enemy)
    
    def _add_items_to_room(self, room: Room):
        item_count = random.randint(1, 3)
        
        for _ in range(item_count):
            item = self._create_random_item()
            item_x = random.randint(room.x + 1, room.x + room.width - 2)
            item_y = random.randint(room.y + 1, room.y + room.height - 2)
            room.items.append((item_x, item_y, item))
    
    def _create_random_enemy(self) -> Enemy:
        enemy_type = random.choice(list(EnemyType))
        
        health_base = int(30 * self.difficulty_multiplier)
        strength_base = int(5 * self.difficulty_multiplier)
        dexterity_base = int(5 * self.difficulty_multiplier)
        
        enemy_stats = {
            EnemyType.ZOMBIE: {
                'health': int(health_base * 1.5),
                'dexterity': int(dexterity_base * 0.5),
                'strength': strength_base,
                'hostility': 3
            },
            EnemyType.VAMPIRE: {
                'health': int(health_base * 1.2),
                'dexterity': int(dexterity_base * 1.5),
                'strength': strength_base,
                'hostility': 4
            },
            EnemyType.GHOST: {
                'health': int(health_base * 0.6),
                'dexterity': int(dexterity_base * 1.5),
                'strength': int(strength_base * 0.5),
                'hostility': 2
            },
            EnemyType.OGRE: {
                'health': int(health_base * 2),
                'dexterity': int(dexterity_base * 0.3),
                'strength': int(strength_base * 2),
                'hostility': 3
            },
            EnemyType.MAGE_SERPENT: {
                'health': int(health_base * 1.3),
                'dexterity': int(dexterity_base * 2),
                'strength': strength_base,
                'hostility': 5
            }
        }
        
        stats = enemy_stats[enemy_type]
        return Enemy(
            enemy_type=enemy_type,
            health=stats['health'],
            max_health=stats['health'],
            dexterity=stats['dexterity'],
            strength=stats['strength'],
            hostility=stats['hostility']
        )
    
    def _create_random_item(self) -> Item:
        item_weights = {
            ItemType.TREASURE: 10,
            ItemType.FOOD: 30,
            ItemType.ELIXIR: 20,
            ItemType.SCROLL: 15,
            ItemType.WEAPON: 10
        }
        
        item_type = random.choices(
            list(item_weights.keys()),
            weights=list(item_weights.values())
        )[0]
        
        if item_type == ItemType.TREASURE:
            return Item(ItemType.TREASURE, cost=random.randint(10, 50))
        elif item_type == ItemType.FOOD:
            return Item(ItemType.FOOD, health=random.randint(10, 30))
        elif item_type == ItemType.ELIXIR:
            return Item(
                ItemType.ELIXIR,
                strength=random.randint(1, 3) if random.random() > 0.5 else 0,
                dexterity=random.randint(1, 2) if random.random() > 0.5 else 0,
                max_health=random.randint(1, 2) if random.random() > 0.5 else 0
            )
        elif item_type == ItemType.SCROLL:
            return Item(
                ItemType.SCROLL,
                strength=random.randint(1, 2),
                dexterity=random.randint(0, 1),
                max_health=random.randint(0, 1)
            )
        else:
            return Item(ItemType.WEAPON, strength=random.randint(2, 5))