# Pac-Man Project --- Proposed Class Structure

This document describes the agreed project architecture so far. It is a
**design reference**, not implementation code. Method names are
conceptual; adapt them to the existing code and the graphical library.

The architecture separates the **engine** (game rules and state) from
the **UI** (keyboard input and drawing). The UI owns the main graphical
loop and calls the engine to update the game.

## 1. Overall class diagram

``` mermaid
classDiagram
direction TB

class Parser {
  +DEFAULT_CONFIG
  +parse_config(filename) GameConfig
  +validate_config(data) GameConfig
}

class GameConfig {
  +highscore_filename: str
  +points_per_pacgum: int
  +points_per_super_pacgum: int
  +points_per_ghost: int
  +seed: int
  +level_max_time: int
  +level: list~LevelConfig~
}

class LevelConfig {
  +width: int
  +height: int
}

class Game {
  +config: GameConfig
  +state: GameState
  +score: int
  +lives: int
  +level_manager: LevelManager
  +highscore_manager: HighscoreManager
  +start_game()
  +update()
  +handle_direction(direction)
  +handle_player_collision(ghost)
  +handle_ghost_eaten(ghost)
  +complete_level()
  +game_over()
  +win_game()
  +return_to_menu()
}

class LevelManager {
  +levels_config: list~LevelConfig~
  +current_level_number: int
  +current_level: Level
  +start_first_level()
  +load_next_level()
  +is_last_level() bool
}

class Level {
  +maze_wrapper: MazeWrapper
  +player: Player
  +ghosts: list~Ghost~
  +pacgums: list~Pacgum~
  +remaining_pacgums: int
  +time_remaining: float
  +frightened_time_remaining: float
  +create_level()
  +place_pacgums()
  +update(delta_time)
  +collect_pacgum(position)
  +check_collisions()
  +is_completed() bool
  +is_timed_out() bool
  +reset_characters()
}

class MazeWrapper {
  +width: int
  +height: int
  +seed: int
  +maze: list
  +get_tile(x, y)
  +is_inside(x, y) bool
  +is_wall_between(x, y, direction) bool
  +is_walkable(x, y) bool
}

class Player {
  +position: tuple
  +direction: Direction
  +requested_direction: Direction
  +movement_interval: float
  +move(direction)
  +update(delta_time)
  +can_move(direction) bool
  +reset_position(position)
}

class Ghost {
  +ghost_type: GhostType
  +position: tuple
  +direction: Direction
  +normal_movement_interval: float
  +respawn_time_remaining: float
  +is_frightened: bool
  +is_respawning: bool
  +update(delta_time, player_position, maze)
  +choose_target(player_position, player_direction, blinky_position)
  +choose_next_direction(target, maze)
  +set_frightened(active)
  +eat_and_respawn()
  +reset_position(position)
}

class Pacgum {
  +position: tuple
  +type: PacgumType
  +points: int
}

class HighscoreManager {
  +filename: str
  +highscores: list
  +load()
  +validate_entries()
  +sort_and_limit()
  +add_score(name, score)
  +save()
  +get_highscores()
}

class GameUI {
  +run()
  +handle_keyboard_input()
  +draw()
  +draw_maze(maze)
  +draw_player(position, direction)
  +draw_ghosts(ghosts)
  +draw_pacgums(pacgums)
  +draw_hud(game_state)
  +draw_menu(game_state)
}

class MazeRenderer {
  +draw_maze(maze)
  +draw_character(position, direction)
  +grid_to_screen(position)
}

class GameState {
  <<enumeration>>
  MAIN_MENU
  PLAYING
  PAUSED
  GAME_OVER
  VICTORY
}

class Direction {
  <<enumeration>>
  UP
  RIGHT
  DOWN
  LEFT
}

class GhostType {
  <<enumeration>>
  BLINKY
  PINKY
  INKY
  CLYDE
}

class PacgumType {
  <<enumeration>>
  NORMAL
  SUPER
}

class MazeGenerator {
  <<external package>>
  +maze
  +maze_entry
  +maze_exit
  +shortest_path
}

Parser ..> GameConfig : creates
GameConfig "1" *-- "10" LevelConfig : contains
Game "1" *-- "1" LevelManager : owns
Game "1" *-- "1" HighscoreManager : owns
Game "1" --> "1" GameConfig : uses
LevelManager "1" *-- "1" Level : current level
LevelManager ..> LevelConfig : reads
Level "1" *-- "1" MazeWrapper : uses
Level "1" *-- "1" Player : owns
Level "1" *-- "4" Ghost : owns
Level "1" *-- "0..*" Pacgum : owns
MazeWrapper ..> MazeGenerator : creates
Player ..> MazeWrapper : asks about movement
Ghost ..> MazeWrapper : asks about corridors
GameUI ..> Game : sends input / requests updates
GameUI ..> MazeRenderer : uses
GameUI ..> GameState : displays
Player ..> Direction
Ghost ..> Direction
Ghost ..> GhostType
Pacgum ..> PacgumType
Game ..> GameState
```

