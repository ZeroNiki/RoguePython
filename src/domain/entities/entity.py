from dataclasses import dataclass
from typing import Tuple

@dataclass
class Entity:
    x: int
    y: int
    char: str
    color: int
    name: str
    hp: int
    max_hp: int
    
    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy
    
    def take_damage(self, damage: int) -> int:
        actual_damage = min(damage, self.hp)
        self.hp -= actual_damage
        return actual_damage
    
    def heal(self, amount: int) -> int:
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        return healed
    
    def is_alive(self) -> bool:
        return self.hp > 0
    
    def get_position(self) -> Tuple[int, int]:
        return (self.x, self.y)