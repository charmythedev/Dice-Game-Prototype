from managers.animation_manager import AnimatedSprite


class Walker(AnimatedSprite):
    def __init__(self, window, file_name, num_frames, x, y, path=None, type="characters"):
        super().__init__(window, file_name, num_frames, type, x, y)
        self.direction = "s"
        self.state = "idle"
        self.dialogue = []
        self.portrait = None

        # each point is (x, y, wait). no path = stand still where you are
        if path is None:
            path = [(x, y, 300)]
        self.path = path
        self.path_index = 0
        self.wait_timer = 0

    def update(self, player = None):
        if self.wait_timer > 0:
            self.wait_timer -= 1
        else:
            self.walk_to_point()
        super().update(player)

    def walk_to_point(self):
        target_x, target_y, wait = self.path[self.path_index]
        dx = target_x - self.tile_x
        dy = target_y - self.tile_y

        # arrived: snap onto the point, start waiting, aim at the next point
        if abs(dx) <= self.move_speed and abs(dy) <= self.move_speed:
            self.tile_x = target_x
            self.tile_y = target_y
            self.wait_timer = wait
            self.path_index = (self.path_index + 1) % len(self.path)
            if self.state != "idle":
                self.state = "idle"
                self.index = self.idle[0]
            return

        # not there yet: finish the x distance first, then y
        if abs(dx) > self.move_speed:
            new_direction = "e" if dx > 0 else "w"
        else:
            new_direction = "s" if dy > 0 else "n"

        # only reset frames when something actually changes
        if self.state != "moving" or new_direction != self.direction:
            self.state = "moving"
            self.direction = new_direction
            self.index = self.directional_frames[self.direction][0]

        self.move()

    def get_dialogue(self, flags):
        if self.dialogue:
            for entry in self.dialogue:
                matches = True
                for key, value in entry.get("condition", {}).items():
                    current = flags.get(key)
                    if isinstance(value, tuple):
                        sign, number = value
                        if sign == "<" and not (current is not None and current < number):
                            matches = False
                        elif sign == ">=" and not (current is not None and current >= number):
                            matches = False
                    elif current != value:
                        matches = False
                    if not matches:
                        break
                if matches:
                    return entry
        return None
    # dialogue, flag combo example:
    # self.punkin_1.dialogue = [
    #     {
    #         "condition": {"punkin_defeated": True},
    #         "lines": ["You already beat me..."]
    #     },
    #     {
    #         "condition": {"punkin_declined": True, "punkin_defeated": False, "punkin_friendship": ("<", 0)},
    #         "lines": ["Leave me alone..."]
    #     },
    #     {
    #         "condition": {"punkin_declined": True, "punkin_defeated": False},
    #         "lines": ["Oh. Didja change your mind?"],
    #         "options": [
    #             {"text": "I guess so", "action": "fight"},
    #             {"text": "Naw", "reply": ["...fine."], "add": {"punkin_friendship": -1}}
    #         ]
    #     },
    #     {
    #         "lines": ["HI!!", "WANNA PLAY?"],
    #         "options": [
    #             {"text": "Yes", "action": "fight"},
    #             {"text": "No", "reply": ["ah man..."], "set": {"punkin_declined": True}}
    #         ]
    #     }
    # ]

