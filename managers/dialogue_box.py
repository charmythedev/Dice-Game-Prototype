import pygame
class DialogueBox:
    def __init__(self, window):
        self.window = window
        self.entry = None
        self.active = False
        self.portrait = None
        self.page = 0
        self.font = pygame.font.SysFont(None, 24)
        self.option_rects = []
        self.chars_shown = 0
        self.text_speed = 0.4

    def open(self, entry, portrait = None):
        self.active = True
        self.entry = entry
        self.portrait = portrait
        self.page = 0
        self.chars_shown = 0
        self.option_rects = []
    def close(self):
        self.entry = None
        self.active = False
    def on_last_page(self):
        return self.page == len(self.entry["lines"]) - 1
    def next_page(self):


        if self.on_last_page():
            if self.entry.get("options"):
                pass
            else:
                self.close()
        else:
            self.page += 1
            self.chars_shown = 0

    def draw(self):
        info_box = pygame.Rect(30, 450, 700, 150)
        pygame.draw.rect(self.window, (255, 255, 255), info_box, 4)
        pygame.draw.rect(self.window, (0, 0, 0), info_box.inflate(-8, -8))

        portrait_box = pygame.Rect(info_box.x + 20, info_box.y + 20, 100, 100)
        pygame.draw.rect(self.window, (255, 255, 255), portrait_box, 2)
        pygame.draw.rect(self.window, (0, 0, 0), portrait_box.inflate(-4, -4))
        line = self.entry["lines"][self.page]
        if self.chars_shown < len(line):
            self.chars_shown += self.text_speed

        if self.portrait is not None:
            if self.chars_shown < len(line):
                new_state = "talking"
            else:
                new_state = "idle"

            if self.portrait.state != new_state:
                self.portrait.state = new_state
                self.portrait.index = getattr(self.portrait, new_state)[0]
            self.portrait.update()
            portrait_scaled = pygame.transform.scale(self.portrait.get_image(), (portrait_box.width - 8, portrait_box.height - 8))
            self.window.blit(portrait_scaled, (portrait_box.x + 4, portrait_box.y + 4))



        text = self.font.render(line[:int(self.chars_shown)], True, (255, 255, 255))
        self.window.blit(text, (portrait_box.right + 20, info_box.y + 20))

        self.option_rects = []
        if self.on_last_page() and self.entry.get("options"):
            for i, opt in enumerate(self.entry["options"]):
                rect = pygame.Rect(info_box.x + 140 + i * 120, info_box.y + 100, 100, 40)
                pygame.draw.rect(self.window, (255, 255, 255), rect, 2)

                label = self.font.render(opt["text"], True, (255, 255, 255))
                self.window.blit(label, (rect.x + 30, rect.y + 8))

                self.option_rects.append(rect)
    def click(self, pos):
        for i, rect in enumerate(self.option_rects):
            if rect.collidepoint(pos):
                return self.entry["options"][i]
        return None






