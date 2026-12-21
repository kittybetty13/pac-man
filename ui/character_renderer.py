import os
import pygame
from engine.maze_wrapper import Direction
from engine.ghost import GHOST_MODE
from engine.game import Game
from ui.dimensions import Dimension

class CharacterRenderer:
    def __init__(self, game: Game, cell_width, cell_height, dimensions: Dimension):
        self.game = game
        self.cell_width = cell_width
        self.cell_height = cell_height
        self.frightened_mode = game.frightened_mode
        self.player_imgs = self.load_pacman_imgs()
        self.ghosts_img = self.get_ghosts_imgs()
        self.ghosts = game.level_manager.current_level.ghosts
        self.grid_to_screen = dimensions.grid_to_screen
        self.ghosts_visual = {}
        
    def draw_player(self, player, screen):
        imgs_path = "imgs/"
        # if there's imgs folder
        if os.path.isdir(imgs_path):
            new_img = self.player_imgs[player.current_direction]
            new_img_w, new_img_h = new_img.get_size()
            draw_x = int(player.current_pixel_x +
                            (self.cell_width - new_img_w) / 2)
            draw_y = int(player.current_pixel_y +
                            (self.cell_height - new_img_h) / 2)
            screen.blit(new_img, (draw_x, draw_y))
        else:
            new_img_w *= 0.7
            new_img_h *= 0.7

            draw_x = int(player.current_pixel_x +
                            (self.cell_width - new_img_w) / 2)
            draw_y = int(player.current_pixel_y +
                            (self.cell_height - new_img_h) / 2)
            for py in range(draw_y, draw_y + new_img_h+1):
                for px in range(draw_x, draw_x + new_img_w+1):
                    screen.set_at((px, py), (255, 192, 0))

       
    def ghosts_visual_initial(self):
        for name, ghost in self.ghosts.items():
            target_ghost_x, target_ghost_y = self.grid_to_screen(ghost.position)
            if name not in self.ghosts_visual:
                self.ghosts_visual[name] = {
                    "x": target_ghost_x,
                    "y": target_ghost_y,
                    "target_x": target_ghost_x,
                    "target_y": target_ghost_y
                }
        return self.ghosts_visual

    def draw_ghost(self, screen, ghost_name):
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
        # print("game_state: ", self.frightened_mode)
        if self.frightened_mode == False:
            sprite_x = self.ghosts_img[ghost_name][direction]["x"]
            sprite_y = self.ghosts_img[ghost_name][direction]["y"]
        if self.frightened_mode:
            sprite_x = self.frighten_ghosts_img[ghost_name][direction]["x"]
            sprite_y = self.frighten_ghosts_img[ghost_name][direction]["y"]
        
        for py in range(new_h):
            for px in range(new_w):
                old_x = int(px * (256 / new_w)) + sprite_x
                old_y = int(py * (256 / new_h)) + sprite_y
                if ghost.mode == GHOST_MODE.NORMAL or ghost.mode == GHOST_MODE.EATEN:
                    color = self.normal_img_surface.get_at((old_x, old_y)) 
                elif ghost.mode == GHOST_MODE.FRIGHTENED:
                    color = self.frighten_img_surface.get_at((old_x, old_y))
                elif ghost.mode == GHOST_MODE.EATEN:
                    self.reset_eaten_ghost(ghost.corner, ghost.ghost_type)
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
        ghost_img = "imgs/girly_ghosts.png"
        ghost = self.game.level_manager.current_level.ghosts
        self.ghosts_img = {}
        self.normal_img_surface = pygame.image.load(ghost_img)
        self.ghosts = {
            "blinky": [(0, 0), (256, 0), (512, 0), (768,0)],
            "pinky": [(0, 256), (256, 256), (512, 256), (768,256)],
            "inky": [(0, 512), (256, 512), (512, 512), (768,512)],
            "clyde": [(0, 768), (256, 768), (512, 768), (768,768)],
        }
        for name, ghost in ghost.items():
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
        return self.ghosts_img
        
    def get_fri_ghosts_imgs(self):
        ghosts = self.game.level_manager.current_level.ghosts
        
        ghost_img = "imgs/new_frightened.png"
        self.frighten_img_surface = pygame.image.load(ghost_img)
        self.frightned_ghosts = {
            "blinky": [(0, 0), (256, 0), (512, 0), (768,0)],
            "pinky": [(0, 256), (256, 256), (512, 256), (768,256)],
            "inky": [(0, 512), (256, 512), (512, 512), (768,512)],
            "clyde": [(0, 768), (256, 768), (512, 768), (768,768)],
        }
        self.frighten_ghosts_img = {}
        for name, ghost in ghosts.items():
            up_sprite_x, up_sprite_y = self.frightned_ghosts[name][0]
            down_sprite_x, down_sprite_y = self.frightned_ghosts[name][1]
            left_sprite_x, left_sprite_y = self.frightned_ghosts[name][2]
            right_sprite_x, right_sprite_y = self.frightned_ghosts[name][3]

            self.frighten_ghosts_img[name] = {
                "up": {"x": up_sprite_x, "y": up_sprite_y},
                "down": {"x": down_sprite_x, "y": down_sprite_y},
                "left": {"x": left_sprite_x, "y": left_sprite_y},
                "right": {"x": right_sprite_x, "y": right_sprite_y},
            }
        return self.frighten_ghosts_img
    
    def load_pacman_imgs(self):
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
        return self.player_imgs