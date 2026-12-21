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
        
        self.pacgums = self.game.level_manager.current_level.pacgums_positions
        self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
        self.normal_pacgums = self.pacgums.get("pacgums_tiles")
        self.ghosts_visual = {}
        self.ghosts_speed = 500
        self.ghostss = self.game.level_manager.current_level.ghosts
        self.frightened_mode: bool = self.game.frightened_mode
        self.last_frightened_mode: bool = self.game.frightened_mode
        self.dimensions = Dimension()
        self.player = game.level_manager.current_level.player
        
    def run_game(self) -> None:
        pygame.init()
        running = True
        width, height = self.dimensions.get_screen_dimension()
        self.dimensions.get_maze_dimensions(self.maze, width, height)
        self.game.dimensions = self.dimensions
        self.dimensions.player_dimensions(self.player)
        self.dimensions.ghosts_initial(self.ghosts) 
            
        screen = pygame.display.set_mode((width, height))
        render = Render(screen, self.game, self.maze, self.dimensions, self.player)
        input_handler = InputHandler()
        hud = HudRender(screen, width, height, self.game)
        visual = VisualState(self.dimensions, self.game)
    
   
    # 
    #     pixel_player_dimension = render.dimensions()
        render.create_maze_once(self.maze, width, height)
    #     self.get_load_pacman_imgs()
    #     self.hud = DrawHud(screen, width, height, self.game)
        
        pygame.display.set_caption("PACMAN")

        fps = 60
        frame_time = 1.0 / fps

        last = time.perf_counter()

    #     # self.menu.draw_menu()
    #     # game_state = self.menu.game_state
    #     # print("game_state", game_state)
    #     # if game_state == "exit":
    #     #     running = False
    #     self.get_ghosts_imgs()
    #     self.get_fri_ghosts_imgs()
        for name, ghost in self.ghosts.items():
            # print(f"in game ui {ghost}")
            print(f"{name}, px_inital = {ghost.initial_pixel_x}")
            print(f"{name}, py_inital = {ghost.initial_pixel_y}")
        while running:
            # for name, ghost in self.ghosts.items():
            #     if ghost.ghost_type == "blinky":
            #         print(ghost.position)
            
            # if self.game.game_state == GAMESTATE.GAMEOVER:
            #     running = False
            #     GameOverMenu(screen, width, height, self.game).draw_menu()
            #     continue
            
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
    #         self.check_collision(player, self.ghostss)
            self.game.update(dt)
            
    #         if self.game.game_state == GAMESTATE.LOST_LIFE:
    #             self.reset_visual_pos(player, self.ghostss)
            # print(self.player.is_moving)
            render.draw()
            hud.draw_hud()
            


            visual.move_ghosts(dt)


    #         self.pacgums = self.game.level_manager.current_level.pacgums_positions
    #         self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
    #         self.normal_pacgums = self.pacgums.get("pacgums_tiles")

            
            pygame.display.flip()
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()
    
   