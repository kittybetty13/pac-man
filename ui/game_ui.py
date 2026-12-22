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
from ui.renderer import LevelRenderer
from ui.dimensions import Dimension
from ui.input_handler import InputHandler
from ui.visual_state import VisualState
class GameUI:
    """Manage the game graphical interface, using pygame"""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.dimensions: Dimension = Dimension()
        self.init_game()
        

    def init_game(self):
        self.game.start()
        self.game.dimensions = self.dimensions
        self.screen_width, self.screen_height = self.\
            dimensions.get_screen_dimension()
        self.frightened_mode: bool = self.game.frightened_mode
        self.last_frightened_mode: bool = self.game.frightened_mode
        self.screen: pygame.Surface = pygame.display.set_mode(
            (self.screen_width, self.screen_height))
        self.hud = HudRender(
            self.screen, self.screen_width, self.screen_height, self.game)
        self.init_level()

    def init_level(self):
        self.maze = self.game.level_manager.current_level.maze
        self.ghosts = self.game.level_manager.current_level.ghosts
        self.player: Player = self.game.level_manager.current_level.player
        self.pacgums: dict[str, list] = self.game.level_manager.\
            current_level.pacgums_positions
        self.dimensions.get_maze_dimensions(
            self.maze, self.screen_width, self.screen_height)
        self.dimensions.player_dimensions(self.player)
        self.dimensions.ghosts_initial(self.ghosts)
        self.super_pacgums: list | None = self.pacgums.get(
            "super_pacgums_tiles")
        self.normal_pacgums: list | None = self.pacgums.get("pacgums_tiles")
        self.level_render = LevelRenderer(
            self.screen, self.game, self.maze, self.dimensions, self.player)
        self.input_handler = InputHandler()
        self.visual = VisualState(self.dimensions, self.game)
        self.level_render.create_maze_once(self.maze, self.screen_width, self.screen_height)
        self.game.frightened_mode = False
        self.frightened_mode: bool = self.game.frightened_mode
        

    def run_game(self) -> None:
        
        # self.init_game()
        pygame.init()
        running = False
        menu = DrawMenu(self.screen, self.screen_width, self.screen_height, self.game)
        pygame.display.set_caption("PACMAN")

        fps = 60
        frame_time = 1.0 / fps
        menu.draw_menu()
        if self.game.game_state == GAMESTATE.PLAYING:
            running = True
            last = time.perf_counter()
        
        while running:
            # print(self.game.game_state)
            # self.init_level()
            
            # print(self.game.game_state)
            # print(self.game.level_manager.current_level.level_elapsed_time)
            if self.game.game_state == GAMESTATE.GAMEOVER:
                running = False
                GameOverMenu(self.screen, self.screen_width, self.screen_height, self.game).draw_menu()
                continue
            if self.game.game_state == GAMESTATE.WIN_LEVEL:
                
                self.game.game_state = GAMESTATE.PLAYING
                print("update win")
                if self.game.level_manager.has_more_levels():
                    print(f"has more {self.game.level_manager.level_count} {self.game.level_manager.levels_length}")
                    self.game.level_manager.load_next_level()
                    self.init_level()
                    print(f" height {self.game.level_manager.current_level.height}")
                else:
                    self.game.game_state = GAMESTATE.WIN
                    break
                    
            # if self.game.game_state == GAMESTATE.WIN_LEVEL:
            #     print("win")
            #     print(f"level count : {self.game.level_manager.level_count}")
            #     
            #     for ghost in self.game.level_manager.current_level.ghosts.values():
            #         print(ghost.current_pixel_x)
                
                # break


            self.frightened_mode = self.game.frightened_mode
            if self.frightened_mode != self.last_frightened_mode:
                self.level_render.create_maze_once(self.maze, self.screen_width, self.screen_height)
            self.last_frightened_mode = self.frightened_mode 
            now = time.perf_counter()
            dt = now - last
            last = now
            self.game.update(dt)

            events = pygame.event.get()
            running = self.input_handler.handle_events(events, self.player)
            self.visual.move_player(self.player, dt)
            self.screen.fill((0, 0, 0))

            self.level_render.draw()
            self.hud.draw_hud()

            self.visual.move_ghosts(dt)
            
            pygame.display.flip()
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()
    
   