import json
from pathlib import Path


class SaveManager:
    """
    Отвечает за сохранение и загрузку прогресса игры.
    """
    item_type = "generic"

    def __init__(self) -> None:
        self.path = Path(__file__).parent / "data" / "save.json"

    def save_progress(self, game_state):
        lm = game_state.level_manager
        data = {
            "floor": lm.current_floor,
            "seed": lm.level_seeds,
            "player": game_state.player.to_dict(),
            "levels": {}
        }

        for floor, level in lm.levels.items():
            data["levels"][str(floor)] = {
                "items": [i.to_dict() for i in level.items],
                "enemies": [e.to_dict() for e in level.enimies],
                "stairs_up": list(level.stairs_up),
                "stairs_down": list(level.stairs_down),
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
