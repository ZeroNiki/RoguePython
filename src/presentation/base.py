class BaseScreen:
    """
    Базовый класс экрана. От него наследуются все остальные экраны, 
    например: MenuScreen, PauseMenu, GameScreen и т.д.

    Атрибуты:
        manager (ScreenManager): Менеджер экранов, через который экран может:
            - сменить текущий экран: ``self.manager.screen = NewScreen(self.manager)``
            - послать сообщение в статус-бар: ``self.manager.message("text")``
            - завершить игру: ``self.manager.running = False``
    """

    def __init__(self, manager) -> None:
        """
        Инициализация базового экрана.

        :param manager: Менеджер экранов.
        :type manager: ScreenManager
        """
        self.manager = manager

    def draw(self, stdscr):
        """
        Отрисовка экрана.

        :param stdscr: Основной экран curses.
        :type stdscr: curses.window
        :raises NotImplementedError: Метод должен быть реализован в наследнике.
        """
        raise NotImplementedError

    def handle_input(self, key):
        """
        Обработка нажатий клавиш.

        :param key: Нажатая клавиша.
        :type key: int
        :raises NotImplementedError: Метод должен быть реализован в наследнике.
        """
        raise NotImplementedError
