from ui.maze_renderer import MazeRenderer
from ui.character_renderer import CharacterRenderer
from ui.pacgum_renderer import PagumsRender
from engine.player import Player
from ui.dimensions import Dimension
from engine.game import Game
import pygame

class Render:
    def __init__(self, screen: pygame.Surface, game: Game, maze, dimensions: Dimension, player: Player):
        self.player = player
        self.screen = screen
        self.s_width, self.s_height = self.screen.get_size()
        self.maze = maze
        self.player_pixel_x = None
        self.player_pixel_y = None
        self.target_pixel_y = None
        self.cell_width = dimensions.cell_width
        self.cell_height = dimensions.cell_height
        self.maze_width = dimensions.maze_width
        self.maze_height = dimensions.maze_height
        self.maze_x = dimensions.maze_x
        self.maze_y = dimensions.maze_y
        self.maze_render = MazeRenderer(game, self.maze_x, self.maze_y, self.cell_width, self.cell_height)
        self.create_maze_once = self.maze_render.create_maze_once
        self.character_render = CharacterRenderer(game)
        self.pugums_render = PagumsRender(game, dimensions)

    def dimensions(self):
        if self.player_pixel_x is None:
            px, py = self.player.position
            self.player_pixel_x = self.maze_x + px * self.cell_width
            self.player_pixel_y = self.maze_y + py * self.cell_height

            self.target_pixel_x = self.player_pixel_x
            self.target_pixel_y = self.player_pixel_y

    def draw(self):
       
        self.pugums_render.draw_pacgums(self.screen, self.cell_width, self.cell_height)
        self.pugums_render.draw_super_pacgums(self.screen, self.cell_width, self.cell_height)
        self.maze_render.draw_maze(self.screen, self.maze)
        # self.character_render.draw_player(self.player, self.screen)
        # self.character_render.draw_ghost(self.screen, "blinky")
        # self.character_render.draw_ghost(self.screen, "pinky")
        # self.character_render.draw_ghost(self.screen, "inky")
        # self.character_render.draw_ghost(self.screen, "clyde")