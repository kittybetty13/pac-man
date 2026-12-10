# Pac-Man Project — Simplified Architecture and 25-Day Plan

**Planning start:** 9 December 2026  
**Hard deadline:** 2 January 2027 (25 calendar days)  
**Team:** Engine developer + UI developer  
**Goal:** A complete, understandable coursework project. This is not a commercial game architecture.

---

## 1. Architecture principles

- Keep the number of classes low. Add a class only when it has a genuinely separate responsibility.
- Do not create manager classes for things that `Game` or `Level` already manage.
- Use the assigned `MazeGenerator` package. Do not modify it or implement another maze generator.
- Keep game logic independent from drawing. The UI reads state and sends input; the engine updates the game.
- `Game` owns the configuration after `Parser` has loaded it. No other class reads the JSON file.
- `Level` owns its player, ghosts, maze, and pacgums.
- Pacgums use a simple representation (for example, position plus type); do not create a class hierarchy for normal and super pacgums.
- Reuse the existing maze renderer where possible. Do not create both `GameUI` and `MazeRenderer` if one existing UI class can do the job.

## 2. Proposed class list

**Nine classes maximum**, including the UI class:

1. `Parser`
2. `MazeWrapper`
3. `HighscoreManager`
4. `Player`
5. `Ghost`
6. `Level`
7. `LevelManager`
8. `Game`
9. `GameUI` — the existing renderer/UI should be extended rather than duplicated.

The exact UI class name can match the existing project. `GameUI` is a placeholder name in this document.

---

## 3. Mermaid class diagram

```mermaid
classDiagram
    direction TB

    class Parser {
        +DEFAULT_CONFIG
        +load_config(filepath)
        +remove_full_line_comments(content)
        +validate_config(data)
        +get_default_config()
    }

    class MazeWrapper {
        -width
        -height
        -seed
        -maze
        +generate(width, height, seed)
        +get_maze()
        +is_walkable(x, y)
        +can_move(x, y, direction)
        +get_walkable_positions()
    }

    class HighscoreManager {
        -filename
        -scores
        +load()
        +validate_entries(data)
        +add_score(name, score)
        +get_top_scores()
        +save()
    }

    class Player {
        -position
        -direction
        -speed
        +set_direction(direction)
        +update(movement_time)
        +try_move(direction, maze)
        +reset_position(position)
        +get_position()
    }

    class Ghost {
        -ghost_type
        -position
        -corner
        -direction
        -speed
        -mode
        -respawn_timer
        +update(movement_time, maze, player, blinky_position)
        +choose_target(player, blinky_position)
        +choose_direction(target, maze)
        +set_frightened()
        +set_normal()
        +eat()
        +update_respawn(movement_time)
        +reset_position()
        +get_position()
    }

    class Level {
        -number
        -maze
        -player
        -ghosts
        -pacgums
        -remaining_time
        -frightened_timer
        +create_level(config, seed)
        +place_pacgums()
        +update(elapsed_time)
        +update_player(direction)
        +update_ghosts(elapsed_time)
        +collect_pacgum()
        +check_collisions()
        +start_frightened_mode()
        +reset_characters()
        +is_complete()
        +is_time_up()
        +get_state()
    }

    class LevelManager {
        -current_level_number
        -current_level
        -level_count
        +start_first_level()
        +load_next_level()
        +get_current_level()
        +has_more_levels()
    }

    class Game {
        -config
        -score
        -lives
        -state
        -level_manager
        -highscore_manager
        +start()
        +update(elapsed_time)
        +handle_direction(direction)
        +toggle_pause()
        +toggle_invincibility()
        +add_score(points)
        +lose_life()
        +handle_level_completion()
        +handle_game_over()
        +handle_victory()
        +return_to_menu()
        +get_state()
    }

    class GameUI {
        -game
        -window
        +run()
        +handle_events()
        +draw()
        +draw_menu()
        +draw_level()
        +draw_hud()
        +draw_pause_menu()
        +draw_end_screen()
        +grid_to_screen(position)
    }

    Parser ..> Game : provides validated config
    Game --> LevelManager : owns
    Game --> HighscoreManager : uses
    LevelManager --> Level : creates current level
    Level --> MazeWrapper : obtains maze
    Level --> Player : owns one
    Level --> Ghost : owns four
    GameUI --> Game : sends input and reads state
```

