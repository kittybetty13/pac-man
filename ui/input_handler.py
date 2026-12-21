from engine.maze_wrapper import Direction
from engine.player import Player
import pygame

class InputHandler:
    
    def handle_events(self, events: list, player: Player) -> bool:
        """Select direction based on event-key """
        running = True
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    player.requested_direction = Direction.N
                    player.is_moving = True
                if event.key == pygame.K_RIGHT:
                    player.requested_direction = Direction.E
                    player.is_moving = True
                if event.key == pygame.K_DOWN:
                    player.requested_direction = Direction.S
                    player.is_moving = True
                if event.key == pygame.K_LEFT:
                    player.requested_direction = Direction.W
                    player.is_moving = True         
        return running