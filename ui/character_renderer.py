import os
import pygame
from engine.maze_wrapper import Direction
from engine.ghost import GHOST_MODE, Ghost
from engine.game import Game
from engine.player import Player
from ui.dimensions import Dimension
from typing import Any

class CharacterRenderer:
    def __init__(
        self,
        game: Game,
        cell_width: int,
        cell_height: int,
        dimensions: Dimension
    ) -> None:
        self.game = game
        self.cell_width: int = cell_width
        self.cell_height: int = cell_height
        self.frightened_mode: bool = game.frightened_mode
        self.imgs_folder = "imgs/"
        if os.path.isdir(self.imgs_folder):
            self.player_imgs: dict[Direction, pygame.Surface] = self.load_pacman_imgs()
            self.ghosts_img: dict[str, dict[str, dict[str, int]]] = self.get_ghosts_imgs()
            self.frighten_ghosts_img: dict[str, dict[str, dict[str, int]]] = self.get_fri_ghosts_imgs()
        self.ghosts: dict[str, Ghost] = game.level_manager.current_level.ghosts
        self.grid_to_screen: Any = dimensions.grid_to_screen
        
    def draw_player(self, player: Player, screen: pygame.Surface) -> None:
        if os.path.isdir(self.imgs_folder):
            new_img = self.player_imgs[player.current_direction]
            new_img_w, new_img_h = new_img.get_size()
            draw_x = int(player.current_pixel_x +
                            (self.cell_width - new_img_w) / 2)
            draw_y = int(player.current_pixel_y +
                            (self.cell_height - new_img_h) / 2)
            screen.blit(new_img, (draw_x, draw_y))
        else:
            new_img_w = int(self.cell_width * 0.6)
            new_img_h = int (self.cell_height * 0.6)

            draw_x = int(player.current_pixel_x +
                            (self.cell_width - new_img_w) / 2)
            draw_y = int(player.current_pixel_y +
                            (self.cell_height - new_img_h) / 2)
            for py in range(draw_y, draw_y + new_img_h+1):
                for px in range(draw_x, draw_x + new_img_w+1):
                    screen.set_at((px, py), (255, 192, 0))

    def draw_ghost(self, screen: pygame.Surface, ghost_name: str) -> None:
        ghost = self.game.level_manager.current_level.ghosts.get(ghost_name)
        if os.path.isdir(self.imgs_folder):
        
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
                    if ghost.mode == GHOST_MODE.NORMAL:
                        color = self.normal_img_surface.get_at((old_x, old_y)) 
                    elif ghost.mode == GHOST_MODE.FRIGHTENED:
                        color = self.frighten_img_surface.get_at((old_x, old_y))
                    elif ghost.mode == GHOST_MODE.EATEN:
                        color = (0, 0, 0, 0)
                    else:
                        color = (0,0,0,0)
                    new_img.set_at((px, py), color)
            draw_x = int(ghost.current_pixel_x + (self.cell_width - new_w) / 2)
            draw_y = int(ghost.current_pixel_y + (self.cell_height - new_h) / 2)
            screen.blit(new_img, (draw_x, draw_y))
        else:
           self.draw_ghosts_safe(screen)

    def get_ghosts_imgs(self) -> dict[str, dict[str, dict[str, int]]]:
        ghost_img = "imgs/girly_ghosts.png"
        ghost = self.game.level_manager.current_level.ghosts
        self.ghosts_img = {}
        self.normal_img_surface = pygame.image.load(ghost_img)
        self.ghosts = {
            "blinky": [(0, 0), (256, 0), (512, 0), (768, 0)],
            "pinky": [(0, 256), (256, 256), (512, 256), (768, 256)],
            "inky": [(0, 512), (256, 512), (512, 512), (768, 512)],
            "clyde": [(0, 768), (256, 768), (512, 768), (768, 768)],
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

    def get_fri_ghosts_imgs(self) -> dict[str, dict[str, dict[str, int]]]:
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
    
    def load_pacman_imgs(self) -> dict[Direction, pygame.Surface]:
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
            new_img = pygame.Surface((new_img_w, new_img_h), pygame.SRCALPHA)

            for py in range(new_img_h):
                for px in range(new_img_w):
                    old_x = int(px * image_w / new_img_w)
                    old_y = int(py * image_h / new_img_h)

                    color = image.get_at((old_x, old_y))

                    new_img.set_at((px, py), color)

            self.player_imgs[direction] = new_img
        return self.player_imgs
    
    def draw_ghosts_safe(self, screen: pygame.Surface):
        ghosts_color = {
            "blinky": (253, 67, 21),
            "pinky": (255, 58, 253),
            "inky": (9, 145, 231),
            "clyde": (227, 114, 57)
        }
        new_img_w = int(self.cell_width * 0.6)
        new_img_h = int (self.cell_height * 0.6)
        
        for name, ghost in self.ghosts.items():
            new_surf = pygame.Surface((new_img_w, new_img_h), pygame.SRCALPHA)
            draw_x = int(ghost.current_pixel_x +
                            (self.cell_width - new_img_w) / 2)
            draw_y = int(ghost.current_pixel_y +
                            (self.cell_height - new_img_h) / 2)
            if ghost.mode == GHOST_MODE.EATEN:
                screen.blit(new_surf, (draw_x, draw_y))
            else:
                for py in range(draw_y, draw_y + new_img_h+1):
                    for px in range(draw_x, draw_x + new_img_w+1):
                        if ghost.mode == GHOST_MODE.FRIGHTENED:
                            screen.set_at((px, py), (25, 22, 184))
                        elif ghost.mode == GHOST_MODE.NORMAL:
                            screen.set_at((px, py), ghosts_color[name])
                
                        
