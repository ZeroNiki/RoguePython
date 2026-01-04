from .actor import Actor 
from .stats import Stats

class Enemy(Actor):
    def __init__(self, x, y, name="Goblin") -> None:
        stats = Stats(
            hp=10,
            attack=3,
            defense=1
        )
        super().__init__(x, y, "g", name, stats)
