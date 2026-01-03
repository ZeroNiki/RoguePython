from typing import Dict
from .level import Level

class LevelManager:
    def __init__(self, generator) -> None:
        self.generator = generator
        self.levels: Dict[int, Level] = {}
        self.current_floor = 1

    def get_current_level(self):
        return self.levels[self.current_floor]

    def generate_if_not_exists(self, floor):
        if floor not in self.levels:
            self.levels[floor] = self.generator.generate_level()

    def go_down(self):
        self.current_floor += 1
        self.generate_if_not_exists(self.current_floor)
        return self.get_current_level()

    def go_up(self):
        if self.current_floor == 1:
            return self.get_current_level()
        self.current_floor -= 1
        return self.get_current_level()
