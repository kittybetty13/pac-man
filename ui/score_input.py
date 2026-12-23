import pygame
from ui.characters import Characters
from engine.game import Game, GAMESTATE

class ScoreInput:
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
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            # self.enter_name_title()
            pygame.display.flip()
                    
   
    def user_input(self):
        text = ""
         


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
            if event.type == pygame.KEYDOWN:
                if event.unicode.isprintable() or 
                                               event.key == pygame.K_BACKSPACE):
                    print("good")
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
   