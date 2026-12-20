import arcade
from consts import *
import math

class Enemy(arcade.Sprite):
    def __init__(self, **kwargs):
        super().__init__()
        self.scale = ENEMY_SCALING
        self.barrier_list = None
        self.path = None
        self.health = 100
        self.can_chase = False
        self.alertness_meter = 0
        self.unalertness_meter = 0

        # Used for flipping between image sequences
        self.walk_cur_texture = 0
        self.attack_cur_texture = 0
        
        self.scale = ENEMY_SCALING

        #animation handling
        self.walk_virtual_textures = 0
        self.attack_virtual_textures = 0

        # --- Load Textures ---
       
        main_path = "assets\character_sprites\cj_enemy_run"
       
        # Load textures for idle standing
        self.texture = arcade.load_texture(f"{main_path}\cj_enemy.png")
        
        # Load textures for walking
        self.walk_textures = []
        for i in range(ENEMY_WALK_FRAMES):
            texture = arcade.load_texture(f"{main_path}\cj_enemy_run{i}.png")
            self.walk_textures.append(texture)

        # Hit box will be set based on the first image used. If you want to specify
        # a different hit box, you can do it like the code below.
        # self.set_hit_box([[-22, -64], [22, -64], [22, 28], [-22, 28]])
        self.set_hit_box(self.texture.hit_box_points)

        self.awake = False
        self.attacking = False
        self.attack_impact = False
        self.attack_needs_reset = False
        self.scream = False
        
    def update_animation(self, delta_time = 1/2):

        # Idle animation
        if self.change_x == 0:
            self.texture = self.texture
            return

        #walk animation
        self.walk_virtual_textures +=1
        if self.walk_virtual_textures > ENEMY_WALK_FRAMES*ENEMY_WALK_FRAMES_PER_TEXTURE -1:
            self.walk_virtual_textures = 0
            self.walk_cur_texture = 0
        if (self.walk_virtual_textures +1)%ENEMY_WALK_FRAMES_PER_TEXTURE == 0:
            self.walk_cur_texture = self.walk_virtual_textures // ENEMY_WALK_FRAMES_PER_TEXTURE
            self.texture = self.walk_textures[self.walk_cur_texture]

    def update(self):
        self.update_animation()
        self.center_x += self.change_x
        self.center_y += self.change_y
        if self.health <= 0:
            self.kill()

    def activate_can_chase(self):
        self.can_chase = True

    def chase_target(self, angle_to_player_r):
        self.angle = math.degrees(angle_to_player_r) 
        self.apply_friction()
        self.apply_directed_acceleration(angle_to_player_r)
        self.limit_speed()

    def apply_friction(self):
        #enemy friction
        if self.change_x > ENEMY_FRICTION:
            self.change_x -= ENEMY_FRICTION
        elif self.change_x < -ENEMY_FRICTION:
            self.change_x += ENEMY_FRICTION

        if self.change_y > ENEMY_FRICTION:
            self.change_y -= ENEMY_FRICTION
        elif self.change_y < -ENEMY_FRICTION:
            self.change_y += ENEMY_FRICTION

    def apply_directed_acceleration(self, angle_to_player_r):
        #enemy chase player movement
        # Taking into account the angle, calculate our change_x
        # and change_y. Velocity is how fast the bullet travels.
        self.change_x += math.cos(angle_to_player_r) * ENEMY_ACCELERATION_RATE
        self.change_y += math.sin(angle_to_player_r) * ENEMY_ACCELERATION_RATE

    def limit_speed(self):
        #enemy max speed
        if self.change_x > ENEMY_MAX_SPEED:
            self.change_x = ENEMY_MAX_SPEED
        elif self.change_x < -ENEMY_MAX_SPEED:
            self.change_x = -ENEMY_MAX_SPEED

        #enemy max speed
        if self.change_y > ENEMY_MAX_SPEED:
            self.change_y = ENEMY_MAX_SPEED
        elif self.change_y < -ENEMY_MAX_SPEED:
            self.change_y = -ENEMY_MAX_SPEED        