from .entity import Entity
from .stats import Stats

class Actor(Entity):
    def __init__(self, x, y, char, name, stats: Stats):
        super().__init__(x, y, char, name)
        self.stats = stats

    def attack_target(self, other: "Actor"):
        damage = max(0, self.stats.attack - other.stats.defense)
        other.stats.take_damage(damage)
        return damage
