# **Документация по проекту Roguelike**

---
#
- Для работы на windows
```bash
pip install windows-curses
```

## **1. Общая архитектура**

Проект реализует **2D/3D roguelike игру с видом сверху и режимом 3D от первого лица**, построенную на Python с использованием библиотеки `curses`.

Структура проекта:

```
dataLayer/
domain/
presentation/
```

* **dataLayer** — управление сохранениями, лидербордом и внешними данными.
* **domain** — логика игрового мира, сущностей, врагов, предметов, уровней и AI.
* **presentation** — интерфейс игры через консоль (`curses`), обработка ввода, отображение 2D и 3D карты.

---

## **2. dataLayer**

### 2.1 `dataLayer/data`

* Папка для хранения файлов сохранений и данных игры.

### 2.2 `dataLayer/__init__.py`

* Инициализация модуля.

### 2.3 `dataLayer/leaderboard.py`

* Управление лидербордом игроков.
* Класс `Leaderboard` содержит методы:

  * `add_score(player_name, score)` — добавляет очки игрока.
  * `get_top(n)` — возвращает топ n игроков.
  * Читает/сохраняет данные в файл.

### 2.4 `dataLayer/save_manager.py`

* Сохраняет состояние игры и загружает его.
* Методы:

  * `save_game(game_state)` — сериализует текущее состояние.
  * `load_game()` — возвращает объект `GameState` из сохранения.

---

## **3. domain**

### 3.1 domain/entities

Содержит все игровые сущности: игрока, врагов, предметы и общие классы.

#### 3.1.1 `entity.py`

* Базовый класс для всех игровых объектов.
* Атрибуты: `x, y, char, color`.
* Методы: `get_position()`, `place(x, y)`.

#### 3.1.2 `actor.py`

* Базовый класс для всех живых существ.
* Атрибуты: `stats, name, effects`.
* Методы: `tick_effects()`, `is_alive()`.

#### 3.1.3 `player.py`

* Класс игрока.
* Атрибуты: `x, y, stats, inventory, current_weapon, strength, agility, treasure, completed`.
* Методы:

  * `place(x, y)` — устанавливает игрока на координаты.
  * Управление инвентарем, эффектами и оружием.

#### 3.1.4 `enemy.py` / `enemy_type.py`

* Определение врагов и их типов.
* Атрибуты: `name, stats, danger_cost, spawn_weight`.
* `enemy_factory.py` — фабрика для создания врагов.

#### 3.1.5 `stats.py`

* Хранит `hp`, `max_hp`, `attack`, `defense`.
* Методы:

  * `take_damage(amount)`
  * `is_alive()`

#### 3.1.6 domain/entities/items

* Предметы, которые игрок может подобрать.
* `food.py`, `elixir.py`, `scroll.py`, `weapon.py`, `treasure.py` — конкретные реализации.
* `registry.py` — список всех доступных предметов.
* `item_factory.py` — создание предметов через фабрику.

---

### 3.2 domain/entities/enemies

* Содержит все типы врагов:

  * `zombie.py`, `ghost.py`, `snake.py`, `vampire.py`, `ogr.py`
* Логика AI вынесена в `AI/`:

  * `ghost_ai.py`, `snake_ai.py`, `vampire_ai.py`, `ogr_ai.py`
* `registry.py` — хранит список всех врагов для спавна.
* `enemy_factory.py` — создание экземпляров врагов.

---

### 3.3 domain/world

Содержит уровень, комнаты и коридоры.

#### 3.3.1 `level.py`

* Основной класс уровня.
* Атрибуты:

  * `width, height, tiles, rooms, corridors, enemies, items, stairs_up, stairs_down`.
* Методы:

  * **Генерация уровня**

    * `generate(max_rooms, min_size, max_size)` — создаёт случайные комнаты и соединяет коридорами.
    * `carve_room(room)`, `carve_h(x1, x2, y)`, `carve_v(y1, y2, x)`.
    * `connect_rooms(room1, room2)`.
  * **Лестницы**

    * `place_stairs()` — расставляет `<` и `>` в первой и последней комнате, учитывает max_floor.
  * **Спавн**

    * `spawn_enemies(player=None)` — враги с учётом бюджета и сложности.
    * `spawn_items(player=None)` — предметы с учётом бюджета.
  * **Игровая логика**

    * `is_walkable(x, y)` — проверка проходимости.
    * `update_enemies(game_state)` — движение врагов.
    * `kill_enemy(enemy)`, `drop_item_near_player(item, player)`.
    * `compute_fov(px, py, radius)` — Fog of War, только видимые клетки.
    * `step_towards(sx, sy, tx, ty)` — движение к цели.
  * **Отображение**

    * `print_ascii()` — консольный вывод уровня.
  * **Интерактивность**

    * `stairs_up` / `stairs_down` — координаты лестниц.
    * `to_dict()` — сериализация уровня.