### Important notes about the diagram

- The methods are the proposed public responsibilities, not a requirement to implement every helper exactly as named. You may combine closely related methods.
- `MazeWrapper` methods should interpret the generator's wall-bit representation. Keep that interpretation out of `Player` and `Ghost` where possible.
- The generator grid is accessed as `maze[y][x]`; positions are represented as `(x, y)`.
- `GameUI` owns the graphical loop and drawing. It sends direction/pause/cheat commands to `Game`; it does not decide whether a move is legal.
- `Game.update(elapsed_time)` is called by the UI loop. The engine uses elapsed time for movement and timers.
- `Level.check_collisions()` detects contact. `Game` applies consequences such as losing a life or adding score.
- If the existing UI renderer already has a suitable class, extend it. Do not add a second renderer class just to match this diagram.

---

## 4. Class responsibilities and method expectations

### `Parser`
Loads the JSON configuration once, removes required full-line `#` comments, validates supported values, applies defaults for invalid or missing values, ignores unknown keys, and reports problems without crashing.

- `load_config(filepath)`: read and parse the file; recover cleanly if it is missing or malformed.
- `remove_full_line_comments(content)`: remove lines whose first non-whitespace character is `#`.
- `validate_config(data)`: validate fields and return a usable configuration.
- `get_default_config()`: provide the complete fallback configuration.

### `MazeWrapper`
The only project class that needs to understand the assigned generator's interface and wall encoding.

- `generate(width, height, seed)`: create a maze using the assigned package with `PERFECT=False`.
- `get_maze()`: return the generated grid.
- `is_walkable(x, y)`: determine whether a position can be occupied.
- `can_move(x, y, direction)`: check the wall between the current tile and its neighbor, including bounds and reciprocal wall consistency.
- `get_walkable_positions()`: provide eligible positions for character/pacgum placement.

### `HighscoreManager`
Owns persistent highscore file operations, not the current session score.

- `load()`: read saved entries, falling back safely if the file is unavailable or invalid.
- `validate_entries(data)`: retain valid names and non-negative integer scores.
- `add_score(name, score)`: insert a score and retain only the top 10.
- `get_top_scores()`: provide entries in descending score order.
- `save()`: write the current top 10 safely.

### `Player`
Owns Pac-Man's position, direction, and movement speed. It does not read keyboard events.

- `set_direction(direction)`: receive a direction requested by the UI.
- `update(movement_time)`: advance movement when the movement interval is reached.
- `try_move(direction, maze)`: attempt a legal move; stop at a wall. No buffered direction input.
- `reset_position(position)`: place Pac-Man at the starting tile after losing a life.
- `get_position()`: expose the current grid position to `Level` and UI.

### `Ghost`
One class instantiated four times, with a type/identity for Blinky, Pinky, Inky, or Clyde.

- `update(...)`: update movement and any per-ghost respawn timer.
- `choose_target(...)`: calculate the target based on the ghost's personality.
- `choose_direction(...)`: choose a valid neighboring tile that best approaches the target, or flees while frightened.
- `set_frightened()` / `set_normal()`: change behavior mode.
- `eat()`: begin the eaten/respawn process.
- `update_respawn(movement_time)`: count down and respawn at the ghost's own corner.
- `reset_position()`: return to the original corner.
- `get_position()`: expose the current grid position.

### `Level`
Owns everything that exists only during one level.

