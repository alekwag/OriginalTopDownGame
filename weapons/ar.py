import arcade
from .weapon import Weapon
from .bullet import Bullet
from consts import *
import math
import random

class AutomaticRifle(Weapon):

    def __init__(self):
        super().__init__()
        self.ammo = AR_START_AMMO
        self.ar_fire = arcade.load_sound("sounds\sound 2022\hg fire.mp3")

    def fire(self, light_layer,  start_x, start_y, dest_x, dest_y):

        if self.ammo <= 0:
            return []
        
        self.ammo += -1
        arcade.play_sound(self.ar_fire)


        bullet = Bullet(light_layer)

        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        bullet.center_x = start_x + AR_BARREL_LENGTH * math.cos(angle_in_radians)
        bullet.center_y = start_y + AR_BARREL_LENGTH * math.sin(angle_in_radians)

        fire_angle = random.uniform(-AR_SPREAD,AR_SPREAD)
        # arcade.play_sound(self.gun_sound)

        # Create a bullet
        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        # Angle the bullet sprite so it doesn't look like it is flying
        # sideways.
        bullet.angle = math.degrees(angle_in_radians + fire_angle ) 

        # Taking into account the angle, calculate our change_x
        # and change_y. Velocity is how fast the bullet travels.
        bullet.change_x = math.cos(angle_in_radians + fire_angle) * BULLET_SPEED
        bullet.change_y = math.sin(angle_in_radians + fire_angle) * BULLET_SPEED
        return [bullet]                 

        
       