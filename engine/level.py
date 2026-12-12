from .maze_wrapper import MazeWrapper, Direction
import random
from .player import Player


class Level:
    """ Only manages level progression """

    def __init__(
            self, number: int, config: dict, seed: int = 0, ) -> None:
        self.number = number
        self.width = config["level"][number]["width"]
        self.height = config["level"][number]["height"]
        self.pacgum = config["pacgum"]
        
        self.maze_wrapper: MazeWrapper
        self.maze: list[list[int]] = []
        self.seed = seed
        self.level_timer = 0
        self.create_level()
        self.pacgums_positions = self.place_pacgums()

    def create_level(self) -> None:
        """ Create the maze, player, four ghosts, pacgums and timer"""

        self.maze_wrapper = MazeWrapper(
            width=self.width, height=self.height, seed=self.seed)
        self.maze = self.maze_wrapper.get_maze()
        self.player: Player = Player(self.get_maze_center())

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
        """ Forward player input to Player"""
        self.player.requested_direction = direction
        self.player.try_move(
            self.player.requested_direction, self.maze_wrapper)

    def update(self, elapsed_time: float) -> None:
        """update level timer, frightened timer, player, ghosts,
        and collection/collision checks """
        self.player.update(elapsed_time, MazeWrapper)

    def place_pacgums(self) -> dict[str, list]:
        """Place ordinary pacgums on eligible tiles and super pacgums
            in the four designated corners."""
        all_eligible_tiles = set(self.maze_wrapper.get_walkable_positions())
        super_pacgums_tiles = {
            (0, 0), (self.width - 1, 0),
            (0, self.height - 1), (self.width - 1, self.height - 1)
        }
        pacgums_tiles = all_eligible_tiles.difference(super_pacgums_tiles)
        pacgums_tiles = random.sample(pacgums_tiles, k=self.pacgum)
        return {
                    "super_pacgums_tiles": list(super_pacgums_tiles),
                    "pacgums_tiles": pacgums_tiles
                }


class LevelManager:
    """ Only manages level progression """

    def __init__(self, config: dict):
        self.config = config
        self.seeds: list[int] = [config["seed"]]
        self.current_level_number: int = 0
        self.current_level: Level | None = None
        self.level_count = 0
        self.levels: list[Level] = []

    def start_first_level(self):
        """create the first level with the fixed initial seed  """
        seed = self.seeds[-1]
        self.current_level = Level(
            self.current_level_number, self.config, seed)
        self.levels.append(self.current_level)
        self.level_count += 1

    def load_next_level(self):
        """create the next level using that level's
            configuration and the required seed rule """
        self.current_level_number += 1
        # seed = self.seeds[-1]
        # self.seeds.append(random.seed())
        width = self.config["level"][self.current_level_number]["width"]
        height = self.config["level"][self.current_level_number]["height"]
        self.current_level = Level(
            number=self.current_level_number, width=width,
            height=height)
        self.levels.append(self.current_level)
        self.level_count += 1

    def get_current_level(self) -> Level:
        """ Return the current level"""
        return self.current_level

    def has_more_levels(self) -> bool:
        """ Reports whether another level remains"""
        if len(self.levels < 10):
            return True
        return False
