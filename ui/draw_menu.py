import pygame
from engine.game import Game, GAMESTATE
from ui.characters import Characters


class DrawMenu:
    def __init__(self, screen, screen_width, screen_height, game: Game):
        self.game = game
        self.screen: pygame.Surface = screen
        self.offset = 0
        self.characters = Characters().characters
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.start_x = 0
        self.start_y = 0
        self.top_margin = 100
        self.margin_number = 150
        self.points_per_pacgum = game.config.get("points_per_pacgum")
        self.points_per_super_pacgum = game.config.get(
            "points_per_super_pacgum")
        self.events = None
        self.menu_state: str = "main"

    def draw_menu(self):
        running = True
        while running:
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            self.draw_pacman_title()
            self.draw_play_title()
            self.draw_highscore_title()
            self.draw_instructions()
            self.draw_exit_title()
            pygame.display.flip()

    def draw_text(self, text, color, scale, top_margin):
        self.offset = 0
        total_text_width = 0
        
        for ch in text:
            if ch == " ":
                total_text_width += 4 * scale
            else:
                total_text_width += 6 * scale

        self.start_x = (self.screen_width - total_text_width) // 2
        self.start_y = top_margin
        for ch in text:
            if ch == " ":
                self.offset += 4 * scale
            for letter, value in self.characters.items():
                if letter == ch:
                    self.draw_letter(letter, color, scale,
                                     self.start_x, self.start_y)
                    

    def draw_letter(self, letter, color, scale, start_x, start_y):
        choosen_letter = self.characters.get(letter)
        
        for row, bit_block in enumerate(choosen_letter):
            for col, bit in enumerate(bit_block):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            x = (col * scale) + dx + self.offset + start_x
                            y = (row * scale) + dy + start_y
                            self.screen.set_at((x, y), color)
        
        self.offset += 6 * scale

    def draw_pacman_title(self):
        color = (255, 102, 255)
        color = (255, 102, 255)
        text_pacman = "PACMAN GAME"
        scale = 12
        top_margin = self.top_margin + 100
        self.draw_text(text_pacman, color, scale, top_margin)

    def draw_play_title(self):
        color = (255, 255, 255)
        text_play = "PLAY"
        scale = 8
        top_margin = self.top_margin + 250
        self.draw_text(text_play, color, scale, top_margin)
        return top_margin

    def draw_highscore_title(self):
        color = (255, 255, 255)
        text_play = "HIGHSCORS"
        scale = 8
        top_margin = self.top_margin + 390
        self.draw_text(text_play, color, scale, top_margin)
        return top_margin

    def draw_instructions(self):
        
        color = (255, 255, 255)
        text_instructions = "INSTRUCTIONS"
        scale = 8
        top_margin = self.top_margin + 530
        self.draw_text(text_instructions, color, scale, top_margin)
     
        return top_margin

    def instructions_content(self):
        # instructions_window = pygame.display.set_mode((self.screen_width, self.screen_height))
        running = True
        while running:
            self.events = pygame.event.get()
            running = self.handle_events()
            
            self.screen.fill((0,0,0))
            text1 = "Press arrow keys: Move Pac-Man".upper()
            scale = 6
            color = (255, 102, 255)
            top_margin = self.top_margin + 50
            self.draw_text(text1, color, scale, top_margin)
            text2 = "Collect all dots to complete the level".upper()
            top_margin = self.top_margin + 200
            self.draw_text(text2, color, scale, top_margin)
            text3 = "Avoid ghosts".upper()
            top_margin = self.top_margin + 350
            self.draw_text(text3, color, scale, top_margin)
            text4 = f"Got {self.points_per_pacgum} points per pacgum".upper()
            top_margin = self.top_margin + 500
            self.draw_text(text4, color, scale, top_margin)
            text5 = (
                f"Got {self.points_per_super_pacgum}"
                f"points per super-pacgum".upper()
            )
            top_margin = self.top_margin + 650
            self.draw_text(text5, color, scale, top_margin)
            text5 = ("GO BACK")
            top_margin = self.top_margin + 790
            self.draw_text(text5, color, scale, top_margin)
            pygame.display.flip()
        
    def draw_exit_title(self):
        color = (255, 255, 255)
        text_play = "EXIT"
        scale = 8
        top_margin = self.top_margin + 670
        self.draw_text(text_play, color, scale, top_margin)
        return top_margin
    
    def handle_events(self):
        text = "PLAY"
        instructions_text = "INSTRUCTIONS"
        exit_text = "EXIT"
        go_back_text = "GO BACK"
        scale = 6
        play_x, play_width, play_y, play_height = (
            self.get_state_dimensions(text, scale, self.top_margin + 250)
        )
        instructions_x, instructions_width, instructions_y, instructions_height = (
            self.get_state_dimensions(instructions_text, scale, self.top_margin + 530)
        )
        exit_x, exit_width, exit_y, exit_height = (
            self.get_state_dimensions(exit_text, scale, self.top_margin + 670)
        )
        
        go_back_x, go_back_width, go_back_y, go_back_height = (
            self.get_state_dimensions(go_back_text, scale, self.top_margin + 790)
        )

        running = True
        for event in self.events:
            if event.type == pygame.QUIT:
                self.game.game_state = GAMESTATE.GAMEOVER
                running = False
                self.menu_state = "main"
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
               
                if (
                    mouse_x >= play_x and mouse_x <= play_width
                    and mouse_y >= play_y and mouse_y <= play_height and self.menu_state == "main"
                ):
                    self.game.game_state = GAMESTATE.PLAYING
                    running = False
                elif (
                    mouse_x >= exit_x and mouse_x <= exit_width
                    and mouse_y >= exit_y and mouse_y <= exit_height and self.menu_state == "main"):
                    self.game.game_state = GAMESTATE.GAMEOVER
                    running = False
                elif (mouse_x >= instructions_x and mouse_x <= instructions_width
                    and mouse_y >= instructions_y and mouse_y <= instructions_height
                    and self.menu_state == "main"
                ):
                    self.menu_state = "instructions"
                    self.instructions_content()
                elif (mouse_x >= go_back_x and mouse_x <= go_back_width
                    and mouse_y >= go_back_y and mouse_y <= go_back_height and self.menu_state == "instructions"):
                    running = False
                    self.menu_state = "main"
        return running

    def get_state_dimensions(self, text, scale, top_margin):
        total_text_width = 0
        for _ in text:
            total_text_width += 6 * scale

        text_x= (self.screen_width - total_text_width) // 2
        text_width = text_x + total_text_width
        text_y = top_margin
        text_height =  text_y + 7 * scale
        
        return (text_x, text_width, text_y, text_height)
        
