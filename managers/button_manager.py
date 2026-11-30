import pygame

from managers.animation_manager import AnimatedSprite


class Button(AnimatedSprite):
    def __init__(self, window, file_name, num_frames, x, y):
        super().__init__(window, fr"\{file_name}", num_frames, fr"\buttons", x, y)
        self.active = [1,self.num_frames - 1]

    def hover(self, stay_active=False):
        old_state = self.state
        if self.get_hitbox().collidepoint(pygame.mouse.get_pos()) or stay_active:
            self.state = "active"
        else:
            self.state = "idle"
        if self.state != old_state:
            self.index = getattr(self, self.state)[0]
            self.dwell_countdown = self.dwell
        self.advance_image()
