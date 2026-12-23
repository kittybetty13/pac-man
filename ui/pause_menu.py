from ui.characters import Characters
import pygame
from engine.game import Game, GAMESTATE

class PauseMenu:
    def __init__(self, screen: pygame.Surface, width, height, game: Game):
        self.screen: pygame.Surface = screen
        self.game = game
        self.offset = 0
        self.characters = Characters().characters
        self.screen_width = width
        self.screen_height = height
        self.start_x = 0
        self.start_y = 0
        self.top_margin = 90
        self.margin_number = 150

    def draw_menu(self):
        
        running = True
        while running:
            # print("loop")
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            self.main_title()
            self.main_menu_title()
            self.resume_title()
            self.quit_title()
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

    def main_title(self):
        text = "PAUSE MENU"
        color = (255, 102, 255)
        scale = 12
        self.draw_text(text, color, scale, 250)

    def resume_title(self):
        text = "RESUME"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 400)

    def main_menu_title(self):
        text = "GO BACK TO MAIN MENU"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 550)

    def quit_title(self):
        text = "QUIT"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 700)

    def handle_events(self):
        resume_text = "RESUME"
        exit_text = "QUIT"
        main_text = "GO BACK TO MAIN MENU"
        scale = 8
        resume_x, resume_width, resume_y, resume_height = self.get_state_dimensions(resume_text, scale, 400)
        exit_x, exit_width, exit_y, exit_height = self.get_state_dimensions(exit_text, scale, 700)
        main_text_x, main_text_width, main_text_y, main_text_height = self.\
            get_state_dimensions(main_text, scale, 550)
        running = True
        for event in self.events:
            if event.type == pygame.QUIT:
                running = False
                # self.game.paused = False
                self.game.game_state = GAMESTATE.GAMEOVER
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                if resume_x <= mouse_x <= resume_width and resume_y <= mouse_y <= resume_height:
                    running = False
                    self.game.game_state = GAMESTATE.RESUMED
                    self.game.paused = False
                if mouse_x >= exit_x and mouse_x <= exit_width and mouse_y >= exit_y and mouse_y <= exit_height:
                    self.game.game_state = GAMESTATE.GAMEOVER
                    running = False
                    # self.game.paused = False
                if mouse_x >= main_text_x and mouse_x <= main_text_width and \
                        mouse_y >= main_text_y and mouse_y <= main_text_height:
                    self.game.game_state = GAMESTATE.BACK_TO_MENU
                    running = False
                    self.game.paused = False
        return running
    
    def get_state_dimensions(self, text, scale, top_margin):
        total_text_width = 0
        for ch in text:
            total_text_width += 6 * scale

        text_x= (self.screen_width - total_text_width) // 2
        text_width = text_x + total_text_width
        text_y = top_margin
        text_height =  text_y + 7 * scale
        
        return (text_x, text_width, text_y, text_height)