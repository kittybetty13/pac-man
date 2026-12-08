from enum import Enum
import random
import tkinter as tk ##need to be reviewed
from typing import Any
from mlx import Mlx
from maze_wrapper import Colors, MazeWrapper


class Walls(Enum):
    """Represent the walls values"""
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

class Displayer:
    """Render and interact with the maze window."""
    @staticmethod
    def display_maze(maze) -> None:
        """Create windows and start the rendering loop."""
        mlx_inst = Mlx()
        mlx = mlx_inst.mlx_init()
        win = mlx_inst.mlx_new_window(
            mlx,
            (maze.width * maze.cell_size) + 2,
            (maze.height * maze.cell_size) + 2,
            "A_Maze_Ing",
        )
        # Displayer.draw_menu(mlx_inst, mlx, win, maze)
        Displayer.draw_grid(mlx_inst, mlx, win, maze)
        # Displayer.fill_42(mlx_inst, mlx, win, maze)
        # path_gen = maze.generate_maze()
        # Displayer.animate(mlx_inst, mlx, win, path_gen, maze)

        # solved_path = maze.solve_maze()
        # maze.generate_output_file(solved_path)
        # y, x = maze.entry
        # Displayer.draw_ball(mlx_inst, mlx, win, x, y, maze.cell_size)
        # Displayer.draw_gate(mlx_inst, mlx, win, maze, Colors.WHITE.value)
        Displayer.draw_grid(mlx_inst, mlx, win, maze)
        mlx_inst.mlx_do_sync(mlx)
        mlx_inst.mlx_loop(mlx)

    @staticmethod
    def draw_cell(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        x: int,
        y: int,
        cell_value: int,
        cell_size: int,
        color: int,
    ) -> None:
        """Draw all active walls of one maze cell."""
        start_x = x * cell_size
        start_y = y * cell_size
        if cell_value & Walls.NORTH.value:
            Displayer.draw_horizontal_wall(
                mlx_inst, mlx, win, start_x, start_y, cell_size, color
            )
        if cell_value & Walls.EAST.value:
            Displayer.draw_vertical_wall(
                mlx_inst,
                mlx,
                win,
                start_x + cell_size,
                start_y,
                cell_size,
                color,
            )
        if cell_value & Walls.SOUTH.value:
            Displayer.draw_horizontal_wall(
                mlx_inst,
                mlx,
                win,
                start_x,
                start_y + cell_size,
                cell_size,
                color,
            )
        if cell_value & Walls.WEST.value:
            Displayer.draw_vertical_wall(
                mlx_inst, mlx, win, start_x, start_y, cell_size, color
            )

    @staticmethod
    def draw_grid(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        maze: MazeWrapper,
    ) -> None:
        """Draw every cell wall in the maze."""
        cell_size = maze.cell_size
        for y, row in enumerate(maze.maze):
            for x, cell_value in enumerate(row):
                Displayer.draw_cell(
                    mlx_inst, mlx, win, x, y, cell_value, cell_size, maze.color
                )
        mlx_inst.mlx_do_sync(mlx)

    @staticmethod
    def draw_horizontal_wall(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        start_x: int,
        start_y: int,
        cell_size: int,
        color: int,
    ) -> None:
        """Draw one horizontal wall segment."""
        end_x = start_x + cell_size
        for x in range(start_x, end_x):
            mlx_inst.mlx_pixel_put(mlx, win, x, start_y, color)

    @staticmethod
    def draw_vertical_wall(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        start_x: int,
        start_y: int,
        cell_size: int,
        color: int,
    ) -> None:
        """Draw one vertical wall segment."""
        end_y = start_y + cell_size
        for y in range(start_y, end_y):
            mlx_inst.mlx_pixel_put(mlx, win, start_x, y, color)

    @staticmethod
    def fill_cell(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        x: int,
        y: int,
        cell_size: int,
        color: int,
    ) -> None:
        """Fill one cell interior with a color."""
        start_x = x * cell_size
        start_y = y * cell_size
        for i in range(start_x + 1, start_x + cell_size):
            for j in range(start_y + 1, start_y + cell_size):
                mlx_inst.mlx_pixel_put(mlx, win, i, j, color)

    # @staticmethod
    # def fill_42(
    #     mlx_inst: Any,
    #     mlx: Any,
    #     win: Any,
    #     maze,
    # ) -> None:
    #     """Fill cells that form the 42 marker."""
    #     lst2, lst4 = maze.find_42()
    #     for x, y in lst4:
    #         if 0 <= x < maze.width and 0 <= y < maze.height:
    #             Displayer.fill_cell(
    #                 mlx_inst,
    #                 mlx,
    #                 win,
    #                 x,
    #                 y,
    #                 maze.cell_size,
    #                 Colors.PURPLE.value,
    #             )
    #     for x, y in lst2:
    #         if 0 <= x < maze.width and 0 <= y < maze.height:
    #             Displayer.fill_cell(
    #                 mlx_inst,
    #                 mlx,
    #                 win,
    #                 x,
    #                 y,
    #                 maze.cell_size,
    #                 Colors.PURPLE.value,
    #             )

    @staticmethod
    def animate(
        mlx_inst: Any,
        mlx: Any,
        win: Any,
        path: list[tuple[int, int, str]],
        maze,
    ) -> None:
        """Animate wall removals along the generated path."""
        i = 0
        for y, x, direction in path:
            start_x = x * maze.cell_size
            start_y = y * maze.cell_size
            if direction == "N":
                end_x = start_x + maze.cell_size
                for px in range(start_x + 1, end_x):
                    mlx_inst.mlx_pixel_put(
                        mlx, win, px, start_y, Colors.BLACK.value
                    )
            if direction == "E":
                start_x += maze.cell_size
                end_y = start_y + maze.cell_size
                for py in range(start_y, end_y):
                    mlx_inst.mlx_pixel_put(
                        mlx, win, start_x, py, Colors.BLACK.value
                    )
            if direction == "S":
                start_y += maze.cell_size
                end_x = start_x + maze.cell_size
                for px in range(start_x + 1, end_x):
                    mlx_inst.mlx_pixel_put(
                        mlx, win, px, start_y, Colors.BLACK.value
                    )
            if direction == "W":
                end_y = start_y + maze.cell_size
                for py in range(start_y, end_y):
                    mlx_inst.mlx_pixel_put(
                        mlx, win, start_x, py, Colors.BLACK.value
                    )
            if i % 2 == 0:
                mlx_inst.mlx_do_sync(mlx)
            i += 1

