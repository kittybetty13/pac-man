from engine.player import Player
from ui.dimensions import Dimension
from engine.game import Game
class VisualState:
    def __init__(self, dimensions: Dimension, game: Game):
        self.game = game
        self.has_started = False
        self.player_speed = 300
        # self.player_pixel_x = dimensions.player_pixel_x
        # self.player_pixel_y = dimensions.player_pixel_y
        # self.target_pixel_x = dimensions.target_pixel_x
        # self.target_pixel_y = dimensions.target_pixel_y
        self.cell_width = dimensions.cell_width
        self.cell_height = dimensions.cell_height
        self.maze_width = dimensions.maze_width
        self.maze_height = dimensions.maze_height
        self.maze_x = dimensions.maze_x
        self.maze_y = dimensions.maze_y


    def move_player(self, player: Player, dt):
        # print("is_moving param", is_moving)
        # self.is_moving = is_moving
        if not player.is_moving:
            return
        
        # print("is moving attr", self.is_moving)
        distance = self.player_speed * dt
        # print(distance)
        
        while distance > 0:
            dx = int(player.target_pixel_x - player.current_pixel_x)
            dy = int(player.target_pixel_y - player.current_pixel_y)
            remaining = abs(dx) + abs(dy)

            # Pac-Man has reached the center of the current cell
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
                # print(player.position)
                col, row = player.position
                player.target_pixel_x = self.maze_x + col * self.cell_width
                # print(self.target_pixel_x)
                player.target_pixel_y = self.maze_y + row * self.cell_height
                # print(self.target_pixel_y)

                player.requested_direction = requested_direction
                continue

            pixels_to_move = min(distance, remaining)
            if dx != 0:
                player.current_pixel_x += pixels_to_move * (1 if dx > 0 else -1)
            elif dy != 0:
                player.current_pixel_y += pixels_to_move * (1 if dy > 0 else -1)

            distance -= pixels_to_move

    def  move_ghosts(self, dt):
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
                if dx != 0:
                    speed = self.cell_width / ghost.move_interval
                else:
                    speed = self.cell_height / ghost.move_interval

                step = min(speed * dt, distance)
                
                visual["x"] += (dx / distance) * step
                visual["y"] += (dy / distance) * step
        # print(self.ghosts_visual)