#### 3.3.2 `level_manager.py`

* Управляет текущим этажом подземелья.
* Методы:

  * `go_down()`, `go_up()`.
  * `get_current_level()`
  * Хранит `current_floor` и `MAX_FLOOR`.

#### 3.3.3 `room.py` / `corridor.py`

* `Room` — прямоугольная комната (`x1, y1, x2, y2`).
* `center()` — возвращает центр комнаты.
* `intersects(other)` — проверка пересечения.
* `Corridor` — соединение между комнатами (`tiles`).

---

## **4. presentation**

### 4.1 `game.py`

* Основной экран игры.
* Атрибуты:

  * `controller: PlayerController`
  * `mode_3d: bool` — режим 3D.
  * `player_angle: float` — направление игрока в радианах.
* Методы:

  * `draw(stdscr)` — главный рендеринг, объединяет 3D и мини-карту.
  * `draw_2d(stdscr)` — отрисовка карты сверху с Fog of War.
  * `draw_3d(stdscr)` — Ray Casting 3D-рендеринг.
  * `draw_minimap(stdscr)` — мини-карта в углу.
  * `handle_input(key)` — передаёт ввод контроллеру.
  * Поддержка HUD, эффектов, предметов и врагов.
* Особенности:

  * 3D и 2D одновременно.
  * Fog of War полностью работает как раньше.
  * Переход по лестницам в 3D исправлен через `try_move_and_check_stairs`.

### 4.2 `controller.py`

* Управление игроком:

  * `PlayerController(game_state, manager)`
  * Методы:

    * `handle_input(key, mode_3d=False)` — ввод игрока, поворот и движение.
    * `move_forward() / move_backward()` — движение в направлении угла.
    * `try_move_and_check_stairs(dx, dy)` — универсальный метод для движения + лестницы.
    * `fight(player, enemy)` — пошаговый бой.
    * `attack_actor(attacker, target)` — атака с проверкой попадания и урона.
    * `choose_item_from_inventory(player, item_type, allow_none=False)` — выбор предметов.
  * Атрибуты:

    * `player_angle: float` — направление игрока для 3D.
    * `DEBUG` — отладочные команды.
* Особенности:

  * Поддержка 2D и 3D управления.
  * Переход по лестницам работает независимо от режима.

### 4.3 `base.py`

* Базовый экран для всех окон (`BaseScreen`).
* Атрибуты: `manager`, `stdscr`.
* Методы: `draw()`, `handle_input()` (переопределяемые).

### 4.4 `manager.py`

* `ScreenManager` — управляет экранами.
* Методы:

  * `loop(stdscr)` — основной игровой цикл.
  * Переключение экранов: меню, игра, пауза.

### 4.5 `menu.py`, `leader_menu.py`

* Меню игры и лидерборд.
* Обработка ввода, навигация и отображение очков.

### 4.6 `colors.py`

* Определяет цветовую палитру для `curses`.

### 4.7 `present.py`

* Запуск игры через `curses.wrapper(main)`.

---

## **5. Особенности, реализованные за сессию**

1. **Лестницы**

   * `<` — лестница вверх, `>` — лестница вниз.
   * `Level.place_stairs()` учитывает max_floor, предотвращает наложение лестниц.
   * Игрок теперь корректно переходит на новые уровни в 2D и 3D.

2. **Fog of War**

   * `compute_fov(px, py, radius)` отображает только видимые клетки.
   * `visible` и `explored` массивы.
   * Мини-карта теперь полностью копирует логику 2D `draw_2d`, чтобы Fog работал корректно.

3. **3D-режим**

   * `mode_3d: bool` в `GameScreen` и `PlayerController`.
   * Ray Casting на основе `player_angle`.
   * Управление:

     * `W` — вперед
     * `S` — назад
     * `A` — поворот налево
     * `D` — поворот направо
   * Мини-карта отображается в углу, полностью совместима с Fog of War.

4. **PlayerController**

   * Добавлен `player_angle` для направления движения в 3D.
   * Метод `try_move_and_check_stairs` объединяет движение и проверку лестниц.
   * Боевые взаимодействия (`fight`, `attack_actor`) и подбор предметов реализованы одинаково для 2D и 3D.

5. **HUD и интерфейс**

   * Отображение статов игрока, эффектов, инвентаря, уровня и экипировки.
   * Мини-карта на 3D экране.
   * Сообщения через `manager.message()`.

---
