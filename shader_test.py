import pygame
import moderngl
import sys
from array import array
from managers.card_functions import *

pygame.init()
window = pygame.display.set_mode((800, 600), pygame.OPENGL | pygame.DOUBLEBUF)
display = pygame.Surface((800, 600))
ctx = moderngl.create_context()

clock = pygame.time.Clock()

running = True
img = pygame.image.load(r'C:\Users\trevo\PycharmProjects\dice_game_proto_v1\img\maps\punkin room 1.png')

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
    vec2 sample_pos = vec2(uvs.x + sin(uvs.y * 10 + time * 0.01) * 0.1, uvs.y);
    vec3 color = texture(tex, sample_pos).rgb;
    vec3 night_tint = vec3(0.4, 0.5, 0.9);
    f_color = vec4(color * (1.0 - darkness), 1.0);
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

t = 0
darkness = 0.0

while running:
    display.fill((0, 0, 0))
    display.blit(img, pygame.mouse.get_pos())
    t+=1
    darkness += 0.001
    if darkness >= 1.0:
        darkness -= 1.0


    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
            sys.exit()
    frame_tex = surf_to_texture(display)
    frame_tex.use(0)
    program['tex'] = 0
    program['time'] = t
    program['darkness'] = darkness
    render_object.render(mode=moderngl.TRIANGLE_STRIP)


    pygame.display.flip()

    frame_tex.release()

    clock.tick(60)