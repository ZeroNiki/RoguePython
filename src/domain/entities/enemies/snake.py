from domain.entities.enemies.AI.snake_ai import snake_mage_take_turn
from domain.entities.enemy_type import EnemyType


class SnakeMage(EnemyType):
    name = "Snake Mage"
    char = "s"
    color = "WHITE"

    hp = 12
    attack = 4
    defense = 2

    strength = 8
    agility = 20
    hostility = 9

    sleep_chance = 0.3
    treasure = 35

    min_floor = 10 
    max_floor = 21 
    spawn_weight = 1 
    danger_const = 6 

    @classmethod
    def init_ai(cls, enemy):
        enemy.ai = snake_mage_take_turn
        enemy.diagonal_dir = (1, 1)
