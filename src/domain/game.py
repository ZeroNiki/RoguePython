import random
import math
from typing import List, Optional, Tuple
from .entities import (
    Character, Enemy, Item, ItemType, EnemyType,
    GameSession, Room
)


class CombatSystem:
    HIT_BASE_CHANCE = 50
    HIT_MODIFIER_PER_STAT = 2
    
    @staticmethod
    def calculate_hit_chance(attacker_dexterity: int, defender_dexterity: int) -> bool:
        dexterity_diff = attacker_dexterity - defender_dexterity
        hit_chance = CombatSystem.HIT_BASE_CHANCE + (dexterity_diff * CombatSystem.HIT_MODIFIER_PER_STAT)
        hit_chance = max(10, min(90, hit_chance))
        return random.randint(1, 100) <= hit_chance
    
    @staticmethod
    def calculate_damage(strength: int, weapon: Optional[Item] = None) -> int:
        base_damage = random.randint(1, max(1, strength // 2))
        if weapon and weapon.item_type == ItemType.WEAPON:
            base_damage += weapon.strength
        return max(1, base_damage)
    
    @staticmethod
    def calculate_treasure_drop(enemy: Enemy) -> int:
        base = enemy.hostility + enemy.strength + enemy.dexterity + (enemy.max_health // 10)
        return base + random.randint(0, base // 2)


class MovementSystem:
    @staticmethod
    def manhattan_distance(x1: int, y1: int, x2: int, y2: int) -> int:
        return abs(x1 - x2) + abs(y1 - y2)
    
    @staticmethod
    def get_direction_towards(from_x: int, from_y: int, to_x: int, to_y: int) -> Tuple[int, int]:
        dx = 0
        dy = 0
        
        if abs(to_x - from_x) > abs(to_y - from_y):
            dx = 1 if to_x > from_x else -1
        else:
            dy = 1 if to_y > from_y else -1
        
        return dx, dy


class GameEngine:
    def __init__(self):
        self.session = GameSession()
        self.combat = CombatSystem()
        self.movement = MovementSystem()
        self.last_message = ""
    
    def start_new_game(self):
        self.session = GameSession()
        self.session.character.health = 100
        self.session.character.max_health = 100
        self.session.character.strength = 10
        self.session.character.dexterity = 10
        self.session.character.current_weapon = None
        self.session.level = 1
    
    def player_move(self, dx: int, dy: int) -> bool:
        new_x = self.session.character.x + dx
        new_y = self.session.character.y + dy
        
        if not self._is_valid_position(new_x, new_y):
            return False
        
        enemy_at_pos = self._get_enemy_at(new_x, new_y)
        if enemy_at_pos:
            self._initiate_combat(self.session.character, enemy_at_pos)
            return True
        
        self._pick_up_items_at(new_x, new_y)
        
        self.session.character.x = new_x
        self.session.character.y = new_y
        self.session.cells_traveled += 1
        
        self._enemy_turn()
        
        return True
    
    def _is_valid_position(self, x: int, y: int) -> bool:
        if not self.session.current_level_map:
            return False
        
        height = len(self.session.current_level_map)
        width = len(self.session.current_level_map[0]) if height > 0 else 0
        
        if x < 0 or x >= width or y < 0 or y >= height:
            return False
        
        cell = self.session.current_level_map[y][x]
        return cell != 0
    
    def _get_enemy_at(self, x: int, y: int) -> Optional[Enemy]:
        for room in self.session.current_level_rooms:
            for enemy in room.enemies:
                if enemy.x == x and enemy.y == y:
                    return enemy
        return None
    
    def _pick_up_items_at(self, x: int, y: int):
        for room in self.session.current_level_rooms:
            items_to_remove = []
            for i, (item_x, item_y, item) in enumerate(room.items):
                if item_x == x and item_y == y:
                    if self.session.character.backpack.add_item(item):
                        items_to_remove.append(i)
                    else:
                        self.last_message = "Backpack full!"
            
            for i in reversed(items_to_remove):
                room.items.pop(i)
    
    def _initiate_combat(self, player: Character, enemy: Enemy) -> bool:
        if self.combat.calculate_hit_chance(player.dexterity, enemy.dexterity):
            damage = self.combat.calculate_damage(player.strength, player.current_weapon)
            enemy.take_damage(damage)
            self.session.hits_made += 1
            self.last_message = f"Hit! {damage} damage"
        else:
            self.session.hits_missed += 1
            self.last_message = "Missed!"
        
        if enemy.is_alive():
            if self.combat.calculate_hit_chance(enemy.dexterity, player.dexterity):
                damage = self.combat.calculate_damage(enemy.strength)
                player.take_damage(damage)
                self.last_message = f"Enemy hit! {damage} damage"
            else:
                self.last_message = "Enemy missed!"
        else:
            self._handle_enemy_defeat(player, enemy)
        
        return True
    
    def _handle_enemy_defeat(self, player: Character, enemy: Enemy):
        treasure = self.combat.calculate_treasure_drop(enemy)
        player.backpack.treasures += treasure
        self.session.treasure_collected += treasure
        self.session.enemies_defeated += 1
        self.last_message = f"Victory! +{treasure} gold"
    
    def use_food(self, index: int) -> bool:
        items = self.session.character.backpack.food
        if index < 0 or index >= len(items):
            return False
        
        item = items[index]
        self.session.character.heal(item.health)
        self.session.food_eaten += 1
        items.pop(index)
        self.last_message = f"Ate food. HP +{item.health}"
        self._enemy_turn()
        return True
    
    def use_elixir(self, index: int) -> bool:
        items = self.session.character.backpack.elixirs
        if index < 0 or index >= len(items):
            return False
        
        item = items[index]
        char = self.session.character
        
        effects = []
        if item.strength > 0:
            char.strength += item.strength
            effects.append(f"STR+{item.strength}")
        
        if item.dexterity > 0:
            char.dexterity += item.dexterity
            effects.append(f"DEX+{item.dexterity}")
        
        if item.max_health > 0:
            char.increase_max_health(item.max_health)
            effects.append(f"MaxHP+{item.max_health}")
        
        self.session.elixirs_used += 1
        items.pop(index)
        self.last_message = f"Elixir: {' '.join(effects)}"
        self._enemy_turn()
        return True
    
    def use_scroll(self, index: int) -> bool:
        items = self.session.character.backpack.scrolls
        if index < 0 or index >= len(items):
            return False
        
        item = items[index]
        char = self.session.character
        
        effects = []
        if item.strength > 0:
            char.strength += item.strength
            effects.append(f"STR+{item.strength}")
        
        if item.dexterity > 0:
            char.dexterity += item.dexterity
            effects.append(f"DEX+{item.dexterity}")
        
        if item.max_health > 0:
            char.increase_max_health(item.max_health)
            effects.append(f"MaxHP+{item.max_health}")
        
        self.session.scrolls_read += 1
        items.pop(index)
        self.last_message = f"Scroll: {' '.join(effects)}"
        self._enemy_turn()
        return True
    
    def equip_weapon(self, index: int) -> bool:
        weapons = self.session.character.backpack.weapons
        if index < 0 or index >= len(weapons):
            return False
        
        old_weapon = self.session.character.current_weapon
        new_weapon = weapons[index]
        
        if old_weapon:
            weapons[index] = old_weapon
        else:
            weapons.pop(index)
        
        self.session.character.current_weapon = new_weapon
        self.last_message = f"Equipped {new_weapon.name}"
        self._enemy_turn()
        return True
    
    def unequip_weapon(self) -> bool:
        if not self.session.character.current_weapon:
            return False
        
        weapon = self.session.character.current_weapon
        if self.session.character.backpack.add_item(weapon):
            self.session.character.current_weapon = None
            self.last_message = "Unequipped weapon"
            self._enemy_turn()
            return True
        else:
            self.last_message = "Backpack full!"
            return False
    
    def _enemy_turn(self):
        for room in self.session.current_level_rooms:
            for enemy in room.enemies[:]:
                if not enemy.is_alive():
                    continue
                
                dist = self.movement.manhattan_distance(
                    enemy.x, enemy.y,
                    self.session.character.x, self.session.character.y
                )
                
                if dist <= enemy.hostility:
                    enemy.is_pursuing = True
                
                if enemy.is_pursuing:
                    self._move_enemy_towards_player(enemy, room)
                else:
                    self._move_enemy_random(enemy, room)
                
                if enemy.x == self.session.character.x and enemy.y == self.session.character.y:
                    self._initiate_combat(self.session.character, enemy)
                
                if not enemy.is_alive():
                    room.enemies.remove(enemy)
    
    def _move_enemy_towards_player(self, enemy: Enemy, room: Room):
        player = self.session.character
        dx, dy = self.movement.get_direction_towards(
            enemy.x, enemy.y,
            player.x, player.y
        )
        
        if enemy.enemy_type == EnemyType.OGRE:
            dx *= 2
            dy *= 2
        
        new_x = enemy.x + dx
        new_y = enemy.y + dy
        
        if self._is_valid_position(new_x, new_y):
            enemy.x = new_x
            enemy.y = new_y
    
    def _move_enemy_random(self, enemy: Enemy, room: Room):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            new_x = enemy.x + dx
            new_y = enemy.y + dy
            
            if room.contains_position(new_x, new_y) and self._is_valid_position(new_x, new_y):
                enemy.x = new_x
                enemy.y = new_y
                return
    
    def is_game_over(self) -> bool:
        return not self.session.character.is_alive()
    
    def is_level_completed(self) -> bool:
        for room in self.session.current_level_rooms:
            if room.is_end and room.contains_position(
                self.session.character.x,
                self.session.character.y
            ):
                return True
        return False
    
    def get_player_health_percent(self) -> int:
        if self.session.character.max_health <= 0:
            return 0
        return int((self.session.character.health / self.session.character.max_health) * 100)
    
    def get_stats_summary(self) -> dict:
        return {
            'level': self.session.level,
            'treasure': self.session.treasure_collected,
            'enemies_defeated': self.session.enemies_defeated,
            'food_eaten': self.session.food_eaten,
            'elixirs_used': self.session.elixirs_used,
            'scrolls_read': self.session.scrolls_read,
            'hits_made': self.session.hits_made,
            'hits_missed': self.session.hits_missed,
            'cells_traveled': self.session.cells_traveled,
            'accuracy': self._calculate_accuracy(),
        }
    
    def _calculate_accuracy(self) -> float:
        total_hits = self.session.hits_made + self.session.hits_missed
        if total_hits == 0:
            return 0.0
        return (self.session.hits_made / total_hits) * 100