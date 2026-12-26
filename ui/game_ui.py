import sys
import time
import pygame
from engine.game import Game, GAMESTATE
from engine.player import Player
# from ui.draw_menu import DrawMenu
from ui.hud_render import HudRender
# from ui.game_over_menu import GameOverMenu
from ui.renderer import LevelRenderer
from ui.dimensions import Dimension
from ui.input_handler import InputHandler
from ui.visual_state import VisualState
# from ui.pause_menu import PauseMenu
from ui.menu import AllMenus, MENU_STATE


class GameUI:
    """Manage the game graphical interface, using pygame"""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.dimensions: Dimension = Dimension()
        self.screen_width, self.screen_height = self.\
            dimensions.get_screen_dimension()
        self.screen: pygame.Surface = pygame.display.set_mode(
            (self.screen_width, self.screen_height))
        self.init_game()

    def init_game(self):
        self.game.start()
        self.game.dimensions = self.dimensions
        # self.screen_width, self.screen_height = self.\
        #     dimensions.get_screen_dimension()
        self.frightened_mode: bool = self.game.frightened_mode
        self.last_frightened_mode: bool = self.game.frightened_mode
        # self.screen: pygame.Surface = pygame.display.set_mode(
        #     (self.screen_width, self.screen_height))
        self.hud = HudRender(
            self.screen, self.screen_width, self.screen_height, self.game)
        self.init_level()
      
        # self.pause_menu = PauseMenu(
        #     self.screen, self.screen_width, self.screen_height, self.game
        # )
        self.menu = AllMenus(self.screen, self.screen_width, self.screen_height, self.game)

    def init_level(self):
        self.maze = self.game.level_manager.current_level.maze
        self.ghosts = self.game.level_manager.current_level.ghosts
        self.player: Player = self.game.level_manager.current_level.player
        self.pacgums: dict[str, list] = self.game.level_manager.\
            current_level.pacgums_positions
        self.dimensions.get_maze_dimensions(
            self.maze, self.screen_width, self.screen_height)
        self.dimensions.player_dimensions(self.player)
        self.dimensions.ghosts_initial(self.ghosts)
        self.super_pacgums: list | None = self.pacgums.get(
            "super_pacgums_tiles")
        self.normal_pacgums: list | None = self.pacgums.get("pacgums_tiles")
        self.level_render = LevelRenderer(
            self.screen, self.game, self.maze, self.dimensions, self.player)
        self.input_handler = InputHandler()
        self.visual = VisualState(self.dimensions, self.game)
        self.level_render.create_maze_once(
            self.maze, self.screen_width, self.screen_height)
        self.game.deactivate_frightened_mode()
        self.frightened_mode: bool = self.game.frightened_mode

   
    # def reset_game(self, screen):
    #     self.init_game()
    #     render = LevelRenderer(screen, self.game, self.maze, self.dimensions, self.player)
    #     visual = VisualState(self.dimensions, self.game)
    #     render.create_maze_once(self.maze, self.screen_width, self.screen_height)
    #     return (render, visual)

    def run_game(self) -> None:
        pygame.init()
        running = False
     
        
        pygame.display.set_caption("PACMAN")
        fps = 60
        frame_time = 1.0 / fps
        self.menu.draw_menu()
        if self.game.game_state == GAMESTATE.PLAYING:
            self.init_game()
            running = True
            last = time.perf_counter()

        while running:
            now = time.perf_counter()
            dt = now - last
            last = now
            # print(self.game.game_state)
            if self.game.game_state == GAMESTATE.GAMEOVER:
                self.menu.menu_state = MENU_STATE.GAME_OVER
                self.menu.game_over_menu.update_choices()
                self.menu.draw_menu()
                if self.game.game_state == GAMESTATE.EXIT:
                    break
                if self.game.game_state == GAMESTATE.PLAYING:
                    self.init_game()
                    last = time.perf_counter()
                
                # print(self.game.game_state)
                if self.game.game_state == GAMESTATE.SAVE_SCORE:
                    self.menu.draw_menu()
                if self.game.game_state == GAMESTATE.PLAYING:
                    self.init_game()
                    last = time.perf_counter()
                if self.game.game_state == GAMESTATE.EXIT:
                    break
                if self.game.game_state == GAMESTATE.REPLAY:
                    self.init_game()
                    self.game.game_state = GAMESTATE.PLAYING
                    last = time.perf_counter()
                if self.game.game_state == GAMESTATE.BACK_TO_MENU:
                    self.menu.draw_menu()
                    if self.game.game_state == GAMESTATE.EXIT:
                        break
                    if self.game.game_state == GAMESTATE.PLAYING:
                        self.init_game()
                        last = time.perf_counter()

            if self.game.game_state == GAMESTATE.WIN_LEVEL or \
                    self.game.level_skip:
                self.game.level_skip = False
                self.game.game_state = GAMESTATE.PLAYING
                if self.game.level_manager.has_more_levels():
                    self.game.level_manager.load_next_level()
                    self.init_level()
                else:
                    self.game.game_state = GAMESTATE.WIN
                    self.menu.menu_state = MENU_STATE.WINGAME
                    self.menu.win_menu.update_choices()
                    self.menu.draw_menu()
                    if self.game.game_state == GAMESTATE.SAVE_SCORE:
                        self.menu.draw_menu()
                    if self.game.game_state == GAMESTATE.PLAYING:
                        self.init_game()
                        last = time.perf_counter()
                    if self.game.game_state == GAMESTATE.EXIT:
                        break
                    if self.game.game_state == GAMESTATE.REPLAY:
                        self.init_game()
                        self.game.game_state = GAMESTATE.PLAYING
                        last = time.perf_counter()
                    if self.game.game_state == GAMESTATE.BACK_TO_MENU:
                        self.menu.draw_menu()
                        if self.game.game_state == GAMESTATE.EXIT:
                            break
                        if self.game.game_state == GAMESTATE.PLAYING:
                            self.init_game()
                            last = time.perf_counter()
            # if self.game.game_state == GAMESTATE.SAVE_SCORES:
            #     if self.game.game_state == GAMESTATE.BACK_TO_MENU:
            #         self.menu.draw_menu()
            #     if self.game.game_state == GAMESTATE.EXIT:
            #         break
            #     if self.game.game_state == GAMESTATE.PLAYING:
            #         self.init_game()
            #         last = time.perf_counter()
                
            if self.game.game_state == GAMESTATE.PAUSED:
                self.menu.menu_state = MENU_STATE.PAUSE
                self.menu.draw_menu()
                
                if self.game.game_state == GAMESTATE.RESUMED:
                    last = time.perf_counter()
                    self.game.game_state = GAMESTATE.PLAYING
                elif self.game.game_state == GAMESTATE.BACK_TO_MENU:
                    self.menu.draw_menu()
                    # last = time.perf_counter()
                    if self.game.game_state == GAMESTATE.EXIT:
                        break
                    if self.game.game_state == GAMESTATE.PLAYING:
                        self.init_game()
                        last = time.perf_counter()
                elif self.game.game_state == GAMESTATE.EXIT:
                    break
                # elif self.game.game_state == GAMESTATE.GAMEOVER:
                #     break

            self.frightened_mode = self.game.frightened_mode
            if self.frightened_mode != self.last_frightened_mode:
                self.level_render.create_maze_once(
                    self.maze, self.screen_width, self.screen_height)
            self.last_frightened_mode = self.frightened_mode
            self.game.update(dt)

            events = pygame.event.get()
            running = self.input_handler.handle_events(events, self.game)
            self.visual.move_player(self.player, dt)
            self.screen.fill((0, 0, 0))

            self.level_render.draw()
            self.hud.draw_hud()

            self.visual.move_ghosts(dt)

            pygame.display.flip()
            elapsed_time = time.perf_counter() - now
            if elapsed_time < frame_time:
                time.sleep(frame_time - elapsed_time)
        pygame.quit()
        sys.exit()
