from enum import Enum

from mazegenerator import MazeGenerator


class Direction(Enum):

    N = (0, -1, 1, 4)
    E = (1, 0, 2, 8)
    S = (0, 1, 4, 1)
    W = (-1, 0, 8, 2)


class MazeWrapper:

    def __init__(self, width: int, height: int, seed: int):
        """ Class Constructor """
        self.width = width
        self.height = height
        self.seed = seed
        self.maze: list[list[int]] = MazeGenerator(
            size=(self.width, self.height), seed=seed, perfect=False
            ).maze
        self.four_regions = {
            "Top-left": [(x, y) for y in range(self.height // 2)
                         for x in range(self.width // 2)
                         if self.is_walkable(x, y)],
            "Top-right": [(x, y) for y in range(self.height // 2)
                          for x in range(self.width // 2, self.width)
                          if self.is_walkable(x, y)],
            "Bottom-left": [(x, y)
                            for y in range(self.height // 2, self.height)
                            for x in range(self.width // 2)
                            if self.is_walkable(x, y)],
            "Bottom-right": [(x, y)
                             for y in range(self.height // 2, self.height)
                             for x in range(self.width // 2, self.width)
                             if self.is_walkable(x, y)],
        }
        self.opposite_regions = {
            "Top-left": "Bottom-right",
            "Top-right": "Bottom-left",
            "Bottom-left": "Top-right",
            "Bottom-right": "Bottom-left"
        }

    def get_maze(self) -> list[list[int]]:
        """ return the generated maze"""
        return self.maze

    def is_walkable(self, x: int, y: int) -> bool:
        """ Determine whether a position can be occupied """
        return 0 <= x < self.width and 0 <= y < self.height and \
            self.maze[y][x] != 15

    def can_move(self, x: int, y: int, direction: Direction) -> bool:
        """ Check if we can move from a tile in a direction"""
        if not self.is_walkable(x, y):
            return False
        cell_wall_code = direction.value[2]
        n_cell_wall_code = direction.value[3]
        x_move = direction.value[0]
        y_move = direction.value[1]
        cell = self.maze[y][x]
        if not self.is_walkable(x + x_move, y + y_move):
            return False
        neighbour_cell = self.maze[y + y_move][x + x_move]
        if cell & cell_wall_code == 0 \
                and neighbour_cell & n_cell_wall_code == 0:
            return True
        return False

    def get_walkable_positions(self) -> list:
        """ Provides all eligible positions for character/pacgum placement"""
        walkable_positions = []
        for x in range(self.width):
            for y in range(self.height):
                if self.is_walkable(x, y):
                    walkable_positions.append((x, y))
        return walkable_positions

    def get_maze_center(self) -> tuple[int, int]:
        """ Returns the center cell of the maze
        for pac-man initial position, checks first if it is walkable
        if not return the nearest walkable one"""
        directions = [Direction.N, Direction.E, Direction.S, Direction.W]
        center_x = self.width // 2
        center_y = self.height // 2
        if self.is_walkable(center_x, center_y):
            return (center_x, center_y)
        for direction in directions:
            if self.can_move(center_x, center_y, direction):
                break
        return (center_x + direction.value[0], center_y + direction.value[1])
