import pygame
import helpers
from helpers import resource_path
from managers.interaction import interaction
from managers.animation_manager import AnimatedSprite
from managers.map_manager import Map
from random import randint

from managers.overworld_player import OverworldPlayer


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
        self.npcs = []
        self.sprites =[]

        self.patch_spawn_x = 2
        self.patch_spawn_y = 3

        self.punkin_sprite = pygame.image.load(resource_path("img/characters/punkin 1.png")).convert_alpha()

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


        self.npc_hitbox = pygame.Rect(0, 0, 0, 0)
        self.npc_footbox = pygame.Rect(0, 0, 0, 0)
        self.npc_direction = ""


        # dialogue timer and response

        self.dialogue_response = None
        self.dialogue_timer = 0
        self.sign_timer = 0
        self.yes_response = 0
        self.msg_timer = 0

        ###### MOVEMENT #####

    ######## LOAD ANIMATED SPRITES ################
        #### w_patch ##############
        self.vincent = AnimatedSprite(self.window, "vincent", 10, "characters", 2,9)
        self.vincent.set_scale((1.5,3),in_tiles=True)
        self.vincent.state = "idle"
        self.vincent.idle = [0,0]
        self.vincent.prep = [1,8]
        self.vincent.directional_frames["s"] = [9,9]
        self.vincent.moving = [9,9]
        self.torch = AnimatedSprite(self.window, "torch", 3, "objects", 10, 8)
        self.torch.idle = [0,2]
        self.torch.state = "idle"

        ### patch ##########
        self.punkin_1 = AnimatedSprite(self.window, "punkin 1", 5, "characters",10,8)
        self.npcs.append(self.punkin_1)
        self.punkin_1.state = "moving"
        for key in self.punkin_1.directional_frames:
            self.punkin_1.directional_frames[key] = [0, 4]

        #### forest ##########
        self.more_crows = []
        for i in range(20):
            crow = AnimatedSprite(self.window, "crow 1", 5, "objects",randint(0,12), randint(0,12))
            crow.prep = [0, 1]
            crow.idle = [0, 0]
            crow.directional_frames["w"] = [2, 4]
            crow.move_speed = 0.08

            crow.spooked = False
            crow.prep_counter = 20
            self.more_crows.append(crow)



        self.crow = AnimatedSprite(self.window, "crow 1", 5, "objects",9, 6)
        self.crow.prep = [0, 1]
        self.crow.idle = [0, 0]
        self.crow.directional_frames["w"] = [2, 4]
        self.spooked = False
        self.crow.move_speed = 0.08

        self.crow.state = "idle"
        ########### DEBUG MODE ################
        self.debug_mode = False
        ######################## MAPS ###########
        self.forest = Map(self.window,
                        r"ancient_forest_bot.png",
                        r"ancient_forest_collision.png",
                        r"ancient_forest_top_v1.png",
                     )
        self.patch = Map(self.window,
                         r"shifty town 1.png",
                         r"town_collision_map1.png",
                         r"statue_top.png")
        self.room = Map(self.window,
                        r"punkin room 1.png",
                        r"room_collision_exit3.png"
                        )
        self.room.exits["s"] = 10.5
        self.w_patch = Map(self.window,
                           r"w_patch_proto.png",
                           r"w_patch_prot_colission.png")

        # connections
        self.w_patch.connections ={"n": None,
                                   "e": self.patch,
                                   "w": None,
                                   "s": None}
        self.patch.connections = {"n": None,
                                   "e": None,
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

        #### w_patch ######
        #### room ####
        win_w, win_h = self.window.get_size()
        self.cat_clock = AnimatedSprite(self.window, "cat_clock", 6, "objects", 9.5, .75)
        self.cat_clock.idle = [0,5]
        self.cat_clock.set_scale((win_w / 160, win_h / 120))
        self.cat_clock.dwell = 10
        ### map interactions ###
        # forest
        tree = interaction(1, 2, 16, 16, "spooky")
        self.forest.interactions.append(tree)
        # room
        self.tv = interaction(13, 10, 2, 7, "It looks like there's a commercial for cat food on", item=False)
        self.cat = interaction(10, 5, 1, 2, "It's Cat O'Clock")
        self.bookcase = interaction(1, 8, 2, 1, "There are lots of gardening books.")

        self.room.interactions = [self.tv, self.cat, self.bookcase]
        self.statue = interaction(7,7,3,2,"Jack - Hero of Patch")
        self.patch.interactions= [self.statue]

        ## set current map ###
        self.current_map = self.patch

        # todo separate all map data into a data json and load it here


        # todo add doors to map objects so that we can add that to the connection data

        #todo make this more modular for other maps

        #todo add text box and portrai


    def draw_interaction_hitboxes(self):

        for i in self.interactions:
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

    #### todo refactor display info, make info_box a method that takes text as argument, ** kwargs for enemies, portraits, none for signs
    def display_info(self, punkin_defeated=False):
        info_box = pygame.Rect(30, 450, 700, 150)
        pygame.draw.rect(self.window, (255, 255, 255), info_box, 4)
        pygame.draw.rect(self.window, (0, 0, 0), info_box.inflate(-8, -8))

        portrait_box = pygame.Rect(info_box.x + 20, info_box.y + 20, 100, 100)
        pygame.draw.rect(self.window, (255, 255, 255), portrait_box, 2)
        pygame.draw.rect(self.window, (0, 0, 0), portrait_box.inflate(-4, -4))

        portrait_img = pygame.image.load(resource_path("img/characters/punkin 1.png")).convert_alpha()
        portrait_scaled = pygame.transform.scale(portrait_img, (portrait_box.width - 8, portrait_box.height - 8))
        self.window.blit(portrait_scaled, (portrait_box.x + 4, portrait_box.y + 4))

        font = pygame.font.SysFont(None, 24)

        if self.dialogue_response == "no":
            lines = ["??? : ah man..."]
        elif punkin_defeated or self.dialogue_response == "defeated":
            lines = ["??? : You already beat me..."]
        else:
            lines = ["??? : HI!! WANNA PLAY?"]

        for i, line in enumerate(lines):
            text = font.render(line, True, (255, 255, 255))
            self.window.blit(text, (portrait_box.right + 20, info_box.y + 20 + i * 30))

        # Only show buttons if no response yet
        if self.dialogue_response is None and not punkin_defeated:
            self.yes_button = pygame.Rect(info_box.x + 140, info_box.y + 100, 100, 40)
            self.no_button = pygame.Rect(info_box.x + 260, info_box.y + 100, 100, 40)

            pygame.draw.rect(self.window, (255, 255, 255), self.yes_button, 2)
            pygame.draw.rect(self.window, (255, 255, 255), self.no_button, 2)

            yes_text = font.render("Yes", True, (255, 255, 255))
            no_text = font.render("No", True, (255, 255, 255))
            self.window.blit(yes_text, (self.yes_button.x + 30, self.yes_button.y + 8))
            self.window.blit(no_text, (self.no_button.x + 30, self.no_button.y + 8))

        return True
    # todo refactor this as a method for an NPC object


    def signs(self):
        statue_info = ['"Jack: Hero of Patch"']

        font = pygame.font.SysFont(None, 24)

        info_box = pygame.Rect(30, 450, 700, 150)
        pygame.draw.rect(self.window, (255, 255, 255), info_box, 4)
        pygame.draw.rect(self.window, (0, 0, 0), info_box.inflate(-8, -8))

        text = font.render(statue_info[0], True, (255, 255, 255))
        self.window.blit(text, (info_box.x + 275, info_box.y + 60))
        # once again needs to be it's own method for objects that we pass into OM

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
        for npc in self.npcs:
            if self.player.get_hitbox().colliderect(npc.get_hitbox()):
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

            if self.player.get_footbox().colliderect(rect):
                return i.description

        return None

    def draw_order(self, screen):
        # todo fix this
        for s in sorted(self.sprites, key = lambda sprite: sprite.rect.bottom):
            s.draw()


    def draw(self):
        # todo refactor to accept objects and cycle through map objects?
        # Always refresh window size
        ### this needs a huge refactor, draw should take args? this will help draw order, and more but goodness
        self.win_w, self.win_h = self.window.get_size()
        tile_w = self.win_w / self.grid_w
        tile_h = self.win_h / self.grid_h

        if self.current_map == self.patch:
            self.current_map.draw()
            self.player.overworld_state = "overworld"

            drawables = []

            player_image = self.player.get_image()
            player_feet_y = self.player.get_footbox().bottom

            drawables.append((player_feet_y, player_image,
                              int(self.player.tile_x * (self.win_w / 16)),
                              int(self.player.tile_y * (self.win_h / 16))))
            # --- Statue top ---
            statue_top = pygame.image.load(resource_path("img/maps/statue_top.png")).convert_alpha()
            stat_scaled = pygame.transform.scale(statue_top, (self.win_w, self.win_h))

            statue_y = int(0.45 * self.win_h)

            if player_feet_y < statue_y:
                sort_y = player_feet_y + 1
            else:
                sort_y = player_feet_y - 1

            drawables.append((sort_y, stat_scaled, 0, 0))
            # self.player.draw()
            self.punkin_1.follow_path()
            self.punkin_1.advance_image()
            self.punkin_1.draw()

            # Sort and draw
            drawables.sort(key=lambda obj: obj[0])
            for _, surface, x, y in drawables:
                self.window.blit(surface, (x, y))

            # Debug
            if self.debug_mode:
                self.draw_interaction_hitboxes()
                pygame.draw.rect(self.window, (255, 0, 0), self.player.get_hitbox(), 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player.get_footbox(), 2)
                pygame.draw.rect(self.window, (0, 0, 255), self.punkin_hitbox, 2)
                self.window.blit(self.self.current_map.collision, (0, 0))
                helpers.draw_grid(self)

                ############################################ ROOM ##############################################

        if self.current_map == self.room:
            drawables = []
            self.room.draw()

            # Update hitboxes
            if self.no_teleport == False:
                self.player.tile_x = self.room_spawn_x
                self.player.tile_y = self.room_spawn_y
                self.no_teleport = True
            self.cat_clock.advance_image()
            self.cat_clock.draw()
            self.player.draw()

            if self.debug_mode:
                helpers.draw_grid(self)
                self.draw_interaction_hitboxes()
                pygame.draw.rect(self.window, (255, 0, 0), self.player.get_hitbox(), 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player.get_footbox(), 2)
                # self.window.blit(self.self.current_map.collision, (0, 0))

                ###################### W PATCH #################################
        if self.current_map == self.w_patch:

            self.is_flying = True
            print("IN W PATCH")
            self.w_patch.draw()

            player_x = self.player.get_hitbox().x

            print("PLayer X:", player_x)
            if player_x < 640:
                self.spooked = True
                print("you spooked the Vulture")
            if self.spooked == True:
                if self.prep_counter > 0:
                    self.vincent.state = "prep"


                    self.vincent.advance_image()
                    self.vincent.move()
                    self.vincent.draw()

                    self.prep_counter -= 1
                else:
                    self.vincent.state = "moving"
                    self.vincent.direction = "s"
                    self.vincent.advance_image()
                    self.vincent.move()


            self.player.draw()
            self.vincent.draw()
            self.torch.advance_image()
            self.torch.draw()

            if self.debug_mode:
                pygame.draw.rect(self.window, (255, 0, 0), self.player.get_hitbox(), 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player.get_footbox(), 2)
                self.window.blit(self.self.current_map.collision, (0, 0))

            ## todo something isnt scaling or loading properly with the collision map in west patch
        if self.current_map == self.forest:

            print("loading forest")

            self.forest.draw()
            self.crow.draw()
            for crow in self.more_crows:
                crow.draw()
            (self.crow.get_hitbox())
            if (
                    abs(self.player.tile_x - self.crow.tile_x) <= 2
                    and
                    abs(self.player.tile_y - self.crow.tile_y) <= 2
            ):
                print("you spooked the crow")
                self.spooked = True
                print("you spooked the crow")
            if self.spooked == True:
                if self.prep_counter > 0:
                    self.crow.state = "prep"
                    self.crow.direction = "n"

                    self.crow.advance_image()
                    self.crow.move()
                    self.crow.draw()

                    self.prep_counter -= 1
                else:
                    self.crow.state = "moving"
                    self.crow.direction = "w"
                    self.crow.advance_image()
                    self.crow.move()
            for crow in self.more_crows:
                if (
                        abs(self.player.tile_x - crow.tile_x) <= 2
                        and
                        abs(self.player.tile_y - crow.tile_y) <= 2
                ):
                    print("you spooked the crow")
                    crow.spooked = True
                    print("you spooked the crow")
                if crow.spooked == True:
                    if crow.prep_counter > 0:
                        crow.state = "prep"
                        crow.direction = "n"

                        crow.advance_image()
                        crow.move()
                        crow.draw()

                        crow.prep_counter -= 1
                    else:
                        crow.state = "moving"
                        crow.direction = "w"
                        crow.advance_image()
                        crow.move()
            self.player.draw()
            #self.forest.draw_order()
            self.forest.draw_top()
            # todo turn the if current map section ito a method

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
