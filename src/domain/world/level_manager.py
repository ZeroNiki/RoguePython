from typing import Dict
from .level import Level

class LevelManager:
    def __init__(self, generator, start_floor) -> None:
        self.generator = generator
        self.levels: Dict[int, Level] = {}
        self.current_floor = start_floor 
        self.generate_if_not_exists(self.current_floor)

    def get_current_level(self):
        return self.levels[self.current_floor]

    def generate_if_not_exists(self, floor):
        if floor not in self.levels:
            level = self.generator.generate_level()
            level.place_stairs()
            self.levels[floor] = level

    def go_down(self):
        self.current_floor += 1
        self.generate_if_not_exists(self.current_floor)
        return self.get_current_level()

    def go_up(self):
        if self.current_floor == 1:
            return self.get_current_level()
        self.current_floor -= 1
        return self.get_current_level()

class LevelGenerator:
    def __init__(self, width=60, height=25, max_rooms=10, min_size=4, max_size=8):
        self.width = width
        self.height = height
        self.max_rooms = max_rooms
        self.min_size = min_size
        self.max_size = max_size

    def generate_level(self):
        return Level(
            width=self.width,
            height=self.height,
            max_rooms=self.max_rooms,
            min_size=self.min_size,
            max_size=self.max_size
        )
