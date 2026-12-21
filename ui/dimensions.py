from tkinter import Tk

class Dimension:
    def __init__(self):
        # self.player_pixel_x = None
        # self.player_pixel_y = None
        # self.target_pixel_X = None
        # self.target_pixel_y = None
        self.cell_width = None
        self.cell_height = None
        self.maze_width = None
        self.maze_height = None
        self.maze_x = None
        self.maze_y = None
        # self.ghosts = ghosts
    def get_screen_dimension(self) -> tuple[int, int]:
        root = Tk()
        width = root.winfo_screenwidth()
        height = root.winfo_screenheight()
        return (width, height)
    
    def grid_to_screen(self, position):
        x, y = position
        
        pixel_x = int(self.maze_x + x * self.cell_width)
        pixel_y = int(self.maze_y + y * self.cell_height)
        return (pixel_x, pixel_y)

    def player_dimensions(self, player):
        # if player.current_pixel_x is None or player.current_pixel_y is None:
        px, py = self.grid_to_screen(player.position)
        player.initial_pixel_x = px
        player.initial_pixel_y = py
        player.current_pixel_x = px
        player.current_pixel_y = py
        player.target_pixel_x = px
        player.target_pixel_y = py

    def ghosts_initial(self, ghosts):
        for  ghost in ghosts.values():
            # print(ghost.position)
            # print(f"in dimension: {ghost}")
            gx, gy = self.grid_to_screen(ghost.position)
            # print(gx, gy)
            # current_ghost_x, current_ghost_y = self.grid_to_screen(ghost.position)
            ghost.intial_pixel_x = gx
            # print(ghost.ghost_type, ghost.intial_pixel_x)
            ghost.inital_pixel_y = gy
            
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
            """ Return ((x_min, y_min), (x_max, y_max)) coordinates of rectable,
                calculated from start pixels and scale
            """
            x_min, y_min = self.grid_to_screen(position)
            x_min_centered = x_min + ((self.cell_width - self.cell_width * scale) / 2)
            y_min_centered = y_min + ((self.cell_height - self.cell_height * scale) / 2)
            x_max = x_min_centered + self.cell_width * scale
            y_max = y_min_centered + self.cell_height * scale
            return ((x_min_centered, y_min_centered), (x_max, y_max))

    def get_maze_dimensions(self, maze, WIDTH, HEIGHT):
        TOP_MARGIN = 90
        BOTTOM_MARGIN = 0
        SIDES_MARGIN = 0
        ROWS = len(maze)
        COLS = len(maze[0])

        available_width = WIDTH - SIDES_MARGIN * 2
        available_height = HEIGHT - TOP_MARGIN - BOTTOM_MARGIN
    
        self.cell_height = (available_height // ROWS) * 0.85
        self.cell_width = (available_width // COLS) * 0.85

        self.maze_width = self.cell_width * COLS
        self.maze_height = self.cell_height * ROWS

        self.maze_x = SIDES_MARGIN + (available_width - self.maze_width) / 2
        self.maze_y = TOP_MARGIN + (available_height - self.maze_height) / 2