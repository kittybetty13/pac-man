from ui.characters import Characters
from engine.game import Game
import pygame


class HudRender:
    def __init__(
        self,
        screen: pygame.Surface,
        screen_width: int,
        screen_height: int,
        game: Game
    ) -> None:
        self.screen: pygame.Surface = screen
        self.offset = 0
        self.characters = Characters().characters
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.game = game

    def draw_hud(self) -> None:
        self.draw_scores()
        self.draw_lives()
        self.draw_level()
        self.draw_remain_time()

    def draw_text(
        self,
        text: str,
        color: tuple[int, int, int],
        scale: int,
        margin_x: int
    ) -> None:
        self.offset = 0

        for ch in text:
            if ch == " ":
                self.offset += 4 * scale
            for letter, value in self.characters.items():
                if letter == ch:
                    self.draw_letter(letter, color, scale, margin_x)

    def draw_letter(
        self,
        letter: str,
        color: tuple[int, int, int],
        scale: int,
        margin_x: int
    ) -> None:
        choosen_letter: list[str] = self.characters.get(letter, [])
        for row, bit_block in enumerate(choosen_letter):
            for col, bit in enumerate(bit_block):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            x = (col * scale) + dx + self.offset + margin_x
                            y = (row * scale) + dy + 50
                            self.screen.set_at((x, y), color)

        self.offset += 6 * scale

    def draw_scores(self) -> None:
        color = (255, 255, 255)
        text = f"SCORES:{self.game.score}"
        self.draw_text(text, color, 5, 100)

    def draw_lives(self) -> None:
        color = (255, 255, 255)
        text = f"LIVES:{self.game.lives}"
        self.draw_text(text, color, 5, 530)

    def draw_level(self) -> None:
        color = (255, 255, 255)
        text = f"LEVEL:{self.game.level_manager.level_count + 1}"
        self.draw_text(text, color, 5, 900)

    def draw_remain_time(self) -> None:
        color = (255, 255, 255)
        text = f"REMAIN TIME:{int(self.game.config['level_max_time'] - self.game.level_manager.current_level.level_elapsed_time) + 1}"
        self.draw_text(text, color, 5, 1250)
