
def whack(user, enemy, combo_dice):
    dam = sum(combo_dice)

    dam_block = max(0, dam - enemy.defense)
    enemy.health -= dam_block
    print(f"dam dealt:{dam_block}")
def punkin_bomb(user, enemy, combo_dice):
    dam = sum(combo_dice) + 3
    dam_block = max(0, dam - enemy.defense)
    enemy.health -= dam_block
    print(f"dam dealt:{dam_block}")

def fireball(user,enemy, combo_dice):
    dam = sum(combo_dice) * 2
    dam_block = max(0, dam - enemy.defense)
    enemy.health -= dam_block
    print(f"dam dealt:{dam_block}")

def guard(user,enemy, combo_dice):
    user.defense += sum(combo_dice)
    print(f"{user} increased defense +{sum(combo_dice)} to user.defense")
def focus(user,enemy, combo_dice):
    pass
def heal(user,enemy, combo_dice):
    user.health = min(user.health + sum(combo_dice), user.max_hp)
def meditate(user,enemy, combo_dice):
    user.energy += sum(combo_dice)

