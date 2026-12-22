from engine.maze_wrapper import Direction
from engine.game import Game
import pygame

class InputHandler:
    
    def handle_events(self, events: list, game: Game) -> bool:
        """Select direction based on event-key """
        running = True
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_UP:
                    game.paused = False
                    game.level_manager.current_level.\
                        player.requested_direction = Direction.N
                    game.level_manager.current_level.player.is_moving = True
                    
                elif event.key == pygame.K_RIGHT:
                    game.level_manager.current_level.\
                            player.requested_direction = Direction.E
                    game.level_manager.current_level.player.is_moving = True
                    game.paused = False
                elif event.key == pygame.K_DOWN:
                    game.level_manager.current_level.player.\
                        requested_direction = Direction.S
                    game.level_manager.current_level.player.is_moving = True
                    game.paused = False
                elif event.key == pygame.K_LEFT:
                    game.level_manager.current_level.player.\
                        requested_direction = Direction.W
                    game.level_manager.current_level.player.is_moving = True
                    game.paused = False
                elif event.key == pygame.K_c:
                    game.cheat_mode = True
                elif event.key == pygame.K_n:
                    game.cheat_mode = False
                elif event.key == pygame.K_s:
                    game.level_skip = True
                elif event.key == pygame.K_SPACE:
                    game.paused = not game.paused

        return running