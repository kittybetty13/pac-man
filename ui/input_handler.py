from engine.maze_wrapper import Direction
import pygame

class InputHandler:
    def __init__(self):
        pass
    
    def handle_events(self, events: list, player) -> bool:
        """Select direction based on event-key """
        running = True
        # is_moving = False
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            # direction = None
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
                # if direction is not None:
                #     print("direction",direction)
                #     player.requested_direction = direction
                #     print(player.requested_direction)
                    # is_moving = True
                    
        return running