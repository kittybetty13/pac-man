import pygame
from engine.game import Game, GAMESTATE
from ui.characters import Characters
from typing import Any
from enum import Enum
from engine.highscores_manager import HighscoresManager
import json

class MENU_STATE(Enum):
    MAIN = "main"
    INSTRUCTIONS = "instructions"
    GAME_OVER = "game_over"
    ENTER_NAME = "enter_name"
    WINGAME = "win"
    HIGHSCORES = "highscores"
    SAVE_SCORE = "save_score"
    PAUSE = "pause"

class Menu:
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
        self.points_per_ghost = game.config.get("points_per_ghost")
        self.events = None
        self.menu_state = MENU_STATE.MAIN
        self.text = ""

    def draw_menu(self):
        running = True
        while running:
            self.events = pygame.event.get()
            if self.menu_state == MENU_STATE.MAIN:
                running = self.handle_events(self.main_menu.choice_measurements)
            elif self.menu_state == MENU_STATE.INSTRUCTIONS:
                running = self.handle_events(self.instruction_init.choice_measurements)
            elif self.menu_state == MENU_STATE.GAME_OVER:
                running = self.handle_events(self.game_over_menu.choice_measurements)
            elif self.menu_state == MENU_STATE.ENTER_NAME:
                running = self.handle_events(self.enter_name_menu.title_measurement)
            elif self.menu_state == MENU_STATE.WINGAME:
                running = self.handle_events(self.win_menu.choice_measurements)
            elif self.menu_state == MENU_STATE.HIGHSCORES:
                running = self.handle_events(self.highscores_menu.choice_measurements)
            elif self.menu_state == MENU_STATE.PAUSE:
                running = self.handle_events(self.pause_menu.choice_measurements)

            self.screen.fill((0, 0, 0))
            if self.menu_state == MENU_STATE.MAIN:
                self.draw_titles(self.main_menu.choices)
            elif self.menu_state == MENU_STATE.INSTRUCTIONS:
                self.draw_titles(self.instruction_init.instructions)
            elif self.menu_state == MENU_STATE.GAME_OVER:
                self.draw_titles(self.game_over_menu.choices)
            elif self.menu_state == MENU_STATE.WINGAME:
                self.draw_titles(self.win_menu.choices)
            elif self.menu_state == MENU_STATE.ENTER_NAME:
                self.draw_titles(self.enter_name_menu.title)
                self.draw_text(self.text, (255, 255, 255), 8, 330)
            elif self.menu_state == MENU_STATE.HIGHSCORES:
                self.draw_titles(self.highscores_menu.window_text)
            elif self.menu_state == MENU_STATE.PAUSE:
                self.draw_titles(self.pause_menu.choices)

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
            for letter in self.characters.keys():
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

    def draw_titles(self, choices: dict[str, dict[str, Any]]):
        for name, features in choices.items():
            self.draw_text(name, features["color"], features["scale"], features["top_margin"])

    def handle_events(self, choices_measurement: dict[str, dict[str, int]]):
        running = True
        for event in self.events:
            if event.type == pygame.QUIT:
                self.game.game_state = GAMESTATE.EXIT
                running = False
                # print(self.menu_state)
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
               
                if self.menu_state == MENU_STATE.MAIN:
                    if (
                        
                        mouse_x >= choices_measurement["PLAY/RESUME"]["text_x"] and
                        mouse_x <= choices_measurement["PLAY/RESUME"]["text_width"] and 
                        mouse_y >= choices_measurement["PLAY/RESUME"]["text_y"] and
                        mouse_y <= choices_measurement["PLAY/RESUME"]["text_height"]
                    ):  
                        self.game.game_state = GAMESTATE.PLAYING
                        running = False
                    if (
                        mouse_x >= choices_measurement["EXIT"]["text_x"] and
                        mouse_x <= choices_measurement["EXIT"]["text_width"] and 
                        mouse_y >= choices_measurement["EXIT"]["text_y"] and
                        mouse_y <= choices_measurement["EXIT"]["text_height"]
                    ):
                        self.game.game_state = GAMESTATE.EXIT
                        running = False

                    if (
                        mouse_x >= choices_measurement["INSTRUCTIONS"]["text_x"] and
                        mouse_x <= choices_measurement["INSTRUCTIONS"]["text_width"] and 
                        mouse_y >= choices_measurement["INSTRUCTIONS"]["text_y"] and
                        mouse_y <= choices_measurement["INSTRUCTIONS"]["text_height"]
                    ):
                        self.menu_state = MENU_STATE.INSTRUCTIONS
                    if (
                        mouse_x >= choices_measurement["HIGHSCORES"]["text_x"] and
                        mouse_x <= choices_measurement["HIGHSCORES"]["text_width"] and 
                        mouse_y >= choices_measurement["HIGHSCORES"]["text_y"] and
                        mouse_y <= choices_measurement["HIGHSCORES"]["text_height"]
                    ):
                        self.menu_state = MENU_STATE.HIGHSCORES
                        try:
                            self.game.highscores_manager.scores = self.game.highscores_manager.load()
                            self.highscores_menu.update_highscores()
                        except json.decoder.JSONDecodeError:
                            self.game.highscores_manager.scores = {}

                elif self.menu_state == MENU_STATE.INSTRUCTIONS:
                    if (
                        mouse_x >= choices_measurement["GO BACK TO MAIN MENU"]["text_x"] and
                        mouse_x <= choices_measurement["GO BACK TO MAIN MENU"]["text_width"] and 
                        mouse_y >= choices_measurement["GO BACK TO MAIN MENU"]["text_y"] and
                        mouse_y <= choices_measurement["GO BACK TO MAIN MENU"]["text_height"]
                    ):
                        self.menu_state = MENU_STATE.MAIN

                elif self.menu_state == MENU_STATE.GAME_OVER or self.menu_state == MENU_STATE.WINGAME:
                    if (
                        mouse_x >= choices_measurement["SAVE SCORES"]["text_x"] and
                        mouse_x <= choices_measurement["SAVE SCORES"]["text_width"] and 
                        mouse_y >= choices_measurement["SAVE SCORES"]["text_y"] and
                        mouse_y <= choices_measurement["SAVE SCORES"]["text_height"]
                    ):
                        self.menu_state = MENU_STATE.ENTER_NAME

                    if (
                        mouse_x >= choices_measurement["RESTART"]["text_x"] and
                        mouse_x <= choices_measurement["RESTART"]["text_width"] and 
                        mouse_y >= choices_measurement["RESTART"]["text_y"] and
                        mouse_y <= choices_measurement["RESTART"]["text_height"]
                    ):
                        self.game.paused = False
                        self.game.game_state = GAMESTATE.REPLAY
                        running = False
                    if (
                        mouse_x >= choices_measurement["BACK TO MAIN MENU"]["text_x"] and
                        mouse_x <= choices_measurement["BACK TO MAIN MENU"]["text_width"] and 
                        mouse_y >= choices_measurement["BACK TO MAIN MENU"]["text_y"] and
                        mouse_y <= choices_measurement["BACK TO MAIN MENU"]["text_height"]
                    ):
                        
                        self.menu_state = MENU_STATE.MAIN
                        self.game.game_state = GAMESTATE.BACK_TO_MENU                        
                        running = False
                    
                    if (
                        mouse_x >= choices_measurement["QUIT"]["text_x"] and
                        mouse_x <= choices_measurement["QUIT"]["text_width"] and 
                        mouse_y >= choices_measurement["QUIT"]["text_y"] and
                        mouse_y <= choices_measurement["QUIT"]["text_height"]
                    ):
                        self.game.game_state = GAMESTATE.EXIT
                        running = False
                elif self.menu_state == MENU_STATE.HIGHSCORES:
                    if (
                        mouse_x >= choices_measurement["GO BACK TO MAIN MENU"]["text_x"] and
                        mouse_x <= choices_measurement["GO BACK TO MAIN MENU"]["text_width"] and 
                        mouse_y >= choices_measurement["GO BACK TO MAIN MENU"]["text_y"] and
                        mouse_y <= choices_measurement["GO BACK TO MAIN MENU"]["text_height"]
                    ):
                        self.menu_state = MENU_STATE.MAIN
    
                elif self.menu_state == MENU_STATE.ENTER_NAME:
                    if (
                        mouse_x >= choices_measurement["SAVE"]["text_x"] and
                        mouse_x <= choices_measurement["SAVE"]["text_width"] and 
                        mouse_y >= choices_measurement["SAVE"]["text_y"] and
                        mouse_y <= choices_measurement["SAVE"]["text_height"]
                    ):
                        if HighscoresManager.is_valid(self.text):
                            self.game.highscores_manager.save(self.text, self.game.score)
                            self.game.game_state = GAMESTATE.SAVE_SCORE
                            self.menu_state = MENU_STATE.MAIN
                            
                            running = False

                elif self.menu_state == MENU_STATE.PAUSE:
                    if (
                        mouse_x >= choices_measurement["RESUME"]["text_x"] and
                        mouse_x <= choices_measurement["RESUME"]["text_width"] and 
                        mouse_y >= choices_measurement["RESUME"]["text_y"] and
                        mouse_y <= choices_measurement["RESUME"]["text_height"]
                    ):
                        # self.menu_state = MENU_STATE.MAIN
                        self.game.game_state = GAMESTATE.RESUMED
                        self.game.paused = False
                        running = False
                    if (
                        mouse_x >= choices_measurement["GO BACK TO MAIN MENU"]["text_x"] and
                        mouse_x <= choices_measurement["GO BACK TO MAIN MENU"]["text_width"] and 
                        mouse_y >= choices_measurement["GO BACK TO MAIN MENU"]["text_y"] and
                        mouse_y <= choices_measurement["GO BACK TO MAIN MENU"]["text_height"]
                    ):
                        
                        self.menu_state = MENU_STATE.MAIN
                        self.game.paused = False

                    if (
                        mouse_x >= choices_measurement["QUIT"]["text_x"] and
                        mouse_x <= choices_measurement["QUIT"]["text_width"] and 
                        mouse_y >= choices_measurement["QUIT"]["text_y"] and
                        mouse_y <= choices_measurement["QUIT"]["text_height"]
                    ):
                        self.game.game_state = GAMESTATE.EXIT
                        running = False

            elif event.type == pygame.KEYDOWN and self.menu_state == MENU_STATE.ENTER_NAME:
                print(event.unicode)
                if HighscoresManager.is_valid(self.text+event.unicode):
                    self.text += event.unicode
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                   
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
            

