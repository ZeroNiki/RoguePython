from domain.entities.player import Player
from domain.world.level_manager import LevelManager
from domain.world.level_manager import LevelGenerator 

class GameState:
    """Класс состояния игры.

    Атрибуты:
        dungeon (Dungeon): подземелье с уровнями.
        player (Player): игрок.
    """

    def __init__(self):
        """Инициализация нового состояния игры."""
        self.level_manager = LevelManager(generator=LevelGenerator(), start_floor=1)
        self.player = Player()

        level = self.level_manager.get_current_level()
        self.player.place_on(level)