## 2. Engine classes and responsibilities

### `Parser`

-   Reads the JSON configuration file, including the required full-line
    `#` comments handling.
-   Validates values and applies defaults according to the subject.
-   Produces one validated `GameConfig`.
-   The parser is used at startup; game components do not independently
    read the configuration file.

### `GameConfig` and `LevelConfig`

-   `GameConfig` contains global settings and the configured level list.
-   Each `LevelConfig` contains the width and height for one level.
-   `Game` owns the parsed configuration and passes relevant settings to
    other components.

### `Game`

Owns the overall game lifecycle and game-wide state: - Current game
state: main menu, playing, paused, game over or victory. - Total score
and remaining lives. - The `LevelManager` and `HighscoreManager`. -
Consequences of collisions reported by the current level. - Transitions
between playing, paused, game over and victory.

`Game` does not draw anything and does not read keyboard hardware
directly. The UI sends commands to it.

### `LevelManager`

-   Creates and replaces the current `Level`.
-   Starts the first level and loads the next one.
-   Tracks the current level number and determines whether the final
    level has been completed.
-   Uses the configured level dimensions and seed rules when creating a
    level.

### `Level`

Owns everything that belongs to one level: - Its generated maze. - One
`Player`. - Four `Ghost` instances. - The level's `Pacgum` objects. -
The level time limit and remaining time. - The shared frightened-mode
timer.

It coordinates updates of the player and ghosts, pacgum collection,
collision detection and level-completion checks. It reports
events/consequences to `Game`; it does not own the total game score or
remaining lives.

### `MazeWrapper`

-   Adapts the assigned `MazeGenerator` package for the engine.
-   Exposes the generated maze and maze-related queries needed by
    movement and AI.
-   Keeps the generator's integer-grid representation; it does not need
    to convert the maze into a separate wall/corridor grid.
-   Interprets the generator's directional wall bits so `Player` and
    `Ghost` do not need to know the package's encoding.

The package's grid is indexed as `maze[y][x]`. Character positions
should use one agreed convention, preferably `(x, y)`. The generator
encodes walls between neighboring cells using bits: north `1`, east `2`,
south `4`, west `8`. A movement check must respect the wall between the
current and neighboring tile, not merely whether the destination is
inside the grid.

### `Player`

-   Stores Pac-Man's grid position and movement direction.
-   Receives direction requests from `Game` (originating from UI
    keyboard input).
-   Decides whether a requested turn/movement is valid, using maze
    queries.
-   Moves one tile at a time according to its movement timing.
-   Does not read keyboard input and does not draw itself.

### `Ghost`

There is one `Ghost` class instantiated four times, with a `GhostType`
identifying Blinky, Pinky, Inky or Clyde. - Each ghost handles its own
movement and target/direction selection. - Target calculation depends on
its identity. - All ghosts share the same normal movement speed. -
During frightened mode, they use the shared fleeing behavior rather than
their normal personalities. - Each ghost handles its own
eaten/respawning state and returns to its assigned corner after the
respawn delay. - `Level` coordinates the shared frightened timer and
updates all four ghosts. There is no separate `GhostManager`.

