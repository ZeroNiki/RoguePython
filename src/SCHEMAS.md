# **Документация схем и связей проекта Roguelike**

---

## **1. Общая архитектура проекта**

Проект разделён на 3 слоя:

| Слой                    | Папка           | Назначение                                                   |
| ------------------------| --------------- | ------------------------------------------------------------ |
| **Data Layer**          | `dataLayer/`    | Работа с сохранениями, лидербордом, хранение прогресса.      |
| **Domain Layer**        | `domain/`       | Бизнес-логика: сущности игрока, врагов, предметов и уровней. |
| **World (ALSO DOMAIN)** | `domain/world/` | Генерация карт, комнат, коридоров, лестниц. Fog of War.      |
| **Presentation Layer**  | `presentation/` | Интерфейс на `curses`: 2D, 3D, HUD, ввод игрока.             |

---

## **2. Схема основных объектов**

```text
GameState
  ├─ Player (domain/entities/player.py)
  │     ├─ Stats
  │     ├─ Inventory (Items)
  │     └─ Position (x, y)
  ├─ LevelManager (domain/world/level_manager.py)
  │     ├─ Levels[Level]
  │     └─ Current_Level
  ├─ Controller (presentation/controller.py)
  │     └─ PlayerController
  │           ├─ move_player(dx,dy)
  │           ├─ player_angle (для 3D)
  │           └─ handle_input()
  └─ ScreenManager (presentation/manager.py)
        └─ Screens
              ├─ GameScreen
              │     ├─ draw_2d() / draw_minimap()
              │     └─ draw_3d()
              └─ MenuScreens
```

---

### **2.1 Player и Level**

* `Player` хранит:

  * позицию `(x, y)`
  * инвентарь
  * здоровье и эффекты
  * текущее оружие

* `Level` хранит:

  * карту `tiles[y][x]`
  * список комнат `rooms` и коридоров `corridors`
  * врагов `enimies` и предметы `items`
  * лестницы `stairs_up`, `stairs_down`
  * поля для **Fog of War**: `visible` и `explored`

* Взаимодействие:

  * Player двигается через `PlayerController.move_player()`
  * Проверка стен и врагов происходит через `Level.is_walkable()` и `Level.tiles`
  * Переход на лестницы вызывает `LevelManager.go_up()` / `go_down()`

---

### **2.2 Fog of War**

```text
Player ----> Level.compute_fov(px,py,radius)
                 ├─ visible[y][x]  (текущий FOV)
                 └─ explored[y][x] (ранее исследованные клетки)
GameScreen.draw_2d() / draw_minimap()
                 └─ использует visible & explored для отображения
```

* Алгоритм:

  1. Для каждой клетки вокруг игрока проверяется радиус.
  2. Используется Ray Casting (линии Брезенхема) для проверки видимости через стены.
  3. visible обновляется динамически, explored сохраняется.

---

### **2.3 Full 3D**

```text
PlayerController.player_angle
                 └─ используется в GameScreen.draw_3d()
Level.tiles
                 └─ Ray Casting проверяет столкновения с стенами
GameScreen.draw_3d()
                 ├─ вертикальные полосы символов на экране
                 └─ мини-карта (draw_minimap) поверх 3D
```

* Управление игроком:

  * W/S — движение вперед/назад по углу `player_angle`
  * A/D — поворот на ±угол
  * MiniMap обновляется через draw_2d, чтобы показывать Fog of War

* Ray Casting:

  * Игрок испускает лучи в диапазоне ±30° (например)
  * Находит расстояние до ближайшей стены
  * В зависимости от расстояния рисует столбцы (`█`, `▓`, `▒`, `░`)

---

## **3. Схема взаимодействия слоёв**

```text
+--------------------+          +----------------------+
|    Presentation    |          |       Domain         |
|  GameScreen/Controller|<----->| Level, Player, Items|
| draw / handle_input |          |  Stats, Enemy AI    |
+--------------------+          +----------------------+
          ^                                ^
          |                                |
          |                                |
          v                                v
+--------------------+          +----------------------+
|    Data Layer      |<-------->|      World Layer     |
| save_manager.py    |          | LevelManager, Level  |
| leaderboard.py     |          | Rooms, Corridors     |
+--------------------+          +----------------------+
```

* **Presentation**:

  * Отвечает за отрисовку (2D/3D)
  * Обрабатывает ввод игрока (Controller)
  * Вызовы функций Domain Layer для логики игры (движение, бой)

* **Domain/World**:

  * Генерация карт и уровней
  * Fog of War (visible/explored)
  * Логика спавна врагов и предметов

* **Data Layer**:

  * Сохраняет прогресс игрока
  * Лидерборд и статистика

---

## **4. Переходы и события**

```text
Игрок ходит
   │
   ▼
PlayerController.move_player()
   │
   ├─ Проверка стен/врагов (Level.is_walkable())
   ├─ Бой с врагом (fight)
   ├─ Подбор предметов (Level.items)
   └─ Проверка лестниц:
         stairs_up -> LevelManager.go_up()
         stairs_down -> LevelManager.go_down()
```

* При Full 3D:

  * player_angle + move_forward/backward реализует движение по лучу
  * draw_3d визуализирует ближайшие стены
  * Мини-карта рисуется через draw_2d с Fog of War

---

## **5. Мини-карта и 3D связь**

* Мини-карта всегда отражает текущий уровень.
* `draw_minimap()` копирует логику `draw_2d()`, используя:

  * `tiles`
  * `visible` (текущий FOV)
  * `explored` (ранее видимые клетки)
* Отображение поверх 3D:

  * 3D экран занимает левую часть терминала
  * Мини-карта рисуется в правом верхнем углу

---

## **6. Fog of War + Full 3D взаимодействие**

```text
Player moves
   │
   ▼
Level.compute_fov(player.x, player.y)
   │
   ├─ обновление visible
   └─ обновление explored
   │
   ▼
GameScreen.draw_3d() + draw_minimap()
   │
   ├─ 3D рендеринг через Ray Casting
   └─ Мини-карта (draw_2d) использует visible & explored
```

* Таким образом игрок видит:

  * Ближайшие стены в перспективе
  * Полный Fog of War на мини-карте
  * Врагов и предметы только в зоне видимости
