from domain.entities.enemies.AI.vampire_ai import vampire_take_turn
from domain.entities.enemy_type import EnemyType


class Vampire(EnemyType):
    name = "Vampire"
    char = "v"
    color = "RED"

    hp = 15
    attack = 5
    defense = 3
    strength = 10
    agility = 15
    hostility = 8

    first_strike_miss = True
    drain_hp = 3
    treasure = 50 

    @classmethod
    def init_ai(cls, enemy):
        from domain.entities.enemies.AI.ghost_ai import ghost_take_turn

        enemy.ai = vampire_take_turn
