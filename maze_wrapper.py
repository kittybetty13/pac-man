from mazegenerator import MazeGenerator


class MazeWrapper:

    def __init__(self, width:int = 15, height:int = 15, seed: int = 0):
        self.size = (width, height) if width >= 15  and height >= 15 else (15, 15)
        self.seed = seed
        self.maze = MazeGenerator(size=self.size, seed=seed).maze






