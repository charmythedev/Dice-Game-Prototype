import sys, os
import pygame

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def make_tile_rect(tile_x, tile_y, tile_w, tile_h,
                   screen_w, screen_h,
                   grid_w=16, grid_h=16):

    pixel_w = screen_w / grid_w
    pixel_h = screen_h / grid_h

    return pygame.Rect(
        int(tile_x * pixel_w),
        int(tile_y * pixel_h),
        int(tile_w * pixel_w),
        int(tile_h * pixel_h)
    )


def draw_grid(self):
    tile_w = self.win_w / self.grid_w
    tile_h = self.win_h / self.grid_h

    font = pygame.font.SysFont(None, 16)

    # Vertical lines
    for x in range(self.grid_w + 1):
        px = int(x * tile_w)
        pygame.draw.line(
            self.window,
            (80, 80, 80),
            (px, 0),
            (px, self.win_h)
        )

    # Horizontal lines
    for y in range(self.grid_h + 1):
        py = int(y * tile_h)
        pygame.draw.line(
            self.window,
            (80, 80, 80),
            (0, py),
            (self.win_w, py)
        )

    # Coordinates
    for y in range(self.grid_h):
        for x in range(self.grid_w):
            label = font.render(
                f"{x},{y}",
                True,
                (255, 255, 255)
            )

            self.window.blit(
                label,
                (
                    int(x * tile_w + 2),
                    int(y * tile_h + 2)
                )
            )