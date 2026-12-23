from ui.characters import Characters
import pygame
from engine.game import Game, GAMESTATE
from ui.draw_menu import DrawMenu
from ui.score_input import ScoreInput

class GameOverMenu:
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
        self.score_input = ScoreInput(self.screen, self.screen_width, self.screen_height, self.game)

    def draw_menu(self):
        
        running = True
        while running:
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            self.main_title()
            self.save_scores_title()
            self.restart_title()
            self.back_menu_title()
            self.quit_title()
            pygame.display.flip()
            
    def open_save_score(self):
            
        running = True
        while running:
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            self.save_scores_title()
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
        text = "GAME OVER"
        color = (255, 102, 255)
        scale = 12
        self.draw_text(text, color, scale, 250)

    def save_scores_title(self):
        text = "SAVE SCORES"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 400)

    def restart_title(self):
        text = "RESTART"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 550)
        
    def back_menu_title(self):
        text = "BACK TO MAIN MENU"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 700)

    def quit_title(self):
        text = "QUIT"
        color = (255, 255, 255)
        scale = 8
        self.draw_text(text, color, scale, 850)


    def handle_events(self):
        text = "REPLAY"
        exit_text = "QUIT"
        back_text = "BACK TO MAIN MENU"
        save_text = "SAVE SCORES"

        scale = 8
        save_x, save_width, save_y, save_height = self.get_state_dimensions(save_text, scale, 400)
        replay_x, replay_width, replay_y, replay_height = self.get_state_dimensions(text, scale, 550)
        back_x, back_width, back_y, back_height = self.get_state_dimensions(back_text, scale, 700)
        exit_x, exit_width, exit_y, exit_height = self.get_state_dimensions(exit_text, scale, 850)

        
        running = True
        for event in self.events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                if mouse_x >= replay_x and mouse_x <= replay_width and mouse_y >= replay_y and mouse_y <= replay_height:
                    self.game.game_state = GAMESTATE.REPLAY
                    running = False
                if mouse_x >= exit_x and mouse_x <= exit_width and mouse_y >= exit_y and mouse_y <= exit_height:
                    self.game.game_state = GAMESTATE.GAMEOVER
                    running = False
                if mouse_x >= back_x and mouse_x <= back_width and mouse_y >= back_y and mouse_y <= back_height:
                    self.game.game_state = GAMESTATE.BACK_TO_MENU
                    running = False
                if mouse_x >= save_x and mouse_x <= save_width and mouse_y >= save_y and mouse_y <= save_height:                    
                    running = False
                    self.score_input.draw_menu()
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