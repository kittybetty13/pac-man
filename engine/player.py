from .maze_wrapper import Direction, MazeWrapper


class Player:
    """ Owns Pac-Man's position, direction, and movement speed.
        It does not read keyboard events.
    """

    def __init__(
            self, position: tuple[int, int]) -> None:
        """ Constructor"""
        self.position = position
        self.initial_position = position
        self.initial_direction = Direction.N
        self.requested_direction: Direction | None = None
        self.current_direction = self.initial_direction
        self.time_interval: float = 0.15
        self.time_counter: float = 0

    def reset_player(self) -> None:
        """ place Pac-Man at the starting tile after losing a life """
        self.position = self.initial_position
        self.time_counter: float = 0
        self.current_direction = self.initial_direction

    def get_position(self) -> tuple[int, int]:
        """ expose the current grid position to Level and UI """
        return self.position

    def try_move(
            self, direction: Direction, maze_wrapper: MazeWrapper
            ) -> None:
        """ Attempt a legal move; stop at a wall """
        current_x = self.position[0]
        current_y = self.position[1]
        self.requested_direction = direction

        if maze_wrapper.can_move(current_x, current_y, direction):
            self.position = (
                current_x + self.requested_direction.value[0], current_y
                + self.requested_direction.value[1]
            )
            self.current_direction = self.requested_direction

    def update(self, elapsed_time: float, maze_wrapper: MazeWrapper) -> None:
        """advance movement when the movement interval is reached """
        self.time_counter += elapsed_time
        if self.time_counter > self.time_interval:
            self.time_counter = 0
