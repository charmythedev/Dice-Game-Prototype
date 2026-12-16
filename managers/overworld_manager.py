import pygame
import helpers
from helpers import resource_path
from managers.button_manager import Button
from managers.critter import Critter
from managers.interaction import Interaction
from managers.object_functions import *
from managers.animation_manager import AnimatedSprite
from managers.map_manager import Map, BuildingSprite
from random import randint

from managers.overworld_player import OverworldPlayer
from managers.walker import Walker


# todo today 2/12/26 focus on grid system and collision and if it feels right make another map W Patch
class OverworldManager:
    def __init__(self, window, player_sprite, background_sprite):
        self.no_teleport = False
        self.is_moving = None
        self.window = window
        self.grid_w = 16
        self.grid_h = 16
        self.win_w, self.win_h = window.get_size()
        self.room_spawn_x = 7.0
        self.room_spawn_y = 8
        self.is_flying = True
        self.interactions = []

        self.sprites =[]

        self.patch_spawn_x = 2
        self.patch_spawn_y = 3

        self.sign_timer = 0
        self.msg_timer = 0



        self.vincent_sprite = pygame.image.load(resource_path("img/characters/vincent1.png")).convert_alpha()

        ############# Load Player #############################
        self.player = OverworldPlayer(self.window)
        ################ PRep animation coutner ##############
        self.prep_counter = 15
        ##############################

        self.punkin_pos = [0.1875, 0.666]

        self.punkin_hitbox = pygame.Rect(
            self.punkin_pos[0],
            self.punkin_pos[1],
            64,
            82
        )
        self.win_w, self.win_h = self.window.get_size()

        self.hud_button = Button(self.window, "hud_btn", 2,0.25,0)
        self.hud_button.on = False
        self.hud_button.idle = [0,0]
        self.hud_button.active = [1,1]


        self.npc_hitbox = pygame.Rect(0, 0, 0, 0)
        self.npc_footbox = pygame.Rect(0, 0, 0, 0)
        self.npc_direction = ""



        ######################## MAPS ###########
        self.w_w_patch = Map(self.window,
                            r"w_w_patch.png",
                            r"w_w_patch_collision.png",
                            r"")
        self.carnival = Map(self.window,
                            r"carnival\carnival_bot.png",
                            r"carnival\carnival_collision.png",
                            r"carnival\carnival_top.png")
        self.forest = Map(self.window,
                        r"ancient_forest_bot.png",
                        r"ancient_forest_collision.png",
                        r"ancient_forest_top_v1.png",
                     )
        self.patch = Map(self.window,
                         r"patch.png",
                         r"patch_collision.png"
                         )
        self.room = Map(self.window,
                        r"punkin room 1.png",
                        r"room_collision_exit3.png"
                        )
        self.statue = BuildingSprite(self.window,"patch", "statue",1,6.5,4 )
        self.statue.set_scale(((self.win_w / 256, self.win_h / 256)))
        self.patch.drawables.append(self.statue)
        self.room.is_inside = True
        self.room.exits["s"] = 10.5
        self.n_patch = Map(self.window,
                           r"n_patch_bot.png",
                           r"n_patch_collision.png")
        self.w_patch = Map(self.window,
                           r"w_patch.png",
                           r"w_patch_collision.png")
        self.cool_room = Map(self.window,
                             "cool_room_patch_v2.png",
                             "cool_room_patch_collision_2.png",
                             "")
        self.e_patch = Map(self.window, "e_patch_unfin.png", "e_patch_unfin_collision.png", "")
        self.tv = AnimatedSprite(self.window, "tv", 53,"objects", 3.5,3)
        self.tv.idle = [0, 0]
        self.tv.change = [1,3]
        self.tv.play = [26,52]
        self.tv.prep =[4,25]
        self.tv.dwell = 10
        self.tv.set_scale((self.win_w / 160, self.win_h / 120))
        self.tv_int = Interaction(3.5,6,2,1, action=play, obj = self.tv)
        self.couch_int = Interaction(2.5,12,4,1, action=sit, direction="n")
        # self.tv_int.action = self.tv.state = "play"
        self.cool_room.interactions=[self.tv_int, self.couch_int]
        self.cool_room.drawables.append(self.tv)
        self.cool_room_up = Map(self.window,
                             "cool_room_patch_upstairs_v3.png",
                             "cool_room_patch_upstairs_collision.png",
                             "")
        self.cool_room.is_inside = True
        self.cool_room_up.is_inside = True
        self.win_w, self.win_h = self.window.get_size()
        self.patch.doors.append({"x": 13, "y": 5, "target": self.cool_room, "teleport": (9,8.5), "w": 2, "h": 1})
        self.patch.doors.append({"x": 1, "y": 4, "target": self.room, "teleport": (9, 8), "w": 2, "h": 1})
        self.cool_room.doors.append({"x": 1, "y": 5, "target": self.cool_room_up, "teleport": (7, 7), "w": 2, "h": 1})
        self.cool_room_up.doors.append({"x": 8, "y": 13, "target": self.cool_room, "teleport": (1, 4), "w": 3, "h": 1})
        self.cool_room.doors.append({"x": 9, "y": 13, "target": self.patch, "teleport": (13.5, 4.5), "w": 2, "h": 1})

        ### cool_room and upstairs interactions ############

        self.lava_lamp = AnimatedSprite(self.window, "lava_lamp", 13, "objects", 1, 5)
        self.lava_lamp.idle = [0,12]
        self.lava_lamp.set_scale((self.win_w / 160, self.win_h / 160))
        self.lava_lamp.dwell = 10

        self.cool_room_up.drawables.append(self.lava_lamp)
        # connections
        self.e_patch.connections = {"n": None,
                                   "e": self.carnival,
                                   "w": self.patch,
                                   "s": None}
        self.w_w_patch.connections = {"n": None,
                                   "e": self.w_patch,
                                   "w": None,
                                   "s": None}
        self.n_patch.connections = {"n": None, "e": None, "w": None, "s": self.patch}
        self.w_patch.connections ={"n": None,
                                   "e": self.patch,
                                   "w": self.w_w_patch,
                                   "s": None}
        self.patch.connections = {"n": self.n_patch,
                                   "e": self.e_patch,
                                   "w": self.w_patch,
                                   "s": self.forest}
        self.forest.connections = {"n": self.patch,
                                   "e": None,
                                   "w": None,
                                   "s": None}
        self.room.connections ={"n": None,
                                   "e": None,
                                   "w": None,
                                   "s": self.patch}
        self.carnival.connections = {"n": None,
                                 "e": None,
                                 "w": self.e_patch,
                                 "s": None}

        #### w_patch ######

        #### room ####
        win_w, win_h = self.window.get_size()
        self.cat_clock = AnimatedSprite(self.window, "cat_clock", 6, "objects", 9.5, .75)
        self.cat_clock.idle = [0,5]
        self.cat_clock.set_scale((win_w / 160, win_h / 120))
        self.cat_clock.dwell = 10
        self.room.drawables.append(self.cat_clock)

        ### map interactions ###
        # forest

        tree = Interaction(1, 2, 16, 16, description="spooky")
        self.forest.interactions.append(tree)
        # room
        self.tv = Interaction(13, 10, 2, 7, description="It looks like there's a commercial for cat food on", item=False)
        self.cat = Interaction(10, 5, 1, 2, description="It's Cat O'Clock")
        self.bookcase = Interaction(1, 8, 2, 1, description="There are lots of gardening books.")
        self.room_chair = Interaction(13,7,2,1, direction="s", action=sit)


        self.room.interactions = [self.tv, self.cat, self.bookcase,self.room_chair]
        self.statue = Interaction(7,7,3,2,description="Jack - Hero of Patch")
        self.patch.interactions= [self.statue]

            ##### N patch sprites ######
        self.styx = Walker(self.window, "styx_playing", 10,5,6)
        self.merch_cart = AnimatedSprite(self.window, "merch_cart", 28, "characters", 6, 0)
        self.styx.idle = [0, (self.styx.num_frames - 1)]
        self.styx.dwell =10
        self.merch_cart.dwell = 10
        self.merch_cart.idle = [0, (self.merch_cart.num_frames - 10)]
        self.styx.portrait = AnimatedSprite(self.window,"styx_port",3,"portraits",0,0)
        self.styx.portrait.idle = [0,0]
        self.styx.portrait.talking = [0, 2]
        self.styx.dialogue = [{"condition": {}, "lines": ["Say, stranger", "Could you throw an old skull a bone?"]}]


        self.n_patch.drawables = [self.styx, self.merch_cart]

        for drawable in self.n_patch.drawables:
            drawable.set_scale((self.win_w / 256, self.win_h / 256))

        ###3 carnival sprites ####
        self.clown = Walker(self.window, "clown_1_s", 18, 1, 0, path=[(1, 0, 300), (1, 3, 300)])
        self.clown.portrait = AnimatedSprite(self.window, "jinx", 13,"portraits",0,0)
        self.clown.portrait.idle = [0,10]
        self.clown.portrait.talking = [11,12]
        self.clown.portrait.dwell = 10
        self.clown.set_scale((2, 2))
        self.clown.idle = [4,11]
        self.clown.state = "idle"
        self.clown.directional_frames["s"] = [0,3]
        self.clown.directional_frames["n"] = [12,17]

        self.hi = Walker(self.window, "mal", 22, 12, 4, path=[(12, 4, 60), (12, 8, 60), (12, 12, 60)])
        self.hi.idle = [0,10]
        self.hi.portrait = AnimatedSprite(self.window, "mal_portrait", 2, "portraits", 0, 0)
        self.hi.portrait.idle = [0, 0]
        self.hi.portrait.talking = [0, 1]
        self.hi.portrait.dwell = 10
        self.hi.set_scale(
            (2,2)
        )
        # self.hi.idle = [4, 11]
        self.hi.state = "idle"
        self.hi.directional_frames["s"] = [10, 15]
        self.hi.directional_frames["n"] = [16,21]
        self.hi.dialogue = [
            # first meeting
            {
                "condition": {"hi_friendship": (">=", 2)},
                "lines": ["Say hi to Sketti and Meatball for me!"]},
            {"condition": {"hi_friendship": 1},
                "lines": ["Hey, What's your name?"],
                "options": [
                    # option 1: tell your name
                    {
                        "text": f"{self.player.name}",
                        "reply": [
                            f"Oh {self.player.name}?",
                            "I feel like I've heard that name before.",
                            f"well, {self.player.name}, do you think you could do me a favor?",
                        ],
                        "add": {"hi_friendship": +1},
                        "options": [
                            {
                                "text": "sure",
                                "reply": [
                                    "My cats love bones, but I just lost my last few to Jinx",
                                    "If you happen to see them, you think you could spare them a few?",
                                ],
                                "add": {"hi_friendship": +1},
                            },
                        ],
                    },
                    # option 2: dodge the question
                    {
                        "text": "Nunya",
                        "reply": ["Nunya!?", "That's a good one", "haha."],
                        "add": {"humor": +1},
                    },
                ],
            },

            # friendship went negative
            {
                "condition": {"hi_friendship": ("<", 0)},
                "lines": ["I hope they're ok..."],
            },

            # default
            {
                "lines": ["Sketti & Meatball. hmmmm..."],
                "options": [
                    {
                        "text": "Yum",
                        "reply": ["Oh haha!", "Those are my cats' names.", ""],
                        "add": {"humor": +1, "hi_friendship": + 1},
                    },
                    {
                        "text": "Ew",
                        "reply": ["Oh, haha!", "Sorry, just thinking out loud"],
                        "add": {"hi_friendship": -1},
                    },
                ],
            },
        ]

        self.clown.dialogue = [
            {
              "condition": {"risk": (">=", 1)},
                "lines": ["Oh, yer back, pip", "So what d'ya say?", "word is the prize is a fat sack of bones"]
            },
            {
                "condition": {"risk": ("<", 0)},
                "lines": ["Don'tcha worry , pip", "No sense rattling a cage for a measly pile of bones", "Just leaves more for the rest of us!", "HAHAHA!", "HeHEE!","HooHaaaHooooo!!!!", " aHa", "... heh", ".............. *sigh*"]
            },

            {
                "lines": ["Well hullo there, pip", "Fancy yerself a gambler?"],
                "options": [
                    {"text": "Yes", "reply": ["OI!", "Methinks we have a right proper contender fer the Gauntlet!"], "add": {"risk": + 1}},
                    {"text": "No", "reply": ["Right, right. Why take a gamble, when the loss is assured?"], "add": {"risk": - 1}}
                ]
            }
        ]


        ### Map Drawables ######
        ### carnival ###
        self.circus_tent = BuildingSprite(self.window,"carnival","circus_tent",1,4,5.5 )
        self.tent_1 = BuildingSprite(self.window, "carnival", "tall_tent", 1, 2, 1)
        self.tent_2 = BuildingSprite(self.window, "carnival", "tall_tent", 1, 12, 1)
        self.balloon_stand_1 = BuildingSprite(self.window, "carnival", "balloon stand", 1, 0.5, 9.5)
        self.balloon_stand_2 = BuildingSprite(self.window, "carnival", "balloon stand", 1, 13.5, 9.5)
        self.balloon_stand_2.flip()
        self.tent_2.flip()

        self.carnival.drawables = [self.circus_tent, self.tent_1, self.tent_2, self.balloon_stand_1, self.balloon_stand_2]
        for sprite in self.carnival.drawables:

            sprite.set_scale((win_w / 256, win_h / 256))
        self.carnival.drawables.append(self.clown)
        self.carnival.drawables.append(self.hi)

        #### forest ###
        for i in range(10):
            crow = Critter(self.window, "crow 1", 35, type="objects",x=randint(0,12), y=randint(0,12), prep_direction="n")
            crow.prep = [30,31]
            crow.idle = [0, 29]
            crow.directional_frames["w"] = [32, 34]
            crow.move_speed = 0.08
            crow.dwell = randint(15,20)
            crow.index = randint(0,29)

            self.forest.drawables.append(crow)

        for i in range(5):
            crow = Critter(self.window, "crow 1", 35, type="objects",x=randint(0,12), y=randint(0,12), prep_direction="n")
            crow.prep = [30,31]
            crow.idle = [0, 29]
            crow.directional_frames["w"] = [32, 34]
            crow.move_speed = 0.08
            crow.index = randint(0, 29)
            crow.dwell = randint(15,20)
            self.w_w_patch.drawables.append(crow)
        for i in range(5):
            crow = Critter(self.window, "crow 1", 35, type="objects",x=randint(0,12), y=randint(0,12), prep_direction="n")
            crow.prep = [30,31]
            crow.idle = [0, 29]
            crow.directional_frames["w"] = [32, 34]
            crow.move_speed = 0.08
            crow.index = randint(0, 29)
            crow.dwell = randint(15,20)
            self.n_patch.drawables.append(crow)
        for i in range(5):
            crow = Critter(self.window, "crow 1", 35, type="objects",x=randint(0,12), y=randint(0,12), prep_direction="n")
            crow.prep = [30,31]
            crow.idle = [0, 29]
            crow.directional_frames["w"] = [32, 34]
            crow.move_speed = 0.08
            crow.index = randint(0, 29)
            crow.dwell = randint(15,20)
            self.e_patch.drawables.append(crow)


        self.crow = Critter(self.window, "crow 1", 35, 9,6, type="objects",prep_direction="n")
        self.crow.prep = [30,31]
        self.crow.idle = [0, 29]
        self.crow.directional_frames["w"] = [32, 34]
        self.crow.move_speed = 0.08
        self.crow.dwell = 15
        self.forest.drawables.append(self.crow)

        #### w_patch ##############
        self.vincent = Critter(self.window, "vincent", 10, type="characters", x=1.75, y=9, spook_range=11, prep_time=15, flee_direction="s")
        self.vincent.set_scale((1.5, 3), in_tiles=True)
        self.vincent.prep_time = 40
        self.vincent.state = "idle"
        self.vincent.idle = [0, 0]
        self.vincent.prep = [1, 8]
        self.vincent.directional_frames["s"] = [9, 9]
        self.vincent.moving = [9, 9]
        # self.torch = AnimatedSprite(self.window, "torch", 3, "objects", 10, 8)
        # self.torch.idle = [0, 2]
        # self.torch.state = "idle"
        self.w_patch.drawables = [self.vincent]
        # todo separate all map data into a data json and load it here


        # todo add doors to map objects so that we can add that to the connection data

        #todo make this more modular for other maps

        #todo add text box and portrai
        ### patch ##########

        self.punkin_1 = Walker(self.window, "punkin 1", 5, 10, 5,
                               path=[(10, 5, 60), (10, 12, 60), (5, 12, 60), (5, 5, 60)])
        self.punkin_1.portrait = AnimatedSprite(self.window,"punkin_portrait",6, "portraits",0,0)
        self.punkin_1.portrait.talking = [2,4]
        self.punkin_1.portrait.idle = [0, 2]


        self.punkin_1.state = "moving"
        for key in self.punkin_1.directional_frames:
            self.punkin_1.directional_frames[key] = [0, 4]

        self.patch.drawables.append(self.punkin_1)
        self.punkin_1.dialogue = [
            {
                "condition": {"punkin_defeated": True},
                "lines": ["You already beat me..."]
            },
            {
                "condition": {"punkin_declined": True, "punkin_defeated": False, "punkin_friendship": ("<", 0)},
                "lines": ["Leave me alone..."]
            },
            {
                "condition": {"punkin_declined": True, "punkin_defeated": False},
                "lines": ["Oh. Didja change your mind?"],
                "options": [
                    {"text": "I guess so", "action": "fight"},
                    {"text": "Naw", "reply": ["...fine."], "add": {"punkin_friendship": -1}}
                ]
            },
            {
                "lines": ["HI!!", "WANNA PLAY?"],
                "options": [
                    {"text": "Yes", "action": "fight"},
                    {"text": "No", "reply": ["ah man..."], "set": {"punkin_declined": True}}
                ]
            }
        ]

        ######################## DEBUG ##############################
        ## set current map ###
        self.current_map = self.patch
        ############# set debug_mode ##################################

        self.debug_mode = False

    def draw_interaction_hitboxes(self):

        for i in self.current_map.interactions:
            rect = helpers.make_tile_rect(
                i.x,
                i.y,
                i.tile_w,
                i.tile_h,
                self.win_w,
                self.win_h
            )

            pygame.draw.rect(
                self.window,
                (255, 0, 255),
                rect,
                2
            )

    def draw_info(self, message):
        font = pygame.font.SysFont(None, 24)
        info = pygame.Rect(30, 450, 700, 150)
        pygame.draw.rect(self.window, (255, 255, 255), info, 4)
        pygame.draw.rect(self.window, (0, 0, 0), info.inflate(-8, -8))

        text_surface = font.render(message, True, (255, 255, 255))
        self.window.blit(text_surface, (info.x + 30, info.y + 30))

        print(f"drew info with msg: {message}")
        # todo this needs to be a method of an object in the world, maybe make an object class each with a description and then use coordinates to determine where they live



    def signs(self):
        statue_info = ['"Jack: Hero of Patch"']

        font = pygame.font.SysFont(None, 24)

        info_box = pygame.Rect(30, 450, 700, 150)
        pygame.draw.rect(self.window, (255, 255, 255), info_box, 4)
        pygame.draw.rect(self.window, (0, 0, 0), info_box.inflate(-8, -8))

        text = font.render(statue_info[0], True, (255, 255, 255))
        self.window.blit(text, (info_box.x + 275, info_box.y + 60))
        # once again needs to be it's own method for objects that we pass intoa
        # resue info_box logic for dialogue boxes

    def get_direction(self, keys):
        if keys[pygame.K_a]:
            return "W"
        elif keys[pygame.K_d]:
            return "E"
        elif keys[pygame.K_w]:
            return "N"
        elif keys[pygame.K_s]:
            return "S"
        return None

    def make_scaled_rect(self, x_r, y_r, w_r, h_r):
        x = int(x_r * self.win_w)
        y = int(y_r * self.win_h)
        w = int(w_r * self.win_w)
        h = int(h_r * self.win_h)
        return pygame.Rect(x, y, w, h)

    def check_collision(self):
        for npc in self.current_map.drawables:
            if self.player.get_hitbox().colliderect(npc.get_hitbox()) and getattr(npc, "dialogue", None):
                return npc

        return None

    def check_collide_obj(self, current_map):

        for i in current_map.interactions:

            rect = helpers.make_tile_rect(
                i.x,
                i.y,
                i.tile_w,
                i.tile_h,
                self.win_w,
                self.win_h
            )
            # pygame.draw.rect(self.window, (255, 255, 255), rect, 4)
            if self.player.get_footbox().colliderect(rect):


                return i

        return None



    def draw(self):
        # todo refactor to accept objects and cycle through map objects?
        if self.current_map.is_inside:
            self.player.overworld_state = "inside"
        else:
            self.player.overworld_state = "overworld"
        self.current_map.update(self.player)
        self.current_map.draw_all(self.player)
        for door in self.current_map.doors:
            door_rect = helpers.make_tile_rect(
                door["x"],
                door["y"],
                door["w"],
                door["h"],
                self.win_w,
                self.win_h
            )
            pygame.draw.rect(self.window, (255, 0, 0), door_rect, 2)
            if self.player.get_footbox().colliderect(door_rect):
                self.current_map = door["target"]
                self.player.tile_x = door["teleport"][0]
                self.player.tile_y = door["teleport"][1]



        if self.debug_mode:
            helpers.draw_grid(self)
            self.draw_interaction_hitboxes()
            pygame.draw.rect(self.window, (255, 0, 0), self.player.get_hitbox(), 2)
            pygame.draw.rect(self.window, (0, 255, 0), self.player.get_footbox(), 2)
            alpha_col = self.current_map.collision.convert_alpha()
            self.window.blit(alpha_col, (0, 0))

    def check_exit(self):
        if not self.current_map.collision:
            return False

        footbox = self.player.get_footbox()
        x = footbox.centerx
        y = footbox.bottom - 1

        try:
            color = self.current_map.collision.get_at((x, y))

            if color[:3] == (0, 235, 0):
                print(f"EXIT DETECTED")
                print(f"Current map: {self.current_map}")
                print(f"Player position: ({self.player.tile_x}, {self.player.tile_y})")
                print(f"Footbox pixel: ({x}, {y})")
                print(f"Pixel color: {color}")

                return True

            return False

        except IndexError:
            return False
    def is_blocked(self, x, y):
        if not self.current_map.collision:
            return False
        # todo refactor to accept any collision map make current_collision_map the variable
        try:
            color = self.current_map.collision.get_at((x, y))
            # print(f"BLOCK CHECK at ({x}, {y}) → {color}")
            # print(f'player coords: ({self.player_tile_x}, {self.player_tile_y})')
            return color[:3] == (235, 0, 0)
        except IndexError:
            return True

    # # todo this belongs to NPC class or animated sprite since it will become both

    ### todo get good and add animations, overlays, research draw order
