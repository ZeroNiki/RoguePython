from domain.world.dungeon import Dungeon
from domain.character.player import Player

class GameState:
    def __init__(self):
        self.dungeon = Dungeon()
        self.player = Player()

        level = self.dungeon.get_current_level()
        self.player.place_on(level)
