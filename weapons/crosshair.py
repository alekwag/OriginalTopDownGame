import arcade
from consts import *



class CrossHair(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.texture = arcade.load_texture("assets\hg cross_hair.png")
        self.scale = CROSS_HAIR_SCALING
     

    # def handle_fire(self):
    #     self.scale *= 1.5 # fix this
    #     # callback to fix size here 