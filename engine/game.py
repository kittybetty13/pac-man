from engine.level import LevelManager
from engine.maze_wrapper import Direction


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
            self.score += self.level_manager.\
                    current_level.handle_player_direction(
                        direction)

    def update(self, dt) -> None:
        if self.level_manager.current_level is not None:
            self.level_manager.current_level.update(dt)
        # print(self.score)
        # print(self.level_manager.current_level.number)
