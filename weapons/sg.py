import arcade
from .weapon import Weapon
from .bullet import Bullet
from consts import *
import math
import random 

class Shotgun(Weapon):

    def __init__(self):
        super().__init__()
        self.ammo = SG_START_AMMO
        self.sg_fire = arcade.load_sound("sounds\sound 2022\sg fire.mp3")

    

    def fire(self, light_layer, start_x, start_y, dest_x, dest_y):

        if self.ammo <= 0:
            return []
        
        self.ammo += -1
        arcade.play_sound(self.sg_fire)

        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)
        

        
        bullet_start_x = start_x + SG_BARREL_LENGTH * math.cos(angle_in_radians)
        bullet_start_y = start_y + SG_BARREL_LENGTH * math.sin(angle_in_radians)



        bullet1 = Bullet(light_layer)

        fired_angle_1 = random.uniform(0, SG_SPREAD)

        bullet1.center_x = bullet_start_x
        bullet1.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        

        bullet1.angle = math.degrees(angle_in_radians + fired_angle_1) 

        bullet1.change_x = math.cos(angle_in_radians + fired_angle_1) * BULLET_SPEED
        bullet1.change_y = math.sin(angle_in_radians + fired_angle_1) * BULLET_SPEED

        bullet2 = Bullet(light_layer)

        fired_angle_2 = random.uniform(0, SG_SPREAD)

        bullet2.center_x = bullet_start_x
        bullet2.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        bullet2.angle = math.degrees(angle_in_radians - fired_angle_2)  

        bullet2.change_x = math.cos(angle_in_radians - fired_angle_2) * BULLET_SPEED
        bullet2.change_y = math.sin(angle_in_radians - fired_angle_2) * BULLET_SPEED

        bullet3 = Bullet(light_layer)

        fired_angle_3 = random.uniform(0, SG_SPREAD)

        bullet3.center_x = bullet_start_x
        bullet3.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff + fired_angle_3)

        bullet3.angle = math.degrees(angle_in_radians + fired_angle_3) 

        bullet3.change_x = math.cos(angle_in_radians + fired_angle_3 ) * BULLET_SPEED
        bullet3.change_y = math.sin(angle_in_radians + fired_angle_3) * BULLET_SPEED

        bullet4 = Bullet(light_layer)

        fired_angle_4 = random.uniform(0, SG_SPREAD)

        bullet4.center_x = bullet_start_x
        bullet4.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        bullet4.angle = math.degrees(angle_in_radians - fired_angle_4)

        bullet4.change_x = math.cos(angle_in_radians - fired_angle_4) * BULLET_SPEED
        bullet4.change_y = math.sin(angle_in_radians - fired_angle_4) * BULLET_SPEED

        bullet5 = Bullet(light_layer)

        fired_angle_5 = random.uniform(0, SG_SPREAD)

        bullet5.center_x = bullet_start_x
        bullet5.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        bullet5.angle = math.degrees(angle_in_radians + fired_angle_5) 

        bullet5.change_x = math.cos(angle_in_radians + fired_angle_5) * BULLET_SPEED
        bullet5.change_y = math.sin(angle_in_radians + fired_angle_5) * BULLET_SPEED

        bullet6 = Bullet(light_layer)

        fired_angle_6 = random.uniform(0, SG_SPREAD)

        bullet6.center_x = bullet_start_x
        bullet6.center_y = bullet_start_y

        # Do math to calculate how to get the bullet to the destination.
        # Calculation the angle in radians between the start points
        # and end points. This is the angle the bullet will travel.
        x_diff = dest_x - start_x
        y_diff = dest_y - start_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        bullet6.angle = math.degrees(angle_in_radians - fired_angle_6)

        bullet6.change_x = math.cos(angle_in_radians - fired_angle_6) * BULLET_SPEED
        bullet6.change_y = math.sin(angle_in_radians - fired_angle_6) * BULLET_SPEED

        

        return [bullet1, bullet2, bullet3, bullet4, bullet5, bullet6]