import arcade
import arcade.gui
from consts import *
from menu import Menu
from game import Game
from item import Item

class Window(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        # self.deathsceen_view = DeathScreen()
        self.game_view = Game()
        self.game_view.setup()
        self.item_view = Item()
        self.menu_view = Menu()
    
def main():
    """Main function"""   
    window = Window()
    window.show_view(window.menu_view)
    arcade.run()
    DW
if __name__ == "__main__":
    main()