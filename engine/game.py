from engine.level import LevelManager
from engine.maze_wrapper import Direction
from engine.ghost import GHOST_MODE
from enum import Enum
from ui.dimensions import Dimension

class GAMESTATE(Enum):
    PLAYING = "playing"
    LOST_LIFE = "Lost_life"
    GAMEOVER = "Game over"
    WIN = "Win"


class Game:
    """ Owns the whole session state
    and applies consequences from level events"""

    def __init__(
            self, config: dict):
        """ Constructor """
        self.config = config
        self.score = 0
        self.lives = config["lives"]
        self.level_manager = LevelManager(config)
        self.frightened_mode: bool = False
        self.frightened_duration: float = 8.0
        self.frightened_elapsed: float = 0
        self.game_state: GAMESTATE = GAMESTATE.PLAYING
        self.life_lost: bool = False
        self.eaten_time_elapsed: float = 0
        self.eaten_time_duration: float = 3.0
        self.dimensions: Dimension = None
        # self.ghosts = self.level_manager.current_level.ghosts
        # self.player = self.level_manager.current_level.player

    def start(self) -> None:
        """begin a new game session, initialize score/lives,
            and start the first level """
        self.score = 0
        self.lives = self.config["lives"]
        self.level_manager.start_first_level()
        if self.game_state == GAMESTATE.WIN and \
                self.level_manager.has_more_levels():
            self.level_manager.load_next_level()

    def handle_player_direction(self, direction: Direction) -> None:
        """ Forward a direction command to the current player """
        if self.level_manager.current_level is not None:
            # move player and get the score and type of collected pacgum
            self.level_manager.current_level.handle_player_direction(direction)

    def check_collisions(self, character_position):
        player_min_pix, player_max_pix = self.dimensions.get_rectangle_coordinates_player(
            (self.level_manager.current_level.player.current_pixel_x, self.level_manager.current_level.player.current_pixel_y)
            , 0.2)
        char_min_pix, char_max_pix = self.dimensions.get_rectangle_coordinates_character(character_position, 0.2)
        px_min, py_min = player_min_pix
        px_max, py_max = player_max_pix

        cx_min, cy_min = char_min_pix
        cx_max, cy_max = char_max_pix
        return px_min < cx_max and cx_min < px_max and py_min < cy_max and cy_min < py_max

    def get_collided_ghosts(self):
        return [
            ghost for ghost in self.level_manager.current_level.ghosts.values()
            if self.check_collisions(ghost.position)
        ]

    def get_collided_pacgums_positions(self):
        pacgums_positions = self.level_manager.current_level.pacgums_positions["pacgums_tiles"]
        return [
            position for position in pacgums_positions
            if self.check_collisions(position)
        ]

    def get_collided_superpacgums_positions(self):
        super_pacgums_positions = self.level_manager.current_level.pacgums_positions["super_pacgums_tiles"]
        return [
            position for position in super_pacgums_positions
            if self.check_collisions(position)
        ]

    def update(self, dt) -> None:
        
        if self.lives <= 0:
            self.game_state = GAMESTATE.GAMEOVER
            return
        if self.lives > 0:
            self.game_state = GAMESTATE.PLAYING

        if self.level_manager.current_level is not None:
            # self.level_manager.current_level.update(dt)
            self.handle_collisions_ghosts(dt)
            self.handle_collisions_pacgums()
            if self.frightened_mode:
                self.frightened_elapsed += dt
                if self.frightened_elapsed >= self.frightened_duration:
                    self.deactivate_frightened_mode()

    def handle_collisions_ghosts(self, dt):
        collided_ghosts = self.get_collided_ghosts()

        if not collided_ghosts:
            return
        for ghost in collided_ghosts:
            if ghost.mode == GHOST_MODE.FRIGHTENED:
                ghost.mode = GHOST_MODE.EATEN
                self.eaten_time_elapsed += dt
                self.score += self.config["points_per_ghost"]
            elif not self.frightened_mode and ghost.mode == GHOST_MODE.NORMAL:
                self.lives -= 1
                self.game_state = GAMESTATE.LOST_LIFE
                self.level_manager.current_level.player.reset_player()
                for g in self.level_manager.current_level.ghosts.values():
                    g.position = g.corner

            elif ghost.mode == GHOST_MODE.EATEN:
                if self.eaten_time_elapsed >= self.eaten_time_duration:
                    self.eaten_time_elapsed = 0
                    ghost.mode = GHOST_MODE.NORMAL
                    # print(ghost.mode)
                    ghost.position = ghost.corner

    def handle_collisions_pacgums(self):
        pacgums_positions = self.get_collided_pacgums_positions()
        super_pacgums_positions = self.get_collided_superpacgums_positions()
        for position in pacgums_positions:
            self.score += self.config["points_per_pacgum"]
            self.level_manager.current_level.pacgums_positions["pacgums_tiles"].remove(position)

        for super_position in super_pacgums_positions:
            self.score += self.config["points_per_super_pacgum"]
            self.level_manager.current_level.pacgums_positions["super_pacgums_tiles"].remove(super_position)
            self.activate_frightened_mode()

    def activate_frightened_mode(self) -> None:
        """ Activate frightened mode for all ghosts"""
        self.frightened_mode = True
        for ghost in self.level_manager.current_level.ghosts.values():
            ghost.mode = GHOST_MODE.FRIGHTENED

    def deactivate_frightened_mode(self) -> None:
        """ Deactivate Frightened mode for frightened ghost back to normal"""
        self.frightened_mode = False
        self.frightened_elapsed = 0
        for ghost in self.level_manager.current_level.ghosts.values():
            if ghost.mode == GHOST_MODE.FRIGHTENED:
                ghost.mode = GHOST_MODE.NORMAL
