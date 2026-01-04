from .stats import Stats
from .actor import Actor


class Player(Actor):
    def __init__(self, x=0, y=0):
        stats = Stats(
            hp=20,
            attack=5,
            defense=2
        )
        super().__init__(x, y, "@", "Player", stats)
