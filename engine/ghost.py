from engine.maze_wrapper import Direction, MazeWrapper
from engine.player import Player


class Ghost:
    """One class instantiated four times, with a type/identity for
    Blinky, Pinky, Inky, or Clyde. """

    def __init__(
            self, ghost_type: str,
            corner: tuple[int, int], direction: Direction,
            mode: str, respawn_timer: float, maze_wrapper: MazeWrapper
    ) -> None:
        """ Constructor """
        self.ghost_type = ghost_type
        self.corner = corner
        self.mode = mode
        self.respawn_timer = respawn_timer
        self.position = corner
        self.direction = direction
        self.maze_wrapper = maze_wrapper

    def choose_target(self,
                      player: Player, blinky_position: tuple[int, int]
                      ) -> tuple[int, int]:
        """ calculate the target based on the ghost's personality """
        if self.ghost_type == "blinky":
            pass
        elif self.ghost_type == "pinky":
            pass
        elif self.ghost_type == "clyde":
            pass
        elif self.ghost_type == "inky":
            pass

    @staticmethod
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
        queue = deque()
        visited_tiles = []
        queue.append(start)
        visited_tiles.append({None: start})
        while queue:
            parent, current = queue.popleft().items()
            visited_tiles.append({parent: current})
            for direction in directions:
                x, y = current
                if self.maze_wrapper.can_move(x, y, direction)\
                        and current not in visited_tiles\
                        and (x, y) not in queue:
                    neighbour = (
                        x + direction.value[0], y + direction.value[1])

                    if neighbour == target:
                        break
                    queue.append({current: neighbour})

        path = []
        while parent is not None:
            path.append(visited_tiles)
