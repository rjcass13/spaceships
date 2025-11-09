import pygame
import math as m
import os
from classes import Ship
from classes import Laser

# Set directory to base file location
abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)

# pygame setup
pygame.init()
screen_x = 1280
screen_y = 720
screen = pygame.display.set_mode((screen_x, screen_y))
background_surf = pygame.Surface((screen_x, screen_y))
draw_surf = pygame.Surface((screen_x, screen_y), pygame.SRCALPHA)
draw_surf.fill(pygame.Color('#000000'))

clock = pygame.time.Clock()
running = True
dt = 0
player1 = Ship(pos = pygame.Vector2(screen.get_width() / 4, screen.get_height() / 2), player = 1)
player2 = Ship(pos = pygame.Vector2(screen.get_width() * 3/4, screen.get_height() / 2), player = 2)
framerate = 30
laser_list = []

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    dark_grey = (28, 28, 28)
    screen.fill(dark_grey)
    background_surf.fill(dark_grey)
    draw_surf.fill(dark_grey)
    player1.image = player1.image_standard
    player2.image = player2.image_standard

    keys = pygame.key.get_pressed()
    # Player 1
    if keys[pygame.K_w]:
        player1.accel('forward', dt)
        player1.image = player1.image_forward
    if keys[pygame.K_s]:
        player1.accel('backward', dt)
        player1.image = player1.image_back
    if keys[pygame.K_a]:
        player1.angular_velocity += .1
        player1.image = player1.image_left
    if keys[pygame.K_d]:
        player1.angular_velocity -= .1
        player1.image = player1.image_right
    if keys[pygame.K_SPACE]:
        if (player1.laser_current_charge > player1.laser_cost) & (player1.laser_cooldown_value == 0):
            x, y = player1.image.get_rect(topleft = player1.pos).center
            laser_list.append(Laser(pos = [x,y], orientation = player1.orientation))
            player1.laser_current_charge -= player1.laser_cost 
            player1.laser_cooldown_value = player1.laser_cooldown_time

    # Player 2
    if keys[pygame.K_UP]:
        player2.accel('forward', dt)
        player2.image = player2.image_forward
    if keys[pygame.K_DOWN]:
        player2.accel('backward', dt)
        player2.image = player2.image_back
    if keys[pygame.K_LEFT]:
        player2.angular_velocity += .1
        player2.image = player2.image_left
    if keys[pygame.K_RIGHT]:
        player2.angular_velocity -= .1
        player2.image = player2.image_right
    if keys[pygame.K_RETURN]:
        if (player2.laser_current_charge > player2.laser_cost) & (player2.laser_cooldown_value == 0):
            x, y = player2.image.get_rect(topleft = player2.pos).center
            laser_list.append(Laser(pos = [x,y], orientation = player2.orientation))
            player2.laser_current_charge -= player2.laser_cost 
            player2.laser_cooldown_value = player2.laser_cooldown_time

    for beam in laser_list:
        if beam.age >= beam.range:
            laser_list.remove(beam)
        beam.tick(draw_surf)

    player1.tick(draw_surf, dt)
    player2.tick(draw_surf, dt)
    screen.blit(draw_surf, (0,0))

    if player1.out_of_bounds_time >= player1.out_of_bounds_limit:
        screen.fill(dark_grey)
        background_surf.fill(dark_grey)
        draw_surf.fill(dark_grey)
        running = False

    if player2.out_of_bounds_time >= player1.out_of_bounds_limit:
        screen.fill(dark_grey)
        background_surf.fill(dark_grey)
        draw_surf.fill(dark_grey)
        running = False

    # flip() the display to put your work on screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since last frame, used for framerate-
    # independent physics.
    dt = clock.tick(framerate) / 1000

end_screen = True

while end_screen:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            end_screen = False
    
    my_font = pygame.freetype.SysFont('Comic Sans MS', 30)
    my_font.render_to(draw_surf, (100, 300), 'You were out of bounds too long!', (0, 0, 0))

    screen.blit(draw_surf, (0,0))

    # flip() the display to put your work on screen
    pygame.display.flip()

pygame.quit()