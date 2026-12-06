from maze_wrapper import MazeWrapper
import json
from parser import parser
import sys



def main() -> None:
    """ The game entry point """

    if len(sys.argv) != 2:
        print("The command must take exactly "
              "one argument: a configuration file "
              "The filename file does not matter, "
              "but the file must be a json file.")
    config_file = sys.argv[1]
    try:
        parser(config_file)
        # create maze using config
        # draw maze

    except IOError as e:
        print(e)


if __name__ == "__main__":
    main()