### `Pacgum`

One representation is used for both ordinary and super-pacgums: -
`position` identifies its grid tile. - `type` distinguishes normal and
super. - `points` represents the configured score value. - `Level`
handles placement, collection and removal.

### `HighscoreManager`

-   Loads and validates the highscore file.
-   Sorts scores and retains the top ten.
-   Adds a completed game's name and score.
-   Saves the updated list.
-   `Game` interacts with it when a game ends and when the highscore
    screen is shown.

## 3. UI classes and responsibilities

The exact class names and structure of the peer's existing renderer are
not yet confirmed. Treat `GameUI` and `MazeRenderer` in the diagram as
conceptual placeholders to map onto the existing code, not as a
requirement to create two new classes.

### UI responsibilities

-   Owns the graphical main loop.
-   Captures keyboard input and translates it into commands such as
    directions, pause and cheat toggle.
-   Calls the engine's update operation.
-   Reads the current game state and draws it.
-   Converts engine grid positions into screen/pixel positions.
-   Draws the maze, Pac-Man, ghosts, pacgums, HUD and menus.

### Engine/UI boundary

-   **UI → engine:** direction commands and other user actions.
-   **Engine → UI:** current state to display, including maze, character
    positions/directions, pacgums, score, lives, level and timer.
-   The engine owns the authoritative game state. The UI must not
    directly modify Pac-Man's position, ghost positions, score, lives or
    pacgum collection state.

## 4. Agreed gameplay rules reflected in this design

-   Exactly ten levels are planned (the subject requires at least ten).
-   The first level uses a fixed seed; later levels use random seeds.
-   Pac-Man starts in a valid central corridor position.
-   Pac-Man moves one tile at a time and cannot cross walls.
-   Pac-Man moves faster than ghosts; all ghosts share the same normal
    speed.
-   Ghosts have individual chase personalities and share a fleeing
    behavior while frightened.
-   Frightened mode lasts 10 seconds.
-   An eaten ghost respawns at its original corner after 5 seconds.
-   Losing a life resets Pac-Man to the center and all ghosts to their
    corners; eaten pacgums stay collected, frightened mode is cancelled,
    and there is no temporary invincibility.
-   Normal and super-pacgums must both be collected to complete a level.
-   Level timeout causes game over.
-   Completing a level immediately loads the next level.
-   Remaining lives and total score carry between levels.
-   ESC pauses and opens the pause menu.
-   The cheat mode currently planned is Pac-Man invincibility.
-   Collision detection is coordinated by `Level`; `Game` applies
    game-wide consequences such as losing a life or awarding ghost
    points.

## 5. Decisions intentionally left open

Do not block the first playable milestone on these details: - Exact
timing API and whether the UI passes elapsed time (`delta_time`) to the
engine. - Exact names/signatures of public methods between UI and
engine. - Exact renderer class structure; inspect the peer's existing
code before deciding. - Exact direction tie-breaking priority for ghost
movement. - Exact central walkable tile chosen for Pac-Man's initial
position. - How the UI represents smooth animation between grid tiles.

## 6. Suggested implementation order

1.  Agree on the engine/UI data contract and coordinate convention.
2.  Finalize the maze-query interface in `MazeWrapper`.
3.  Determine a valid initial Pac-Man position.
4.  Finalize `Player` attributes and movement responsibilities.
5.  Connect the existing renderer to the engine's maze and player state.
6.  Implement keyboard-to-direction communication.
7.  Test movement and wall restrictions in the rendered maze.
8.  Add ghosts, pacgums, level progression, scoring and highscore
    behavior afterward.

**Keep the design simple:** do not add manager classes or abstractions
unless implementation reveals a real need. This diagram records the
current decisions and should be updated when you and your peer agree on
an interface or change a responsibility.
