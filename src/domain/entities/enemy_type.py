from .enemy import Enemy
from .stats import Stats


class EnemyType:
    """
    Шаблон врага. Используется генератором уровней. Прописываются базовые характеристики и используется при spawn
    """

    name = "Enemy"
    char = "?"
    color = "WHITE"

    hp = 10
    attack = 3
    defense = 1
    strength = 5
    agility = 5

    hostility = 5

    @classmethod
    def spawn(cls, x, y) -> Enemy:
        stats = Stats(hp=cls.hp, attack=cls.attack, defense=cls.defense)

        enemy = Enemy(
            x=x, y=y, name=cls.name, color=cls.color, char=cls.char, stats=stats
        )

        enemy.type = cls
        enemy.treasure_value = getattr(cls, "treasure", 0)
        enemy.strength = cls.strength
        enemy.agility = cls.agility

        cls.init_ai(enemy)
        return enemy

    @classmethod
    def init_ai(cls, enemy):
        enemy.ai = None
