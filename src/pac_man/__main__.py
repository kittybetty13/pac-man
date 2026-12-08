from maze_wrapper import MazeWrapper
from ui.Displayer import Displayer

if __name__ == "__main__":
    maze = MazeWrapper(20 ,20)
    Displayer.display_maze(maze)
