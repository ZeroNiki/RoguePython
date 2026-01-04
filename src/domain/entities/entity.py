from typing import Tuple

class Entity:
    def __init__(self, x, y, char, name) -> None:
        self.x = x
        self.y = y
        self.char = char
        self.name = name
    
    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy

    def place(self, x, y):
        self.x = x
        self.y = y

    def get_position(self) -> Tuple[int, int]:
        return (self.x, self.y)
