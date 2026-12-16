import pygame
import random
from helpers import resource_path
from managers.animation_manager import AnimatedSprite
from managers.dice_manager import Die
from managers.button_manager import Button

from managers.character_class import Character


class UIManager:
    def __init__(self, window):
        self.window = window
        self.font = pygame.font.SysFont("arial", 20)
        self.selected_dice = []
        self.dice_rects = []
        self.card_buttons = []
        self.held_card = None
        self.played_cards = []
        self.enemy_played_cards = []

        self.shaking = False
        self.shake_timer = 0
        self.shake_duration = 10
        self.shake_offset = 10
        self.phase_timer = 300
        self.bones_symbol = Button(self.window, "bone_symbol", 1, 5.75, 0)

        self.phase = "bets"
        self.combo_amt = ""
        ##### initialize buttons ####
        self.reroll_button = Button(self.window, "reroll", 5, 0.2, 3.75)
        self.reroll_button.set_scale((2,1),in_tiles=True)
        self.reroll_button.dwell = 6

        self.sort_button = Button(self.window, "sort", 2, 5.2,2.30)
        self.sort_button.dwell = 0

        self.attack_phase_button = Button(self.window,"attack",7, 3, 3.75)
        self.attack_phase_button.set_scale((2, 1), in_tiles=True)
        self.attack_phase_button.dwell = 6

        self.end_turn_button = Button(self.window, "end_turn", 9, 3,3.75)
        self.end_turn_button.set_scale((2, 1), in_tiles=True)
        self.end_turn_button.dwell = 5

        self.numbers = Button(self.window, "numbers", 10, 0, 0)
        self.numbers.set_scale((1.5, 1.5))  # 2 = crisp, 1.5 = smaller but can look a bit uneven

        win_w, win_h = self.window.get_size()
        self.card_table = pygame.image.load(fr"C:\Users\trevo\PycharmProjects\dice_game_proto_v1\img\bg\card_table.png").convert_alpha()
        self.table_scaled = pygame.transform.scale(self.card_table,(win_w, win_h) )
        self.hud_table = pygame.image.load(r"C:\Users\trevo\PycharmProjects\dice_game_proto_v1\img\sprite_sheets\buttons\hud_table.png").convert_alpha()

        self.grid = []
        self.enemy_grid = []
        self.enemy_slots = [None] * 6
        self.slots = [None] * 6
        tile_x = win_w /16
        tile_y = win_h/16
        x = tile_x * 1
        y = tile_y * 6
        en_x = tile_x * 8


        for _ in range(3):
            x +=65
            rect = pygame.Rect(x, y, 50, 85)
            self.grid.append(rect)
        y = tile_y * 9
        x = tile_x * 1
        for _ in range(3):
            x += 65
            rect = pygame.Rect(x, y, 50, 85)
            self.grid.append(rect)

        y = tile_y * 6
        for _ in range(3):
            en_x +=65
            rect = pygame.Rect(en_x, y, 50, 85)
            self.enemy_grid.append(rect)
        y = tile_y * 9
        en_x = tile_x * 8
        for _ in range(3):
            en_x += 65
            rect = pygame.Rect(en_x, y, 50, 85)
            self.enemy_grid.append(rect)


        ######### layout ##########

        self.original_layout = {

            "card_start": (50, 400),
            "dice_start": (50, 120),
        }
        self.x_start = 0
        self.y_start = 1

        ### todo move this into diff class for energy gain
        ###todo move anything that does damage, energy or whatever calc outside of the scope of this class
        ## todo this class is for drawing ui only
        ## todo and possibly only combat ui not overworld


        self.start_button_rect = pygame.Rect(250, 400, 200, 60)

        ######################################## menu  ###########################################################################################
        self.moon_frames = []
        for i in range(1,8):
            frame = pygame.image.load(resource_path(f"animation/crescent proto hd{i}.png")).convert_alpha()
            self.moon_frames.append(frame)
        self.moon_frame_index = 0
        self.moon_anim_timer = 0

        ######################################## game over #############################################################################################

        self.go_frames = []
        for i in range(1,27):
            go_frame = pygame.image.load(resource_path(f"animation/game_over/gameover{i}.png")).convert_alpha()
            self.go_frames.append(go_frame)
        self.go_frame_index = 0
        self.go_anim_timer = 0
    def draw_number(self, value, tile_x, tile_y, right_align=False):
        # tiles -> pixels, same math as AnimatedSprite.draw()
        tile_w = self.window.get_width() / 16
        tile_h = self.window.get_height() / 16
        digits = str(int(max(0, value)))  # int() drops decimals, max() avoids a "-" sign
        digit_w = self.numbers.dimensions[0] - 7  # minus = tighter spacing (eats the empty edges of each cell)

        x = tile_x * tile_w
        y = tile_y * tile_h
        if right_align:
            # tile_x is where the number ENDS, so back up by the whole number's width
            x -= len(digits) * digit_w

        for num in digits:
            self.window.blit(self.numbers.frames[int(num)], (int(x), int(y)))
            x += digit_w

    def draw_numbers(self, character, enemy):
        # player: just right of the bars (bars start at 1.7 and are 4 tiles wide)
        self.draw_number(character.health, 5.8, 0)
        self.draw_number(character.energy, 5.8, 1)

        # enemy: ends just left of the bars (bars start at 10.3)
        self.draw_number(enemy.health, 10.2, 0, right_align=True)
        self.draw_number(enemy.energy, 10.2, 1, right_align=True)

    def draw_menu(self):
        win_w, win_h = self.window.get_size()
        self.window.fill((0, 0, 0))

        # Animate moon sprite
        self.moon_anim_timer += 1
        if self.moon_anim_timer >= 9:
            self.moon_frame_index = (self.moon_frame_index + 1) % len(self.moon_frames)
            self.moon_anim_timer = 0

        moon_sprite = self.moon_frames[self.moon_frame_index]
        moon_scaled = pygame.transform.scale(moon_sprite, (win_w, win_h))
        self.window.blit(moon_scaled, (0, 0))

        # Draw start button dynamically
        button_w, button_h = int(win_w * 0.25), int(win_h * 0.1)
        button_x, button_y = int(win_w * 0.375), int(win_h * 0.75)
        self.start_button_rect = pygame.Rect(button_x, button_y, button_w, button_h)




    def menu_click(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:

            return "start_game"

    def draw_game_over(self):
        win_w, win_h = self.window.get_size()
        self.window.fill((0, 0, 0))

        self.go_anim_timer += 1
        if self.go_anim_timer >= 8:
            self.go_frame_index = (self.go_frame_index + 1) % len(self.go_frames)
            self.go_anim_timer = 0

        go_sprite = self.go_frames[self.go_frame_index]
        go_scaled = pygame.transform.scale(go_sprite, (win_w, win_h))
        self.window.blit(go_scaled, (0, 0))

        # Optional: overlay text
        # font = pygame.font.SysFont("arial", int(win_h * 0.08))
        # label = font.render("Game Over", True, "white")
        # self.window.blit(label, (int(win_w * 0.35), int(win_h * 0.1)))
    def draw_character(self, character):
        character.portrait.advance_image()
        character.portrait.draw()
        pygame.draw.rect(self.window,(36,82,59), character.portrait.get_hitbox(), 2)


    def draw_energy_bar(self, character, anchor_x_ratio, anchor_y_ratio):
        win_w, win_h = self.window.get_size()
        bar_w, bar_h = int(win_w * 0.2), int(win_h * 0.02)
        x = int(win_w * anchor_x_ratio)
        y = int(win_h * anchor_y_ratio)

        energy_ratio = min(character.energy / character.max_energy, 1)
        pygame.draw.rect(self.window, "gray", (x, y, bar_w, bar_h))
        pygame.draw.rect(self.window, "yellow", (x, y, int(bar_w * energy_ratio), bar_h))


    def draw_text(self, text, anchor_x, anchor_y, color="white", size_ratio=0.03, center=False):
        win_w, win_h = self.window.get_size()
        font_size = max(12, int(win_h * size_ratio))  # Prevent font from getting too small
        font = pygame.font.SysFont("arial", font_size)
        label = font.render(text, True, color)

        x = int(win_w * anchor_x)
        y = int(win_h * anchor_y)

        if center:
            x -= label.get_width() // 2
            y -= label.get_height() // 2

        self.window.blit(label, (x, y))


    def draw_card_buttons(self, hand):
        win_w, win_h = self.window.get_size()

        # Fixed card size for consistency across resolutions
        card_w, card_h = int(100), int(170)

        num_cards = len(hand)
        total_card_width = num_cards * card_w
        available_space = win_w - total_card_width

        # Calculate spacing between cards
        spacing = max(20, available_space // (num_cards + 1))

        # Center the row of cards
        start_x = (win_w - (num_cards * card_w + (num_cards - 1) * spacing)) // 2
        start_y = int(win_h * 0.8)

        self.card_buttons = []

        for i, card in enumerate(hand):
            x = start_x + i * (card_w + spacing)
            rect = pygame.Rect(x, start_y, card_w, card_h)
            self.card_buttons.append((card, rect))

            if hasattr(card, "art") and card.art:
                scaled_art = pygame.transform.scale(card.art, (card_w, card_h))
                self.window.blit(scaled_art, rect)
            else:
                pygame.draw.rect(self.window, "blue", rect)
                self.draw_text(card.name, rect.x + 10, rect.y + 10)

    def show_card_hover(self):
        mouse_pos = pygame.mouse.get_pos()

        for card, rect in self.card_buttons:
            if rect.collidepoint(mouse_pos):
                if hasattr(card, "art") and card.art:
                    scaled_art = pygame.transform.scale(card.art, (300, 450))

                    screen_rect = self.window.get_rect()  # 1. the fence
                    big_rect = pygame.Rect(rect.x, rect.y - 360, 300, 450)  # 2. the big card's box
                    big_rect = big_rect.clamp(screen_rect)  # 3. slide it inside the fence
                    self.window.blit(scaled_art, big_rect)  # 4. draw it there
                break  # Only show one hover at a time
        for i, rect in enumerate(self.grid):

            if rect.collidepoint(mouse_pos):
                card = self.slots[i]
                if card is not None:
                    scaled_art = pygame.transform.scale(card.art, (300, 450))

                    screen_rect = self.window.get_rect()  # 1. the fence
                    big_rect = pygame.Rect(rect.x, rect.y - 360, 300, 450)  # 2. the big card's box
                    big_rect = big_rect.clamp(screen_rect)  # 3. slide it inside the fence
                    self.window.blit(scaled_art, big_rect)  # 4. draw it there
                break  # Only show one hover at a time
        for i, rect in enumerate(self.enemy_grid):

            if rect.collidepoint(mouse_pos):
                card = self.enemy_slots[i]
                if card is not None:
                    scaled_art = pygame.transform.scale(card.art, (300, 450))

                    screen_rect = self.window.get_rect()  # 1. the fence
                    big_rect = pygame.Rect(rect.x, rect.y - 360, 300, 450)  # 2. the big card's box
                    big_rect = big_rect.clamp(screen_rect)  # 3. slide it inside the fence
                    self.window.blit(scaled_art, big_rect)  # 4. draw it there
                break  # Only show one hover at a time

    def sort_rolls(self, character):
        return sorted(character.dice_pouch, key = lambda die: die.value)


    def click(self, event, character, enemy):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos

            # Dice selection
            for i, rect in enumerate(self.dice_rects):
                if rect.collidepoint(mouse_pos):
                    if i in self.selected_dice:
                        self.selected_dice.remove(i)
                    else:
                        self.selected_dice.append(i)
            ## sort button
            if hasattr(self, 'sort_button') and self.sort_button.get_hitbox().collidepoint(mouse_pos):
                character.dice_pouch = self.sort_rolls(character)
                character.rolls = [die.value for die in character.dice_pouch]
                return "sorted"

            # Reroll button
            if hasattr(self, 'reroll_rect') and self.reroll_rect.collidepoint(mouse_pos) and self.phase == "reroll":
                self.reroll_dice(character)
                return "reroll"

            # ✅ NEXT button logic
            if self.phase == "bets" and self.attack_phase_button.get_hitbox().collidepoint(mouse_pos):
                # combo_score, combo_synergy = character.check_combo(character.rolls)
                # character.calc_energy(character.rolls, combo_score)
                # self.combo_amt = f"{combo_synergy} (+{combo_score} energy)"

                self.phase = "reroll"
                return None

            # ✅ END TURN button logic
            if self.phase == "reroll" and self.end_turn_button.get_hitbox().collidepoint(mouse_pos):
                self.phase = "showdown"

                return "end_turn"

            # ✅ Card logic (only if in "bets" phase)
            if self.phase == "bets":
                if self.held_card is not None:
                    # SECOND click: put the held card down
                    card = self.held_card

                    card_x, card_y = pygame.mouse.get_pos()
                    for i, rect in enumerate(self.grid):
                        if rect.collidepoint((card_x, card_y)):
                            if self.slots[i] is None:
                                self.held_card.played_pos = rect.topleft

                                if character.place_card(card):
                                    self.card_buttons = [(c, r) for c, r in self.card_buttons if c is not card]
                                    self.played_cards.append(card)
                                    self.slots[i] = card
                                    print(f"Played {card.name}, cost {card.cost}")
                                else:
                                    print("Not enough energy")

                                self.held_card = None
                                return None

                        print(f"Played {card.name}, cost {card.cost}")
                    else:
                        print("Not enough energy")
                    self.held_card = None
                    return None

                else:
                    # FIRST click: pick up a card if one was clicked
                    for card, rect in self.card_buttons:
                        if rect.collidepoint(mouse_pos):
                            self.held_card = card
                            return None

    def draw_dice(self, character):
        tile_w = self.window.get_width() / 16

        # only the player's dice are clickable, so only they fill dice_rects
        if not character.mirrored:
            self.dice_rects = []

        for i, die in enumerate(character.dice_pouch):
            if die.timer > 0:
                die.timer -= 1
                if die.timer % 6 == 0:
                    die.index = random.choice(die.faces) - 1

            if die.timer <= 0:
                die.index = die.value - 1
                # selected highlight is for the player's dice only
                if not character.mirrored and i in self.selected_dice:
                    die.index += 6

            x = i + .2
            if character.mirrored:
                die_w = die.dimensions[0] / tile_w  # die width in tiles
                x = 16 - x - die_w  # mirror across the screen
            die.tile_x = x

            if not character.mirrored:
                self.dice_rects.append(die.get_hitbox())

            die.draw()

    def draw_hud(self, character):
        hp_ratio = max(0,character.health / character.max_hp)
        energy_ratio = min(1, character.energy / character.max_energy)
        if hp_ratio < .5 and hp_ratio >= .25:
            character.heart_sprite.state = "unhealthy"
        elif hp_ratio < .25:
            character.heart_sprite.state = "critical"
        else:
            character.heart_sprite.state = "idle"
        hud_rect = character.portrait.get_hitbox().unionall([character.will_bar.get_hitbox(),
                                                            character.energy_bar.get_hitbox(),
                                                            character.heart_sprite.get_hitbox(),
                                                            character.energy_star.get_hitbox(),
                                                             self.bones_symbol.get_hitbox()],

                                                            )
        padded_hud_rect = hud_rect.inflate(10,10)
        panel = pygame.transform.scale(self.hud_table, padded_hud_rect.size)
        self.window.blit(panel, padded_hud_rect.topleft)

        # self.window.blit(self.hud_table, padded_hud_rect.topleft, padded_hud_rect)
        character.will_bar.index = round(hp_ratio * (character.will_bar.num_frames - 1))
        character.energy_bar.index = round(energy_ratio * (character.energy_bar.num_frames - 1))
        character.heart_sprite.advance_image()
        character.heart_sprite.draw()

        character.will_bar.draw()

        character.energy_bar.draw()
        character.energy_star.advance_image()
        character.energy_star.draw()


        self.draw_character(character)


    def draw_combat_buttons(self, character, enemy):

        self.reroll_rect = self.reroll_button.get_hitbox()
        self.reroll_button.hover(any(d.timer > 0 for d in character.dice_pouch))
        if self.phase == "bets":
            self.attack_phase_button.hover()
            self.attack_phase_button.draw()
        else:
            self.end_turn_button.hover()
            self.end_turn_button.draw()


        self.reroll_button.draw()
        self.sort_button.hover()
        self.sort_button.draw()

        self.draw_hud(character)
        self.draw_hud(enemy)
        self.draw_numbers(character, enemy)

        self.window.blit(self.table_scaled,(0,0))
        for rect in self.grid:
            pygame.draw.rect( self.window,"red", rect, 2)
        for rect in self.enemy_grid:

            pygame.draw.rect(self.window, "red", rect, 2)

    def reroll_dice(self, character):
        if character.rerolls > 0 and self.selected_dice:

            for i in self.selected_dice:
                character.rolls[i] = character.dice_pouch[i].roll()
            self.selected_dice.clear()
            character.rerolls -= 1
        #todo move this function into character and pass in to ui.draw dice



    def start_shake(self):
        self.shaking = True
        self.shake_timer = 0

    def update_shake(self, sprite, x, y):
        if self.shaking:
            offset = self.shake_offset if self.shake_timer % 2 == 0 else -self.shake_offset
            self.window.blit(sprite, (x+offset, y))
            self.shake_timer += 1
            if self.shake_timer >= self.shake_duration:
                self.shaking = False
        else:
            self.window.blit(sprite, (x, y))

    def hold_card(self):
        if self.held_card is not None and self.held_card.art:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            art = pygame.transform.scale(self.held_card.art, (100, 170))
            self.window.blit(art, (mouse_x - 50, mouse_y - 85))
    def draw_played_cards(self):
        if self.played_cards is not None:
            for card in self.played_cards:
                card_x, card_y = card.played_pos[0], card.played_pos[1]
                art = pygame.transform.scale(card.art, (50, 85))
                self.window.blit(art, (card_x, card_y))
        if self.enemy_played_cards is not None:
            for card in self.enemy_played_cards:
                card_x, card_y = card.played_pos[0], card.played_pos[1]
                art = pygame.transform.scale(card.art, (50, 85))
                self.window.blit(art, (card_x, card_y))