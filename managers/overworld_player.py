import pygame

from helpers import resource_path
from managers.animation_manager import AnimatedSprite

dwell = 5
speed = 5

class OverworldPlayer(AnimatedSprite):

    def __init__(self, window):

        super().__init__(
            window,
            "proto_char_walk_sheet",
            13,
            "characters",
            4,
            6,
            reverse=True
        )

        self.directional_frames = {
            "n": (9,12),
            "s": (0,2),
            "e": (3,8),
            "w": (16,21),
        }

        self.hitbox = pygame.Rect(0, 0, 0, 0)
        self.footbox = pygame.Rect(0, 0, 0, 0)

        self.direction = "s"
        self.is_moving = False
        self.reverse = True


    def get_direction(self, keys):
        if keys[pygame.K_a]:
            return "w"
        elif keys[pygame.K_d]:
            return "e"
        elif keys[pygame.K_w]:
            return "n"
        elif keys[pygame.K_s]:
            return "s"
        return None
    #
    #
    #
    # def make_scaled_rect(self, x_r, y_r, w_r, h_r):
    #     x = int(x_r * self.win_w)
    #     y = int(y_r * self.win_h)
    #     w = int(w_r * self.win_w)
    #     h = int(h_r * self.win_h)
    #     return pygame.Rect(x, y, w, h)

    def process_input(self, keys):
        direction = self.get_direction(keys)

        if direction:
            if direction != self.direction or self.state != "moving":
                self.index = self.directional_frames[direction][0]
                self.dwell_countdown = dwell

            self.direction = direction
            self.state = "moving"
            self.move()
        else:
            self.state = "idle"

        self.advance_image()
    def update_hitbox(self):
        win_w, win_h = self.window.get_size()

        tile_w = win_w / self.grid_w
        tile_h = win_h / self.grid_h

        # Convert tile coords → pixel coords
        player_x = self.player_tile_x * tile_w
        player_y = self.player_tile_y * tile_h

        # --- Overworld scale ---
        if self.current_map == "Patch":
            self.no_teleport = False
            player_w = tile_w * 1
            player_h = tile_h * 2

        # --- Room scale ---
        elif self.current_map == "room":
            player_w = tile_w * 2.5  # match your room sprite scale
            player_h = tile_h * 5
        else:
            player_w = tile_w * 1
            player_h = tile_h * 2

        # Main hitbox
        self.player_hitbox.update(
            int(player_x),
            int(player_y),
            int(player_w),
            int(player_h)
        )

        # Footbox (bottom 10%)
        foot_h = int(player_h * 0.2)
        foot_y = player_y + player_h - foot_h

        self.player_footbox.update(
            int(player_x),
            int(foot_y),
            int(player_w),
            int(foot_h)
        )
        self.player_footbox.update(
            int(player_x),
            int(foot_y),
            int(player_w),
            int(foot_h)
        )




