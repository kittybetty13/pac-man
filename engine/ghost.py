from engine.maze_wrapper import Direction, MazeWrapper
from engine.player import Player
import math
from enum import Enum
import random


class GHOST_MODE(Enum):
    NORMAL = "normal"
    FRIGHTENED = "frightened"
    EATEN = "eaten"


class Ghost:
    """One class instantiated four times, with a type/identity for
    Blinky, Pinky, Inky, or Clyde. """

    def __init__(
            self, ghost_type: str,
            corner: tuple[int, int],
            maze_wrapper: MazeWrapper,
            mode: GHOST_MODE = GHOST_MODE.NORMAL,
            move_interval: float = 0.4
    ) -> None:
        """ Constructor """
        self.ghost_type = ghost_type
        self.corner = corner
        self.direction: Direction | None = Direction.N
        self.mode: str = mode
        self.respawn_timer: float = 0
        self.position: tuple[int, int] = corner
        self.maze_wrapper: MazeWrapper = maze_wrapper
        self.path = []
        self.move_timer = 0
        self.move_interval = move_interval
        self.current_target: tuple[int, int] | None = None
        self.initial_pixel_x = None
        self.initial_pixel_y = None
        self.current_pixel_x = None
        self.current_pixel_y = None
        self.target_pixel_x = None
        self.target_pixel_y = None
        self.eaten_time: float = 0
        self.eaten_time_duration: float = 3.0
        self.is_moving: bool = False

    def reset_ghost(self) -> None:
        """ Reset Ghost in inital position """
        self.current_pixel_x = self.initial_pixel_x
        self.current_pixel_y = self.initial_pixel_y
        self.target_pixel_x = self.initial_pixel_x
        self.target_pixel_y = self.initial_pixel_y
        self.position = self.corner
        if self.eaten_time >= self.eaten_time_duration:
            self.eaten_time = 0
            self.mode = GHOST_MODE.NORMAL

    def get_target(
            self, player: Player, blinky_position: tuple[int, int]
            ) -> tuple[int, int]:
        """ calculate the target based on the ghost's personality """

        if self.mode == GHOST_MODE.NORMAL:
            if self.ghost_type == "blinky":
                # chase the player directly
                return player.position
            if self.ghost_type == "pinky":
                # chase 4 tiles ahead of player in its direction
                direction = player.current_direction
                target = (
                    player.position[0] + direction.value[0] * 4,
                    player.position[1] + direction.value[1] * 4
                    )
                if not self.maze_wrapper.is_walkable(target[0], target[1]):
                    return player.position
                return target

            if self.ghost_type == "inky":
                # 2 tiles ahead of player direction ->
                # calculate distance between
                # blinky and that spot -> distance * 2
                direction = player.current_direction
                x_two_tiles = player.position[0] + direction.value[0] * 2
                y_two_tiles = player.position[1] + direction.value[1] * 2
                vector_from_blinky = (
                        (x_two_tiles - blinky_position[0]),
                        (y_two_tiles - blinky_position[1])
                        )
                double = (vector_from_blinky[0] * 2, vector_from_blinky[1] * 2)
                target = (
                    (double[0] + blinky_position[0]),
                    (double[1] + blinky_position[1]))
                if not self.maze_wrapper.is_walkable(target[0], target[1]):
                    return player.position
                return target

            if self.ghost_type == "clyde":
                # if distance between clyde > 8 chase else go back to corner
                x_player = player.position[0]
                y_player = player.position[1]
                x_ghost = self.position[0]
                y_ghost = self.position[1]

                distance = math.sqrt(
                    (x_player - x_ghost) ** 2 + (y_player - y_ghost) ** 2)
                if distance > 8:
                    return player.position
                return self.get_random_opposite_target(player)

            return player.position
        else:
            return self.get_random_opposite_target(player)
        
        # return self.corner

    def get_random_opposite_target(self, player: Player):
        """ Return a random walkable cell from the diagonly opposite player 
            region"""
        for region_name, region_cells in self.maze_wrapper.four_regions.items():
            if player.position in region_cells:
                opposite_region = self.maze_wrapper.opposite_regions[region_name]
        return random.choice(self.maze_wrapper.four_regions[opposite_region])

    def find_path(
            self, player: Player, blinky_position: tuple[int, int]
            ) -> list[tuple[int, int]]:
        """ Finds path usinf BFS and the target based on ghost personality"""
        target = self.get_target(
            player=player, blinky_position=blinky_position)
        return self.bfs(self.position, target)

    def bfs(
        self, start: tuple[int, int], target: tuple[int, int]
    ) -> list[tuple[int, int]]:
        """ Return a list of ordered positions
            of the shortest path between start and target
        """
        from collections import deque
        directions = [Direction.N,
                      Direction.E,
                      Direction.W,
                      Direction.S
                      ]
        queue: deque = deque()
        # visited_tiles = []
        queue.append(start)
        parent_child: dict[tuple[int, int],
                           tuple[int, int] | None] = {start: None}

        while queue:
            current = queue.popleft()
            # visited_tiles.append(current)
            x, y = current
            for direction in directions:
                if self.maze_wrapper.can_move(x, y, direction):
                    neighbour = (
                        x + direction.value[0], y + direction.value[1])

                    if neighbour not in parent_child:
                        queue.append(neighbour)
                        parent_child[neighbour] = current
            if current == target:
                break

        rev_path = [target]
        parent = parent_child[target]
        while parent is not None:
            rev_path.append(parent)
            parent = parent_child[parent]

        rev_path.reverse()
        rev_path.pop(0)
        return rev_path

    def update(self, player, blinky_position, dt):
        directions = [Direction.N,
                      Direction.E,
                      Direction.W,
                      Direction.S
                      ]
        if self.mode == GHOST_MODE.EATEN:
            return
        self.move_timer += dt
        new_target = self.get_target(player, blinky_position)
        if not self.path or new_target != self.current_target or \
                self.position == self.current_target:
            self.path = self.find_path(player, blinky_position)

        if self.move_timer >= self.move_interval and self.path:
            self.move_timer = 0
            current_position = self.position
            self.position = self.path.pop(0)
            next_position = self.position
            x_delta = next_position[0] - current_position[0]
            y_delta = next_position[1] - current_position[1]
            for direction in directions:
                if x_delta == direction.value[0] and \
                        y_delta == direction.value[1]:
                    self.direction = direction
