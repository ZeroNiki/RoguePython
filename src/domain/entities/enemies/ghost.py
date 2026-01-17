from domain.entities.enemy_type import EnemyType


class Ghost(EnemyType):
    name = "Ghost"
    char = "g"
    color = "WHITE"

    hp = 5
    attack = 1
    defense = 0
    strength = 3
    agility = 10
    hostility = 2
    treasure = 5

    min_floor = 3
    max_floor = 10 
    spawn_weight = 3
    danger_const = 2

    @classmethod
    def init_ai(cls, enemy):
        from domain.entities.enemies.AI.ghost_ai import ghost_take_turn

        enemy.ai = ghost_take_turn
        enemy.invisible = True
