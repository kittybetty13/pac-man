import os
import sys
import time
from tkinter import Tk

import pygame

from engine.game import Game, GAMESTATE
from engine.maze_wrapper import Direction
from engine.player import Player
from ui.draw_menu import DrawMenu
from ui.draw_hud import DrawHud
from engine.ghost import Ghost, GHOST_MODE
from ui.game_over_menu import GameOverMenu


class GameUI:
    """Manage the game graphical interface, using pygame"""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.game.start()
        self.player_pixel_x = None
        self.player_pixel_y = None
        self.target_pixel_x = None
        self.target_pixel_y = None
        self.cell_width = None
        self.cell_height = None
        self.maze_width = None
        self.maze_height = None
        self.maze_x = None
        self.maze_y = None
        self.is_moving = False
        self.has_started = False
        self.player_speed = 300
        self.pacgums = self.game.level_manager.current_level.pacgums_positions
        self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
        self.normal_pacgums = self.pacgums.get("pacgums_tiles")
        self.ghosts_visual = {}
        self.ghosts_speed = 500
        self.ghostss = self.game.level_manager.current_level.ghosts
        self.frightened_mode: bool = self.game.frightened_mode
        self.last_frightened_mode: bool =  self.game.frightened_mode
        

    def run_game(self) -> None:
        """Run game interface with opening window"""
        pygame.init()
        maze = self.game.level_manager.current_level.maze
        player = self.game.level_manager.current_level.player
        width, height = self.get_screen_dimension()
        screen = pygame.display.set_mode((width, height))
        
        self.get_maze_dimensions(maze, width, height)
        self.create_maze_once(maze, width, height)
        self.get_load_pacman_imgs()
        self.hud = DrawHud(screen, width, height, self.game)
        
        running = True
        pygame.display.set_caption("PACMAN")

        # self.menu = DrawMenu(screen, width, height, self.game)

        fps = 60
        frame_time = 1.0 / fps

        last = time.perf_counter()

        # self.menu.draw_menu()
        # game_state = self.menu.game_state
        # print("game_state", game_state)
        # if game_state == "exit":
        #     running = False
        self.get_ghosts_imgs()
        self.get_fri_ghosts_imgs()
    
        while running:
            if self.game.game_state == GAMESTATE.GAMEOVER:
                running = False
                GameOverMenu(screen, width, height, self.game).draw_menu()
                continue
            self.frightened_mode = self.game.frightened_mode
            if self.frightened_mode != self.last_frightened_mode:
                self.create_maze_once(maze, width, height)
            self.last_frightened_mode = self.frightened_mode 
            now = time.perf_counter()
            dt = now - last
            last = now

            events = pygame.event.get()
            running = self.handle_events(events, player)
            self.hud.draw_hud()
            pygame.display.flip()

            self.check_collision(player, self.ghostss)
            self.game.update(dt)
            
            if self.game.game_state == GAMESTATE.LOST_LIFE:
                self.reset_visual_pos(player, self.ghostss)

            self.move_player(player, dt)


            self.move_ghosts(dt)

            # self.game.level_manager.current_level.collect_pagums()

            self.pacgums = self.game.level_manager.current_level.pacgums_positions
            self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
            self.normal_pacgums = self.pacgums.get("pacgums_tiles")

            self.draw(screen, player)
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()

    def draw(self, screen, player):
        
        screen.blit(self.maze_surface, (0, 0))
        if self.player_pixel_x is None:
            px, py = player.position
            self.player_pixel_x = self.maze_x + px * self.cell_width
            self.player_pixel_y = self.maze_y + py * self.cell_height

            self.target_pixel_x = self.player_pixel_x
            self.target_pixel_y = self.player_pixel_y

        self.draw_pacgums(screen)
        self.draw_super_pacgums(screen)
        self.draw_player(player, screen)
        self.draw_ghost(screen, "blinky")
        self.draw_ghost(screen, "pinky")
        self.draw_ghost(screen, "inky")
        self.draw_ghost(screen, "clyde")
        
  

    
    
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
    
   

    def reset_visual_pos(self, player, ghosts):
        self.game.collided_ghosts = []
        x, y = self.grid_to_screen(player.position)
 
        self.player_pixel_x = x
        self.player_pixel_y = y
        self.target_pixel_x = x
        
        self.target_pixel_y = y

        for name, ghost in ghosts.items():
            gx, gy = self.grid_to_screen(ghost.position)
            self.ghosts_visual[name] = {
                "x": gx,
                "y": gy,
                "target_x": gx,
                "target_y": gy
            }
        
        self.is_moving = False
        self.has_started = False
        player.requested_direction = None

    def reset_eaten_ghost(self, ghost_corner, ghost_name):
        x, y = self.grid_to_screen(ghost_corner)
        self.ghosts_visual[ghost_name] = {
            "x": x,
            "y": y,
            "target_x": x,
            "target_y": y
        }
        print("corner", ghost_corner)
    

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
    
    def check_collision(self, player, ghosts):
        x, y = self.grid_to_screen(player.position)
        player_pos_pixel = (x, y)
        for ghost in ghosts.values():
            ghost_x, ghost_y = self.grid_to_screen(ghost.position)
            ghost_pos_pixel = (ghost_x, ghost_y)
            if player_pos_pixel == ghost_pos_pixel:
                print("collision")
                self.reset_visual_pos(player, ghosts)
                self.game.collided_ghosts.append(ghost)
        
