class ResetCharacters:
    def __init__(self):
        pass
    
    
    def reset_visual_pos(self, player, ghosts):
        self.game.collided_ghosts = []
        x, y = self.grid_to_screen(player.position)
    
        self.player_pixel_x = x
        self.player_pixel_y = y
        self.target_pixel_x = x
        
        self.target_pixel_y = y

        for name, ghost in ghosts.items():
            gx, gy = self.grid_to_screen(ghost.position)
            ghost.current_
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