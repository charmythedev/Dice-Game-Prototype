import pygame
from helpers import resource_path

# todo add "emotion" (color) to cards and start implementing the emotion mechanic
# emotion mechanic explained: colors change the field color, the field color makes some cards more effective, some less, a red field strengthens
# red and weakens blue, so on and so forth, need 3 cards of the same type to change field or make special cards to change field
# some boss effects change the field permanently

class Card:
    def __init__(self, name, function, card_type, effect, value, cost, synergy, art_path, color):
        self.name = name
        self.card_type = card_type
        self.effect = effect
        self.cost = cost
        self.synergy = synergy
        self.value = value
        self.art_path = art_path
        self.color = color
        self.played_pos = [0,0]
        self.function = function
        if art_path:
            try:
                self.art = pygame.image.load(resource_path(art_path)).convert_alpha()
            except Exception as e:
                print(f"Failed to load art for {self.name}: {e}")
                self.art = None
        else:
            self.art = None

    def __repr__(self):
        return f'{self.name} {self.card_type} {self.effect} {self.cost}'
