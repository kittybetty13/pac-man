from engine.player import Player


class VisualState:
    def __init__(self):
        pass
    
    def move_player(self, player: Player, dt):
        if not self.is_moving:
            return
        

        distance = self.player_speed * dt
        
        while distance > 0:
            
            dx = int(self.target_pixel_x - self.player_pixel_x)
            dy = int(self.target_pixel_y - self.player_pixel_y)
            remaining = abs(dx) + abs(dy)

            # Pac-Man has reached the center of the current cell
            if remaining < 0.001:
                self.player_pixel_x = self.target_pixel_x
                self.player_pixel_y = self.target_pixel_y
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
                self.target_pixel_x = self.maze_x + col * self.cell_width
                self.target_pixel_y = self.maze_y + row * self.cell_height
                player.requested_direction = requested_direction
                continue

            pixels_to_move = min(distance, remaining)
            if dx != 0:
                self.player_pixel_x += pixels_to_move * (1 if dx > 0 else -1)
            elif dy != 0:
                self.player_pixel_y += pixels_to_move * (1 if dy > 0 else -1)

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