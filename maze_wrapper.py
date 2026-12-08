from mazegenerator import MazeGenerator
from enum import Enum


class Colors(Enum):
    """Define available RGBA color constants."""
    BLACK = 0xFF000000
    GREEN = 0xFF0CDFA4
    PURPLE = 0xFF4A0CDE
    ORANGE = 0xFFFFA500
    BLUE = 0xFF7fceff
    PINK = 0xFFCB0CDF
    RED = 0xFFDF0C1C
    DARK_BLUE = 0xFF2A3AC7
    WHITE = 0xFFE6E7F1
    YELLOW = 0xFFFFD700

class MazeWrapper:

    def __init__(self, width:int = 15, height:int = 15, seed: int = 0):
        self.width = width
        self.height = height
        # (width, height) if width >= 15  and height >= 15 else (15, 15)
        self.seed = seed
        self.maze = MazeGenerator(size=(width, height), seed=seed).maze
        self.cell_size = self.calculate_cell_size(width, height)
        self.color = Colors.GREEN.value

    @staticmethod
    def calculate_cell_size(width: int, height: int) -> int:
        """Compute pixel size per cell from maze dimensions."""
        adjust_width = 1920 // width
        adjust_height = 1080 // height
        if (width * height) < 100:
            return min(adjust_width, adjust_height) - 40
        if (width * height) < 1000:
            return min(adjust_width, adjust_height) - 10
        if (width * height) < 10000:
            return min(adjust_width, adjust_height) - 2
        return min(adjust_width, adjust_height)






