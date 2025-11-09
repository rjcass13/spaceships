import pygame
import math as m
import os

class Ship:
    def __init__(self, pos = None, size = None, velocity = None, angular_velocity = None, orientation = None, player = None):
        if pos == None: self.pos = [0,0] 
        else: self.pos = pos
        if size == None: self.size = 25
        else: self.size = size
        if velocity == None: self.velocity = [0,m.pi/2]
        else: self.velocity = velocity
        if angular_velocity == None: self.angular_velocity = 0
        else: self.angular_velocity = angular_velocity
        if orientation == None: self.orientation = m.pi/2
        else: self.orientation = orientation
        if player == None: self.player = 1
        else: self.player = player
        self.image_standard = pygame.image.load("models/spaceship.png")
        self.image_forward = pygame.image.load("models/spaceship - forward.png")
        self.image_back = pygame.image.load("models/spaceship - back.png")
        self.image_left = pygame.image.load("models/spaceship - left.png")
        self.image_right = pygame.image.load("models/spaceship - right.png")
        self.image = self.image_standard
        self.laser_battery = 30
        self.laser_cost = 10
        self.laser_current_charge = 10
        self.laser_recharge_rate = .1
        self.laser_cooldown_value = 0
        self.laser_cooldown_rate = 1
        self.laser_cooldown_time = 2
        self.laser_range = 1
        self.out_of_bounds_time = 0
        self.out_of_bounds_limit = 10

    # Update the location based on current velocity/acceleration
    def move(self, dt):
        self.pos[0] += self.velocity[0] * dt * m.cos(self.velocity[1])
        self.pos[1] -= self.velocity[0] * dt * m.sin(self.velocity[1])
        self.orientation += self.angular_velocity * dt
    
    # Calculate new motion vector
    def accel(self, direction = 'forward', dt = 0):
        # Math determined via this thread: https://math.stackexchange.com/questions/1365622/adding-two-polar-vectors
        if direction == 'forward':
            rotate = 0
        else:
            rotate = m.pi
        r1 = self.velocity[0]
        theta1 = self.velocity[1]
        r2 = 300*dt
        theta2 = self.orientation + rotate
        r = m.sqrt(r1**2 + r2**2 + 2 * r1 * r2 * m.cos(theta2 - theta1))
        theta = theta1 + m.atan2(r2 * m.sin(theta2 - theta1), r1 + r2 * m.cos(theta2 - theta1))
        self.velocity[0] = r
        self.velocity[1] = theta
        return ()

    # Show the ship, including accounting for rotation
    def plot(self, surface, dt):
        x_max, y_max = surface.get_size()
        image_x, image_y = self.image.get_size()
        x_func_max = x_max - image_x
        y_func_max = y_max - image_y
        
        # Inbounds spaceship
        if (0 < self.pos[0] < x_func_max) & (0 < self.pos[1] < y_func_max):
            # Determine correct rotation
            display_image = pygame.transform.rotate(self.image, m.degrees(self.orientation) - 90)
            new_rect = display_image.get_rect(center = self.image.get_rect(topleft = self.pos).center)
            self.out_of_bounds_time = 0
        # Out-of-bounds spaceship
        else:
            # Find nearest x value
            if 0 < self.pos[0] < x_func_max:
                nearest_x = self.pos[0]
            elif self.pos[0] < 0:
                nearest_x = 0
            else:
                nearest_x = x_func_max
            # Find nearest y value
            if 0 < self.pos[1] < y_func_max:
                nearest_y = self.pos[1]
            elif self.pos[1] < 0:
                nearest_y = 0
            else:
                nearest_y = y_func_max

            distance = m.sqrt((self.pos[0] - nearest_x)**2 + (self.pos[1] - nearest_y)**2)
            
            display_image = pygame.transform.rotozoom(self.image, m.degrees(self.orientation) - 90, m.e**(-distance/1000))
            new_rect = display_image.get_rect(center = self.image.get_rect(topleft = (nearest_x, nearest_y)).center)
            shrunk_x, shrunk_y = display_image.get_size()
            circle_size = max(shrunk_x, shrunk_y)/2 + 3
            circle_color = (255, 255 - (255/self.out_of_bounds_limit - 5)*self.out_of_bounds_time, 255 - (255/self.out_of_bounds_limit - 5)*self.out_of_bounds_time)
            pygame.draw.circle(surface, circle_color, (nearest_x + image_x/2, nearest_y + image_y/2), circle_size)
            self.out_of_bounds_time += dt

        # Show ship
        surface.blit(display_image, new_rect.topleft)
        return()
    
    # Laser Charge HUD
    def charge_laser(self, surface):
        box_width = 100
        box_height = 20
        box_border = 3
        box_top_left_y = surface.get_height() - 60
        
        if self.player == 1:
            box_top_left_x = 50
        else:
            box_top_left_x = surface.get_width() - 150

        
        # Create box outline
        pygame.draw.rect(surface, (179,179,179), [box_top_left_x, box_top_left_y, box_width, box_height], width = box_border)
        # If fully charged, bar is green. Otherwise, 
        charge_bar_color = (0,255,0)
        if self.laser_current_charge < self.laser_cost:
            charge_bar_color = (255,0,0)
        pygame.draw.rect(surface,charge_bar_color, [box_top_left_x + box_border, 
                                                    box_top_left_y + box_border,
                                                    (box_width- 2*box_border)/self.laser_battery*self.laser_current_charge, 
                                                    box_height - 2*box_border])

        # Increment Laser
        if self.laser_current_charge < self.laser_battery:
            self.laser_current_charge += 1

        if self.laser_cooldown_value > 0:
            self.laser_cooldown_value -= self.laser_cooldown_rate

    # Runs all the 'per tick' actions: move, plot, decrease laser heat, display laser charge, etc.
    def tick(self, surface, dt):
        self.move(dt)
        self.plot(surface, dt)
        self.charge_laser(surface)

