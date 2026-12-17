import random

from engine.maze_wrapper import Direction, MazeWrapper
from engine.player import Player
from engine.ghost import Ghost, GHOST_MODE


class Level:
    """ Only manages level progression """

    def __init__(
            self, number: int, config: dict, seed: int = 0, ) -> None:
        self.number = number
        self.width = config["level"][number]["width"]
        self.height = config["level"][number]["height"]
        self.pacgum = config["pacgum"]
        self.pacgums_points: int = config["points_per_pacgum"]
        self.super_pacgums_points: int = config["points_per_super_pacgum"]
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

    def handle_player_direction(self, direction: Direction) -> int:
        """ Forward player input to Player,
            Collect pacgums and return collected points
        """
        
        self.player.requested_direction = direction
        current_player_position = self.player.position
        # print(current_player_position)
        self.player.try_move(
            self.player.requested_direction, self.maze_wrapper)
        if self.player.position != current_player_position:
            return self.collect_pagums()
        return (None, 0)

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

        if self.pacgum >= len(pacgums_tiles):
            return {
                "super_pacgums_tiles": list(
                    super_pacgums_tiles),
                "pacgums_tiles": list(pacgums_tiles)
            }
        pacgums_tiles_list: list = random.sample(pacgums_tiles, k=self.pacgum)
        return {
            "super_pacgums_tiles": list(super_pacgums_tiles),
            "pacgums_tiles": pacgums_tiles_list
        }

    def collect_pagums(self) -> int:
        """ Removes a collected super/pacgums and return its points"""

        if self.player.position in self.pacgums_positions[
                "super_pacgums_tiles"]:
            self.pacgums_positions["super_pacgums_tiles"].remove(
                self.player.position)
            return ("super_pacgum", self.super_pacgums_points)
        if self.player.position in self.pacgums_positions["pacgums_tiles"]:
            self.pacgums_positions["pacgums_tiles"].remove(
                self.player.position)
            return ("pacgum", self.pacgums_points)
        return (None, 0)

    def update(self, dt) -> None:
        """ Update level state"""
        blinky_position = self.ghosts["blinky"].position
        for ghost in self.ghosts.values():
            ghost.update(self.player, blinky_position, dt)
            # print(ghost.ghost_type, ghost.mode)

    def activate_frightened_mode(self) -> None:
        """ Activate frightened mode for all ghosts"""
        for ghost in self.ghosts.values():
            ghost.mode = GHOST_MODE.FRIGHTENED

    def deactivate_frightened_mode(self) -> None:
        """ Deactivate Frightened mode for frightened ghost back to normal"""
        self.ghosts["blinky"].mode = GHOST_MODE.EATEN
        for ghost in self.ghosts.values():
            if ghost.mode == GHOST_MODE.FRIGHTENED:
                ghost.mode = GHOST_MODE.NORMAL

    def check_collisions(self) -> list[Ghost]:
        """ Return a list of Normal/frightened ghosts colliding with player"""
        return [
            ghost for ghost in self.ghosts.values()
            if ghost.mode != GHOST_MODE.EATEN and
            self.player.position == ghost.position
        ]
    

class LevelManager:
    """ Only manages level progression """

    def __init__(self, config: dict):
        self.config = config
        self.seeds: list[int] = [config["seed"]]
        self.levels_length: int = len(config["level"])
        self.current_level_number: int = 0
        self.current_level: Level | None = None
        self.level_count = 0
        self.levels: list[Level] = []

    def start_first_level(self) -> None:
        """create the first level with the fixed initial seed  """
        seed = self.seeds[-1]
        self.current_level = Level(
            self.current_level_number, self.config, seed)
        self.levels.append(self.current_level)
        self.level_count += 1

    def load_next_level(self) -> None:
        """create the next level using that level's
            configuration and the required seed rule """
        self.current_level_number += 1
        self.current_level = Level(
            number=self.current_level_number, config=self.config)
        self.levels.append(self.current_level)
        self.level_count += 1

    def get_current_level(self) -> Level | None:
        """ Return the current level"""
        return self.current_level

    def has_more_levels(self) -> bool:
        """ Reports whether another level remains"""
        return len(self.levels) < self.levels_length