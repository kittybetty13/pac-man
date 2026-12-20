import pygame

class PagumsRender:
    def __init__(self):
        pass

    def draw_pacgums(self, screen: pygame.Surface):
        pacgums_tiles = self.normal_pacgums
        pacgums_color = (255, 0, 255)
        if self.frightened_mode:
            pacgums_color = (25, 22, 184)
    
        for pos in pacgums_tiles:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(self.cell_width * 0.1)
            pacgum_height = int(self.cell_height * 0.1)
            pixel_x += int((self.cell_width - pacgum_width) / 2)
            pixel_y += int((self.cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)
    
    def draw_super_pacgums(self, screen):
        self.super_pacgums = self.super_pacgums
        pacgums_color = (0, 255, 255)

        for pos in self.super_pacgums:
            pixel_x, pixel_y = self.grid_to_screen(pos)
            pacgum_width = int(self.cell_width * 0.4)
            pacgum_height = int(self.cell_height * 0.4)
            pixel_x += int((self.cell_width - pacgum_width) / 2)
            pixel_y += int((self.cell_height - pacgum_height) / 2)

            for py in range(pixel_y, pixel_y + pacgum_height+1):
                for px in range(pixel_x, pixel_x + pacgum_width + 1):
                    screen.set_at((px, py), pacgums_color)