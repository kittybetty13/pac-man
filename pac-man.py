import sys
from pathlib import Path
from engine.game import Game
from engine.parser import Parser
from ui.game_ui import GameUI
from engine.highscores_manager import HighscoresManager


def main() -> None:
    """ The game entry point """

    try:
        if not (len(sys.argv) == 2 and sys.argv[1].lower().endswith(".json")):
            print("The command must take exactly "
                  "one argument: a configuration file "
                  "The filename file does not matter, "
                  "but the file must be a json file.")
            return
        config_file = sys.argv[1]
        config_path = Path(config_file)
        p = Parser(config_path)
        try:
            config = p.load_config(config_file)
        except OSError as e:
            print(e)
            return
        game = Game(config)
        game_ui = GameUI(game)
        # game.start()
        game_ui.run_game()

    except KeyboardInterrupt:
        sys.exit()


if __name__ == "__main__":
    main()
