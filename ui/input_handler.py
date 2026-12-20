from engine.maze_wrapper import Direction
import pygame

class InputHandler:
    def __init__(self):
        pass
    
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