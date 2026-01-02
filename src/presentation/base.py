class BaseScreen:
    def __init__(self, manager) -> None:
        self.manager = manager

    def draw(self, stdscr):
        raise NotImplementedError

    def handle_input(self, key):
        raise NotImplementedError
