import curses
from .base import BaseScreen
from dataLayer.leaderboard import LeaderboardManager


class LeaderboardScreen(BaseScreen):
    """Экран для отоброжения таблицы лидеров."""

    def __init__(self, manager) -> None:
        super().__init__(manager)
        self.leaderboard = LeaderboardManager()
        self.entries = self.leaderboard.get_top_attempts(n=10)

    def draw(self, stdscr):
        stdscr.clear()
        curses.curs_set(0)

        stdscr.addstr(1, 2, "LEADERBOARD", curses.A_BOLD | curses.A_UNDERLINE)

        start_y = 3
        stdscr.addstr(
            start_y,
            2,
            f"{'Rank':<5}{'Name':<15}{'Floor':<10}{'Treasure':<10}{'Completed':<10}",
            curses.A_BOLD,
        )

        for i, entry in enumerate(self.entries):
            rank = i + 1
            name = entry.get("player_name", "Unknown")
            floor = entry.get("max_floor", 0)
            treasure = entry.get("treasure", 0)
            complete = "Yes" if entry.get("completed", False) else "No"
            stdscr.addstr(
                start_y + i + 1,
                2,
                f"{rank:<5}{name:<15}{floor:<10}{treasure:<10}{complete:<10}",
            )

        stdscr.addstr(
            start_y + len(self.entries) + 3,
            2,
            "Press ESC or Q to return to menu",
            curses.A_DIM,
        )

        stdscr.refresh()

    def handle_input(self, key):
        if key in [27, ord("q"), ord("Q")]:
            from .menu import MenuScreen

            self.manager.screen = MenuScreen(self.manager)
