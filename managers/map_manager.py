import pygame
# import overworld_manager
from helpers import resource_path


class Map:
    def __init__(self, window, map_path, collision_path, top_path=""):
        self.window = window
        self.base_path = fr"C:\Users\trevo\PycharmProjects\dice_game_proto_v1\img\maps"
        self.map_path = fr"{self.base_path}\{map_path}"
        self.top_path = fr"{self.base_path}\{top_path}"
        self.collision_path = fr"{self.base_path}\{collision_path}"
        self.window = window
        self.tile_size = 16
        self.map = pygame.image.load(resource_path(self.map_path)).convert()
        self.collision = pygame.image.load(resource_path(self.collision_path)).convert()
        if top_path != "":
            self.top = pygame.image.load(resource_path(self.top_path)).convert_alpha()
        self.interactions = []
        self.exits = {"w": 1, "e": 14, "n": 1, "s": 13}
        self.connections = {}
        self.is_inside = False


        self.win_h = window.get_size()[1]
        self.win_w = window.get_size()[0]

        # need to import overworld somehow to extract player sprite and draw???? maybe not
        # need exit points/ connections
        # need animations

    def check_exit(self, player):
        for direction, exit_data in self.exits.items():
            coordinate, enabled = exit_data

            if not enabled:
                continue
        #todo make this seamlessly load entrances and exits (ex: if exit:w, start in E connection of next map, etc.)
    def is_blocked(self, x, y):
        color = self.collision.get_at((x, y))
        return color == (235, 0, 0)  # red is blocked

    def draw(self):
        self.map = pygame.transform.scale(self.map, (self.win_w, self.win_h))
        self.collision = pygame.transform.scale(self.collision, (self.win_w, self.win_h))
        self.window.blit(self.map, (0, 0))

    def draw_top(self):
        self.top = pygame.transform.scale(self.top, (self.win_w, self.win_h))
        self.window.blit(self.top, (0, 0))






