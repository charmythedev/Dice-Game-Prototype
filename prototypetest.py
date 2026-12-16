import pygame
from managers.ui_manager import UIManager
from managers.game_manager import  GameManager
import sys, os
from helpers import resource_path
import moderngl
from array import array



#------------------------------------------- UI ---------------------------------------------------------------#

pygame.init()

fullscreen = False

window = pygame.display.set_mode((768, 768), pygame.OPENGL | pygame.DOUBLEBUF)
display = pygame.Surface((800, 600))
ctx = moderngl.create_context()

clock = pygame.time.Clock()
pygame.display.set_caption('Dice Game Prototype')
icon = pygame.image.load(resource_path("img/icon.ico"))
pygame.display.set_icon(icon)


quad_buffer = ctx.buffer(data=array('f', [
    # position (x,y), uv coords (x,y)
    -1.0,1.0,0.0,0.0,    # top left
    1.0, 1.0, 1.0, 0.0,  #top right
    -1.0, -1.0, 0.0, 1.0,# bottom left
    1.0, -1.0, 1.0, 1.0, # bottom right
]))

vert_shader = '''
#version 330 core

in vec2 vert;
in vec2 texcoord;
out vec2 uvs;

void main() {
    uvs = texcoord;
    gl_Position = vec4(vert, 0.0, 1.0);
}
'''
frag_shader = '''
#version 330 core

uniform sampler2D tex;
uniform float time;
uniform float darkness;

in vec2 uvs;
out vec4 f_color;

void main() {
    vec3 color = texture(tex, uvs).rgb;
    f_color = vec4(color, 1.0);
}
'''
program = ctx.program(vertex_shader=vert_shader, fragment_shader=frag_shader)
render_object= ctx.vertex_array(program, [(quad_buffer, '2f 2f', 'vert', 'texcoord')])

def surf_to_texture(surf):
    tex = ctx.texture(surf.get_size(), 4)
    tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
    tex.swizzle = 'BGRA'
    tex.write(surf.get_view('1'))
    return tex

running = True

gm = GameManager(display)
ui = UIManager(display)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        gm.handle_click(event)
        gm.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            print(event.pos)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            pygame.display.toggle_fullscreen()

    gm.update()
    frame_tex = surf_to_texture(display)
    frame_tex.use(0)
    program['tex'] = 0
    ctx.clear(0, 0, 0)
    render_object.render(mode=moderngl.TRIANGLE_STRIP)


    pygame.display.flip()


    frame_tex.release()
    clock.tick(60)
#todo this should just run the game, noit run any checks, all the managers exist here and work together
pygame.quit()