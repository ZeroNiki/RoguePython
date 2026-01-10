from dataLayer.save_manager import SaveManager
from domain.entities.items.weapon import Weapon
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
        self.save_manager = SaveManager()

        starter_sword = Weapon("Rusty sword", damage=3)

        self.player = self.level_manager.player
        self.player.add_item(starter_sword)
        self.player.equip_weapon(starter_sword)

    def resume_game(self):
        save = self.save_manager.load_progress()
        if not save:
            return False

        floor = save["floor"]
        player_data = save["player"]

        self.player.load_from_save(player_data)

        self.level_manager.current_floor = floor
        self.level_manager.generate_if_not_exists(floor)

        level = self.level_manager.get_current_level()
        level.place_player(self.player)

        return True
