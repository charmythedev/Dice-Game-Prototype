import random
from collections import Counter
import math
from managers.card import Card
from managers.deck import ProtoDeck
from helpers import resource_path
from managers.dice_manager import Die
from managers.button_manager import Button

## todo: determine what exactly a character can do
## todo: create subclasses, levels? xp?
## todo: draw cards, roll dice, play cards, and make these affect enemy or game logic

class Character:
    def __init__(self, window, name, subclass, health, max_hp, defense, deck, mirrored=False):
        self.name = name
        self.subclass = subclass
        self.energy = 0

        self.health = health
        self.max_hp = max_hp
        self.max_energy = 100

        # enemy only #
        self.awards = {"bones": 0, "xp": 0, "items": []}
        self.defeated = False

        self.deck = deck()
        self.hand = []
        self.rolls =[]
        self.sprite_path = None

        self.draw_bonus = 0
        self.defense = defense

        self.base_rerolls = 2
        self.rerolls = self.base_rerolls

        self.bonus_rerolls = 0
        self.bonus_energy = 0

        self.window = window
        self.combo_synergy = ""
        self.dice_pouch = []

        self.x_start = 0
        self.portrait = None
        self.max_energy = 100

        self.mirrored = mirrored

        self.max_hand_size = 5
        self.inventory = {"bones": 0, "xp": 0, "items": []}

        self.combo_dict = {
            "none": [],
            "pair": ["pair"],
            "two pair": ["two pair", "pair"],
            "3 of a kind": ["3 of a kind", "pair"],
            "full house": ["full house", "3 of a kind", "two pair", "pair"],
            "4 of a kind": ["4 of a kind", "3 of a kind", "pair"],
            "5 of a kind": ["5 of a kind", "4 of a kind", "3 of a kind", "pair"],
            "small straight": ["small straight"],
            "large straight": ["large straight", "small straight"],
        }




        if mirrored:
            bar_x = 16 - 1.7 - 4
            will_bar = "will_bar_enemy"
            energy_bar = "energy_bar_mirror"
        else:
            will_bar= "will_bar"
            energy_bar = "energy_bar"
            bar_x = 1.7

        self.will_bar = Button(self.window, will_bar, 11, bar_x, 0)
        self.will_bar.dwell = 5
        self.will_bar.set_scale((4, 1), in_tiles=True)
        self.will_bar.idle = [10, 10]

        self.heart_sprite = Button(self.window, "heart_sprite", 13, bar_x, 0)
        self.heart_sprite.dwell = 7
        self.heart_sprite.set_scale((4, 1), in_tiles=True)
        self.heart_sprite.idle = [0, 3]
        self.heart_sprite.unhealthy = [4, 7]
        self.heart_sprite.critical = [8, 12]

        self.energy_bar = Button(self.window, energy_bar, 15, bar_x, 1)
        self.energy_bar.dwell = 5
        self.energy_bar.set_scale((4, 1), in_tiles=True)
        self.energy_bar.idle = [0, 2]

        self.energy_star = Button(self.window, "energy_star", 3, bar_x, 1)
        self.energy_star.dwell = 10
        self.energy_star.set_scale((4, 1), in_tiles=True)
        self.energy_star.idle = [0, 2]

        if mirrored:
            for sprite in [self.heart_sprite, self.energy_star]:
                sprite.flip()

        ###### dice logic test ####

        for d in range(5):


            d = Die(self.window,"basic_dice_blue", 12, "objects", self.x_start, 2.25 )
            self.x_start += 1

            self.dice_pouch.append(d)

    def draw_cards(self, amount):
        if not self.deck.cards:
            self.deck.reshuffle()

        drawn = 0
        while drawn < amount and self.deck.cards and len(self.hand) < self.max_hand_size:
            card = self.deck.cards.pop()
            self.hand.append(card)
            # self.deck.discard_pile.append(card)
            drawn += 1

        if len(self.hand) >= self.max_hand_size:
            print("Hand is full")

    def roll_dice(self):



        self.rolls = [d.roll() for d in self.dice_pouch]

        print(f"Initial rolls: {self.rolls}")
        return self.rolls


    def check_combo(self, rolls):

        counts = Counter(rolls).values()
        sorted_unique = sorted(set(rolls))
        combo_dice = []

        # Check for large straight (5 consecutive numbers)
        if any(all(num + i in sorted_unique for i in range(5)) for num in range(1, 3)):
            combo = (35, "large straight")
            self.combo_synergy = combo[1]
            return combo

        # Check for small straight (4 consecutive numbers)
        if any(all(num + i in sorted_unique for i in range(4)) for num in range(1, 4)):
            combo = (15, "small straight")
            self.combo_synergy = combo[1]
            return combo

        if 5 in counts:
            print("Yahtzee!")
            combo = (50, "5 of a kind")




            self.combo_synergy = combo[1]
            return combo
        elif 4 in counts:
            combo = (40, "4 of a kind")
            self.combo_synergy = combo[1]
            return combo
        elif 3 in counts and 2 in counts:
            combo = (30, "full house")
            self.combo_synergy = combo[1]
            return combo
        elif 3 in counts:
            combo = (25, "3 of a kind")
            self.combo_synergy = combo[1]
            return combo
        elif list(counts).count(2) == 2:
            combo = (20, "two pair")
            self.combo_synergy = combo[1]
            return combo

        elif 2 in counts:
            combo =(10, "pair")
            self.combo_synergy = combo[1]
            return combo

        ###todo add sm and large straight

        else:
            combo = (0,"none")
            self.combo_synergy = combo[1]
            return combo

    def calc_energy(self, rolls, score):
        energy_gained = sum(rolls) + math.floor(score/2)

        self.energy += energy_gained + self.bonus_energy
        if self.energy > self.max_energy:
            self.energy = self.max_energy
        return energy_gained
    def place_card(self, card):
        if card in self.hand and self.energy >= card.cost:
            self.energy -= card.cost
            self.hand.remove(card)
            return True
        return False


    def activate_card(self, card, enemy):
        # if card in self.hand and self.energy >= card.cost:
        #     self.energy -= card.cost
        #     self.hand.remove(card)
        #     self.deck.discard_pile.append(card)
        if card.synergy.strip().lower() in self.combo_dict[self.combo_synergy]:

            if card.function is not None:
                card.function(self,enemy, self.get_combo_dice(card.synergy))
            else:
                if card.card_type == "attack":
                    damage = max(0, card.value - enemy.defense)
                    enemy.health -= damage
                    print(f"damage dealt:{damage}")

                if card.card_type == "heal":
                    self.health = min(self.max_hp, self.health + card.value)
                    print("")
                if card.card_type == "buff":
                    pass  # Add buff logic here
                if card.card_type == "defense":
                    self.defense += card.value
                    print(f"defense:{self.defense}")
                if card.card_type == "spell":
                    pass
                if card.name.lower() == "focus":
                    self.draw_bonus += 2
                    print(f"{self.name} gained draw bonus: {self.draw_bonus}")
                if card.name.lower() == "lucky rabbit's foot":
                    self.bonus_rerolls += 1
                    print(self.rerolls)
                if card.name.lower() == "meditate":
                    self.bonus_energy += card.value
                    print(f"meditate activated: bonus energy: {self.bonus_energy}")
        self.deck.discard_pile.append(card)

    def get_combo_dice(self, synergy):
        counter = Counter(self.rolls)
        needed = {
            "pair": 2,
            "3 of a kind": 3,
            "4 of a kind": 4,
            "5 of a kind": 5

        }
        n = needed[synergy]
        matches = []
        # pair
        for key, value in counter.items():
            if value >= n:
                matches.append(key)
        if not matches:
            return []

        best = max(matches)  # the highest number wins
        return [best] * n