class AllMenus(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.main_menu = MainMenu(self.screen, self.screen_width, self.screen_height, self.game)
        self.instruction_init = DrawInstructions(self.screen, self.screen_width, self.screen_height, self.game)
        self.game_over_menu = GameOverMenu(self.screen, self.screen_width, self.screen_height, self.game)
        self.enter_name_menu = EnterNameMenu(self.screen, self.screen_width, self.screen_height, self.game)
        self.win_menu = WinMenu(self.screen, self.screen_width, self.screen_height, self.game)
        self.highscores_menu = DrawHighscores(self.screen, self.screen_width, self.screen_height, self.game)
        self.pause_menu = PauseMenu(self.screen, self.screen_width, self.screen_height, self.game)

class MainMenu(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.choices: dict[str, tuple[int, int, int]] = {
            "PACMAN GAME": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
            "PLAY/RESUME": {"color": (255, 255, 255), "top_margin": 330, "scale": 8},
            "HIGHSCORES": {"color": (255, 255, 255), "top_margin": 500, "scale": 8},
            "INSTRUCTIONS": {"color": (255, 255, 255), "top_margin": 680, "scale": 8},
            "EXIT": {"color": (255, 255, 255), "top_margin": 860, "scale": 8},
            }
        self.choice_measurements = {}
        for name, features in self.choices.items():
            text_x, text_width, text_y, text_height  = (
                self.get_state_dimensions(name, features["scale"], features["top_margin"])
                )
            self.choice_measurements[name] = {
                "text_x": text_x,
                "text_y": text_y,
                "text_width": text_width,
                "text_height": text_height,
                }

class DrawInstructions(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        # self.menu_state = MENU_STATE.INSTRUCTIONS
        self.instructions_text = [
            "GO BACK TO MAIN MENU"
        ]
        self.instructions = {
           "Press arrow keys: Move Pac-Man" : {"color": (255, 255, 255), "top_margin": 150, "scale": 5},
           "You will lose a life if you touch a ghost in normal mode PINK": {"color": (255, 255, 255), "top_margin": 250, "scale": 5},
           "Collect all pacgums to complete the level": {"color": (255, 255, 255), "top_margin": 350, "scale": 5},
           f"Get {self.points_per_ghost} per eaten ghost in frightened mode BLUE": {"color": (255, 255, 255), "top_margin": 450, "scale": 5},
           f"Get {self.points_per_pacgum} points per pacgum": {"color": (255, 255, 255), "top_margin": 550, "scale": 5},
           f"Get {self.points_per_super_pacgum} points per super-pacgum": {"color": (255, 255, 255), "top_margin": 650, "scale": 5},
           "GO BACK TO MAIN MENU": {"color": (255, 102, 255), "top_margin": 750, "scale": 8},
           
        }
        self.choice_measurements = {}
        features = self.instructions.get("GO BACK TO MAIN MENU")
        text_x, text_width, text_y, text_height  = (
            self.get_state_dimensions("GO BACK TO MAIN MENU", features["scale"], features["top_margin"])
            )
        self.choice_measurements["GO BACK TO MAIN MENU"] = {
            "text_x": text_x,
            "text_y": text_y,
            "text_width": text_width,
            "text_height": text_height,
            }

class GameOverMenu(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        
        self.choices: dict[str, dict[str, Any]] = {
            "GAME OVER": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
            f"YOUR SCORE: {self.game.score}": {"color": (255, 255, 255), "top_margin": 350, "scale": 8},
            "SAVE SCORES": {"color": (255, 255, 255), "top_margin": 550, "scale": 8},
            "RESTART": {"color": (255, 255, 255), "top_margin": 660, "scale": 8},
            "BACK TO MAIN MENU": {"color": (255, 255, 255), "top_margin": 770, "scale": 8},
            "QUIT": {"color": (255, 255, 255), "top_margin": 880, "scale": 8},
            }
        self.choice_measurements = {}
        for name, features in self.choices.items():
            text_x, text_width, text_y, text_height  = (
                self.get_state_dimensions(name, features["scale"], features["top_margin"])
                )
            self.choice_measurements[name] = {
                "text_x": text_x,
                "text_y": text_y,
                "text_width": text_width,
                "text_height": text_height,
                }
    def update_choices(self):
            self.choices = {
            "GAME OVER": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
            f"YOUR SCORE: {self.game.score}": {"color": (255, 255, 255), "top_margin": 350, "scale": 8},
            "SAVE SCORES": {"color": (255, 255, 255), "top_margin": 550, "scale": 8},
            "RESTART": {"color": (255, 255, 255), "top_margin": 660, "scale": 8},
            "BACK TO MAIN MENU": {"color": (255, 255, 255), "top_margin": 770, "scale": 8},
            "QUIT": {"color": (255, 255, 255), "top_margin": 880, "scale": 8},
            }

class EnterNameMenu(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.title = {
            "Enter Your Name:": {
                "color": (255, 102, 255), "top_margin": 150, "scale": 12
            },
            "_________": {
                "color": (255, 255, 255), "top_margin": 350, "scale": 8
            },
            "SAVE": {
            "color": (255, 102, 255), "top_margin": 500, "scale": 12
        }
        }
        features = self.title.get("SAVE")
        text_x, text_width, text_y, text_height  = (
        self.get_state_dimensions("SAVE", features["scale"], features["top_margin"])
        )
        self.title_measurement = {
            "SAVE": {
                "text_x": text_x,
                "text_y": text_y,
                "text_width": text_width,
                "text_height": text_height,
            }
                
        }
class WinMenu(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.choices: dict[str, dict[str, Any]] = {
            "CONGRATULATIONS YOU WIN": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
            f"YOUR SCORE: {self.game.score}": {"color": (255, 255, 255), "top_margin": 350, "scale": 8},
            "SAVE SCORES": {"color": (255, 255, 255), "top_margin": 550, "scale": 8},
            "RESTART": {"color": (255, 255, 255), "top_margin": 660, "scale": 8},
            "BACK TO MAIN MENU": {"color": (255, 255, 255), "top_margin": 770, "scale": 8},
            "QUIT": {"color": (255, 255, 255), "top_margin": 880, "scale": 8},
            }
        self.choice_measurements = {}
        for name, features in self.choices.items():
            text_x, text_width, text_y, text_height  = (
                self.get_state_dimensions(name, features["scale"], features["top_margin"])
                )
            self.choice_measurements[name] = {
                "text_x": text_x,
                "text_y": text_y,
                "text_width": text_width,
                "text_height": text_height,
                }
    def update_choices(self):
                self.choices = {
                "CONGRATULATIONS YOU WIN": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
                f"YOUR SCORE: {self.game.score}": {"color": (255, 255, 255), "top_margin": 350, "scale": 8},
                "SAVE SCORES": {"color": (255, 255, 255), "top_margin": 550, "scale": 8},
                "RESTART": {"color": (255, 255, 255), "top_margin": 660, "scale": 8},
                "BACK TO MAIN MENU": {"color": (255, 255, 255), "top_margin": 770, "scale": 8},
                "QUIT": {"color": (255, 255, 255), "top_margin": 880, "scale": 8},
                }

class DrawHighscores(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.update_highscores()

    def update_highscores(self):
        self.top_margin = 150

        self.highscores_text = [
            f"{name}   {score}"
            for name, score in self.game.highscores_manager.scores.items()
        ]
        self.window_text = {}
        
        for text in self.highscores_text:
            self.top_margin += 65
            self.window_text[text] = {"color": (255, 255, 255), "top_margin": self.top_margin, "scale": 5}
            

        self.window_text["TOP 10 HIGHSCORES"] = {"color": (255, 102, 255), "top_margin": 100, "scale": 8}
        self.window_text["GO BACK TO MAIN MENU"] = {"color": (255, 102, 255), "top_margin": 900, "scale": 5}
        
        self.choice_measurements = {}
        features = self.window_text.get("GO BACK TO MAIN MENU")
        text_x, text_width, text_y, text_height  = (
            self.get_state_dimensions("GO BACK TO MAIN MENU", features["scale"], features["top_margin"])
            )
        self.choice_measurements["GO BACK TO MAIN MENU"] = {
            "text_x": text_x,
            "text_y": text_y,
            "text_width": text_width,
            "text_height": text_height,
            }

class PauseMenu(Menu):
    def __init__(self, screen, screen_width, screen_height, game):
        super().__init__(screen, screen_width, screen_height, game)
        self.choices: dict[str, dict[str, Any]] = {
            "PAUSE MENU": {"color": (255, 102, 255), "top_margin": 150, "scale": 12},
            "RESUME": {"color": (255, 255, 255), "top_margin": 320, "scale": 8},
            "GO BACK TO MAIN MENU": {"color": (255, 255, 255), "top_margin": 490, "scale": 8},
            "QUIT": {"color": (255, 255, 255), "top_margin": 660, "scale": 8},
        }
        self.choice_measurements = {}
        for name, features in self.choices.items():
            text_x, text_width, text_y, text_height  = (
                self.get_state_dimensions(name, features["scale"], features["top_margin"])
                )
            self.choice_measurements[name] = {
                "text_x": text_x,
                "text_y": text_y,
                "text_width": text_width,
                "text_height": text_height,
                }