- `create_level(config, seed)`: create the maze, player, four ghosts, pacgums, and timer.
- `place_pacgums()`: place ordinary pacgums on eligible tiles and super pacgums in the four designated corners.
- `update(elapsed_time)`: update level timer, frightened timer, player, ghosts, and collection/collision checks.
- `update_player(direction)`: pass player input to `Player`.
- `update_ghosts(elapsed_time)`: update the four ghosts.
- `collect_pacgum()`: remove a collected item and report its type/points or effect.
- `check_collisions()`: detect player/ghost contact, including crossing paths if that is the agreed movement rule.
- `start_frightened_mode()`: frighten all ghosts and start the shared duration.
- `reset_characters()`: reset player and ghosts after a life is lost; preserve already-collected pacgums.
- `is_complete()`: true only when all required pacgums have been collected.
- `is_time_up()`: report timeout.
- `get_state()`: expose the information needed by `Game` and UI.

### `LevelManager`
Only manages level progression; it does not manage ghosts or pacgums.

- `start_first_level()`: create the first level with the fixed initial seed.
- `load_next_level()`: create the next level using that level's configuration and the required seed rule.
- `get_current_level()`: return the current level.
- `has_more_levels()`: report whether another level remains.

### `Game`
Owns the whole-session state and applies consequences from level events.

- `start()`: begin a new game session, initialize score/lives, and start the first level.
- `update(elapsed_time)`: update the active level and react to completion, timeout, or game-ending events.
- `handle_direction(direction)`: forward a direction command to the current player.
- `toggle_pause()`: switch between playing and paused states.
- `toggle_invincibility()`: toggle the required cheat mode.
- `add_score(points)`: increase the session score.
- `lose_life()`: decrement lives and handle respawn or game over.
- `handle_level_completion()`: preserve score/lives and load the next level, or trigger victory.
- `handle_game_over()` / `handle_victory()`: finalize the session and arrange the name/highscore flow.
- `return_to_menu()`: leave the current session and return to the main menu.
- `get_state()`: expose the game state for rendering.

### `GameUI`
One UI class is enough for the first implementation. It may call small drawing helpers internally; do not make every menu or visual object a separate class.

- `run()`: run the window/event loop.
- `handle_events()`: read keyboard/window events and send commands to `Game`.
- `draw()`: draw the current screen based on the game state.
- `draw_menu()`: draw main menu and highscore/instructions views.
- `draw_level()`: draw maze, player, ghosts, and pacgums.
- `draw_hud()`: draw score, lives, level, and remaining time.
- `draw_pause_menu()`: draw pause options.
- `draw_end_screen()`: draw game-over/victory information and name prompt.
- `grid_to_screen(position)`: convert `(x, y)` grid coordinates into pixel coordinates.

---

## 5. Shared interface agreements before parallel work

Agree on these before implementing movement and rendering:

1. Maze data remains the generator's original `list[list[int]]` representation.
2. Grid access is `maze[y][x]`; character positions are `(x, y)`.
3. Engine positions are grid/tile positions. UI converts them to pixels.
4. UI captures keyboard input and sends direction/pause/cheat commands to `Game`.
5. Engine validates movement and owns all gameplay rules.
6. UI reads state and draws it; it does not modify game positions directly.
7. Decide the exact method names and data returned by `Game.get_state()` and `Level.get_state()` together.
8. Agree how elapsed time is passed from the UI loop to `Game.update()` before implementing timed movement.

---

## 6. 25-day task plan

The dates below assume the first workday is **9 December 2026**. Each task has an owner:
- **Engine:** engine developer
- **UI:** UI developer
- **Both:** pair agreement, integration, or joint testing

