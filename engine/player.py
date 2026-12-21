from engine.maze_wrapper import Direction, MazeWrapper


class Player:
    """ Owns Pac-Man's position, direction, and movement speed.
        It does not read keyboard events.
    """

    def __init__(
            self, position: tuple[int, int]) -> None:
        """ Constructor"""
        self.position = position
        self.is_moving = False
        self.initial_position = position
        self.initial_direction = Direction.N
        self.requested_direction: Direction | None = None
        self.current_direction = self.initial_direction
        self.initial_pixel_x = None
        self.initial_pixel_y = None
        self.current_pixel_x = None
        self.current_pixel_y = None
        self.target_pixel_x = None
        self.target_pixel_y = None

    # def reset_player(self) -> None:
    #     """ place Pac-Man at the starting tile after losing a life """
    #     self.position = self.initial_position
    #     self.current_direction = self.initial_direction
    
    def reset_player(self) -> None:
        """ place Pac-Man at the starting tile after losing a life """
        self.current_pixel_x = self.initial_pixel_x 
        self.current_pixel_y = self.initial_pixel_y
        self.target_pixel_x = self.initial_pixel_x 
        self.target_pixel_y = self.initial_pixel_y
        self.is_moving = False
        self.position = self.initial_position
        self.current_direction = self.initial_direction
        self.requested_direction = None
        

    def get_position(self) -> tuple[int, int]:
        """ expose the current grid position to Level and UI """
        return self.position

    def try_move(
            self, direction: Direction, maze_wrapper: MazeWrapper
            ) -> bool:
        """ Attempt a legal move; stop at a wall """
        current_x = self.position[0]
        current_y = self.position[1]
        self.requested_direction = direction

        if maze_wrapper.can_move(current_x, current_y, direction):
            self.position = (
                current_x + self.requested_direction.value[0], current_y
                + self.requested_direction.value[1]
            )
            # print("inside Player class", self.position)
            self.current_direction = self.requested_direction
            return True
        return False
