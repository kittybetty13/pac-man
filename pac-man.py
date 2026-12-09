from maze_wrapper import MazeWrapper
from draw_maze import GameUI
from parser import Parser
import sys
from pathlib import Path


def main() -> None:
    """ The game entry point """

    if len(sys.argv) != 2:
        print("The command must take exactly "
              "one argument: a configuration file "
              "The filename file does not matter, "
              "but the file must be a json file.")
    config_file = sys.argv[1]
    config_path = Path(config_file)
    p = Parser(config_path)
    config = p.load_config(config_file)
    maze = MazeWrapper(
        width=config["level"][0]["width"], height=config["level"][0]["height"],
        seed=config["seed"])
    run = GameUI(maze.get_maze()).run_game()
    # draw maze


if __name__ == "__main__":
    main()
