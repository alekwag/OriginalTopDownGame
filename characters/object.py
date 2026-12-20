import arcade
from consts import *

class Object(arcade.Sprite):
    # def __init__(self, **kwarg):
    #     super().__init__()
        

    def update(self):

        self.center_x += self.change_x
        self.center_y += self.change_y
        self.angle += self.change_angle
        
    
    def take_damage(self, damage):
        self.properties["health"] += damage

        if self.properties["health"] <= 0:
            self.kill()

    