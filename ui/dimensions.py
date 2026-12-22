from engine.ghost import Ghost
from engine.player import Player

class Dimension:
    def __init__(self):
        self.cell_width: int = None
        self.cell_height: int = None
        self.maze_width_pixels: int = None
        self.maze_height_pixels: int = None
        self.maze_x: int = None
        self.maze_y: int = None

    def get_screen_dimension(self) -> tuple[int, int]:
        width, height = (1920, 1080)
        return (width, height)
    
    def grid_to_screen(self, position: tuple[int, int]) -> tuple[int, int]:
        x, y = position
        
        pixel_x = int(self.maze_x + x * self.cell_width)
        pixel_y = int(self.maze_y + y * self.cell_height)
        return (pixel_x, pixel_y)

    def player_dimensions(self, player: Player) -> None:
        px, py = self.grid_to_screen(player.position)
        player.initial_pixel_x = px
        player.initial_pixel_y = py
        player.current_pixel_x = px
        player.current_pixel_y = py
        player.target_pixel_x = px
        player.target_pixel_y = py

    def ghosts_initial(self, ghosts: dict[str, Ghost]) -> None:
        for ghost in ghosts.values():
            gx, gy = self.grid_to_screen(ghost.position)
            ghost.initial_pixel_x = gx
            ghost.initial_pixel_y = gy
            ghost.current_pixel_x = gx
            ghost.current_pixel_y = gy
            ghost.target_pixel_x = gx
            ghost.target_pixel_y = gy

    def get_rectangle_coordinates_player(
            self, position: tuple[int, int], scale: float
            ) -> tuple[tuple[int, int], tuple[int, int]]:
        """ Return ((x_min, y_min), (x_max, y_max)) coordinates of rectable,
            calculated from start pixels and scale
        """
        x_min, y_min = position
        x_min_centered = x_min + ((self.cell_width - self.cell_width * scale) / 2)
        y_min_centered = y_min + ((self.cell_height - self.cell_height * scale) / 2)
        x_max = x_min_centered + self.cell_width * scale
        y_max = y_min_centered + self.cell_height * scale
        return ((x_min_centered, y_min_centered), (x_max, y_max))

    def get_rectangle_coordinates_character(
                self, position: tuple[int, int], scale: float
                ) -> tuple[tuple[int, int], tuple[int, int]]:
            """ Return ((x_min, y_min), (x_max, y_max)) coordinates of rectangle,
                calculated from start pixels and scale
            """
            x_min, y_min = self.grid_to_screen(position)
            x_min_centered = x_min + ((self.cell_width - self.cell_width * scale) / 2)
            y_min_centered = y_min + ((self.cell_height - self.cell_height * scale) / 2)
            x_max = x_min_centered + self.cell_width * scale
            y_max = y_min_centered + self.cell_height * scale
            return ((x_min_centered, y_min_centered), (x_max, y_max))

    def get_maze_dimensions(self, maze: list[list[int]], width: int, height: int):
        TOP_MARGIN = 90
        BOTTOM_MARGIN = 70
        # SIDES_MARGIN = 0
        ROWS = len(maze)
        COLS = len(maze[0])

        # available_width = WIDTH - SIDES_MARGIN * 2
        available_width = width
        available_height = height - TOP_MARGIN - BOTTOM_MARGIN
        cell_size = min(available_width // COLS, available_height // ROWS)
        self.cell_height = cell_size
        self.cell_width = cell_size
        # self.cell_height = available_height / ROWS
        # self.cell_width = available_width / COLS
        # self.cell_height = available_height // ROWS
        # self.cell_width = available_width // COLS
        self.maze_width_pixels = self.cell_width * COLS
        self.maze_height_pixels = self.cell_height * ROWS

        self.maze_x = (available_width - self.maze_width_pixels) / 2
        self.maze_y = TOP_MARGIN + (available_height - self.maze_height_pixels) / 2