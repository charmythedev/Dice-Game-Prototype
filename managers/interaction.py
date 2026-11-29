from getpass import win_getpass

import pygame
import helpers
from helpers import make_tile_rect


class interaction:
    def __init__(self, x, y, tile_w,tile_h, description, item=True):
        self.x = x
        self.tile_w = tile_w

        self.y = y
        self.tile_h = tile_h
        self.item = item
        self.descriptions = []
        self.description = description

