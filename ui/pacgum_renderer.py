import pygame
from engine.game import Game
from ui.dimensions import Dimension
class PagumsRender:
    def __init__(self, game: Game, dimensions: Dimension):
        self.game = game
        # self.super_pacgums_tiles = game.level_manager.current_level.pacgums_positions["super_pacgums_tiles"]
        # self.pacgums_tiles = game.level_manager.current_level.pacgums_positions["pacgums_tiles"]
        # self.frightened_mode = game.frightened_mode
        self.grid_to_screen = dimensions.grid_to_screen

    def draw_pacgums(self, screen: pygame.Surface, cell_width, cell_height):
        pacgums_color = (255, 0, 255)
        if self.game.frightened_mode:
            pacgums_color = (25, 22, 184)
    
        for pos in self.game.level_manager.current_level.pacgums_positions["pacgums_tiles"]:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(cell_width * 0.1)
            pacgum_height = int(cell_height * 0.1)
            pixel_x += int((cell_width - pacgum_width) / 2)
            pixel_y += int((cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)
    
    def draw_super_pacgums(self, screen, cell_width, cell_height):
        pacgums_color = (0, 255, 255)

        for pos in self.game.level_manager.current_level.pacgums_positions["super_pacgums_tiles"]:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(cell_width * 0.4)
            pacgum_height = int(cell_height * 0.4)
            pixel_x += int((cell_width - pacgum_width) / 2)
            pixel_y += int((cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)