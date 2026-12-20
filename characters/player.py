import arcade
from consts import *

class Player(arcade.Sprite):
    def __init__(self):
        super().__init__()
        
        self.scale = CHARACTER_SCALING
        self.health = 100
        self.attacking = False
        self.melee_uses = 0
        self.weapon = None
        self.firing = False
        self.inventory = []

        # Used for flipping between image sequences
        self.idle_cur_texture = 0
        self.walk_cur_texture = 0
        self.attack_cur_texture = 0

        #animation handling
        self.idle_virtual_texture = 0
        self.walk_virtual_texture = 0
        self.attack_virtual_texture = 0

        self.main_path = "assets\character_sprites\stock_suit_hg"

        self.walk_sound_player = None
        self.walk_sound = None

        self.walk_sound = arcade.load_sound("sounds\sound 2022\player walk.mp3")
        self.walk_sound_player = arcade.play_sound(self.walk_sound, volume=0, looping=True)

        self.load_textures()

    def load_textures(self): # --- Load Textures ---
       
        # Load textures for idle standing
        self.texture = arcade.load_texture(f"{self.main_path}.png") #\cj_enemy.png

        # Load textures for idle
        self.idle_textures = []
        for i in range(PLAYER_IDLE_FRAMES):
            texture = arcade.load_texture(f"{self.main_path}_idle{i}.png") #\cj_enemy_idle{i}.png
            self.idle_textures.append(texture)
        
        # Load textures for walking
        self.walk_textures = []
        for i in range(PLAYER_WALK_FRAMES):
            texture = arcade.load_texture(f"{self.main_path}_idle{i}.png") #\cj_enemy_run{i}.png
            self.walk_textures.append(texture)
        
        self.attack_textures = []
        for i in range(PLAYER_ATTACK_FRAMES):
            texture = arcade.load_texture(f"assets\character_sprites\melee_swing\melee attack an{i}.png") #\cj_enemy_run{i}.png
            self.attack_textures.append(texture)

        self.firing_textures = []
        for i in range(PLAYER_FIRING_FRAMES):
            texture = arcade.load_texture(f"{self.main_path}.png") #\cj_enemy_run{i}.png
            self.firing_textures.append(texture)

        # Hit box will be set based on the first image used. If you want to specify
        # a different hit box, you can do it like the code below.
        # self.set_hit_box([[-22, -64], [22, -64], [22, 28], [-22, 28]])
        self.set_hit_box(self.texture.hit_box_points)

    def update_animation(self, delta_time = 1/2):

        # Idle animation
        
        self.texture = self.texture #point of interest

        #idle animation
        if self.change_x == 0 and self.change_y == 0:
            if self.walk_sound_player.volume > 0:
                self.walk_sound_player.volume += -0.05
            self.idle_virtual_texture +=1
            if self.idle_virtual_texture > PLAYER_IDLE_FRAMES*PLAYER_IDLE_FRAMES_PER_TEXTURE -1:
                self.idle_virtual_texture = 0
                self.idle_cur_texture = 0
            if (self.idle_virtual_texture +1)%PLAYER_IDLE_FRAMES_PER_TEXTURE == 0:
                self.idle_cur_texture = self.idle_virtual_texture // PLAYER_IDLE_FRAMES_PER_TEXTURE
                self.texture = self.idle_textures[self.idle_cur_texture]  

        #walk animation
        if not self.change_x == 0 or not self.change_y == 0:
            self.walk_sound_player.volume = 1
            self.walk_virtual_texture +=1
            if self.walk_virtual_texture > PLAYER_WALK_FRAMES*PLAYER_WALK_FRAMES_PER_TEXTURE -1:
                self.walk_virtual_texture = 0
                self.walk_cur_texture = 0
            if (self.walk_virtual_texture +1)%PLAYER_WALK_FRAMES_PER_TEXTURE == 0:
                self.walk_cur_texture = self.walk_virtual_texture // PLAYER_WALK_FRAMES_PER_TEXTURE
                self.texture = self.walk_textures[self.walk_cur_texture]  

        if self.attacking == True:
            self.attack_virtual_texture +=1
            if self.attack_virtual_texture > PLAYER_ATTACK_FRAMES*PLAYER_ATTACK_FRAMES_PER_TEXTURE -1:
                self.attack_virtual_texture = 0
                self.attack_cur_texture = 0
                self.attack_reset()
            if (self.attack_virtual_texture +1)%PLAYER_ATTACK_FRAMES_PER_TEXTURE == 0:
                self.attack_cur_texture = self.attack_virtual_texture // PLAYER_ATTACK_FRAMES_PER_TEXTURE
                self.texture = self.attack_textures[self.attack_cur_texture]  

        #firing animation
        if self.firing == True:
            self.firing_virtual_texture +=1
            if self.firing_virtual_texture > PLAYER_FIRING_FRAMES*PLAYER_FIRING_FRAMES_PER_TEXTURE -1:
                self.firing_virtual_texture = 0
                self.firing_cur_texture = 0
            if (self.firing_virtual_texture +1)%PLAYER_FIRING_FRAMES_PER_TEXTURE == 0:
                self.firing_cur_texture = self.firing_virtual_texture // PLAYER_FIRING_FRAMES_PER_TEXTURE
                self.texture = self.firing_textures[self.firing_cur_texture]  

    def attack_impact(self):
        return (self.attack_virtual_texture > (PLAYER_ATTACK_IMPACT_FRAME *PLAYER_ATTACK_FRAMES_PER_TEXTURE -1) and self.attack_virtual_texture < (PLAYER_ATTACK_IMPACT_FRAME *PLAYER_ATTACK_FRAMES_PER_TEXTURE +1)) or ( self.attack_virtual_texture >(2*PLAYER_ATTACK_IMPACT_FRAME *PLAYER_ATTACK_FRAMES_PER_TEXTURE -1) and self.attack_virtual_texture < (2*PLAYER_ATTACK_IMPACT_FRAME *PLAYER_ATTACK_FRAMES_PER_TEXTURE +1))

    def update(self):
        self.update_animation()
        self.center_x += self.change_x
        self.center_y += self.change_y
       
    def attack_reset(self):
        self.attacking = False

    def kill(self):
        
        self.remove_from_sprite_lists() 
 
    

    
