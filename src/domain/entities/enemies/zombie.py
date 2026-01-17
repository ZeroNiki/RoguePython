from domain.entities.enemy_type import EnemyType


class Zombie(EnemyType):
    name = "Zombie"
    char = "z"
    color = "GREEN"

    hp = 20
    attack = 4
    defense = 1

    strength = 6
    agility = 2
    treasure = 10

    min_floor = 1 
    max_floor = 6 
    spawn_weight = 5 
    danger_const = 1 
