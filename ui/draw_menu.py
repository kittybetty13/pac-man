import pygame
from ui.characters import Characters

class DrawMenu:
    def __init__(self, screen):
        self.screen:pygame.Surface = screen
        self.offset = 0
        self.scale = 5            
        self.characters = Characters().characters

    
    def draw_menu(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            self.screen.fill((0, 0, 0))
            self.draw_pacman_title()
            pygame.display.flip()
        
    def draw_text(self, text, color):
        self.offset = 0
        for ch in text:
            if ch == " ":
                self.offset += 4 * self.scale
            for letter, value in self.characters.items():
                if letter == ch:
                    self.draw_letter(letter, color)
                    
    def draw_letter(self, letter, color):
        choosen_letter = self.characters.get(letter)
        
        for row, bit_block in enumerate(choosen_letter):
            for col, bit in enumerate(bit_block):
                if bit == "1":
                    for dy in range(self.scale):
                        for dx in range(self.scale):
                            x = (col * self.scale) + dx + self.offset
                            y = (row * self.scale) + dy
                            # center_x, center_y = self.text_center(x, y)

                            self.screen.set_at((x, y), color)
        self.offset += 6 * self.scale
                
    def draw_pacman_title(self):
        color = (255, 192, 0)
        text_pacman = "PACMAN GAME"
        self.draw_text(text_pacman, color)
        
    # def text_center(self,text_ x, y):
    #     left_margin = 200
    #     top_margin = 100
    #     center_x = int(x + left_margin / 2)
    #     center_y = int(y + top_margin / 2)
    #     return (center_x, center_y)
        
        
        


  
        