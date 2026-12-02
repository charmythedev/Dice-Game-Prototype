
from helpers import resource_path
from managers.animation_manager import AnimatedSprite
import random


class Die(AnimatedSprite):
    def __init__(self, window, file_name, num_frames, type, x, y):

        super().__init__(window, file_name, num_frames, fr"{type}\dice", x, y)
        self.value = 0
        self.faces = [1,2,3,4,5,6]
        self.timer = 0
        self.dwell = 6
    def roll(self):

        face = random.choice(self.faces)
        print(face)
        self.value = face
        self.timer = random.randint(20,35)




        return face
