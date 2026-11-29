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
        self.room_spawn_y = 9
        self.is_flying = True
        self.interactions = []
        self.npcs = []
        self.sprites =[]

        self.patch_spawn_x = 2
        self.patch_spawn_y = 3

        self.punkin_sprite = pygame.image.load(resource_path("img/characters/punkin 1.png")).convert_alpha()
        self.player_sprite = pygame.image.load(resource_path("img/characters/char placeholder 2.png")).convert_alpha()

        self.vincent_sprite = pygame.image.load(resource_path("img/characters/vincent1.png")).convert_alpha()
        self.background = pygame.image.load(resource_path("img/maps/shifty town 1.png")).convert()

        self.current_map = "Patch"
        self.room = pygame.image.load(resource_path("img/maps/punkin room 1.png")).convert()
        self.collision_map_scaled = self.load_map("town_collision_map1.png")
        self.player_tile_x = 4.0
        self.player_tile_y = 6.0
        self.player = OverworldPlayer(self.window)
        ################ PRep animation coutner ##############
        self.prep_counter = 15
        ##############################

        # self.player_pos = [0.25, 0.36]  # old
        self.punkin_pos = [0.1875, 0.666]

        self.punkin_hitbox = pygame.Rect(
            self.punkin_pos[0],
            self.punkin_pos[1],
            64,
            82
        )
        self.win_w, self.win_h = self.window.get_size()


        ####### todo fix player position x so that the footbox aligns with other hitboxes
        # self.player_tile_x = 4.0
        # self.player_tile_y = 6.0
        #
        # self.player_hitbox = pygame.Rect(0, 0, 0, 0)
        # self.player_footbox = pygame.Rect(0,0,0,0)
        #
        # self.npc_tile_x = 1.5
        # self.npc_tile_y = 8.5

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

        self.player_direction = "S"  # default facing south
        self.animations = {}
        for direction in ["N", "S", "E", "W"]:
            frames = []
            for i in range(1, 5):
                path = f"img/characters/walking/proto character {direction}{i}.png"
                frame = pygame.image.load(resource_path(path)).convert_alpha()
                frames.append(frame)
            self.animations[direction] = frames

            self.npc_walking_frames = []

            for i in range(1, 11):
                frame = pygame.image.load(
                    resource_path(f"img/characters/walking/vincent{i}.png")
                ).convert_alpha()

                self.npc_walking_frames.append(frame)

            self.npc_walking_frame_index = 0
            self.npc_walking_timer = 0
    ######## LOAD ANIMATED SPRITES ################
        self.torch = AnimatedSprite(self.window, "torch", 3, "objects", 10, 8)
        self.torch.idle = [0,2]
        self.torch.state = "idle"
        self.punkin_1 = AnimatedSprite(self.window, "punkin 1", 5, "characters",10,8)
        self.npcs.append(self.punkin_1)
        self.punkin_1.state = "moving"
        for key in self.punkin_1.directional_frames:
            self.punkin_1.directional_frames[key] = [0, 4]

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
        self.forest = Map(self.window, r"ancient_forest_bot.png",
                     r"ancient_forest_collision.png",
                     r"ancient_forest_top_v1.png",
                     )


        self.immovable_defs = {
            "house_ul": (0.0785, 0.09, 0.0985, 0.15),  # wider + taller
            "house_dl": (0.0805, 0.652, 0.0985, 0.15),
            "house_ur": (0.825, 0.16, 0.0985, 0.14),
            "house_br": (0.8225, 0.66, 0.0985, 0.14),
            "statue": (0.41375, 0.44, 0.15, 0.069),
            "mail_1": (0.20125, 0.3383, 0.02, 0.05),
            "mail_2": (0.76625, 0.335, 0.02, 0.05),
            "mail_3": (0.64, 0.845, 0.02, 0.05),
            "mail_4": (0.3286, 0.835, 0.02, 0.05),
        }
        # (x_ratio, y_ratio, w_ratio, h_ratio) to window size respectively

        #todo make this more modular for other maps
        #todo add interactions
        #todo add text box and portraits

        self.rebuild_immovable_objects()

        ###### VINCENT Hitbox #####
        self.tile_size = 16
        self.tile_x = 2
        self.tile_y = 9
        pixel_x = self.tile_x * self.tile_size
        pixel_y = self.tile_y * self.tile_size
        if self.current_map == "w_patch":
            self.vincent_hitbox = pygame.Rect(pixel_x, pixel_y, 16, 16)

        # if self.current_map == "room":
        #     self.tv = interaction(14,11, 2,5,"It looks like there's a commercial for cat food on")
        #     self.interactions=[self.tv]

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

    def check_statue_collision(self):
        for name, rect in self.immovable_objects.items():
            if name == "statue":

                if self.player_hitbox.colliderect(rect):
                    # self.sign_timer = 60
                    return True
                ## this is a band aid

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

    def update_player_hitbox(self):
        win_w, win_h = self.window.get_size()

        tile_w = win_w / self.grid_w
        tile_h = win_h / self.grid_h

        # Convert tile coords → pixel coords
        player_x = self.player_tile_x * tile_w
        player_y = self.player_tile_y * tile_h

        # --- Overworld scale ---
        if self.current_map == "Patch":
            self.no_teleport = False
            player_w = tile_w * 1
            player_h = tile_h * 2

        # --- Room scale ---
        elif self.current_map == "room":
            player_w = tile_w * 2.5  # match your room sprite scale
            player_h = tile_h * 5
        else:
            player_w = tile_w * 1
            player_h = tile_h * 2

        # Main hitbox
        self.player_hitbox.update(
            int(player_x),
            int(player_y),
            int(player_w),
            int(player_h)
        )

        # Footbox (bottom 10%)
        foot_h = int(player_h * 0.2)
        foot_y = player_y + player_h - foot_h

        self.player_footbox.update(
            int(player_x),
            int(foot_y),
            int(player_w),
            int(foot_h)
        )
        self.player_footbox.update(
            int(player_x),
            int(foot_y),
            int(player_w),
            int(foot_h)
        )

    def make_scaled_rect(self, x_r, y_r, w_r, h_r):
        x = int(x_r * self.win_w)
        y = int(y_r * self.win_h)
        w = int(w_r * self.win_w)
        h = int(h_r * self.win_h)
        return pygame.Rect(x, y, w, h)

    def check_collision(self):

        for npc in self.npcs:

            if self.player_hitbox.colliderect(
                    npc.get_hitbox()):
                return npc

        return None

    def check_collide_obj(self):
        for i in self.interactions:

            rect = helpers.make_tile_rect(
                i.x,
                i.y,
                i.tile_w,
                i.tile_h,
                self.win_w,
                self.win_h
            )

            # pygame.draw.rect(
            #     self.window,
            #     (255, 0, 255),
            #     rect,
            #     2
            # )
            if self.player_footbox.colliderect(rect):
                # print("colliding with", i)
                return i.description
        # for name, rect in self.immovable_objects.items():
        #     if self.player_footbox.colliderect(rect):
        #         return name
        return None

    ### todo make modular for any immovable
    def rebuild_immovable_objects(self):
        self.immovable_objects = {}
        for name, (x_r, y_r, w_r, h_r) in self.immovable_defs.items():
            self.immovable_objects[name] = self.make_scaled_rect(x_r, y_r, w_r, h_r)
            ### Outdated with new collision system

    def set_animation(self, direction):
        if direction in self.animations:

            self.walking_frames = self.animations[direction]
            # print(f"SET ANIMATION: {direction}, frames loaded:", len(self.walking_frames))
            self.walking_frame_index = 0
            self.walking_timer = 0
        else:
            print(f"Unknown direction: {direction}")

    def animate_player(self, direction):
        # todo move to player class
        self.walking_frames = []

        for i in range(1, 5):
            frame = pygame.image.load(resource_path(
                f"img/characters/walking/proto character {direction}{i}.png")).convert_alpha()
            self.walking_frames.append(frame)
        self.walking_frame_index = 0
        self.walking_timer = 0

    def load_map(self, map_name):
        # todo make all maps map objects instead (these methods are deprecated)
        win_w, win_h = self.window.get_size()
        raw = pygame.image.load(resource_path(f"./img/maps/{map_name}")).convert_alpha()
        return pygame.transform.scale(raw, (win_w, win_h))
    def scale_map(self):
        bg_scaled = pygame.transform.scale(self.background, (self.win_w, self.win_h))

        self.window.blit(bg_scaled, (0, 0))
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

        if self.current_map == "Patch":
            # Load collision map for Patch
            self.collision_map_scaled = self.load_map("town_collision_map1.png")
            self.background = self.load_map("shifty town 1.png")

            # patch = self.load_map("shifty town 1.png")
            # self.window.blit(patch, (0, 0))

            self.scale_map()

            # Update hitboxes before drawing
            self.update_player_hitbox()

            drawables = []

            # --- Punkin ---
            # punkin_w, punkin_h = int(self.win_w * 0.08), int(self.win_h * 0.14)
            # punkin_x = int(self.punkin_pos[0] * self.win_w)
            # punkin_y = int(self.punkin_pos[1] * self.win_h)
            # punkin_scaled = pygame.transform.scale(self.punkin_sprite, (punkin_w, punkin_h))
            # punkin_feet_y = punkin_y + punkin_h
            # drawables.append((punkin_feet_y, punkin_scaled, punkin_x, punkin_y))

            # --- Player ---
            # player_w = self.player_hitbox.width
            # player_h = self.player_hitbox.height
            # player_x = self.player_hitbox.x
            # player_y = self.player_hitbox.y
            #
            # if self.is_moving and hasattr(self, "walking_frames"):
            #     frame = self.walking_frames[self.walking_frame_index]
            # else:
            #     frame = self.player_sprite
            #
            # player_scaled = pygame.transform.scale(frame, (player_w, player_h))
            # player_feet_y = self.player_footbox.bottom
            # drawables.append((player_feet_y, player_scaled, player_x, player_y))

            # --- Statue top ---
            statue_top = pygame.image.load(resource_path("img/maps/statue_top.png")).convert_alpha()
            stat_scaled = pygame.transform.scale(statue_top, (self.win_w, self.win_h))

            statue_y = int(0.45 * self.win_h)

            # if player_feet_y < statue_y:
            #     sort_y = player_feet_y + 1
            # else:
            #     sort_y = player_feet_y - 1

            # self.update_walk_animation()
            # drawables.append((sort_y, stat_scaled, 0, 0))
            self.player.draw()
            # self.player.process_input(self.keys)
            # self.player.advance_image()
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
                pygame.draw.rect(self.window, (255, 0, 0), self.player_hitbox, 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player_footbox, 2)
                pygame.draw.rect(self.window, (0, 0, 255), self.punkin_hitbox, 2)
                for name, rect in self.immovable_objects.items():
                    pygame.draw.rect(self.window, (255, 0, 0), rect, 2)
                    font = pygame.font.SysFont(None, 20)
                    label = font.render(name, True, (255, 255, 255))
                    self.window.blit(label, (rect.x, rect.y - 18))
                self.window.blit(self.collision_map_scaled, (0, 0))
                helpers.draw_grid(self)

                ############################################ ROOM ##############################################

        if self.current_map == "room":
            drawables = []
            self.tv = interaction(13,10, 2,7,"It looks like there's a commercial for cat food on", item=False)
            self.cat = interaction(10, 5, 1, 2, "It's Cat O'Clock")
            self.bookcase = interaction(1,8,2,1,"There are lots of gardening books.")
            self.interactions=[self.tv, self.cat, self.bookcase]
            # print("length of interactions array",len(self.interactions))
            # print(self.interactions[0].hitbox)
            win_w, win_h = self.window.get_size()
            tile_w = win_w / self.grid_w
            tile_h = win_h / self.grid_h

            # Load collision map
            self.collision_map_scaled = self.load_map("room_collision_exit3.png")

            # Draw room background
            room_scaled = pygame.transform.scale(self.room, (win_w, win_h))
            self.window.blit(room_scaled, (0, 0))

            # Update hitboxes
            if self.no_teleport == False:
                self.player_tile_x = self.room_spawn_x
                self.player_tile_y = self.room_spawn_y
                self.no_teleport = True

            self.update_player_hitbox()

            # --- ROOM PLAYER SCALE (bigger than overworld) ---
            player_w = tile_w * 2.5  # adjust until it looks right
            player_h = tile_h * 5

            player_x = self.player_hitbox.x
            player_y = self.player_hitbox.y

            if self.is_moving and hasattr(self, "walking_frames"):
                frame = self.walking_frames[self.walking_frame_index]
            else:
                frame = self.player_sprite

            player_scaled = pygame.transform.scale(frame, (int(player_w), int(player_h)))
            self.window.blit(player_scaled, (player_x, player_y))

            if self.debug_mode:
                helpers.draw_grid(self)
                self.draw_interaction_hitboxes()
                pygame.draw.rect(self.window, (255, 0, 0), self.player_hitbox, 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player_footbox, 2)
                # self.window.blit(self.collision_map_scaled, (0, 0))

                ###################### W PATCH #################################
        if self.current_map == "w_patch":

            self.is_flying = True
            print("IN W PATCH")
            self.background = pygame.image.load(resource_path("img/maps/w_patch_proto.png")).convert_alpha()

            self.collision_map_scaled = self.load_map("w_patch_prot_colission.png")
            self.scale_map()

            player_w = tile_w * 1  # adjust until it looks right
            player_h = tile_h * 2

            vincent_w = tile_w * 2
            vincent_h = tile_h * 4



            player_x = self.player_hitbox.x
            player_y = self.player_hitbox.y
            npc_frame = self.npc_walking_frames[self.npc_walking_frame_index]
            print("PLayer X:", player_x)
            if player_x < 640:

                self.update_npc_animation(loop=False)
                if self.npc_walking_frame_index > 5:
                    self.move_npc("S")

            vincent_x = self.npc_tile_x * tile_w
            vincent_y = self.npc_tile_y * tile_h

            if self.is_moving and hasattr(self, "walking_frames"):
                frame = self.walking_frames[self.walking_frame_index]
            else:
                frame = self.player_sprite
            vincent_scaled = pygame.transform.scale(npc_frame, (int(vincent_w), int(vincent_h)))
            player_scaled = pygame.transform.scale(frame, (int(player_w), int(player_h)))
            self.window.blit(player_scaled, (player_x, player_y))
            self.window.blit(vincent_scaled, (vincent_x, vincent_y))
            self.torch.advance_image()
            self.torch.draw()

            if self.debug_mode:
                pygame.draw.rect(self.window, (255, 0, 0), self.player_hitbox, 2)
                pygame.draw.rect(self.window, (0, 255, 0), self.player_footbox, 2)
                self.window.blit(self.collision_map_scaled, (0, 0))

            ## todo something isnt scaling or loading properly with the collision map in west patch
        if self.current_map == "forest":
            self.crow.strip_from_sheet()

            player_x = self.player_hitbox.x
            player_y = self.player_hitbox.y
            player_w = tile_w * 1  # adjust until it looks right
            player_h = tile_h * 2
            print("loading forest")
            self.collision_map_scaled = self.forest.collision

            tree = interaction(1,2,16,16,"spooky")
            self.interactions = [tree]
            drawables = []
            self.forest.interactions.append(tree)
            self.forest.draw()
            self.crow.draw()
            for crow in self.more_crows:
                crow.draw()


            (self.crow.get_hitbox())
            # self.window.blit(self.collision_map_scaled, (0, 0))
            if self.is_moving and hasattr(self, "walking_frames"):
                frame = self.walking_frames[self.walking_frame_index]
            else:
                frame = self.player_sprite
            if (
                    abs(self.player_tile_x - self.crow.tile_x) <= 2
                    and
                    abs(self.player_tile_y - self.crow.tile_y) <= 2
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
                        abs(self.player_tile_x - crow.tile_x) <= 2
                        and
                        abs(self.player_tile_y - crow.tile_y) <= 2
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

            #self.forest.draw_order()
            #
            player_scaled = pygame.transform.scale(frame, (int(player_w), int(player_h)))
            self.window.blit(player_scaled, (player_x, player_y))
            self.forest.draw_top()



            # todo turn the if current map section ito a method
            
    def check_exit(self):
        if not self.collision_map_scaled:
            return False

        # Footbox pixel coords
        x = self.player_footbox.centerx
        y = self.player_footbox.bottom - 1
        try:
            color = self.collision_map_scaled.get_at((x, y))
            return color[:3] == (0, 235, 0)
        except IndexError:
            return False

    def is_blocked(self, x, y):
        if not self.collision_map_scaled:
            return False
        # todo refactor to accept any collision map make current_collision_map the variable
        try:
            color = self.collision_map_scaled.get_at((x, y))
            # print(f"BLOCK CHECK at ({x}, {y}) → {color}")
            # print(f'player coords: ({self.player_tile_x}, {self.player_tile_y})')
            return color[:3] == (235, 0, 0)
        except IndexError:
            return True


    def update_walk_animation(self):
        if self.is_moving and hasattr(self, "walking_frames"):
            self.walking_timer += 1
            if self.walking_timer >= 12:
                ("Frame:", self.walking_frame_index, "/", len(self.walking_frames))
                self.walking_frame_index = (self.walking_frame_index + 1) % len(self.walking_frames)
                self.walking_timer = 0

    def move_player(self, direction):
        self.win_w, self.win_h = self.window.get_size()

        # Movement in tile space
        move_speed = 0.1  # tiles per step (tune this)
        next_tile_x = self.player_tile_x
        next_tile_y = self.player_tile_y

        if direction != self.player_direction:
            self.set_animation(direction)
            self.player_direction = direction
        self.is_moving = True

        if direction == "W":
            next_tile_x -= move_speed
        elif direction == "E":
            next_tile_x += move_speed
        elif direction == "N":
            next_tile_y -= move_speed
        elif direction == "S":
            next_tile_y += move_speed

        # Clamp to grid
        next_tile_x = max(0, min(self.grid_w - 1, next_tile_x))
        next_tile_y = max(0, min(self.grid_h - 1, next_tile_y))

        # Save old position
        old_x, old_y = self.player_tile_x, self.player_tile_y

        # Try candidate position
        self.player_tile_x, self.player_tile_y = next_tile_x, next_tile_y
        self.update_player_hitbox()

        ##### Test footbox (prolly way too overdone)

        sample_x = (self.player_footbox.centerx - 9,
                    self.player_footbox.centerx + 9)
        sample_y = (self.player_footbox.top,
                    self.player_footbox.bottom)

        sample_points = [
            (sample_x[0], sample_y[0]),  # left, top
            (sample_x[1], sample_y[0]),  # right, top
            (sample_x[0], sample_y[1]),  # left, bottom
            (sample_x[1], sample_y[1])  # right, bottom
        ]

        for foot_range, foot_height in sample_points:
            if self.is_blocked(foot_range, foot_height):
                self.player_tile_x, self.player_tile_y = old_x, old_y
                self.update_player_hitbox()
                return

        # Commit movement (already set above, but this keeps intent clear)
        self.player_tile_x = next_tile_x
        self.player_tile_y = next_tile_y
        self.update_player_hitbox()


    def process_input(self, keys):

        direction = self.get_direction(keys)
        self.is_moving = False

        if direction:
            self.move_player(direction)

        # Interaction logic
        if keys[pygame.K_SPACE] and self.player_hitbox.colliderect(self.punkin_hitbox):
            self.display_info()

    def move_npc(self, direction):
        # todo this belongs in NPC class (or is superseded by animated sprite)
        # print("npc y:", self.npc_tile_y)
        # print("NPC Moving")

        self.win_w, self.win_h = self.window.get_size()

        # Movement in tile space
        move_speed = 0.07  # tiles per step (tune this)
        next_tile_x = self.npc_tile_x
        next_tile_y = self.npc_tile_y

        if direction != self.npc_direction:
            self.set_animation(direction)
            self.npc_direction = direction
        self.is_moving = True

        if direction == "W":
            next_tile_x -= move_speed
        elif direction == "E":
            next_tile_x += move_speed
        elif direction == "N":
            next_tile_y -= move_speed
        elif direction == "S":
            next_tile_y += move_speed
        ("next y:", next_tile_y)

        # Clamp to grid
        next_tile_x = max(0, min(self.grid_w - 1, next_tile_x))
        next_tile_y = max(0, min(self.grid_h - 1, next_tile_y))

        # Save old position
        old_x, old_y = self.npc_tile_x, self.npc_tile_y

        # Try candidate position
        self.npc_tile_x, self.npc_tile_y = next_tile_x, next_tile_y
        # self.update_npc_hitbox()

        ##### Test footbox (prolly way too overdone)

        sample_x = (self.npc_footbox.centerx - 9,
                    self.npc_footbox.centerx + 9)
        sample_y = (self.npc_footbox.top,
                    self.npc_footbox.bottom)

        sample_points = [
            (sample_x[0], sample_y[0]),  # left, top
            (sample_x[1], sample_y[0]),  # right, top
            (sample_x[0], sample_y[1]),  # left, bottom
            (sample_x[1], sample_y[1])  # right, bottom
        ]
        if self.is_flying == True:
            pass

        else:
            for foot_range, foot_height in sample_points:
                if self.is_blocked(foot_range, foot_height):
                    self.npc_tile_x, self.npc_tile_y = old_x, old_y
                    self.update_npc_hitbox()
                    # print("BLOCKED")
                    return

        # Commit movement (already set above, but this keeps intent clear)
        self.npc_tile_x = next_tile_x
        self.npc_tile_y = next_tile_y
        # print("npc y:", self.npc_tile_y)
        self.update_npc_hitbox()

    def update_npc_animation(self, loop=True):

        self.npc_walking_timer += 1

        if self.npc_walking_timer >= 12:

            if loop:
                self.npc_walking_frame_index = (
                                                       self.npc_walking_frame_index + 1
                                               ) % len(self.npc_walking_frames)

            else:
                if self.npc_walking_frame_index < len(self.npc_walking_frames) - 1:
                    self.npc_walking_frame_index += 1

            self.npc_walking_timer = 0
    def update_npc_hitbox(self):
        pass
    # todo this belongs to NPC class or animated sprite since it will become both

    ### todo get good and add animations, overlays, research draw order
