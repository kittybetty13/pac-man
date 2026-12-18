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
        self.ghostss = self.game.level_manager.current_level.ghosts
        self.frightened_mode: bool = self.game.frightened_mode
        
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
        # print(self.ghosts_img)
        # print(self.frighten_ghosts_img)
        # new_img = self.get_fri_ghosts_imgs()
        while running:
            print(self.frightened_mode)
            if not self.frightened_mode:
                 self.create_maze_once(maze, width, height)
            now = time.perf_counter()
            dt = now - last
            last = now

            events = pygame.event.get()
            running = self.handle_events(events, player)
            self.hud.draw_hud()
            pygame.display.flip()

            # old_lives = self.game.lives
            # print(self.game.game_state)
            
            self.game.update(dt)
            
            if self.game.game_state == GAMESTATE.LOST_LIFE:
                print("LOGICAL POSITION:", player.position)
                print("CURRENT DIRECTION:", player.current_direction)
                print("REQUESTED DIRECTION:", player.requested_direction)
                print("VISUAL POSITION:", self.player_pixel_x, self.player_pixel_y)
                print("TARGET POSITION:", self.target_pixel_x, self.target_pixel_y)
                print("IS MOVING:", self.is_moving)
                # print("i lost a life")
                self.reset_visual_pos(player, self.ghostss)
                # print("im reset")
            self.move_player(player, dt)
            # print("Player: ", player.position)


            self.move_ghosts(dt)

            self.game.level_manager.current_level.collect_pagums()

            self.pacgums = self.game.level_manager.current_level.pacgums_positions
            self.super_pacgums = self.pacgums.get("super_pacgums_tiles")
            self.normal_pacgums = self.pacgums.get("pacgums_tiles")

            self.draw(screen, player)
            # pygame.display.flip()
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
            # print(self.player_pixel_x)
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
        wall_color = (0, 128, 255)
        PATTERN_COLOR = (255, 102, 255)
        if self.frightened_mode:
            wall_color = (25, 22, 184)
            PATTERN_COLOR = (25, 22, 184)
            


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
        if self.frightened_mode:
            pacgums_color = (25, 22, 184)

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
        # print("current_mode ", self.frightened_mode)
        ghost = self.game.level_manager.current_level.ghosts.get(ghost_name)


        new_w = int(self.cell_width * 0.9)
        new_h = int(self.cell_height * 0.9)

        new_img = pygame.Surface((new_w, new_h), pygame.SRCALPHA)
        direction = "up"
        if ghost.direction == Direction.N:
            direction = "up"
        if ghost.direction == Direction.S:
            direction = "down"
        if ghost.direction == Direction.W:
            direction = "left"
        if ghost.direction == Direction.E:
            direction = "right"
        # print("im in draw", self.ghosts_img)
        # print("im in draw", self.frighten_ghosts_img)
        if not self.frightened_mode:
            # print(f"im {ghost_name}: {self.ghosts_img[ghost_name]}")
            sprite_x = self.ghosts_img[ghost_name][direction]["x"]
            sprite_y = self.ghosts_img[ghost_name][direction]["y"]
        elif self.frightened_mode:
            # print(self.frightened_mode)
            sprite_x = self.frighten_ghosts_img[direction]["x"]
            sprite_y = self.frighten_ghosts_img[direction]["y"]
        
        for py in range(new_h):
            for px in range(new_w):
                old_x = int(px * (256 / new_w)) + sprite_x
                old_y = int(py * (256 / new_h)) + sprite_y
                # print(old_x, old_y)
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
        img_size = None
        self.ghosts_img = {}
        self.frighten_ghosts_img = {}
        # print(self.frightened_mode)
        if not self.frightened_mode:
            # print("im in normal mode in get ghosts")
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
            for name, ghost in ghost.items():
                # print(name)
                up_sprite_x, up_sprite_y = self.ghosts[name][0]
                down_sprite_x, down_sprite_y = self.ghosts[name][1]
                left_sprite_x, left_sprite_y = self.ghosts[name][2]
                right_sprite_x, right_sprite_y = self.ghosts[name][3]
                
                self.ghosts_img[name] = {
                    "up": {"x": up_sprite_x, "y": up_sprite_y},
                    "down": {"x": down_sprite_x, "y": down_sprite_y},
                    "left": {"x": left_sprite_x, "y": left_sprite_y},
                    "right": {"x": right_sprite_x, "y": right_sprite_y},
                    }
                # print("im normal", self.ghosts_img)
        else:
            ghost_img = "imgs/new_frightened.png"
            self.img_surface = pygame.image.load(ghost_img)
            # print("Image dimensions:", self.img_surface.get_size())
            img_size = self.img_surface.get_size()
    
            frighten_ghosts = [(0, 0), (256, 0), (512, 0), (768,0)]
            up_sprite_x, up_sprite_y = frighten_ghosts[0]
            down_sprite_x, down_sprite_y = frighten_ghosts[1]
            left_sprite_x, left_sprite_y = frighten_ghosts[2]
            right_sprite_x, right_sprite_y = frighten_ghosts[3]
            
            self.frighten_ghosts_img= {
                "up": {"x": up_sprite_x, "y": up_sprite_y},
                "down": {"x": down_sprite_x, "y": down_sprite_y},
                "left": {"x": left_sprite_x, "y": left_sprite_y},
                "right": {"x": right_sprite_x, "y": right_sprite_y},
            }
            # print("im frightened", self.frighten_ghosts_img)
        # print(self.ghosts_img)
        return img_size
    
    def get_fri_ghosts_imgs(self):
        # ghost = self.game.level_manager.current_level.ghosts
        
        
        print(self.frighten_ghosts_img)
        # self.frighten_ghosts = {
        #     "blinky": [(0, 0), (256, 0), (512, 0), (768,0)],
        #     "pinky": [(0, 0), (256, 0), (512, 0), (768,0)],
        #     "inky": [(0, 0), (256, 0), (512, 0), (768,0)],
        #     "clyde": [(0, 0), (256, 0), (512, 0), (768,0)],
        # }
        # self.ghosts_img = {}
        # for name, ghost in ghost.items():
        #     sprite_x, sprite_y = self.ghosts[name][0]
        #     self.ghosts_img[name] = {"x": sprite_x, "y": sprite_y}
        # return img_size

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

    
    
    
    def move_player(self, player: Player, dt):
        
        # print("NEXT FRAME:",
        #     self.player_pixel_x, self.player_pixel_y,
        #     self.target_pixel_x, self.target_pixel_y)
        # print("Move player in")
        if not self.is_moving:
            # print("im not moving")
            return
        

        distance = self.player_speed * dt
        
        while distance > 0:
            # print("im inside loop")
            # print(self.target_pixel_x)
            # print(self.player_pixel_x)
            dx = int(self.target_pixel_x - self.player_pixel_x)
            dy = int(self.target_pixel_y - self.player_pixel_y)
            remaining = abs(dx) + abs(dy)

            # Pac-Man has reached the center of the current cell
            if remaining < 0.001:
                self.player_pixel_x = self.target_pixel_x
                self.player_pixel_y = self.target_pixel_y
                # print("old_position", player.position)
                old_position = player.position
                previous_direction = player.current_direction
                requested_direction = player.requested_direction
                # print("before condition")
                # Try the requested direction first
                if requested_direction is not None:

                    self.game.handle_player_direction(requested_direction)

                # If it didn't move, continue in the previous direction

                if (player.position == old_position
                        and previous_direction is not None
                        and previous_direction != requested_direction):
                    self.game.handle_player_direction(previous_direction)

                # No available movement
                if player.position == old_position:
                    self.is_moving = False
                    return

                # Calculate the next visual target
                col, row = player.position
                self.target_pixel_x = self.maze_x + col * self.cell_width
                self.target_pixel_y = self.maze_y + row * self.cell_height

                continue

            # Move smoothly toward the target
            pixels_to_move = min(distance, remaining)
            print("DX:", dx, "DY:", dy)
            if dx != 0:
                self.player_pixel_x += pixels_to_move * (1 if dx > 0 else -1)
            elif dy != 0:
                self.player_pixel_y += pixels_to_move * (1 if dy > 0 else -1)

            distance -= pixels_to_move
        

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


    def reset_visual_pos(self, player, ghosts):
        x, y = self.grid_to_screen(player.position)
 
        self.player_pixel_x = x
        self.player_pixel_y = y
        self.target_pixel_x = x
        # print(self.target_pixel_x)
        
        self.target_pixel_y = y
        # print(self.target_pixel_y)

    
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
                    print("LOGICAL POSITION:", player.position)
                    print("CURRENT DIRECTION:", player.current_direction)
                    print("REQUESTED DIRECTION:", player.requested_direction)
                    print("VISUAL POSITION:", self.player_pixel_x, self.player_pixel_y)
                    print("TARGET POSITION:", self.target_pixel_x, self.target_pixel_y)
                    print("IS MOVING:", self.is_moving)
                if event.key == pygame.K_RIGHT:
                    direction = Direction.E
                if event.key == pygame.K_DOWN:
                    direction = Direction.S
                if event.key == pygame.K_LEFT:
                    direction = Direction.W
                if direction is not None:
                    player.requested_direction = direction
                    # print(player.requested_direction)
                    self.is_moving = True
                    # print("KEY PRESSED:", direction, "MOVING:", self.is_moving)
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
