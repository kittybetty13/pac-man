import os
import sys
import time
from tkinter import Tk

import pygame

from engine.game import Game
from engine.maze_wrapper import Direction
from ui.draw_menu import DrawMenu
from ui.draw_hud import DrawHud
from engine.ghost import Ghost


class GameUI:
    """Manage the game graphical interface, using pygame"""

    def __init__(self, game: Game) -> None:
        self.game = game

    def run_game(self) -> None:
        """Run game interface with opening window"""
        pygame.init()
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
        self.player_speed = 250
        self.pacgums = self.game.level_manager.current_level.pacgums_positions
        self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
        self.normal_pacgums = self.pacgums.get("pacgums_tiles")
        self.ghosts_visual = {}
        self.ghosts_speed = 420
        maze = self.game.level_manager.current_level.maze

        running = True
        player = self.game.level_manager.current_level.player
        width, height = self.get_screen_dimension()
        screen = pygame.display.set_mode((width, height))
        self.create_maze_once(maze, width, height)
        self.get_load_pacman_imgs()
        pygame.display.set_caption("PACMAN")

        self.hud = DrawHud(screen, width, height, self.game)
        self.menu = DrawMenu(screen, width, height, self.game)

        fps = 60
        frame_time = 1.0 / fps

        last = time.perf_counter()

        self.menu.draw_menu()
        game_state = self.menu.game_state
        # print("game_state", game_state)
        if game_state == "exit":
            running = False
            
        img_size = self.get_ghosts_imgs()
        while running:
            now = time.perf_counter()
            dt = now - last
            last = now

            events = pygame.event.get()
            running = self.handle_events(events, player)
            self.hud.draw_hud()
            pygame.display.flip()
            self.draw(screen, player, maze, width, height)
            
            self.move_player(player, dt)
            self.game.update(dt)
            self.move_ghosts(dt)
            self.game.level_manager.current_level.collect_pagums()
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()

    def draw(self, screen, player, maze, WIDTH, HEIGHT):
        # self.draw_maze(screen, maze, WIDTH, HEIGHT)
        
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

    def create_maze_once(self, maze, width, height):
        self.maze_surface = pygame.Surface((width, height))
        self.draw_maze(self.maze_surface, maze, width, height)

    def draw_maze(
        self,
        screen: pygame.Surface,
        maze: list[list[int]],
        WIDTH: int,
        HEIGHT: int
    ) -> tuple[int, int]:
        """Display maze on window"""

        background = (0, 0, 0)
        wall_color = (0, 128, 255)
        PATTERN_COLOR = (255, 102, 255)


        TOP_MARGIN = 150
        BOTTOM_MARGIN = 60
        SIDES_MARGIN = 20
        ROWS = len(maze)
        COLS = len(maze[0])

        screen.fill(background)
        available_width = WIDTH - SIDES_MARGIN * 2
        available_height = HEIGHT - TOP_MARGIN - BOTTOM_MARGIN

        self.cell_height = min(
            available_height / ROWS,
            available_width / COLS
        )*0.95
        self.cell_width = self.cell_height

        self.maze_width = self.cell_width * COLS
        self.maze_height = self.cell_height * ROWS

        self.maze_x = SIDES_MARGIN + (available_width - self.maze_width) / 2
        self.maze_y = TOP_MARGIN + (available_height - self.maze_height) / 2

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

    def draw_player(self, player, screen):
        imgs_path = "imgs/"


        # if there's imgs folder
        if os.path.isdir(imgs_path):
            new_img = self.player_imgs[player.current_direction]
            new_img_w, new_img_h = new_img.get_size()
            draw_x = int(self.player_pixel_x +
                         (self.cell_width - new_img_w) / 2)
            draw_y = int(self.player_pixel_y +
                         (self.cell_height - new_img_h) / 2)
            screen.blit(new_img, (draw_x, draw_y))
        else:
            new_img_w *= 0.7
            new_img_h *= 0.7

            draw_x = int(self.player_pixel_x +
                         (self.cell_width - new_img_w) / 2)
            draw_y = int(self.player_pixel_y +
                         (self.cell_height - new_img_h) / 2)
            for py in range(draw_y, draw_y + new_img_h+1):
                for px in range(draw_x, draw_x + new_img_w+1):
                    screen.set_at((px, py), (255, 192, 0))

    def draw_pacgums(self, screen: pygame.Surface):
        pacgums_tiles = self.normal_pacgums
        pacgums_color = (255, 0, 255)

        for pos in pacgums_tiles:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(self.cell_width * 0.1)
            pacgum_height = int(self.cell_height * 0.1)
            pixel_x += int((self.cell_width - pacgum_width) / 2)
            pixel_y += int((self.cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)

    def draw_super_pacgums(self, screen):
        self.super_pacgums = self.super_pacgums
        pacgums_color = (0, 255, 255)

        for pos in self.super_pacgums:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(self.cell_width * 0.4)
            pacgum_height = int(self.cell_height * 0.4)
            pixel_x += int((self.cell_width - pacgum_width) / 2)
            pixel_y += int((self.cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)

    def draw_ghost(self, screen, ghost_name):
        ghost = self.game.level_manager.current_level.ghosts.get(ghost_name)


        new_w = int(self.cell_width * 0.9)
        new_h = int(self.cell_height * 0.9)

        new_img = pygame.Surface((new_w, new_h), pygame.SRCALPHA)
        sprite_x = self.ghosts_img[ghost_name]["x"]
        sprite_y = self.ghosts_img[ghost_name]["y"]
        
        for py in range(new_h):
            for px in range(new_w):
                old_x = int(px * (256 / new_w)) + sprite_x
                old_y = int(py * (256 / new_h)) + sprite_y

                color = self.img_surface.get_at((old_x, old_y))
                new_img.set_at((px, py), color)

            
        visual = self.ghosts_visual.get(ghost_name)
        if visual is None:
            target_ghost_x, target_ghost_y = self.grid_to_screen(ghost.position)
            self.ghosts_visual[ghost_name] = {
                "x": target_ghost_x,
                "y": target_ghost_y,
                "target_x": target_ghost_x,
                "target_y": target_ghost_y
            }
        visual = self.ghosts_visual.get(ghost_name)
        
        draw_x = int(visual["x"] + (self.cell_width - new_w) / 2)
        draw_y = int(visual["y"] + (self.cell_height - new_h) / 2)

        screen.blit(new_img, (draw_x, draw_y))
   
    def get_ghosts_imgs(self):
        ghost = self.game.level_manager.current_level.ghosts
        
        ghost_img = "imgs/girly_ghosts.png"
        self.img_surface = pygame.image.load(ghost_img)
        # print("Image dimensions:", self.img_surface.get_size())
        img_size = self.img_surface.get_size()
        self.ghosts = {
            "blinky": [(0, 0), (256, 0), (512, 0), (768,0)],
            "pinky": [(0, 256), (256, 256), (512, 256), (768,256)],
            "inky": [(0, 512), (256, 512), (512, 512), (768,512)],
            "clyde": [(0, 768), (256, 768), (512, 768), (768,768)],
        }
        self.ghosts_img = {}
        for name, ghost in ghost.items():
            sprite_x, sprite_y = self.ghosts[name][0]
            self.ghosts_img[name] = {"x": sprite_x, "y": sprite_y}
        return img_size

    def get_load_pacman_imgs(self):
        self.player_imgs = {}
        
        img_directions = {
            Direction.N: "imgs/pacman_up.png",
            Direction.S: "imgs/pacman_down.png",
            Direction.E: "imgs/pacman_right.png",
            Direction.W: "imgs/pacman_left.png",
        }
        
        for direction, path in img_directions.items():
            image = pygame.image.load(path)
            image_w, image_h = image.get_size()
            
            new_img_w = int(self.cell_width)
            new_img_h = int(self.cell_height)
            # must check the second argument
            new_img = pygame.Surface((new_img_w, new_img_h), pygame.SRCALPHA)

            for py in range(new_img_h):
                for px in range(new_img_w):
                    old_x = int(px * image_w / new_img_w)
                    old_y = int(py * image_h / new_img_h)

                    color = image.get_at((old_x, old_y))

                    new_img.set_at((px, py), color)

            self.player_imgs[direction] = new_img
            
    def move_player(self, player, dt):
        if self.is_moving is False:
            return

        distance = self.player_speed * dt

        while distance > 0:
            dx = self.target_pixel_x - self.player_pixel_x
            dy = self.target_pixel_y - self.player_pixel_y

            remain_pixels = abs(dx) + abs(dy)

            if remain_pixels <= 0:

                old_position = player.position
                requested_direction = player.requested_direction
                self.player_pixel_x = self.target_pixel_x
                self.player_pixel_y = self.target_pixel_y

                if player.requested_direction is not None:
                    self.game.handle_player_direction(requested_direction)

                if old_position == player.position and self.has_started:
                    self.game.handle_player_direction(player.current_direction)

                if old_position == player.position:
                    self.is_moving = False
                    return
                self.has_started = True
                x, y = player.position

                self.target_pixel_x = self.maze_x + x * self.cell_width
                self.target_pixel_y = self.maze_y + y * self.cell_height
                player.requested_direction = requested_direction
                continue

            pixels_can_move = min(distance, remain_pixels)

            if dx != 0:
                if dx > 0:
                    self.player_pixel_x += pixels_can_move
                else:
                    self.player_pixel_x -= pixels_can_move

            elif dy != 0:
                if dy > 0:
                    self.player_pixel_y += pixels_can_move
                else:
                    self.player_pixel_y -= pixels_can_move
            distance -= pixels_can_move

    def move_ghosts(self, dt):
        ghosts = self.game.level_manager.current_level.ghosts
        for name, ghost in ghosts.items():
            target_ghost_x, target_ghost_y = self.grid_to_screen(ghost.position)
            if name not in self.ghosts_visual:
                self.ghosts_visual[name] = {
                    "x": target_ghost_x,
                    "y": target_ghost_y,
                    "target_x": target_ghost_x,
                    "target_y": target_ghost_y
                }
        
            visual = self.ghosts_visual.get(name)
            
            visual['target_x'] = target_ghost_x
            visual['target_y'] = target_ghost_y
            dx = visual['target_x'] - visual.get("x")
            dy = visual['target_y'] - visual.get("y")
            
            distance = (dx ** 2 + dy ** 2) ** 0.5
            
            if distance > 0:
                speed = self.cell_width / ghost.move_interval

                step = min(speed * dt, distance)
                
                visual["x"] += (dx / distance) * step
                visual["y"] += (dy / distance) * step
        # print(self.ghosts_visual)
    
    def handle_events(self, events: list, player) -> bool:
        """Select direction based on event-key """
        running = True
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            direction = None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    direction = Direction.N
                if event.key == pygame.K_RIGHT:
                    direction = Direction.E
                if event.key == pygame.K_DOWN:
                    direction = Direction.S
                if event.key == pygame.K_LEFT:
                    direction = Direction.W
                if direction is not None:
                    player.requested_direction = direction
                    self.is_moving = True
        return running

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
