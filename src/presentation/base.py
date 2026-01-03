class BaseScreen:
    """Базовое окно. От него должны наследоваться другие. Такие как Menu PauseMenu GameScreen и тд
    
    Аттрибуты:
        manager: Это ScreenManager, передаётся каждому экрану.

    Через него экран может:
            сменить текущий экран: self.manager.screen = NewScreen(self.manager)
            послать сообщение в статус-бар: self.manager.message("text")
            завершить игру: self.manager.running = False
    """
    def __init__(self, manager) -> None:
        self.manager = manager

    def draw(self, stdscr):
        """Отрисовка экрана
        Args:
            stdscr: Основной экран
        """
        raise NotImplementedError

    def handle_input(self, key):
        """Обработка нажатия клавиш
        Args:
            key: Клавиша 
        """
        raise NotImplementedError
