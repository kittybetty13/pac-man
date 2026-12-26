from engine.level import LevelManager
from engine.maze_wrapper import Direction
from engine.ghost import GHOST_MODE, Ghost
from enum import Enum
from ui.dimensions import Dimension
from engine.pac_gums import PacGum, PACGUM_TYPE
from engine.highscores_manager import HighscoresManager

class GAMESTATE(Enum):
    PLAYING = "playing"
    LOST_LIFE = "Lost_life"
    GAMEOVER = "Game over"
    WIN_LEVEL = "Win_level"
    WIN = "Win"
    REPLAY = "replay"
    BACK_TO_MENU = "back_to_menu"
    PAUSED = "paused"
    RESUMED = "resumed"
    SAVE_SCORE = "save_score"
    EXIT = "exit"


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
        self.frightened_duration: float = 10.0
        self.frightened_elapsed: float = 0
        self.game_state: GAMESTATE = None
        self.life_lost: bool = False
        self.cheat_mode: bool = False
        self.level_skip: bool = False
        self.paused: bool = False

        self.dimensions: Dimension = None
        self.eaten_ghosts: Ghost = []
        self.highscores_manager = HighscoresManager(config["highscore_filename"])
        # self.ghosts = self.level_manager.current_level.ghosts
        # self.player = self.level_manager.current_level.player

    def start(self) -> None:
        """begin a new game session, initialize score/lives,
            and start the first level """
        self.score = 0
        self.lives = self.config["lives"]
        self.level_manager.reset()
        self.level_manager.start_first_level()

        
    def handle_player_direction(self, direction: Direction) -> None:
        """ Forward a direction command to the current player """
        if self.level_manager.current_level is not None:
            # move player and get the score and type of collected pacgum
            self.level_manager.current_level.handle_player_direction(direction)

    def check_collisions(self, character):
        character_scale = 0
        player_scale = 0.5
        player_min_pix, player_max_pix = self.dimensions.get_rectangle_coordinates_player(
            (self.level_manager.current_level.player.current_pixel_x, self.level_manager.current_level.player.current_pixel_y)
            , player_scale)
        if isinstance(character, Ghost) and character.mode == GHOST_MODE.FRIGHTENED:
            character_scale = 1
        elif isinstance(character, Ghost) and character.mode == GHOST_MODE.NORMAL:
            character_scale = 0.2
        if isinstance(character, PacGum) and character.type == PACGUM_TYPE.PACGUM:
            character_scale = 0.2
        elif isinstance(character, PacGum) and character.type == PACGUM_TYPE.SUPER_PACGUM:
            character_scale = 0.5
        char_min_pix, char_max_pix = self.dimensions.get_rectangle_coordinates_character(character.position, character_scale)
        px_min, py_min = player_min_pix
        px_max, py_max = player_max_pix

        cx_min, cy_min = char_min_pix
        cx_max, cy_max = char_max_pix
        return px_min < cx_max and cx_min < px_max and py_min < cy_max and cy_min < py_max

    def get_collided_ghosts(self):

        return [
            ghost for ghost in self.level_manager.current_level.ghosts.values()
            if self.check_collisions(ghost)
        ]

    def get_collided_pacgums(self):
        return [
            pacgum for pacgum in self.level_manager.current_level.pacgums
            if self.check_collisions(pacgum)
        ]

    def get_collided_superpacgums(self):
        return [
            super_p for super_p in self.level_manager.current_level.super_pacgums
            if self.check_collisions(super_p)
        ]

    def update(self, dt) -> None:
        if self.game_state == GAMESTATE.REPLAY:
            self.level_manager.reset()
            return
        if self.game_state == GAMESTATE.RESUMED:
            self.level_manager.current_level.level_elapsed_time = self.level_manager.current_level.level_paused_time
            self.paused = False
        if self.lives <= 0 or self.level_manager.current_level.\
            level_elapsed_time >= self.config["level_max_time"]:
            self.game_state = GAMESTATE.GAMEOVER
            return
 
        if self.paused:
            self.game_state = GAMESTATE.PAUSED
            self.level_manager.current_level.level_paused_time = self.level_manager.current_level.level_elapsed_time
            self.level_manager.current_level.player.is_moving = False
            for ghost in self.level_manager.current_level.ghosts.values():
                ghost.is_moving = False
            return
        
        if not self.paused and self.lives > 0:

            self.game_state = GAMESTATE.PLAYING
            for ghost in self.level_manager.current_level.ghosts.values():
                ghost.is_moving = True
        if self.game_state == GAMESTATE.PLAYING:
            if self.level_manager.current_level is not None:
                self.level_manager.current_level.update(dt)
                self.handle_collisions_ghosts()
                self.handle_collisions_pacgums()
                eaten_ghosts = self.eaten_ghosts.copy()
                for ghost in eaten_ghosts:
                    ghost.eaten_time += dt
                    if ghost.eaten_time >= ghost.eaten_time_duration:
                        ghost.reset_ghost()
                        self.eaten_ghosts.remove(ghost)
                if self.frightened_mode:
                    self.frightened_elapsed += dt
                    if self.frightened_elapsed >= self.frightened_duration:
                        self.deactivate_frightened_mode()

    def handle_collisions_ghosts(self):

        collided_ghosts = self.get_collided_ghosts()

        if not collided_ghosts:
            return
        for ghost in collided_ghosts:
            if ghost.mode == GHOST_MODE.FRIGHTENED:
                ghost.mode = GHOST_MODE.EATEN
                # ghost.reset_ghost()

                if ghost not in self.eaten_ghosts:
                    self.eaten_ghosts.append(ghost)
                self.score += self.config["points_per_ghost"]
            elif ghost.mode == GHOST_MODE.NORMAL and not self.cheat_mode:
                # print("im normal")
                self.lives -= 1
                self.game_state = GAMESTATE.LOST_LIFE
                self.level_manager.current_level.player.reset_player()
                for g in self.level_manager.current_level.ghosts.values():

                    g.reset_ghost()

            # elif ghost.mode == GHOST_MODE.EATEN:
            #     ghost.reset_ghost()

    def handle_collisions_pacgums(self):
        if self.level_manager.current_level.collected_pacgums == self.\
            level_manager.current_level.pacgum_num:
            self.game_state = GAMESTATE.WIN_LEVEL

        pacgums = self.get_collided_pacgums()
        super_pacgums = self.get_collided_superpacgums()
        for pacgum in pacgums:
            self.score += pacgum.points
            self.level_manager.current_level.collected_pacgums += 1
            self.level_manager.current_level.pacgums.remove(pacgum)

        for super_pacgum in super_pacgums:
            self.score += super_pacgum.points
            self.level_manager.current_level.super_pacgums.remove(super_pacgum)
            if not self.frightened_mode:
                self.activate_frightened_mode()

    def activate_frightened_mode(self) -> None:
        """ Activate frightened mode for all ghosts"""
        self.frightened_mode = True
        self.frightened_elapsed = 0
        for ghost in self.level_manager.current_level.ghosts.values():
            if ghost.mode == GHOST_MODE.NORMAL:
                ghost.mode = GHOST_MODE.FRIGHTENED

    def deactivate_frightened_mode(self) -> None:
        """ Deactivate Frightened mode for frightened ghost back to normal"""
        self.frightened_mode = False
        self.frightened_elapsed = 0
        for ghost in self.level_manager.current_level.ghosts.values():
            if ghost.mode == GHOST_MODE.FRIGHTENED:
                ghost.mode = GHOST_MODE.NORMAL
