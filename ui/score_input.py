import pygame
from ui.characters import Characters
from engine.game import Game
from engine.highscores_manager import HighscoresManager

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
        self.text = ""
        # self.highscores_manager = HighscoresManager()
        
    def draw_menu(self):
            
        running = True
        while running:
            self.events = pygame.event.get()
            running = self.handle_events()
            self.screen.fill((0, 0, 0))
            self.enter_name_title()
            self.draw_text(self.text, (255, 255, 255), 6, 400)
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
    
    def enter_name_title(self):
        text = "ENTER YOUR NAME"
        color = (255, 102, 255)
        scale = 12
        self.draw_text(text, color, scale, 250)
                    

    def handle_events(self):
        
        running = True
        
        for event in self.events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if HighscoresManager.is_valid(self.text + event.unicode):
                    self.text += event.unicode
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_RETURN:
                    self.game.highscore_manager.save(self.text, self.game.score)
                    running = False
        return running
   