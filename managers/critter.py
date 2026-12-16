from managers.walker import Walker


class Critter(Walker):
    def __init__(self, window, file_name, num_frames, x, y, path=None, type="characters",
                 spook_range=2, prep_time=20, flee_direction="w", prep_direction = None):
        super().__init__(window, file_name, num_frames, x, y, path, type)
        self.spook_range = spook_range
        self.prep_time = prep_time
        self.flee_direction = flee_direction

        self.spooked = False
        self.prep_counter = prep_time
        self.prep_direction = prep_direction

    def update(self, player=None):
        # calm: watch for the player, otherwise act like a normal walker
        if not self.spooked:
            if player is not None and self.player_is_close(player):
                self.spooked = True
                self.state = "prep"
                self.index = self.prep[0]
                if self.prep_direction:
                    self.direction = self.prep_direction
            else:
                super().update(player)
                return

        # spooked: prep first, then flee
        if self.prep_counter > 0:
            self.prep_counter -= 1
            if self.prep_direction:
                self.move()
        else:
            if self.state != "moving":
                self.state = "moving"
                self.direction = self.flee_direction
                self.index = self.directional_frames[self.direction][0]
            self.move()

        self.advance_image()

    def player_is_close(self, player):
        close_x = abs(player.tile_x - self.tile_x) <= self.spook_range
        close_y = abs(player.tile_y - self.tile_y) <= self.spook_range
        return close_x and close_y