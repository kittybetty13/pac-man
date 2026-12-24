import sys
from pathlib import Path
from engine.game import Game
from engine.parser import Parser
from ui.game_ui import GameUI
from engine.highscores_manager import HighscoresManager


def main() -> None:
    """ The game entry point """

    try:
        if len(sys.argv) != 2:
            print("The command must take exactly "
                  "one argument: a configuration file "
                  "The filename file does not matter, "
                  "but the file must be a json file.")
        config_file = sys.argv[1]
        config_path = Path(config_file)
        p = Parser(config_path)
        config = p.load_config(config_file)
        game = Game(config)
        game_ui = GameUI(game)
        # game.start()
        game_ui.run_game()



    except KeyboardInterrupt:
        sys.exit()


if __name__ == "__main__":
    main()
