import math
import random
import curses


class PlayerController:
    """
    Контроллер игрока: обрабатывает ввод и перемещение.

    Атрибуты:
        game (GameState): Объект состояния игры.
        manager (ScreenManager): Менеджер экранов для отображения сообщений и смены экранов.
        player_angle (float): Текущий угол взгляда игрока.
        player_dead (bool): Флаг, указывающий, мертв ли игрок.
        DEBUG (bool): Флаг режима отладки, включает дополнительные возможности.
    """

    #: Аххх ты наглый читер. Ты шо gaUU?
    DEBUG = True

    def __init__(self, game_state, manager) -> None:
        """
        Инициализация контроллера.

        :param game_state: Текущее состояние игры.
        :type game_state: GameState
        :param manager: Менеджер экранов.
        :type manager: ScreenManager
        """
        self.game = game_state
        self.manager = manager
        self.player_dead = False

        self.player_angle = 0.0

    def handle_input(self, key, mode_3d=False):
        """
        Обрабатывает нажатие клавиш игрока и управляет его действиями.

        :param key: Нажатая клавиша.
        :type key: int
        :param mode_3d: Использовать ли управление для 3D режима.
        :type mode_3d: bool
        """        
        player = self.game.player
        level = self.game.level_manager.get_current_level()

        dx = dy = 0

        if not mode_3d:
            if key == ord("i"):
                self.game.god_mode = not getattr(self.game, "god_mode", False)
                self.manager.message(f"God mode: {self.game.god_mode}")
                return
            elif key == ord("b") and self.DEBUG:
                level.enimies.clear()
                self.manager.message("All enemies killed")
                return
            elif key == ord("n") and self.DEBUG:
                self.game.go_down_and_save()
                self.manager.message("Cheat: moved down a floor")
                return

            if key in (ord("w"), ord("W"), curses.KEY_UP):
                dy = -1
            elif key in (ord("s"), ord("S"), curses.KEY_DOWN):
                dy = 1
            elif key in (ord("a"), ord("A"), curses.KEY_LEFT):
                dx = -1
            elif key in (ord("d"), ord("D"), curses.KEY_RIGHT):
                dx = 1

            elif key in (ord("h"), ord("H")):
                self.choose_item_from_inventory(player, "weapon", allow_none=True)

            elif key in (ord("j"), ord("J")):
                self.choose_item_from_inventory(player, "food")

            elif key in (ord("k"), ord("K")):
                self.choose_item_from_inventory(player, "elixir")

            elif key in (ord("e"), ord("E")):
                self.choose_item_from_inventory(player, "scroll")

        else:
            #: WARNING: REPEAT CODE
            if key == ord("i"):
                self.game.god_mode = not getattr(self.game, "god_mode", False)
                self.manager.message(f"God mode: {self.game.god_mode}")
                return
            elif key == ord("b") and self.DEBUG:
                level.enimies.clear()
                self.manager.message("All enemies killed")
                return
            elif key == ord("n") and self.DEBUG:
                self.game.go_down_and_save()
                self.manager.message("Cheat: moved down a floor")
                return

            if key in [ord("w"), ord("W")]:
                self.move_forward()
            elif key in [ord("s"), ord("S")]:
                self.move_backward()
            elif key in [ord("a"), ord("A")]:
                self.player_angle -= 0.2
            elif key in [ord("d"), ord("D")]:
                self.player_angle += 0.2

            #: WARNING: REPEAT CODE
            elif key in (ord("h"), ord("H")):
                self.choose_item_from_inventory(player, "weapon", allow_none=True)

            elif key in (ord("j"), ord("J")):
                self.choose_item_from_inventory(player, "food")

            elif key in (ord("k"), ord("K")):
                self.choose_item_from_inventory(player, "elixir")

            elif key in (ord("e"), ord("E")):
                self.choose_item_from_inventory(player, "scroll")

        self.move_player(dx, dy)

    def choose_item_from_inventory(self, player, item_type, allow_none=False):
        """
        Отображает список предметов указанного типа и ожидает выбор игрока.

        :param player: Игрок, чей инвентарь используется.
        :type player: Player
        :param item_type: Тип предмета ("weapon", "food", "elixir", "scroll").
        :type item_type: str
        :param allow_none: Разрешить выбор "ничего".
        :type allow_none: bool
        :return: Выбранный предмет или None.
        :rtype: Item | None
        """

        #: Фильтруем предметы по типу
        items = [i for i in player.inventory if i.item_type == item_type]

        if not items:
            self.manager.message(f"No {item_type}s in your inventory.")
            return

        #: Если allow_none — показываем 0 как вариант "ничего не использовать"
        options_text = []
        if allow_none:
            options_text.append("0: (none)")

        for idx, item in enumerate(items, start=1):
            options_text.append(f"{idx}: {item.name}")

        stdscr = self.manager.stdscr
        stdscr.clear()
        stdscr.addstr(0, 0, f"Choose {item_type}:")
        for i, line in enumerate(options_text, start=1):
            stdscr.addstr(i, 2, line)
        stdscr.addstr(len(options_text) + 2, 0, "Press number to choose, ESC to cancel")
        stdscr.refresh()

        while True:
            key = stdscr.getch()
            if key in [27]:  # ESC
                return

            if ord("0") <= key <= ord("9"):
                choice = key - ord("0")
                if allow_none and choice == 0:
                    return
                if 1 <= choice <= len(items):
                    item = items[choice - 1]
                    level = self.game.level_manager.get_current_level()
                    msg = item.use(player, level)
                    self.manager.message(msg)
                    return

    def move_player(self, dx, dy):
        """
        Перемещает игрока по карте, учитывая стены, границы и врагов.

        :param dx: Смещение по X.
        :type dx: int
        :param dy: Смещение по Y.
        :type dy: int
        """

        if self.player_dead:
            return

        level = self.game.level_manager.get_current_level()
        level.update_enemies(self.game)
        player = self.game.player

        new_x = player.x + dx
        new_y = player.y + dy

        #: игрок мертв, движения нет
        if getattr(self.game, "player_dead", False):
            return

        #: границы карты
        if new_x < 0 or new_x >= level.width:
            return
        if new_y < 0 or new_y >= level.height:
            return

        #: стена?
        if level.tiles[new_y][new_x] == level.WALL:
            return

        #: Проверка на врага
        target_enemy = None
        for enemy in level.enimies:
            if (enemy.x, enemy.y) == (new_x, new_y):
                target_enemy = enemy
                break

        player.tick_effects()

        if target_enemy:
            msgs = self.fight(player, target_enemy)
            for msg in msgs:
                self.manager.message(msg)
            return

        for item in level.items:
            if (item.x, item.y) == (new_x, new_y):
                msg = item.on_pickup(player, level)
                level.items.remove(item)
                self.manager.message(msg)
                break

        #: двигаемся
        player.x = new_x
        player.y = new_y

        #: переход вниз
        if level.stairs_down and (player.x, player.y) == level.stairs_down:
            self.game.go_down_and_save()
        elif level.tiles[player.y][player.x] == "E":
            self.manager.message("You completed the dungeon! Congratulations!")
            self.game.player.completed = True
            self.game.save_attempt_on_exit()
            from .menu import MenuScreen
            self.manager.screen = MenuScreen(self.manager)


        #: переход вверх
        elif (player.x, player.y) == level.stairs_up:
            self.game.level_manager.go_up()

    def fight(self, player, enemy):
        """
        Перемещает игрока по карте, учитывая стены, границы и врагов.

        :param dx: Смещение по X.
        :type dx: int
        :param dy: Смещение по Y.
        :type dy: int
        """
        messages = []

        #: Игрок атакует
        msg = self.attack_actor(player, enemy)
        messages.append(msg)

        #: Враг атакует игрока, если жив
        if enemy.stats.is_alive():
            msg = self.attack_actor(enemy, player)
            messages.append(msg)

        #: Проверка, умер ли враг
        if not enemy.stats.is_alive():
            level = self.game.level_manager.get_current_level()
            level.kill_enemy(enemy)
            messages.append(f"{enemy.name} is defeated! You gained {enemy.treasure_value} treasure.")

        #: Проверка, умер ли игрок
        if not player.stats.is_alive():
            self.manager.message("You have died! Game over.")

            if self.game.player:
                self.game.save_attempt_on_exit()

            self.player_dead = True

            # Завершаем игру и возвращаем в меню
            from .menu import MenuScreen
            self.manager.screen = MenuScreen(self.manager)

        return messages

    def attack_actor(self, attacker, target):
        """
        Выполняет атаку между двумя участниками боя.

        :param attacker: Атакующий.
        :type attacker: Actor
        :param target: Цель атаки.
        :type target: Actor
        :return: Сообщение о результате атаки.
        :rtype: str
        """
        hit_chance = 0.5 + 0.05 * (
            getattr(attacker, "agility", 5) - getattr(target, "agility", 5)
        )
        if random.random() > hit_chance:
            return f"{attacker.name} missed {target.name}!"

        base_attack = getattr(attacker, "strength", 5)
        weapon = getattr(attacker, "current_weapon", None)
        weapon_damage = weapon.damage if weapon else 0
        strength_bonus = weapon.strength_bonus if weapon else 0

        damage = max(
            0,
            base_attack
            + weapon_damage
            + strength_bonus
            - getattr(target.stats, "defense", 0),
        )

        target.stats.take_damage(damage)
        return f"{attacker.name} hits {target.name} for {damage} damage!"

    def move_player_to(self, pos):
        """
        Перемещает игрока в указанную позицию без проверки столкновений.

        :param pos: Новая позиция игрока (x, y).
        :type pos: tuple[int, int]
        """
        player = self.game.player
        player.x, player.y = pos

    def move_forward(self):
        """
        Перемещает игрока вперёд относительно текущего угла взгляда.

        Смещения по X и Y вычисляются через тригонометрические функции и округляются до целых.
        Используется в 3D режиме при нажатии клавиши движения вперёд.
        """
        dx = round(math.cos(self.player_angle))
        dy = round(math.sin(self.player_angle))
        self.move_player(dx, dy)

    def move_backward(self):
        """
        Перемещает игрока назад относительно текущего угла взгляда.

        Смещение векторно противоположно движению вперёд.
        Используется в 3D режиме при нажатии клавиши движения назад.
        """
        dx = -round(math.cos(self.player_angle))
        dy = -round(math.sin(self.player_angle))
        self.move_player(dx, dy)
