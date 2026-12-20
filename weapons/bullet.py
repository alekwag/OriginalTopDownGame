from threading import Timer
import arcade 
from consts import *
from arcade.experimental.lights import Light

class Bullet(arcade.Sprite):

    def __init__(self, light_layer):
        super().__init__()

        # light area
        self.light_layer = light_layer
        self.light = Light( -1000, -1000, 130,(100,100,300),'soft')
        self.light_layer.add(self.light)

        self.texture = arcade.load_texture(f"assets/items/breakables\laundry trolly.png")
        self.scale = SPRITE_SCALING_BULLET

        

        killtimer = Timer(BULLET_DESPAWN_TIME, self.kill)
        killtimer.start()

    def update(self):
        self.center_x += self.change_x
        self.center_y += self.change_y
        self.light.position = self.position

    def kill(self):
        self.light_layer.remove(self.light) 
        self.remove_from_sprite_lists() 