| Day / deadline | Owner | Tasks and deliverable |
|---|---|---|
| **Day 1 — 9 Dec** | Both | Read this structure and the subject requirements. Confirm the class list, responsibilities, method names, coordinate convention, maze representation, and engine/UI boundary. Inspect the existing renderer and choose the library already used by the project. |
| **Day 2 — 10 Dec** | UI | Set up the chosen graphical library and run a minimal window. Learn only the essentials needed: window creation, drawing, event handling, and the main loop. |
| **Day 2 — 10 Dec** | Engine | Finalize `MazeWrapper` interface and verify the generator's grid, dimensions, entry/exit, and wall encoding. Test legal and illegal neighbor movement conceptually and with small checks. |
| **Day 3 — 11 Dec** | UI | Display the actual generated maze at different configured dimensions. Deliver a correctly scaled maze renderer. |
| **Day 3 — 11 Dec** | Engine | Complete maze access helpers: bounds, walkable positions, and checking movement through wall bits. Find and verify valid player/ghost start positions. |
| **Day 4 — 12 Dec** | Both | Integrate maze generation and rendering. Confirm that engine and UI use the same grid and `(x, y)` positions. No duplicate maze data or second generator. |
| **Days 5–6 — 13–14 Dec** | Engine | Implement `Player` state and grid movement: four directions, wall blocking, stopping at walls, tile-center turns, reversal, and no buffered input. |
| **Days 5–6 — 13–14 Dec** | UI | Draw Pac-Man at the grid position supplied by the engine. Keep rendering independent of movement calculations. |
| **Day 7 — 15 Dec** | UI + Engine | Connect keyboard input to `Game`/`Player`. Demonstrate Pac-Man moving through corridors without crossing walls. **Milestone 1: playable Pac-Man movement in the generated maze.** |
| **Days 8–9 — 16–17 Dec** | Engine | Implement `Ghost`: four identities, corner starts, legal movement, target selection/personality, and basic chase behavior. |
| **Days 8–9 — 16–17 Dec** | UI | Render all four ghosts using positions supplied by the engine. Add basic HUD layout for score, lives, level, and time. |
| **Day 10 — 18 Dec** | Both | Integrate and test ghosts in the rendered maze. Verify they stay in corridors and respond to the player. |
| **Days 11–12 — 19–20 Dec** | Engine | Implement pacgum placement/collection in `Level`, scoring events, super-pacgum frightened mode, ghost eating/respawn, and level completion detection. |
| **Days 11–12 — 19–20 Dec** | UI | Render normal/super pacgums, frightened ghosts, and updated HUD values. |
| **Day 13 — 21 Dec** | Both | Integrate and test collection, scoring, frightened behavior, and ghost respawning. **Milestone 2: core level gameplay works.** |
| **Days 14–15 — 22–23 Dec** | Engine | Implement `LevelManager` and `Game` flow: score, lives, level progression, timeout/game over, victory, pause state, and invincibility cheat. |
| **Days 14–15 — 22–23 Dec** | UI | Add main menu, pause menu, game-over/victory screens, instructions, and highscore display. Use one UI class unless the existing code already has a clear split. |
| **Day 16 — 24 Dec** | Both | Integrate menus and game flow. Verify pause/resume, return to menu, life loss, level transitions, timeout, and cheat toggle. |
| **Days 17–18 — 25–26 Dec** | Engine | Complete `Parser` recovery/default behavior and `HighscoreManager` load/validate/sort/save behavior. Integrate configuration values into `Game` and levels. |
| **Days 17–18 — 25–26 Dec** | UI | Complete name entry on game end, highscore presentation, and screen transitions. |
| **Day 19 — 27 Dec** | Both | Test configuration edge cases, highscore file errors, all required game rules, and all 10 levels. **Milestone 3: feature-complete game.** |
| **Days 20–21 — 28–29 Dec** | Both | Fix bugs, test unusual maze dimensions, test repeated games, check timer behavior, test collisions and respawns, and verify no crashes on invalid/missing files. |
| **Day 22 — 30 Dec** | Engine | Run lint and type checks; add/fix type hints, docstrings, and exception handling. Check resource cleanup. |
| **Day 22 — 30 Dec** | UI | Test window closing, keyboard behavior, resizing/scaling if supported, and visual readability. |
| **Day 23 — 31 Dec** | Both | Write/update README: installation, run instructions, controls, configuration/defaults, highscores, maze generation, architecture, project management, resources, and AI usage. Prepare Makefile targets required by the subject. |
| **Day 24 — 1 Jan** | Both | Full clean test from a fresh checkout/setup. Verify launch command, Makefile, configuration, highscores, gameplay, and submission files. Freeze new features; fix only important defects. |
| **Day 25 — 2 Jan** | Both | Final acceptance test and submission. Confirm both team members can explain the architecture and every important gameplay rule. **Hard deadline.** |

