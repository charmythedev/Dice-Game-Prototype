import pygame


speed = 5

class AnimatedSprite:
    def __init__(self, window, file_name, num_frames, type, x, y, reverse=False):

        self.file_name = file_name
        self.type = type
        self.file_path = self.build_path()
        self.sheet = pygame.image.load(self.file_path).convert_alpha()
        self.window = window
        self.index = 0
        self.tile_x = x
        self.tile_y = y
        self.reverse = reverse
        self.is_moving = False
        self.directional_frames = {
            "w": [0,0],
            "s": [0,0],
            "e": [0,0],
            "n": [0,0],
        }
        self.move_speed = 0.05
        self.direction = ""
        self.path = [
            (10, 5),
            (10, 12),
            (5, 12),
            (5, 5)
        ]
        self.idle = [0,0]
        self.prep = [0,0]
        self.moving = [0,0]
        self.state = "idle"
        self.dwell = 5

        self.path_index = 0
        self.prep_counter = None
        self.next_state = None



        self.dwell_countdown = self.dwell
        # self.rect = pygame.Rect(0, 0, self.window.get_size()[0], self.window.get_size()[1])
        self.num_frames = num_frames
        self.scaling = 1.5
        self.frames = self.strip_from_sheet()
        self.original_frames = self.frames.copy()

        if self.direction:

            self.frame_set_start = self.directional_frames[self.direction][0]
            self.frame_set_end = self.directional_frames[self.direction][1]
        else:
            start, end = getattr(self, self.state)

            self.frame_set_start = start
            self.frame_set_end = end

        self.rect = self.frames[self.index].get_rect()
        self.set_scale((1.5, 1.5))



    def strip_from_sheet(self):
        r = self.sheet.get_rect()
        rows = 1
        columns = self.num_frames
        img_width = r.w//columns
        img_height = r.h//rows
        frames = []
        for row in range(rows):
            for column in range(columns):
                rect = pygame.Rect(column*img_width, row*img_height, img_width, img_height)
                frames.append(self.sheet.subsurface(rect))
        if self.reverse:
            for row in range(rows):
                for column in range(columns):
                    rect = pygame.Rect(column * img_width, row * img_height, img_width, img_height)
                    frames.append(pygame.transform.flip(self.sheet.subsurface(rect), True, False))

        return frames

    def advance_image(self):

        # choose animation frames based on state
        if self.state == "moving":
            start, end = self.directional_frames[self.direction]
        else:
            start, end = getattr(self, self.state)

        self.frame_set_start = start
        self.frame_set_end = end

        self.dwell_countdown -= 1

        if self.dwell_countdown <= 0:
            self.dwell_countdown = self.dwell

            self.index += 1

            if self.index > self.frame_set_end:
                self.index = self.frame_set_start

    def draw(self):
        tile_w = self.window.get_width() / 16
        tile_h = self.window.get_height() / 16

        pixel_x = self.tile_x * tile_w
        pixel_y = self.tile_y * tile_h

        self.window.blit(
            self.frames[self.index],
            (int(pixel_x), int(pixel_y))
        )

    def move(self):
        if self.direction == "w":
            self.tile_x -= self.move_speed

        elif self.direction == "e":
            self.tile_x += self.move_speed

        elif self.direction == "n":
            self.tile_y -= self.move_speed

        elif self.direction == "s":
            self.tile_y += self.move_speed

    def get_hitbox(self):
        tile_w = self.window.get_width() / 16
        tile_h = self.window.get_height() / 16

        return pygame.Rect(
            int(self.tile_x * tile_w),
            int(self.tile_y * tile_h),
            self.dimensions[0],
            self.dimensions[1]
        )
    def follow_path(self):

        target_x, target_y = self.path[self.path_index]

        speed = 0.05
        dx = target_x - self.tile_x
        dy = target_y - self.tile_y
        if abs(dx) > 0.05:

            self.state = "moving"

            if dx > 0:
                self.direction = "e"
                self.tile_x += speed
            else:
                self.direction = "w"
                self.tile_x -= speed

        elif abs(dy) > 0.05:

            self.state = "moving"

            if dy > 0:
                self.direction = "s"
                self.tile_y += speed
            else:
                self.direction = "n"
                self.tile_y -= speed

        else:
            self.state = "idle"

            self.path_index = (
                                      self.path_index + 1
                              ) % len(self.path)

    def get_footbox(self):
        hitbox = self.get_hitbox()

        foot_h = int(hitbox.height * 0.2)
        foot_w = int(hitbox.width * 0.4)

        return pygame.Rect(
            hitbox.centerx - foot_w // 2,
            hitbox.bottom - foot_h,
            foot_w,
            foot_h
        )

    def set_scale(self, scaling, in_tiles=False):
        self.scaling = scaling

        if in_tiles:
            tile_w = self.window.get_width() / 16
            tile_h = self.window.get_height() / 16

            self.dimensions = (
                int(tile_w * scaling[0]),
                int(tile_h * scaling[1])
            )
        else:
            original_size = self.original_frames[0].get_size()

            self.dimensions = (
                int(original_size[0] * scaling[0]),
                int(original_size[1] * scaling[1])
            )

        self.frames = [
            pygame.transform.scale(frame, self.dimensions)
            for frame in self.original_frames
        ]
    def get_image(self):
        return self.frames[self.index]

    def build_path(self):
        return fr'C:\Users\trevo\PycharmProjects\dice_game_proto_v1\img\sprite_sheets\{self.type}\{self.file_name}.png'

    def flip(self):
        self.original_frames = [pygame.transform.flip(f, True, False) for f in self.original_frames]
        self.frames = [pygame.transform.flip(f, True, False) for f in self.frames]
    def update(self, player = None):
        self.advance_image()
        if self.prep_counter is not None and self.state == "prep":
            self.prep_counter -= 1
            if self.prep_counter <= 0:
                self.state = self.next_state

