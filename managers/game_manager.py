from managers.animation_manager import AnimatedSprite
from managers.character_class import Character
from managers.deck import *
from managers.scene_manager import SceneManager
import pygame

from managers.ui_manager import UIManager
import random
from managers.overworld_manager import OverworldManager
from helpers import resource_path
from managers.dialogue_box import DialogueBox


class GameManager:

    def __init__(self, window):


        #### timers ####
        self.win_timer = 0
        self.dialogue_box = DialogueBox(window)

        ## state and ui ##
        self.state = "menu"
        self.window = window
        self.win_h = window.get_height()
        self.win_w = window.get_width()
        self.last_phase = None
        self.card_start_y = 0
        self.enemy_played = None

        self.combat_backgrounds = {
            "punkin": "img/bg/punkin_bg.png",
        }
        self.flags = {"punkin_defeated": False, "punkin_declined": False, "punkin_friendship": 0,"risk": 0}
        ### KEYS ####

        self.keys = pygame.key.get_pressed()

        self.bet_card = AnimatedSprite(self.window, "place_yr_bets", 29, "buttons", 6.25,0)
        self.bet_card.idle = [0, 28]
        self.bet_card.set_scale((2,2))
        self.reroll_card = AnimatedSprite(self.window, "reroll_phase", 29, "buttons", 6.25,0)
        self.reroll_card.idle = [0, 28]
        self.reroll_card.set_scale((2,2))
        self.showdown_card = AnimatedSprite(self.window, "showdown", 29, "buttons", 6.25,0)
        self.showdown_card.idle = [0, 28]
        self.showdown_card.set_scale((2,2))
        self.card_timer = 200
        self.phase_dict = {
            "bets": self.bet_card,
            "reroll": self.reroll_card,
            "showdown": self.showdown_card,
            "enemy": self.showdown_card
        }


        #sprites and drawing#
        self.player = Character(self.window,"Player", "warrior", 100, 100,0, ProtoDeck)
        ####### portrait #####
        self.player.portrait = AnimatedSprite(self.window,"ren_4x", 1,"characters",.2,0 )
        self.player.portrait.set_scale((1.5,2), in_tiles = True)
        ##### Enemy ####

        self.enemy = Character(self.window,"lesser punkin", "trickster", 50, 50,0, EnemyDeck, mirrored=True)
        self.enemy.awards["bones"] = 20
        self.enemy.awards["xp"] = 20
        self.enemy.portrait = AnimatedSprite(self.window, "punkin_portrait", 6, "portraits", 14.3, 0)
        self.enemy.portrait.idle = [0, 2]
        self.enemy.portrait.dwell = 10
        self.enemy.portrait.set_scale((1.5, 2), in_tiles=True)

        self.player.sprite_path = "img/character png.png"
        self.background_sprite = pygame.image.load(resource_path("img/maps/shifty town 1.png")).convert()
        # self.combat_background = pygame.image.load(resource_path(resource_path(self.combat_backgrounds["punkin"])).convert()

        ##music##
        pygame.mixer.init()
        self.select_sound = pygame.mixer.Sound(resource_path("music/select.mp3"))
        self.current_music = None

        #### enemy tokens ####
        self.punkin_token = "1"
        self.player_tokens = []



        ## managers ##
        self.ui = UIManager(window)
        self.overworld = OverworldManager(self.window, self.player, self.background_sprite)
        self.sm = SceneManager(self.window)

        self.player_current_health = self.player.health

        # Initial setup for combat
        self.enemy_turn_pending = False
        self.enemy_action_text = ""
        self.enemy_text_timer = 0

        self.turn_phase = self.first_turn()
        self.game_over = False
        self.first_turn_flag = True
        self.enemy_first_turn = True
        if self.turn_phase == "player":
            self.prepare_player_turn()
        else:
            self.enemy_turn_pending = True  # queue enemy turn if enemy starts

    #### debug ###

    def music(self):
        state_to_music = {
             "menu": r"C:\Users\trevo\PycharmProjects\dice_game_proto_v1\music\sad theme.mp3",
             "game over": "music/tranquil.mp3",
             "playing": "music/fight combat v1.mp3",
             "overworld": "music/tranquil.mp3",
             "credits": "music/credits.mp3",
             "room": "music/room.wav",

         }

        desired_music = state_to_music.get(self.state)

        if desired_music and self.current_music != desired_music:
             pygame.mixer.music.load(resource_path(desired_music))
             pygame.mixer.music.play(-1)
             self.current_music = desired_music

        #todo change init to allow different "player" or "enemy" to be passed in
        #todo fix enemy ai to play more than one card if available
        #todo fix gameplay flow to allow for big hits and more fun less time in combat


    def first_turn(self):
        player_dice_roll = random.randint(1, 6)
        enemy_dice_roll = random.randint(1, 6)
        return "player" if player_dice_roll > enemy_dice_roll else "enemy"

    def prepare_player_turn(self):

        print("Preparing player turn")
        self.player.roll_dice()
        draw_amount = 5 if self.first_turn_flag else 2 + self.player.draw_bonus
        self.player.draw_cards(draw_amount)
        self.player.draw_bonus = 0
        self.player.defense = 0
        self.first_turn_flag = False
        combo_score, combo_synergy = self.player.check_combo(self.player.rolls)
        self.player.calc_energy(self.player.rolls, combo_score)
        self.player.rerolls = self.player.base_rerolls + self.player.bonus_rerolls
        self.ui.combo_amt = f"{combo_synergy} (+{combo_score} energy)"

        self.ui.phase = "bets"

        print("set button to NEXT")

        self.ui.selected_dice.clear()
        # self.ui.combo_amt = ""




    def enemy_turn(self):
        self.enemy_played = None
        print("Enemy turn begins")
        self.enemy.roll_dice()
        self.enemy.defense =0
        draw_amount = 5 if self.enemy_first_turn else 1 + self.enemy.draw_bonus
        self.enemy.draw_cards(draw_amount)
        self.enemy.draw_bonus = 0
        self.enemy_first_turn = False
        self.win_timer = 0

        combo_score, _ = self.enemy.check_combo(self.enemy.rolls)
        self.enemy.calc_energy(self.enemy.rolls, combo_score)


        for card in self.enemy.hand[:]:
            if card.synergy in self.enemy.combo_dict[self.enemy.combo_synergy] and self.enemy.place_card(card):
                if None in self.ui.enemy_slots:
                    i = self.ui.enemy_slots.index(None)  # first empty slot
                    card.played_pos = self.ui.enemy_grid[i].topleft  # snap to it
                    self.ui.enemy_slots[i] = card  # take the slot
                    self.ui.enemy_played_cards.append(card)  # put it on the table
                self.enemy.activate_card(card,self.player)


                self.enemy_action_text = f"{self.enemy.name} played {card.name}"

                # self.ui.dam_shake(self.player,self.player_x,self.player_y)
                print(f"{self.enemy.name} played {card.name}")
                self.enemy_played = card
                self.enemy_text_timer = 120  # ~2 seconds at 60 FPS

                break

        # self.turn_phase = "player"
        # self.prepare_player_turn()
        self.ui.phase = "enemy"
    def choose(self, option):
        for key, value in option.get("set", {}).items():
            self.flags[key] = value

        for key, amount in option.get("add", {}).items():
            self.flags[key] = self.flags.get(key, 0) + amount
        if option.get("action") == "fight":
            self.dialogue_box.close()
            self.start_combat()
        elif option.get("reply"):
            self.dialogue_box.open({"lines": option["reply"], "options": option.get("options")},
                                   self.dialogue_box.portrait)
        else:
            self.dialogue_box.close()

    def handle_event(self, event):
        if self.state != "overworld":
            return
        space_pressed = event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
        if self.dialogue_box.active:
            if space_pressed or event.type == pygame.MOUSEBUTTONDOWN:
                self.dialogue_box.next_page()
            if event.type == pygame.MOUSEBUTTONDOWN:
                option = self.dialogue_box.click(event.pos)
                if option is not None:
                    self.choose(option)
        else:
            if space_pressed:
                npc = self.overworld.check_collision()
                if npc is not None:
                    entry = npc.get_dialogue(self.flags)
                    if entry is not None:
                        self.dialogue_box.open(entry, npc.portrait)
                elif (x := self.overworld.check_collide_obj(self.overworld.current_map)) is not None:
                    if x.action is not None:
                        x.action(x, self.overworld.player)
                    if x.description is not None:
                        entry = {"lines": [x.description]}
                        self.dialogue_box.open(entry)


        if event.type == pygame.MOUSEBUTTONDOWN:
            button = self.overworld.hud_button
            if button.get_hitbox().collidepoint(event.pos):
                button.on = not button.on
                if button.on:
                    button.index = 1
                    button.tile_y = 2.25
                else:
                    button.index = 0
                    button.tile_y=0

    def handle_click(self, event):
        if self.state == "menu":

            if event.type == pygame.KEYDOWN:
                self.select_sound.play()
                # self.start_combat()
                self.state = "overworld"


            elif event.type == pygame.MOUSEBUTTONDOWN:
                result = self.ui.menu_click(event)
                if result == "start_game":
                    # self.start_combat()
                    self.state = "overworld"

        if self.turn_phase == "player":
            result = self.ui.click(event, self.player, self.enemy)

    def draw_game_over(self, message):
        font = pygame.font.SysFont("arial", 40)
        label = font.render(message, True, "white")
        self.window.blit(label, (200, 250))

    def start_combat(self):
        pygame.mixer.music.load(resource_path("music/fight combat v1.mp3"))
        pygame.mixer.music.play(-1)
        self.state = "playing"
        self.turn_phase = self.first_turn()
        self.first_turn_flag = True
        self.enemy_first_turn = True

        if self.turn_phase == "player":
            self.prepare_player_turn()
        else:
            self.enemy_turn_pending = True

    def check_damage(self):

        if self.player.health < self.player_current_health or self.enemy.health:
            return True
        else:
            return False



    def reset(self):
        self.state = "menu"
        self.player = Character(self.window,"Player", "warrior", 100, 100, 0, ProtoDeck)
        self.enemy = Character(self.window,"lesser punkin", "trickster", 50, 50, 0, EnemyDeck)
        self.enemy.sprite_path = "img/characters/punkin 1.png"
        self.player.sprite_path = "img/character png.png"

        self.ui = UIManager(self.window)
        self.enemy_turn_pending = False
        self.enemy_action_text = ""
        self.enemy_text_timer = 0

        self.turn_phase = self.first_turn()
        self.game_over = False
        self.first_turn_flag = True
        self.enemy_first_turn = True
        self.win_timer = 0
        self.music()  # Ensure music resets too

    def phase_card(self):
        phase = self.ui.phase
        card = self.phase_dict[phase]
        if phase != self.last_phase:
            self.last_phase = phase
            self.card_timer = 200
            card.index = 0
            card.tile_y = self.card_start_y
        if self.card_timer > 0:
            if self.card_timer > 165:
                card.direction = "s"
                card.move()
            self.card_timer -= 1
            card.advance_image()
            card.draw()

    def update(self):


        if self.state == "menu":
            self.music()

            self.ui.draw_menu()
            
            return
        if self.state == "game over":
            self.music()


            self.ui.draw_game_over()

            
            return

        if self.state == "playing":
            self.music()
            self.window.fill((0, 0, 0))
            # Clear screen

            # make sure enemy text displays on top

            if self.enemy_text_timer > 0:
                self.ui.draw_text(self.enemy_action_text, 0.7, 0.20, "red")
                self.enemy_text_timer -= 1

            #### BACKGROUND ###
            # win_w, win_h = self.window.get_size()
            # self.combat_background_scaled = pygame.transform.scale(self.combat_background, (win_w, win_h))
            # self.window.blit(self.combat_background_scaled, (0, 0))

            # Draw player UI
            self.ui.draw_character(self.player)
            self.ui.draw_character(self.enemy)

            # self.ui.draw_health_bar(self.player, 0.05, 0.05)
            # self.ui.draw_health_bar(self.enemy, 0.7, 0.05)


            self.ui.draw_dice(self.player)
            self.ui.draw_card_buttons(self.player.hand)
            self.ui.draw_combat_buttons(self.player, self.enemy)
            # todo: custom counters for will, energy and rerolls (pixel art numbers instead of draw_text)
            # todo: reroll counter as a die face showing rerolls left (3, 2, 1, blank; more faces if builds give more rerolls)
            # todo: move the will/energy numbers into ui.draw_hud so they follow each side (right-align for the enemy)
            self.ui.draw_text(f"{self.player.energy}", 0.28, 0.09, "yellow", size_ratio=0.025)
            self.ui.draw_text(f"{self.enemy.energy}", 0.79, 0.09, "yellow", size_ratio=0.025)
            self.ui.draw_text(f"{self.player.health} / {self.player.max_hp}", 0.23, 0.03, "green", size_ratio=0.025)
            self.ui.draw_text(f"{self.enemy.health} / {self.enemy.max_hp}", 0.75, 0.03, "green", size_ratio=0.025)



            self.ui.hold_card()
            self.ui.draw_played_cards()
            self.phase_card()
            if self.ui.phase == "showdown" and self.card_timer <= 0:
                self.player.check_combo(self.player.rolls)
                for card in self.ui.played_cards:
                    self.player.activate_card(card, self.enemy)
                print("Player ended turn")
                self.ui.played_cards = []
                self.ui.slots = [None] * 6
                self.turn_phase = "enemy"
                self.enemy_turn_pending = True
            if self.ui.phase == "enemy" and self.card_timer <= 0:
                self.turn_phase = "player"
                self.prepare_player_turn()

            # self.ui.draw_next_phase()

            # Draw enemy UI
            self.ui.draw_dice(self.enemy)



            # Player phase buttons
            if self.turn_phase == "player":
                self.ui.draw_text(f"{self.player.rerolls}", 0.15, 0.23, "red", size_ratio=0.05)
                #### todo update reroll count here somehow: i think its good

                # 
                if self.ui.combo_amt:

                    self.ui.draw_text(self.ui.combo_amt, 0.4, 0.15, "green", size_ratio=0.04)

                self.ui.show_card_hover()

            # Run enemy turn once
            if self.enemy_turn_pending:
                self.enemy_turn()
                self.enemy_turn_pending = False


            if self.player.health <= 0:
                self.player.health = 0
                self.game_over = True
                self.draw_game_over("You lost!")
                self.win_timer += 1
                if self.win_timer >= 80:
                    self.state = "game over"
                    self.win_timer = 0

                    return

            elif self.enemy.health <= 0:
                self.enemy.health = 0
                self.game_over = True
                self.draw_game_over("You won!")
                self.player_tokens.append(self.punkin_token)
                inv = self.player.inventory
                if self.enemy.defeated == False:
                    rewards = self.enemy.awards
                    if rewards["items"]:
                        # add rng/chance here to what items you can get
                        choice = random.choice(rewards["items"])
                        inv['items'].append(choice)
                    if rewards["bones"] > 0:
                        inv["bones"] += rewards["bones"]
                    if rewards["xp"] > 0:
                        inv["xp"] += rewards["xp"]
                    self.enemy.defeated = True



                self.flags["punkin_defeated"] = True
                self.win_timer += 1
                if self.win_timer >= 20:

                    self.win_timer = 0
                    self.state = "overworld"

                    # reset for next time
                
                return

 #################### OVERWORLD DIALOGUE and other stuff ######################
        if self.state in ("overworld", "room", "w_patch"):

            self.music()
            self.keys = pygame.key.get_pressed()
            print(f"player_x: {self.overworld.player.tile_x}, player_y: {self.overworld.player.tile_y}")

            for direction, coord in self.overworld.current_map.exits.items():
                if direction == "w" and self.overworld.player.tile_x < coord:
                    if self.overworld.current_map.connections.get(direction) is not None:
                        self.overworld.current_map = self.overworld.current_map.connections.get(direction)
                        self.overworld.player.tile_x = 14
                        return
                if direction == "n" and self.overworld.player.tile_y < coord:
                    if self.overworld.current_map.connections.get(direction) is not None:
                        self.overworld.current_map = self.overworld.current_map.connections.get(direction)
                        self.overworld.player.tile_y = 13
                        return
                if direction == "e" and self.overworld.player.tile_x > coord:
                    if self.overworld.current_map.connections.get(direction) is not None:
                        self.overworld.current_map = self.overworld.current_map.connections.get(direction)
                        self.overworld.player.tile_x = 2
                        return
                if direction == "s" and self.overworld.player.tile_y > coord:
                    if self.overworld.current_map.connections.get(direction) is not None:
                        self.overworld.current_map = self.overworld.current_map.connections.get(direction)
                        self.overworld.player.tile_y = 1
                        return



            #
            # # PATCH → ROOM
            if self.overworld.current_map == self.overworld.patch and self.overworld.check_exit() and self.overworld.player.tile_y < 12 :
                print("loading room")
                self.overworld.current_map = self.overworld.room

                self.overworld.player.overworld_state = "inside"

                self.overworld.player.tile_x = self.overworld.room_spawn_x
                self.overworld.player.tile_y = self.overworld.room_spawn_y


            # if self.overworld.check_collide_obj(self.overworld.current_map) and self.keys[pygame.K_SPACE]:
            #     self.overworld.msg_timer = 45  # show for 60 frames


            # if self.overworld.msg_timer > 0:
            #     self.overworld.draw_info(self.overworld.check_collide_obj(self.overworld.current_map).description)
            #     print(self.overworld.check_collide_obj(self.overworld.current_map))
            #
            #     self.overworld.msg_timer -= 1
                return

            ### statue info ##
            if self.overworld.sign_timer > 0:
                self.overworld.draw()
                self.overworld.signs()
                
                self.overworld.sign_timer -= 1
                return  # Prevent movement while sign is showing
            if self.dialogue_box.active:
                self.overworld.current_map.draw_all(self.overworld.player)
                self.dialogue_box.draw()
                return

            # Normal overworld flow
            self.overworld.player.process_input(self.keys, self.overworld.is_blocked)
            self.overworld.draw()
            if self.overworld.hud_button.on:
                self.ui.draw_hud(self.player)
                self.ui.bones_symbol.draw()
                self.ui.draw_text(f"{self.player.inventory['bones']}", 0.37, 0.048, "green", size_ratio=0.025)
            self.overworld.hud_button.draw()

            


        if self.state == "credits":
            print("rolling credits")
            self.music()
            self.sm.play_credits(self.window)
            


#todo split out the combat portion of this into a combat_manager, and the rest should handle loading animations, maps, objects, enemies, characters etc. this is the gameRunner



