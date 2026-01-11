from domain.entities.enemies.AI.ogr_ai import ogr_take_turn
from domain.entities.enemy_type import EnemyType


class Ogr(EnemyType):
    name = "Ogr"
    char = "O"
    color = "YELLOW"

    hp = 30
    attack = 6
    defense = 2

    strength = 15
    agility = 2

    hostility = 5
    treasure = 25

    @classmethod
    def init_ai(cls, enemy):
        enemy.ai = ogr_take_turn
        enemy.resting = False