class Laser:
    def __init__(self, pos = [0, 0], orientation = m.pi/2):
        self.pos = pos
        self.orientation = orientation
        self.age = 0
        self.transparency = 255
        self.range = 30

    # Calculate updated position
    def move(self):
        speed = 20
        self.pos[0] += speed * m.cos(self.orientation)
        self.pos[1] -= speed * m.sin(self.orientation)  

    def plot(self, surface):
        # Define shape of laser (in terms of x:1 ratio)
        aspect_ratio = 10
        size = 1
        internal_angle = m.atan(1/aspect_ratio)
        corner_1_x = self.pos[0] + aspect_ratio * size * m.cos(self.orientation - internal_angle)
        corner_1_y = self.pos[1] - aspect_ratio * size * m.sin(self.orientation - internal_angle)
        corner_2_x = self.pos[0] + aspect_ratio * size * m.cos(self.orientation + internal_angle)
        corner_2_y = self.pos[1] - aspect_ratio * size * m.sin(self.orientation + internal_angle)
        corner_3_x = self.pos[0] + aspect_ratio * size * m.cos(self.orientation + m.pi - internal_angle)
        corner_3_y = self.pos[1] - aspect_ratio * size * m.sin(self.orientation + m.pi - internal_angle)
        corner_4_x = self.pos[0] + aspect_ratio * size * m.cos(self.orientation + m.pi + internal_angle)
        corner_4_y = self.pos[1] - aspect_ratio * size * m.sin(self.orientation + m.pi + internal_angle)
        points = [[corner_1_x, corner_1_y],[corner_2_x, corner_2_y],[corner_3_x, corner_3_y],[corner_4_x, corner_4_y]]

        pygame.draw.polygon(surface, (0,255,0,self.transparency), points = points)

    # Perform each 'per tick' action: move, plot, dace, etc.
    def tick(self, surface):
        self.move()
        self.plot(surface)
        self.age += 1
        self.transparency -= 1/(self.range*1.5) * 255
