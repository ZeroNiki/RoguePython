import json
from pathlib import Path
from datetime import datetime


class LeaderboardManager:
    """
    Работа с лидербордам

    Поведение:
        - Если достигнут 21 уровень или после смерти сохраняет в leaderboard.json 
    """

    def __init__(self, path="dataLayer/data/leaderboard.json"):
        self.path = Path(path)
        if not self.path.exists():
            self._init_file()

    def _init_file(self):
        with self.path.open("w", encoding="utf-8") as f:
            json.dump({"leaderboard": []}, f, indent=2)

    def load_leaderboard(self) -> list[dict]:
        with self.path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("leaderboard", [])

    def save_attempt(self, player_name, max_floor, treasure, completed):
        leaderboard = self.load_leaderboard()
        attempt = {
            "player_name": player_name,
            "max_floor": max_floor,
            "treasure": treasure,
            "completed": completed,
            "date": datetime.now().isoformat(),
        }
        leaderboard.append(attempt)

        with self.path.open("w", encoding="utf-8") as f:
            json.dump({"leaderboard": leaderboard}, f, indent=2)

    def get_top_attempts(self, n=10) -> list[dict]:
        leaderboard = self.load_leaderboard()
        sorted_board = sorted(
            leaderboard, key=lambda x: (x["max_floor"], x["treasure"]), reverse=True
        )
        return sorted_board[:n]
