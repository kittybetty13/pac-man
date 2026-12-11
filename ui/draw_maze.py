from engine.maze_wrapper import Direction
import pygame
from tkinter import Tk
import sys
from engine.game import Game


class GameUI:
    """Manage the game graphical interface, using pygame"""
    def __init__(self, game: Game) -> None:
        self.game = game

    def run_game(self) -> None:
        """Run game interface with opening window"""
        pygame.init()
        self.game.start()
        maze = self.game.level_manager.current_level.maze
        player = self.game.level_manager.current_level.player
        width, height = self.get_screen_dimension()
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("PACMAN")

        running = True
        while running:
            events = pygame.event.get()
            running = self.handle_events(events)
            cell_h, cell_w, m_start, m_end = self.draw_maze(screen, maze, width, height)
            self.draw_player(player, screen, cell_h, cell_w, m_start, m_end)
            pygame.display.flip()
        pygame.quit()
        sys.exit()
    
    def draw_maze(
        self,
        screen: pygame.Surface,
        maze: list[list[int]],
        WIDTH: int,
        HEIGHT: int
    ) -> tuple[int, int]:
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
        
        #calculate maze dimension
      
        
        MAZE_WIDTH = CELL_WIDTH * COLS
        MAZE_HEIGHT = CELL_HEIGHT * ROWS

        #center maze measurement:
        MAZE_X = SIDES_MARGIN + (available_width - MAZE_WIDTH) / 2
        MAZE_Y = TOP_MARGIN + (available_height - MAZE_HEIGHT) / 2
        
        #draw maze in pixel:
        for y in range(ROWS):
            for x in range(COLS):
                
                cell = maze[y][x]
                pixel_x = int(MAZE_X + x * CELL_WIDTH)
                pixel_y = int(MAZE_Y + y * CELL_HEIGHT)
                
                right = pixel_x + int(CELL_WIDTH)
                bottom = pixel_y + int(CELL_HEIGHT)
            
                if cell == 15:
                    for px in range(pixel_x, pixel_x + int(CELL_WIDTH)):
                        for py in range(pixel_y, pixel_y + int(CELL_HEIGHT)):
                            screen.set_at((px, py), PATTERN_COLOR)
                            
                if cell & 1:
                    for px in range(pixel_x, pixel_x + int(CELL_WIDTH)):
                        screen.set_at((px, pixel_y), WALL_COLOR)
                if cell & 2:
                    for py in range(pixel_y, pixel_y + int(CELL_HEIGHT)):
                        screen.set_at((right, py), WALL_COLOR)
                if cell & 4:
                    for px in range(pixel_x, pixel_x + int(CELL_WIDTH)):
                        screen.set_at((px, bottom), WALL_COLOR)
                if cell & 8:
                    for py in range(pixel_y, pixel_y + int(CELL_HEIGHT)):
                        screen.set_at((pixel_x, py), WALL_COLOR)    
        return (CELL_HEIGHT, CELL_WIDTH, MAZE_X, MAZE_Y)

    def handle_events(self, events: list) -> bool:
            """Select direction based on event-key """
            running = True
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.game.handle_player_direction(Direction.N)
                        # print(Direction.N)
                        print(self.game.level_manager.current_level.player.current_direction)
                    if event.key == pygame.K_RIGHT:
                        self.game.handle_player_direction(Direction.E)
                        # print(Direction.E)
                        print(self.game.level_manager.current_level.player.current_direction)
                    if event.key == pygame.K_DOWN:
                        self.game.handle_player_direction(Direction.S)
                        # print(Direction.S)
                        print(self.game.level_manager.current_level.player.current_direction)
                    if event.key == pygame.K_LEFT:
                        self.game.handle_player_direction(Direction.W)
                        # print(Direction.W)
                        print(self.game.level_manager.current_level.player.current_direction)
            return running
    
    
    def draw_player(self, player, screen, cell_height, cell_width, maze_x, maze_y):
        print(player.initial_direction)
        
        image_path = "/home/mabeihaq/Desktop/pac-mann/imgs/pacman.png"
        image = pygame.image.load(image_path)
        image_w, image_h = image.get_size()
        new_img_w = int(cell_width * 1)
        new_img_h = int(cell_height * 1)
        
        
        new_img = pygame.Surface((new_img_w, new_img_h))

        for py in range(new_img_h):
            for px in range(new_img_w):
                old_x = (px * image_w / new_img_w)
                old_y = (py * image_h / new_img_h)
                
                color = image.get_at((old_x, old_y))
                
                new_img.set_at((px,py), color)
        
        pos_x, pos_y = player.position
        pos_x_pixel = maze_x + pos_x * cell_width
        pos_y_pixel = maze_y + pos_y * cell_height
        
        draw_x = int(pos_x_pixel + (cell_width - new_img_w) / 2)
        draw_y = int(pos_y_pixel + (cell_height - new_img_h) / 2)
        
        screen.blit(new_img, (draw_x, draw_y))
        
        
        
        
                
        
        

    def get_screen_dimension(self) -> tuple[int, int]:
        root = Tk()
        width = root.winfo_screenwidth()
        height = root.winfo_screenheight()
        return (width, height)
                    
    