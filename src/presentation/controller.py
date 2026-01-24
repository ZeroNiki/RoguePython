import math
import random
import curses


class PlayerController:
    """Контроллер игрока: обрабатывает ввод и перемещение.

    Атрибуты:
        game (GameState): объект состояния игры
    """

    #: Аххх ты наглый читер. Ты шо gaUU?
    DEBUG = True

    def __init__(self, game_state, manager) -> None:
        """Инициализация контроллера.

        Args:
            game_state (GameState): состояние игры.
        """
        self.game = game_state
        self.manager = manager
        self.player_dead = False

        self.player_angle = 0.0

    def handle_input(self, key, mode_3d=False):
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
                self.game.level_manager.go_down()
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

            elif key in (ord("f"), ord("F")):
                player = self.game.player
                self.choose_item_from_inventory(player, "food")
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
                self.game.level_manager.go_down()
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

            elif key in (ord("f"), ord("F")):
                player = self.game.player
                self.choose_item_from_inventory(player, "food")

        self.move_player(dx, dy)

    def choose_item_from_inventory(self, player, item_type, allow_none=False):
        """
        Показывает игроку список предметов определенного типа из инвентаря
        и ждет, пока он выберет один из них.

        item_type: str - "weapon", "food", "elixir", "scroll"
        allow_none: bool - разрешить отмену выбора (0)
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
        """Двигает игрока, проверяя стены и границы.

        Args:
            dx (int): смещение по X.
            dy (int): смещение по Y.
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
            self.try_go_down()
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
        Пошаговый бой игрока с врагом.

        Возвращает список сообщений для отображения в интерфейсе.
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
        Атака с проверкой попадания, урона и применения.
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
        player = self.game.player
        player.x, player.y = pos

    def try_go_down(self):
        level = self.game.level_manager.get_current_level()
        if (self.game.player.x, self.game.player.y) == level.stairs_down:
            new_level = self.game.level_manager.go_down()
            self.move_player_to(new_level.stairs_up)
            new_level.reset_visability()

        if self.game.level_manager.current_floor >= self.game.level_manager.MAX_FLOOR:
            self.manager.message("You completed the dungeon!")
            self.game.player.completed = True
            self.game.save_attempt_on_exit()
            self.manager.running = False

    def try_go_up(self):
        level = self.game.level_manager.get_current_level()
        if (self.game.player.x, self.game.player.y) == level.stairs_up:
            new_level = self.game.level_manager.go_up()
            self.move_player_to(new_level.stairs_down)
            new_level.reset_visibility()

    def move_forward(self):
        dx = round(math.cos(self.player_angle))
        dy = round(math.sin(self.player_angle))
        self.move_player(dx, dy)

    def move_backward(self):
        dx = -round(math.cos(self.player_angle))
        dy = -round(math.sin(self.player_angle))
        self.move_player(dx, dy)
