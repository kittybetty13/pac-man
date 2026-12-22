from engine.player import Player
from ui.dimensions import Dimension
from engine.game import Game
from typing import Any

class VisualState:
    def __init__(self, dimensions: Dimension, game: Game) -> None:
        self.game = game
        self.player_speed: int = 5
        self.cell_width = dimensions.cell_width
        self.cell_height = dimensions.cell_height
        self.maze_width = dimensions.maze_width_pixels
        self.maze_height = dimensions.maze_height_pixels
        self.maze_x = dimensions.maze_x
        self.maze_y = dimensions.maze_y
        self.grid_to_screen: Any = dimensions.grid_to_screen

    def move_player(self, player: Player, dt: float) -> None:
        if not player.is_moving:
            return
        
        distance = self.player_speed * self.cell_width * dt
        
        while distance > 0:
            dx = int(player.target_pixel_x - player.current_pixel_x)
            dy = int(player.target_pixel_y - player.current_pixel_y)
            remaining = abs(dx) + abs(dy)

            if remaining < 0.001:
                player.current_pixel_x = player.target_pixel_x
                player.current_pixel_y = player.target_pixel_y
                old_position = player.position

                requested_direction = player.requested_direction

                if requested_direction is not None:
                    self.game.handle_player_direction(requested_direction)

                if player.position == old_position:
                    self.game.handle_player_direction(player.current_direction)

                if player.position == old_position:
                    self.is_moving = False
                    return

                col, row = player.position
                player.target_pixel_x = self.maze_x + col * self.cell_width
                player.target_pixel_y = self.maze_y + row * self.cell_height

                player.requested_direction = requested_direction
                continue

            pixels_to_move = min(distance, remaining)
            if dx != 0:
                player.current_pixel_x += pixels_to_move * (1 if dx > 0 else -1)
            elif dy != 0:
                player.current_pixel_y += pixels_to_move * (1 if dy > 0 else -1)

            distance -= pixels_to_move

    def  move_ghosts(self, dt: float) -> None:
        
        ghosts = self.game.level_manager.current_level.ghosts

        for ghost in ghosts.values():
            if not ghost.is_moving:
                return
            ghost.target_pixel_x, ghost.target_pixel_y = self.grid_to_screen(ghost.position)
            dx = ghost.target_pixel_x - ghost.current_pixel_x
            dy = ghost.target_pixel_y - ghost.current_pixel_y
            

            distance = (dx ** 2 + dy ** 2) ** 0.5
            if distance > 0:
                if dx != 0:
                    speed = self.cell_width / ghost.move_interval
                else:
                    speed = self.cell_height / ghost.move_interval

                step = min(speed * dt, distance)
                ghost.current_pixel_x += (dx / distance) * step
                ghost.current_pixel_y += (dy / distance) * step
