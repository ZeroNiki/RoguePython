from domain.entities.enemies.registry import ENEMY_TYPES


class EnemyFactory:
    """
    Экспорт из json
    """
    _type_map = {cls.name: cls for cls in ENEMY_TYPES}

    @classmethod
    def from_dict(cls, data):
        enemy_type_name = data["type"]

        enemy_type = cls._type_map.get(enemy_type_name)
        if not enemy_type:
            raise ValueError(f"Unknown enemy type: {enemy_type_name}")

        enemy = enemy_type.spawn(x=data["x"], y=data["y"])

        enemy.stats.hp = data["hp"]

        return enemy