---

## 7. Milestones and acceptance criteria

### Milestone 1 — 15 December
- Generated maze is displayed correctly.
- Pac-Man is visible at a valid starting tile.
- Keyboard controls move Pac-Man in four directions.
- Pac-Man cannot move through walls and stops at blocked paths.

### Milestone 2 — 21 December
- Four ghosts move autonomously and remain in corridors.
- Pacgums and super pacgums can be collected.
- Score changes correctly.
- Frightened mode works and eaten ghosts respawn.

### Milestone 3 — 27 December
- Lives, level progression, timeout, victory, game over, pause, and cheat mode work.
- Configuration defaults/recovery work.
- Highscores load and save.
- All required levels can be played.

### Final — 2 January
- Required subject features are tested.
- README and Makefile are complete.
- Lint/type checks have been run and important issues fixed.
- The project launches from the documented command.
- Both team members understand the code well enough to explain it.

---

## 8. Scope control: what not to build

Do **not** add these unless a real implementation problem makes one necessary:

- `GhostManager`
- `GhostAI`
- `PacgumManager`
- `SuperPacgum` subclass
- `ScoreManager`
- `LifeManager`
- `CollisionManager`
- `GameState` class or state-pattern hierarchy
- `Character` / `Entity` inheritance hierarchy
- A separate class for every menu or screen
- A second maze renderer if one already exists

If a method becomes long, first consider splitting the method inside its existing class. A long method does not automatically justify a new class.

## 9. Deadline rule

The schedule intentionally leaves only a short final stabilization period. If a task slips, reduce optional polish rather than pushing the deadline:

1. Preserve required gameplay and subject requirements.
2. Prefer a simple working implementation over sophisticated ghost behavior or animations.
3. Do not add new architecture late in the project.
4. Freeze new features on **1 January 2027**.
5. Keep **2 January 2027** for final verification and submission only.


| Pygame function                | MiniLibX equivalent                | Verdict                          |
| ------------------------------ | ---------------------------------- | -------------------------------- |
| `pygame.init()`                | `mlx_init()`                       | Equivalent                       |
| `pygame.display.set_mode()`    | `mlx_new_window()`                 | Equivalent                       |
| `pygame.display.set_caption()` | `mlx_set_window_title()`           | Equivalent (version-dependent)   |
| `pygame.event.get()`           | `mlx_hook()` / `mlx_loop()`        | Equivalent (different mechanism) |
| `pygame.draw.rect()`           | No dedicated drawing function      | No direct equivalent             |
| `pygame.draw.line()`           | No dedicated drawing function      | No direct equivalent             |
| `screen.fill()`                | No dedicated fill function         | No direct equivalent             |
| `pygame.display.flip()`        | `mlx_put_image_to_window()`        | Equivalent (different mechanism) |
| `pygame.quit()`                | `mlx_destroy_window()` and cleanup | Equivalent (different mechanism) |
| `pygame.QUIT`                  | Window close event hook            | Equivalent                       |
| `pygame.KEYDOWN`               | Keyboard event hook                | Equivalent                       |
| `pygame.K_UP`                  | Keyboard keycode                   | Equivalent                       |
| `pygame.K_RIGHT`               | Keyboard keycode                   | Equivalent                       |
| `pygame.K_DOWN`                | Keyboard keycode                   | Equivalent                       |
| `pygame.K_LEFT`                | Keyboard keycode                   | Equivalent                       |
| `Tk()`                         | No direct equivalent               | No direct equivalent             |
| `winfo_screenwidth()`          | `mlx_get_screen_size()`            | Equivalent (version-dependent)   |
| `winfo_screenheight()`         | `mlx_get_screen_size()`            | Equivalent (version-dependent)   |