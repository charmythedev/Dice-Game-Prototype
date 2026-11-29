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
        self.move_speed = 0.08
        self.overworld_state = "overworld"
        self.current_scale_state = None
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

    def update_scale(self):
        if self.overworld_state == "inside":
            self.set_scale((2.5, 5), in_tiles=True)
        else:
            self.set_scale((1.5, 1.5))

    def process_input(self, keys, is_blocked):
        self.check_scale()
        direction = self.get_direction(keys)

        if direction:
            if direction != self.direction or self.state != "moving":
                self.index = self.directional_frames[direction][0]
                self.dwell_countdown = dwell

            self.direction = direction
            self.state = "moving"
            if self.check_movement_collision(is_blocked):
                self.move()
        else:
            self.state = "idle"

        self.advance_image()

    def check_scale(self):
        if self.overworld_state != self.current_scale_state:
            self.update_scale()
            self.current_scale_state = self.overworld_state

    def check_movement_collision(self, is_blocked):
        # Save current position
        old_x = self.tile_x
        old_y = self.tile_y

        # Calculate proposed position
        next_x = old_x
        next_y = old_y

        if self.direction == "w":
            next_x -= self.move_speed
        elif self.direction == "e":
            next_x += self.move_speed
        elif self.direction == "n":
            next_y -= self.move_speed
        elif self.direction == "s":
            next_y += self.move_speed

        # Temporarily test the proposed position
        self.tile_x = next_x
        self.tile_y = next_y

        footbox = self.get_footbox()

        sample_points = [
            (footbox.left + 1, footbox.top + 1),
            (footbox.right - 1, footbox.top + 1),
            (footbox.left + 1, footbox.bottom - 1),
            (footbox.right - 1, footbox.bottom - 1)
        ]

        blocked = any(is_blocked(x, y) for x, y in sample_points)

        # Restore original position
        self.tile_x = old_x
        self.tile_y = old_y

        return not blocked


