from engine.level import LevelManager
from engine.maze_wrapper import Direction
from engine.ghost import GHOST_MODE
from enum import Enum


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
        self.collided_ghosts = []
        self.eaten_time_elapsed: float = 0
        self.eaten_time_duration: float = 3.0

    def start(self) -> None:
        """begin a new game session, initialize score/lives,
            and start the first level """
        self.score = 0
        self.lives = self.config["lives"]
        self.level_manager.start_first_level()
        # time.sleep(5)
        # self.level_manager.load_next_level()

    def handle_player_direction(self, direction: Direction) -> None:
        """ Forward a direction command to the current player """
        if self.level_manager.current_level is not None:
            # move player and get the score and type of collected pacgum
            
            pacgum_type, score = self.level_manager.\
                    current_level.handle_player_direction(
                        direction)
            # print(pacgum_type)
            self.score += score
            if pacgum_type == "super_pacgum":
                
                self.frightened_mode = True
                # print(self.frightened_mode)
                # set frightened timer
                self.level_manager.current_level.activate_frightened_mode()
                self.frightened_elapsed = 0

    def update(self, dt) -> None:
        # print("engine", self.frightened_mode)
        
        if self.lives <= 0:
            self.game_state = GAMESTATE.GAMEOVER
            return
        if self.lives > 0:
            self.game_state = GAMESTATE.PLAYING

        if self.level_manager.current_level is not None:
            self.level_manager.current_level.update(dt)
            if self.frightened_mode:
                self.frightened_elapsed += dt
                
                if self.frightened_elapsed >= self.frightened_duration:
                    self.frightened_mode = False
                    self.level_manager.current_level.\
                        deactivate_frightened_mode()
            self.handle_collisions(dt)

    def handle_collisions(self, dt):
        # for ghost in self.level_manager.current_level.check_collisions():
        #     print(ghost.ghost_type, ghost.mode)
        
        # collided_ghosts = self.level_manager.current_level.check_collisions()
        # print(self.collided_ghosts)
        if not self.collided_ghosts:
            return
        for ghost in self.collided_ghosts:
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
