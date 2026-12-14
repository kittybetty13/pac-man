import pygame
from engine.game import Game
from ui.characters import Characters


class DrawMenu:
    def __init__(self, screen, screen_width, screen_height, game: Game):
        self.screen: pygame.Surface = screen
        self.offset = 0
        self.characters = Characters().characters
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.start_x = 0
        self.start_y = 0
        self.top_margin = 90
        self.margin_number = 150
        self.points_per_pacgum = game.config.get("points_per_pacgum")
        self.points_per_super_pacgum = game.config.get(
            "points_per_super_pacgum")

    def draw_menu(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            self.screen.fill((0, 0, 0))
            self.draw_pacman_title()
            self.draw_play_title()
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
        color = (255, 192, 0)
        text_pacman = "PACMAN GAME"
        scale = 12
        self.draw_text(text_pacman, color, scale, 100)

    def draw_play_title(self):
        color = (255, 255, 255)
        text_play = "PLAY"
        scale = 6
        top_margin = self.top_margin + 150
        self.draw_text(text_play, color, scale, top_margin)
        return top_margin

    def draw_instructions(self):
        color = (255, 255, 255)
        text_instructions = "INSTRUCTIONS:"
        scale = 6
        top_margin = self.top_margin + (self.margin_number * 2 - 30)
        self.draw_text(text_instructions, color, scale, top_margin)
        text1 = "Press arrow keys: Move Pac-Man".upper()
        scale = 3
        color = (255, 192, 0)
        top_margin = self.top_margin + (self.margin_number * 2 + 70)
        self.draw_text(text1, color, scale, top_margin)
        text2 = "Collect all dots to complete the level".upper()
        top_margin = self.top_margin + (self.margin_number * 2 + 150)
        self.draw_text(text2, color, scale, top_margin)
        text3 = "Avoid ghosts".upper()
        top_margin = self.top_margin + (self.margin_number * 2 + 230)
        self.draw_text(text3, color, scale, top_margin)
        text4 = f"Got {self.points_per_pacgum} points per pacgum".upper()
        top_margin = self.top_margin + (self.margin_number * 2 + 310)
        self.draw_text(text4, color, scale, top_margin)
        text5 = (
            f"Got {self.points_per_super_pacgum}"
            f"points per super-pacgum".upper()
        )
        top_margin = self.top_margin + (self.margin_number * 2 + 390)
        self.draw_text(text5, color, scale, top_margin)
        return top_margin

    def draw_exit_title(self):
        color = (255, 255, 255)
        text_play = "EXIT"
        scale = 6
        top_margin = self.top_margin + 790
        self.draw_text(text_play, color, scale, top_margin)
        return top_margin
    
    def handle_events(self):
        pass
