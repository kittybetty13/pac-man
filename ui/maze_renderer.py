import pygame
from engine.game import Game

class MazeRenderer:
    def __init__(self, game: Game, maze_x, maze_y, cell_width, cell_height):
        self.frightened_mode = game.frightened_mode
        self.maze_x = maze_x
        self.maze_y = maze_y
        self.cell_width = cell_width
        self.cell_height = cell_height

    def create_maze_once(self, maze, width, height):
        self.maze_surface = pygame.Surface((width, height))
        self.draw_maze(self.maze_surface, maze)

    def draw_maze(
        self,
        screen: pygame.Surface,
        maze: list[list[int]],
    ) -> tuple[int, int]:
        """Display maze on window"""

        background = (0, 0, 0)
        wall_color = (0, 128, 255)
        PATTERN_COLOR = (255, 102, 255)
        print("game_state", self.frightened_mode)
        if self.frightened_mode:
            print("fri")
            wall_color = (25, 22, 184)
            PATTERN_COLOR = (25, 22, 184)

        ROWS = len(maze)
        COLS = len(maze[0])

        for y in range(ROWS):
            for x in range(COLS):

                cell = maze[y][x]
                pixel_x = int(self.maze_x + x * self.cell_width)
                pixel_y = int(self.maze_y + y * self.cell_height)

                right = pixel_x + int(self.cell_width)
                bottom = pixel_y + int(self.cell_height)

                if cell == 15:
                    for px in range(pixel_x, pixel_x + int(self.cell_width)):
                        for py in range(
                                pixel_y, pixel_y + int(self.cell_height)):
                            screen.set_at((px, py), PATTERN_COLOR)

                if cell & 1:
                    for px in range(
                            pixel_x, pixel_x + int(self.cell_width) + 1):
                        screen.set_at((px, pixel_y), wall_color)
                if cell & 2:
                    for py in range(
                            pixel_y, pixel_y + int(self.cell_height) + 1):
                        screen.set_at((right, py), wall_color)
                if cell & 4:
                    for px in range(
                            pixel_x, pixel_x + int(self.cell_width) + 1):
                        screen.set_at((px, bottom), wall_color)
                if cell & 8:
                    for py in range(
                            pixel_y, pixel_y + int(self.cell_height) + 1):
                        screen.set_at((pixel_x, py), wall_color)
    
   
            
           