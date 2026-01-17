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

    def handle_input(self, key):
        """Обрабатывает нажатие клавиши и двигает игрока.

        Args:
            key (int): код клавиши, полученный от curses.
        """

        if getattr(self, "player_dead", False):
            return

        if not self.DEBUG:
            return

        dx, dy = 0, 0

        #: Обработка для читов
        if key == ord("i"):
            self.game.god_mode = not getattr(self.game, "god_mode", False)
            self.manager.message(f"God mode: {self.game.god_mode}")
        elif key == ord("k"):
            level = self.game.level_manager.get_current_level()
            level.enimies.clear()
            self.manager.message("All enemies killed")
        elif key == ord("n"):
            self.game.level_manager.go_down()

        if key == curses.KEY_UP or key in (ord("w"), ord("W")):
            dy = -1
        elif key == curses.KEY_DOWN or key in (ord("s"), ord("S")):
            dy = 1
        elif key == curses.KEY_LEFT or key in (ord("a"), ord("A")):
            dx = -1
        elif key == curses.KEY_RIGHT or key in (ord("d"), ord("D")):
            dx = 1
        elif key in (ord("1"), ord("2"), ord("3"), ord("4"), ord("5")):
            player = self.game.player
            index = int(chr(key)) - 1
            if index < len(player.inventory):
                item = player.inventory[index]
                level = self.game.level_manager.get_current_level()
                msg = item.use(player, level)
                self.manager.message(msg)
        elif key in (ord("h"), ord("H")):
            player = self.game.player
            if player.current_weapon:
                self.manager.message(f"You swing {player.current_weapon.name}!")
            else:
                self.manager.message("You have no weapon equipped.")
            return

        self.move_player(dx, dy)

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
        if (player.x, player.y) == level.stairs_down:
            self.game.level_manager.go_down()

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
            messages.append(
                f"{enemy.name} is defeated! You gained {enemy.treasure_value} treasure."
            )

        #: Проверка, умер ли игрок
        if not player.stats.is_alive():
            self.manager.message("You have died! Game over.")
            self.game.save_attempt_on_exit()
            self.player_dead = True
            setattr(self, "player_dead", True)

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
            new_level.reset_visibility()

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
