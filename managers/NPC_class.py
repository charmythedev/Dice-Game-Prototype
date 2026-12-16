from managers.character_class import Character
from managers.deck import ProtoDeck  # or whatever deck you want NPCs to use
from helpers import resource_path
from managers.animation_manager import AnimatedSprite

class NPC(Character):
    def __init__(self, name, sprite, subclass="NPC", health=20, max_hp=20, defense=0, deck=ProtoDeck):
        super().__init__(name, subclass, health, max_hp, defense, deck)

        # NPC-specific attributes
        self.is_hostile = True
        self.ai_behavior = "basic"
        self.lines = []
        self.sprite = sprite
        self.tile_x = 0
        self.tile_y = 0
        self.tile_w = 16
        self.tile_h = 16
        self.awards = [{"bones": None, "xp": None, "items": None}]

        #todo make animation method with sprite sheet
        #todo create a hitbox around npc
        #todo make positioning on map follow the draw order rule (if player_y > than npc_y then draw player on top)