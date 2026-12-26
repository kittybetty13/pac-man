import random

from engine.maze_wrapper import Direction, MazeWrapper
from engine.player import Player
from engine.ghost import Ghost, GHOST_MODE
from engine.pac_gums import PACGUM_TYPE, PacGum


class Level:
    """ Only manages level progression """

    def __init__(
            self, number: int, config: dict, seed: int = 0, ) -> None:
        self.number = number
        self.config = config
        self.level_elapsed_time: float = 0
        self.level_paused_time: float = 0
        self.width = config["level"][number]["width"]
        self.height = config["level"][number]["height"]
        self.pacgum_num = config["pacgum"]
        self.seed = seed
        self.pacgums: list[PacGum] = []
        self.super_pacgums: list[PacGum] = []
        self.maze_wrapper: MazeWrapper = MazeWrapper(
                        width=self.width, height=self.height, seed=self.seed)
        self.maze = self.maze_wrapper.get_maze()
        self.player: Player = Player(self.get_maze_center())
        self.pacgums_positions = self.place_pacgums()
        self.collected_pacgums: int = 0
        self.create_level()

    def create_level(self) -> None:
        """ Create the maze, player, four ghosts, pacgums and timer"""
        self.ghosts_inteval = {
            "blinky": 0.4,
            "pinky": 1,
            "inky": 1,
            "clyde": 1
            }
        ghosts = {
            "blinky": (self.maze_wrapper.width - 1, 0),
            "pinky": (0, 0),
            "inky": (
                self.maze_wrapper.width - 1, self.maze_wrapper.height - 1),
            "clyde": (0, self.maze_wrapper.height - 1)
        }
        self.ghosts: dict[str, Ghost] = {ghost: Ghost(
            ghost_type=ghost, corner=corner,
            maze_wrapper=self.maze_wrapper,
            move_interval=self.ghosts_inteval[ghost])
            for ghost, corner in ghosts.items()}
        for type_str, positions in self.pacgums_positions.items():
            # print(type_str)
            if type_str == "super_pacgums_tiles":
                for position in positions:
                    self.super_pacgums.append(
                        PacGum(type=PACGUM_TYPE.SUPER_PACGUM,
                               points=self.config["points_per_super_pacgum"],
                               position=position))
            elif type_str == "pacgums_tiles":
                for position in positions:
                    self.pacgums.append(
                        PacGum(type=PACGUM_TYPE.PACGUM,
                               points=self.config["points_per_pacgum"],
                               position=position))
        # print(self.super_pacgums)

    def get_maze_center(self) -> tuple[int, int]:
        """ Returns the center cell of the maze
        for pac-man initial position, checks first if it is walkable
        if not return the nearest walkable one"""
        directions = [Direction.N, Direction.E, Direction.S, Direction.W]
        center_x = self.maze_wrapper.width // 2
        center_y = self.maze_wrapper.height // 2
        if self.maze_wrapper.is_walkable(center_x, center_y):
            return (center_x, center_y)
        for direction in directions:
            if self.maze_wrapper.can_move(center_x, center_y, direction):
                break
        return (center_x + direction.value[0], center_y + direction.value[1])

    def handle_player_direction(self, direction: Direction) -> None:
        """ Forward player input to Player,
            Collect pacgums and return collected points
        """
        self.player.requested_direction = direction
        self.player.try_move(
            self.player.requested_direction, self.maze_wrapper)

    def place_pacgums(self) -> dict[str, list]:
        """Place ordinary pacgums on eligible tiles and super pacgums
            in the four designated corners."""
        all_eligible_tiles = set(self.maze_wrapper.get_walkable_positions())
        super_pacgums_tiles = {
            (0, 0), (self.width - 1, 0),
            (0, self.height - 1), (self.width - 1, self.height - 1)
        }
        pacgums_tiles: set = all_eligible_tiles.difference(
            super_pacgums_tiles, {self.player.position})

        if self.pacgum_num >= len(pacgums_tiles):
            return {
                "super_pacgums_tiles": list(
                    super_pacgums_tiles),
                "pacgums_tiles": list(pacgums_tiles)
            }
        # we used list because random.sample raises error for using a set in python 3.11
        pacgums_tiles_list: list = random.sample(list(pacgums_tiles), k=self.pacgum_num)
        return {
            "super_pacgums_tiles": list(super_pacgums_tiles),
            "pacgums_tiles": pacgums_tiles_list
        }

    def update(self, dt) -> None:
        """ Update level state"""
        blinky_position = self.ghosts["blinky"].position
        self.level_elapsed_time += dt
        for ghost in self.ghosts.values():
            ghost.update(self.player, blinky_position, dt)
       

class LevelManager:
    """ Only manages level progression """

    def __init__(self, config: dict):
        self.config = config
        self.seed: int = config["seed"]
        self.levels_length: int = len(config["level"])
        self.current_level: Level | None = None
        self.level_count = 0
        self.levels: list[Level] = []
        self.create_all_level()

    def create_all_level(self):
        for i in range(self.levels_length):
            if i == 0:
                self.levels.append(Level(
                    number=i, config=self.config, seed=self.seed))
            else:
                self.levels.append(Level(
                    number=i, config=self.config, seed=0))
        # print(self.levels)

    def reset(self):
        self.level_count = 0
        self.levels = []
        self.create_all_level()
        
    def start_first_level(self) -> None:
        """create the first level with the fixed initial seed  """
        self.current_level = self.levels[self.level_count]

    def load_next_level(self) -> None:
        """create the next level using that level's
            configuration and the required seed rule """
        self.level_count += 1
        self.current_level = self.levels[self.level_count]

    def get_current_level(self) -> Level | None:
        """ Return the current level"""
        return self.current_level

    def has_more_levels(self) -> bool:
        """ Reports whether another level remains"""
        return self.level_count < self.levels_length - 1