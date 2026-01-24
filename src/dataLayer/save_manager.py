import json
from pathlib import Path


class SaveManager:
    """
    Отвечает за сохранение и загрузку прогресса игры.
    """
    item_type = "generic"

    def __init__(self) -> None:
        self.path = Path(__file__).parent / "data" / "save.json"

    def save_progress(self, floor, player, level_seeds):
        data = {
            "floor": floor,
            "seed": level_seeds,
            "player": {
                "hp": player.stats.hp,
                "max_hp": player.stats.max_hp,
                "strength": player.strength,
                "agility": player.agility,
                "treasure": player.treasure,
                "weapon": player.current_weapon.to_dict() if player.current_weapon else None,
                "inventory": [item.to_dict() for item in player.inventory],
            },
        }

        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def has_save(self) -> bool:
        return self.path.exists()

    def load_progress(self) -> dict | None:
        if not self.has_save():
            return None

        with self.path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def to_dict(self):
        return {
            "type": self.item_type,
            "class": self.__class__.__name__,
            "data": self.__dict__,
        }

    @classmethod
    def from_dict(cls, data: dict):
        raise NotImplementedError
