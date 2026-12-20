from cgitb import text
import arcade
from consts import *
from arcade.gui import UIManager, UIBoxLayout, UITextureButton, UIAnchorWidget
from arcade.gui.widgets import UITextArea, UIInputText, UITexturePane

class Item(arcade.View):
    def __init__(self):
        super().__init__()

        self.manager = UIManager()

        # Set background color
        arcade.set_background_color(arcade.color.BLACK)

    def setup(self, interactable):

        image = interactable.properties["image"]

        self.background_sprite = arcade.Sprite(image, 2)
        self.background_sprite.center_x = float((SCREEN_WIDTH/2)-102)
        self.background_sprite.center_y = float((SCREEN_HEIGHT/2)-75)

        old_text= interactable.properties["text"]

        new_text = old_text.replace(" ] ", "\n")

        bg_tex = arcade.load_texture("assets/blank.png")
        text_area = UITextArea(x= float((SCREEN_WIDTH/2)-200),
                               y= float((SCREEN_HEIGHT/2)-125),
                               width=204,
                               height=300,
                               text = new_text,
                               text_color=(0, 0, 0, 255))

        close = arcade.load_texture("assets\cross.png")

        close_button = UITextureButton(float(SCREEN_WIDTH - 600), float(SCREEN_HEIGHT - 100), texture = close, scale = 1)

        close_button.on_click = self.on_click_close

        self.text_pane =  UITexturePane(
                text_area.with_space_around(right=20),
                tex=bg_tex,
                padding=(10, 10, 10, 10))

        self.manager.add(self.text_pane)

        self.manager.add(close_button)


    def on_click_close(self, event):
        self.window.show_view(self.window.game_view)
        self.window.game_view.grab_pressed = False
        self.manager.remove(self.text_pane)
            
    def on_draw(self):
        self.clear()
        self.background_sprite.draw()
        self.manager.draw()
        

    def on_show_view(self):
        self.manager.enable()
        self.window.set_mouse_visible(True)
           
    def on_hide_view(self):
        self.manager.disable()
        self.window.set_mouse_visible(False)