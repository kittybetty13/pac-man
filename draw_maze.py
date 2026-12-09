from maze_wrapper import Direction
from pygame import Event, Surface
from typing import Any
from tkinter import Tk
import pygame
import sys

class GameUI:
    """Manage the game graphical interface, using pygame"""
    def __init__(self, maze: list[list[int]]) -> None:
        self.maze = maze

    def run_game(self) -> None:
        """Run game interface with opening window"""
        pygame.init()

        width, height = self.get_screen_dimension()
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("PACMAN ᗧ")
        
        running = True
        while running:
            events = pygame.event.get()
            running = self.handle_events(events)
            self.draw_maze(screen, self.maze, width, height)
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    def get_screen_dimension(self) -> tuple[int, int]:
        root = Tk()
        width = root.winfo_screenwidth()
        height = root.winfo_screenheight()
        return (width, height)
    
    def draw_maze(
        self,
        screen: Surface,
        maze: list[list[int]],
        WIDTH: int,
        HEIGHT: int
    ) -> None:
        """Display maze on window"""

        BACKGROUND = (0, 0, 0)
        WALL_COLOR = (0, 0, 255)
        PATTERN_COLOR = (255, 192, 0)
        TOP_MARGIN = 80
        BOTTOM_MARGIN = 60
        SIDES_MARGIN = 20
        ROWS = len(maze)
        COLS = len(maze[0])

        screen.fill(BACKGROUND)
        available_width = WIDTH - SIDES_MARGIN * 2
        available_height = HEIGHT - TOP_MARGIN - BOTTOM_MARGIN
        
        # calculate cell dimension:
        CELL_HEIGHT =  min(
            available_height / ROWS,
            available_width / COLS
        )*0.95
        CELL_WIDTH =  CELL_HEIGHT
        
        #calculate maze dimensions:
        
        MAZE_WIDTH = CELL_WIDTH * COLS
        MAZE_HEIGHT = CELL_HEIGHT * ROWS
        
        #center maze measurement:
        MAZE_X = SIDES_MARGIN + (available_width - MAZE_WIDTH) / 2
        MAZE_Y = TOP_MARGIN + (available_height - MAZE_HEIGHT) / 2
        
        for row in range(ROWS):
            for col in range(COLS):
                
                x = MAZE_X + col * CELL_WIDTH
                y = MAZE_Y + row * CELL_HEIGHT
                
                cell = maze[row][col]
                # draw 42 pattern
                if cell == 15:
                    pygame.draw.rect(
                        screen,
                        PATTERN_COLOR,
                        (
                            int(x),
                            int(y),
                            int(CELL_WIDTH),
                            int(CELL_HEIGHT)),
                    )
                
                if cell & 1:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (int(x), int(y)),
                        (int(x + CELL_WIDTH), int(y)),
                        3
                    )
                if cell & 2:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (int(x + CELL_WIDTH), int(y)),
                        (int(x + CELL_WIDTH), int(y + CELL_HEIGHT)),
                        3
                    )
                if cell & 4:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (int(x), int(y + CELL_HEIGHT)),
                        (int(x + CELL_WIDTH), int(y + CELL_HEIGHT)),
                        3
                    )
                if cell & 8:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (int(x), int(y)),
                        (int(x), int(y + CELL_HEIGHT)),
                        3
                    )

    def handle_events(self, events: list[Event]) -> bool:
        """Select direction based on event-key """
        running = True
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    direction = Direction.N
                if event.key == pygame.K_RIGHT:
                    direction = Direction.E
                if event.key == pygame.K_DOWN:
                    direction = Direction.S
                if event.key == pygame.K_LEFT:
                    direction = Direction.W
        return running
            
                    
    