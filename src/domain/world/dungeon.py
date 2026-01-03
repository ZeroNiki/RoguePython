from .level import Level
import random

class Dungeon:
    def __init__(self, floors=3, w=60, h=25) -> None:
        self.levels = []
        self.current_floor = 0

        for _ in range(floors):
            self.levels.append(Level(w, h))


    def get_current_level(self):
        return self.levels[self.current_floor]
