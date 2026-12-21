import os
import sys
import time
from tkinter import Tk

import pygame

from engine.game import Game, GAMESTATE
from engine.maze_wrapper import Direction
from engine.player import Player
from ui.draw_menu import DrawMenu
from ui.hud_render import HudRender
from engine.ghost import Ghost, GHOST_MODE
from ui.game_over_menu import GameOverMenu
from ui.renderer import Render
from ui.dimensions import Dimension
from ui.input_handler import InputHandler
from ui.visual_state import VisualState
class GameUI:
    """Manage the game graphical interface, using pygame"""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.game.start()
        self.maze = game.level_manager.current_level.maze
        self.ghosts = game.level_manager.current_level.ghosts
        
        self.pacgums: dict[str, list] = self.game.level_manager.current_level.pacgums_positions
        self.super_pacgums: list | None = self.pacgums.get("super_pacgums_tiles")
        self.normal_pacgums: list | None = self.pacgums.get("pacgums_tiles")
        self.frightened_mode: bool = self.game.frightened_mode
        self.last_frightened_mode: bool = self.game.frightened_mode
        self.dimensions: Dimension = Dimension()
        self.player: Player = game.level_manager.current_level.player
        
    def run_game(self) -> None:
        pygame.init()
        running = True
        width, height = self.dimensions.get_screen_dimension()
        self.dimensions.get_maze_dimensions(self.maze, width, height)
        self.game.dimensions = self.dimensions
        self.dimensions.player_dimensions(self.player)
        self.dimensions.ghosts_initial(self.ghosts) 
        screen: pygame.Surface = pygame.display.set_mode((width, height))
        render = Render(screen, self.game, self.maze, self.dimensions, self.player)
        input_handler = InputHandler()
        hud = HudRender(screen, width, height, self.game)
        visual = VisualState(self.dimensions, self.game)
        menu = DrawMenu(screen, width, height, self.game)
   
        render.create_maze_once(self.maze, width, height)
        
        pygame.display.set_caption("PACMAN")

        fps = 60
        frame_time = 1.0 / fps

        last = time.perf_counter()

        menu.draw_menu()
        if menu.game_state == "exit":
            running = False
        while running:
            if self.game.game_state == GAMESTATE.GAMEOVER:
                running = False
                GameOverMenu(screen, width, height, self.game).draw_menu()
                continue
            
            self.frightened_mode = self.game.frightened_mode
            if self.frightened_mode != self.last_frightened_mode:
                render.create_maze_once(self.maze, width, height)
            self.last_frightened_mode = self.frightened_mode 
            now = time.perf_counter()
            dt = now - last
            last = now

            events = pygame.event.get()
            running = input_handler.handle_events(events, self.player)
            visual.move_player(self.player, dt)
            screen.fill((0, 0, 0))

            self.game.update(dt)

            render.draw()
            hud.draw_hud()

            visual.move_ghosts(dt)
            
            pygame.display.flip()
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()
    
   