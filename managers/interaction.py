from getpass import win_getpass

import pygame
import helpers
from helpers import make_tile_rect
from managers.object_functions import *


class Interaction:
    def __init__(self, x, y, tile_w,tile_h, action=None, description=None, item=True, obj=None, direction=None):
        self.x = x
        self.tile_w = tile_w

        self.y = y
        self.tile_h = tile_h
        self.item = item
        self.descriptions = []
        self.description = description
        self.action = action
        self.obj = obj
        self.direction = direction

