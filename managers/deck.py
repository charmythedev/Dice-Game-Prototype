import random
from managers.card import Card
from helpers import resource_path
from managers.card_functions import *

# to be able to add and remove cards i need a manager system for the decks
# also will need a for loop eventually to build the decks based on what player chooses
# but we'll do that later

class ProtoDeck:
    def __init__(self):
        self.cards = self.build_deck()
        random.shuffle(self.cards)
        self.discard_pile = []

        ##todo define cards, what they do and how they work with dice rolls
        # todo fix deck to actually be random

        # as a basic we'll make a block and a Whack each costing some amount of energy
    def build_deck(self):
        return [
            Card("Whack", whack, "attack", "Deal damage equal to the sum of your highest combo dice", 10, 10, "pair", "img/cards/whack unfinished.png", "blue"),
            Card("Whack", whack, "attack", "Deal damage equal to the sum of your highest combo dice", 10, 10, "pair", "img/cards/whack unfinished.png", "blue"),
            Card("Whack", whack, "attack", "Deal damage equal to the sum of your highest combo dice", 10, 10, "pair", "img/cards/whack unfinished.png", "blue"),
            Card("Guard",guard, "defense", "block the sum of your combo dice's damage next turn", 5, 10, "pair", "img/cards/guard unfinished.png", "blue"),
            Card("Guard",guard, "defense", "block the sum of your combo dice's damage next turn", 5, 10, "pair", "img/cards/guard unfinished.png", "blue"),
            Card("Heal", heal,"heal", "Restore 5 HP", 5, 8, "pair", "img/cards/heal unfinished.png", "blue"),
            Card("Fireball", fireball,"attack", "Deal damage equal to the sum of your combo dice x 2", 8, 13, "3 of a kind", "img/fireball card 1.png", "blue"),
            Card("Fireball",fireball, "attack", "Deal damage equal to the sum of your combo dice x 2", 8, 13, "3 of a kind", "img/fireball card 1.png", "blue"),
            Card("Focus", None,"spell", "Draw 2 cards next turn", 2, 10, "two pair", r"img/cards/Focus 1.png", "blue"),
            Card("Meditate", meditate,"spell", "gain an extra 5 energy next turn", 3, 0, "3 of a kind",
                 "img/cards/meditate bad.png", "blue"),
            Card("Lucky Rabbit's Foot", None,"relic", " one extra reroll next turn", 1, 10, "5 of a kind",
                 "img/cards/lucky rabbit's foot precursor.png", "blue")
        ] * 2

            ####unfinished return later
    def reshuffle(self):
        self.cards = self.build_deck()
        random.shuffle(self.cards)
class EnemyDeck:
    def __init__(self):
        self.cards = self.build_deck()
        self.discard_pile = []

    def build_deck(self):
        return [
            Card("Whack", whack,"attack", "Deal 5 damage", 5, 10, "pair", "img/cards/whack unfinished.png", "blue"),
            Card("Punkin Bomb", punkin_bomb,"attack", "Deal 10 damage", 5, 15, "3 of a kind", "img\cards\punkin_bomb.png", "blue"),
            Card("Whack", whack,"attack", "Deal 5 damage", 5, 5, "pair", "img/cards/whack unfinished.png", "blue"),

        ] * 4

        ####unfinished return later

    def reshuffle(self):
        self.cards = self.build_deck()
        random.shuffle(self.cards)



