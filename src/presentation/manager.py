from .menu import MenuScreen


class ScreenManager:
    """Менеджер состояния окон

    Аттрибуты:
        screen: Основное (первое) окно
        running: Состояния запуска окна
    """

    def __init__(self):
        self.screen = MenuScreen(self)
        self.running = True

    def message(self, text):
        """Сообщение в текущее окно"""
        self.temp_message = text

    def loop(self, stdscr):
        """Цикл котороый позволяет дрежать окно в активном состоянии

        Описание:
            Пока running = True окно будет держатся в включенном состоянии
            также к ниму при определенный действиях будет добовлятся текст и ключь нажимаемой клавиши
        """
        self.stdscr = stdscr
        while self.running:
            self.screen.draw(stdscr)

            if hasattr(self, "temp_message"):
                stdscr.addstr(1, 2, f"[INFO] {self.temp_message}")
                del self.temp_message

            key = stdscr.getch()
            self.screen.handle_input(key)
