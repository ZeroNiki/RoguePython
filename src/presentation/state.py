from domain.world.dungeon import Dungeon
from domain.character.player import Player

class GameState:
    """Класс состояния игры.

    Атрибуты:
        dungeon (Dungeon): подземелье с уровнями.
        player (Player): игрок.
    """

    def __init__(self):
        """Инициализация нового состояния игры."""
        self.dungeon = Dungeon()
        self.player = Player()

        level = self.dungeon.get_current_level()
        self.player.place_on(level)
