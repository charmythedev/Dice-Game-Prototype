def play(interaction, player):
    obj = interaction.obj
    if obj.state == "idle":
        obj.prep_counter = 10
        obj.state = "prep"
        obj.next_state = "play"
    elif obj.state == "prep" or obj.state == "play":
        obj.state = "change"
        obj.index = obj.change[0]
    elif obj.state == "change":
        obj.state = "idle"
        obj.index = obj.idle[0]
def sit(interaction, player):
    direction = interaction.direction
    player.state = "sit"
    player.index = player.sit[direction]
