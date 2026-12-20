import arcade
import arcade.gui
import os
import math
from consts import *
from weapons.hg import Handgun
from weapons.ar import AutomaticRifle
from weapons.sg import Shotgun
from threading import Timer
from characters.enemy import Enemy
from characters.object import Object
from characters.player import Player
from weapons.crosshair import CrossHair
import random
from pathlib import Path
from arcade.experimental import Shadertoy
from arcade.experimental.lights import Light, LightLayer

class Game(arcade.View):
    """the actual game"""
 
    def __init__(self):
        super().__init__()

        # Set the path to start with this program
        file_path = os.path.dirname(os.path.abspath(__file__))
        os.chdir(file_path)

        self.scene = None

        # The shader toy and 'channels' we'll be using
        self.shadertoy = None
        self.channel0 = None
        self.channel1 = None
        self.load_shader()

        self.load_sound()

        # Tilemap Object
        self.tile_map = None

        self.end_of_map = 0

        # our player
        self.player_sprite = None

        self.player_sprite_crouching = False

        self.player_sprite_speed = PLAYER_SPEED

        # enemy
        self.enemy_sprite = None

        # our bullet
        self.bullet_sprite = None

        # the cross hair
        self.cross_hair_sprite = None

        # hand gun pick up
        self.hg_pickup_sprite = None

        # automatic rifle
        self.ar_pickup_sprite = None

        # shot gun pick up
        self.sg_pickup_sprite = None

        # Our physics engine
        self.physics_engine = None

        # varrable to hold the info on which keys are pressed
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.jump_needs_reset = False
        self.left_dodge_pressed = False
        self.right_dodge_pressed = False
        self.grab_pressed = False
        self.interact = False
        self.interact_needs_reset = False

        self.mouse_x = 0
        self.mouse_y = 0
        # weapon selected tracked by a interger variable 
        self.autofire = False

        # attack meter used to time when damage is taken by the player
        self.player_attack_meter = 0
        self.player_attack = False

        #end of map
        self.end_of_map = 0

        # inital/ starting map name... so not the relivant path
        self.map_name = "map1"

        self.player_sprite = Player()

        # gun class holders
        self.player_sprite_hg = Handgun()
        self.player_sprite_ar = AutomaticRifle()
        self.player_sprite_sg = Shotgun()

          # --- Light related ---
        # List of all the lights
        self.light_layer = None

        # Individual light we move with player, and turn on/off
        self.player_light = None
        self.player_flash_light = None

        self.bullet_light = None

        # A Camera that can be used for scrolling the screen
        self.camera = None
        self.hud_camera = None

    def load_shader(self):

        """from python arcade raycast"""

        # Where is the shader file? Must be specified as a path.
        shader_file_path = Path("game.glsl")

        # Size of the window
        window_size = [SCREEN_WIDTH, SCREEN_HEIGHT]

        # Create the shader toy
        self.shadertoy = Shadertoy.create_from_file(window_size, shader_file_path)

        # Create the channels 0 and 1 frame buffers.
        # Make the buffer the size of the window, with 4 channels (RGBA)
        self.channel0 = self.shadertoy.ctx.framebuffer(
            color_attachments=[self.shadertoy.ctx.texture(window_size, components=4)]
        )
        self.channel1 = self.shadertoy.ctx.framebuffer(
            color_attachments=[self.shadertoy.ctx.texture(window_size, components=4)]
        )

        # Assign the frame buffers to the channels
        self.shadertoy.channel_0 = self.channel0.color_attachments[0]
        self.shadertoy.channel_1 = self.channel1.color_attachments[0]

    def load_sound(self):
        self.book_shelf_moving_sound = arcade.load_sound("sounds\sound 2022/book self moving.mp3")
        self.book_shelf_moving_sound_player = arcade.play_sound(self.book_shelf_moving_sound, volume=0, looping=True)
        self.gate_open_sound = arcade.load_sound("sounds\sound 2022\gate open.mp3")

        music = arcade.load_sound("sounds\sound 2022/background creepy sounds.mp3")
        self.music_1_player = arcade.play_sound(music, volume=0.025, looping=True)

        music_2 = arcade.load_sound("sounds\sound 2022\heavy game rock.mp3")
        self.music_2_player = arcade.play_sound(music_2, volume=0, looping=True)

    def setup(self):
        # Initialize Scene
        self.scene = arcade.Scene()
        # Setup the Camera
        self.camera = arcade.Camera(SCREEN_WIDTH, SCREEN_HEIGHT)

        # Layer specific options are defined based on Layer names in a dictionary
        # Doing this will make the SpriteList for the platforms layer
        # use spatial hashing for detection.
        layer_options = {

            LAYER_NAME_WALL: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_FOREGROUND: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_BACKGROUND: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_COVER: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_STATIC_OBJECT: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_LIGHT_EMITTER: {
                "use_spatial_hash": True,
            },

            LAYER_NAME_ENEMY: {
                "custom_class" : Enemy 
            },

            LAYER_NAME_LIGHT_OBJECT: {
                "custom_class" : Object  
                        },
            LAYER_NAME_HEAVY_OBJECT: {
                "custom_class" : Object  
                        }
        }

        map_file = f"maps/{self.map_name}.tmx"
        
        # Read in the tiled map
        self.tile_map = arcade.load_tilemap(map_file, TILE_SCALING, layer_options)

        # Initialize Scene with our TileMap, this will automatically add all layers
        # from the map as SpriteLists in the scene in the proper order.
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        #load the player after the foreground
        self.scene.add_sprite_list_before("Player", LAYER_NAME_FOREGROUND)
        self.scene.add_sprite_list_after("Player", LAYER_NAME_BACKGROUND)
        self.scene.add_sprite_list_after("Bullet", LAYER_NAME_COVER)
        self.scene.add_sprite_list_after("Player", LAYER_NAME_IMAGE)
        self.scene.add_sprite_list_before(LAYER_NAME_IMAGE, LAYER_NAME_ENEMY)
        self.scene.add_sprite_list_after("Object", LAYER_NAME_IMAGE)
        self.scene.add_sprite_list_after("Bullet", LAYER_NAME_BACKGROUND)
        
        # Set up the player, specifically placing it at these coordinates.
        self.player_sprite.center_x = self.tile_map.tile_width * TILE_SCALING * PLAYER_START_X + 50
        self.player_sprite.center_y = self.tile_map.tile_height * TILE_SCALING * PLAYER_START_Y + 50
        self.scene.add_sprite("Player" , self.player_sprite)

        self.cross_hair = CrossHair()
        self.cross_hair.center_x = SCREEN_WIDTH/2
        self.cross_hair.center_y = SCREEN_HEIGHT/2
        self.scene.add_sprite("Cross_hair" , self.cross_hair)

        # Calculate the right edge of the my_map in pixels
        self.end_of_map = self.tile_map.width * GRID_PIXEL_SIZE

        # Set the background color
        if self.tile_map.background_color:
            arcade.set_background_color(self.tile_map.background_color)
        
        # Create the 'physics engine'
        self.engine_list = []

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player_sprite, walls = [ self.scene[LAYER_NAME_WALL], self.scene[LAYER_NAME_HEAVY_OBJECT], self.scene[LAYER_NAME_COVER ], self.scene[LAYER_NAME_STATIC_OBJECT], self.scene[LAYER_NAME_STATIC_INTERACTABLE]] )
        self.engine_list.append(self.physics_engine)

        # ive found a way to help fps but it replaces physics with just stopping the enemy when it colidies with the wall, to make this effective ill first have to add code for avoiding walls

        for enemy in self.scene["Enemy"]:
            enemy_engine = arcade.PhysicsEngineSimple(enemy,  walls = [self.scene[LAYER_NAME_HEAVY_OBJECT], self.scene[LAYER_NAME_STATIC_OBJECT], self.scene[LAYER_NAME_WALL], self.scene[LAYER_NAME_COVER], self.scene[LAYER_NAME_PLAYER], self.scene["Enemy"]])
            self.engine_list.append(enemy_engine)

        for lo in self.scene[LAYER_NAME_LIGHT_OBJECT]:
            if self.grab_pressed == True:
                lo_engine = arcade.PhysicsEngineSimple(lo, walls = [ self.scene[LAYER_NAME_STATIC_OBJECT], self.scene[LAYER_NAME_WALL], self.scene[LAYER_NAME_COVER], self.scene[LAYER_NAME_LIGHT_OBJECT], self.scene[LAYER_NAME_HEAVY_OBJECT], self.scene["Enemy"]])
            else:
                lo_engine = arcade.PhysicsEngineSimple(lo, walls = [ self.scene[LAYER_NAME_PLAYER], self.scene[LAYER_NAME_STATIC_OBJECT], self.scene[LAYER_NAME_WALL], self.scene[LAYER_NAME_COVER], self.scene[LAYER_NAME_LIGHT_OBJECT], self.scene[LAYER_NAME_HEAVY_OBJECT], self.scene["Enemy"]])
            self.engine_list.append(lo_engine)
        
        for ho in self.scene[LAYER_NAME_HEAVY_OBJECT]:
                ho_engine = arcade.PhysicsEngineSimple(ho, walls = [self.scene[LAYER_NAME_WALL], self.scene[LAYER_NAME_STATIC_OBJECT], self.scene[LAYER_NAME_COVER], self.scene[LAYER_NAME_HEAVY_OBJECT]])
                self.engine_list.append(ho_engine)

    # lighting area -loading in the maps light from each light emittier and applying the values for the playr light and flash light

        self.light_layer = LightLayer(SCREEN_WIDTH, SCREEN_HEIGHT)
        radius = PLAYER_LIGHT_RADIUS
        mode = PLAYER_LIGHT_MODE
        color = PLAYER_LIGHT_COLOR
        self.player_light = Light(0, 0, radius, color, mode)
        self.light_layer.add(self.player_light)

        radius = PLAYER_FLASH_LIGHT_RADIUS
        mode = PLAYER_FLASH_LIGHT_MODE
        color = PLAYER_FLASH_LIGHT_COLOR
        self.player_flash_light = Light(0, 0, radius, color, mode)
        self.light_layer.add(self.player_flash_light)

        for light_emitter in self.scene[LAYER_NAME_LIGHT_EMITTER]:
                light = Light(light_emitter.center_x, light_emitter.center_y, light_emitter.properties["size"] , (500,0,0), mode='soft')
                self.light_layer.add(light)

    def on_draw(self):
        """Render the screen and draw scene with ray casting which I coded with help from python arcade tutoriuals"""

        self.camera.use()

        # list of what stops the players vision/casted ray
        self.channel0.use()
        self.scene[LAYER_NAME_WALL].draw()
        if self.player_sprite_crouching == True:
            self.scene[LAYER_NAME_COVER].draw()

        #list of what the player wont see when out of vision/ what the casted ray can cover
        self.channel1.use()
        # 'with' statement. Nothing is rendered to the screen yet, just the light
        with self.light_layer:
            self.scene.draw()

        self.window.use()

        self.clear()

        # Draw the light layer to the screen.
        # This fills the entire screen with the lit version
        # of what we drew into the light layer above.
        self.light_layer.draw(ambient_color=AMBIENT_COLOR)
        
        # Calculate the light position. We have to subtract the camera position
        # from the player position to get screen-relative coordinates.
        p = (self.player_sprite.position[0] - self.camera.position[0],
             self.player_sprite.position[1] - self.camera.position[1])

        # Set the uniform data
        self.shadertoy.program['lightPosition'] = p
        self.shadertoy.program['lightSize'] = RAY_CAST_LIGHT_SIZE

        # Run the shader and render to the window
        self.shadertoy.render()
        self.channel0.clear()
        self.channel1.clear()
        self.scene[LAYER_NAME_WALL].draw()
        self.scene["Cross_hair"].draw()

    def process_keychange(self):
       
        # Process up/down
        if self.up_pressed and not self.down_pressed:
            self.player_sprite.change_y = self.player_sprite_speed       
        elif self.down_pressed and not self.up_pressed:
             self.player_sprite.change_y = -self.player_sprite_speed 
        else:
            self.player_sprite.change_y = 0

        # Process left/right
        if self.right_pressed and not self.left_pressed:
            self.player_sprite.change_x = self.player_sprite_speed 
        elif self.left_pressed and not self.right_pressed:
            self.player_sprite.change_x = -self.player_sprite_speed 
        else:
            self.player_sprite.change_x = 0

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed. """

        # movement states
        if key == arcade.key.UP or key == arcade.key.W:
            self.up_pressed = True
        elif key == arcade.key.DOWN or key == arcade.key.S:
            self.down_pressed = True
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.left_pressed = True
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.right_pressed = True
        elif key == arcade.key.Q:
            self.left_dodge_pressed = True
        elif key == arcade.key.E:
            self.right_dodge_pressed = True

        elif key == arcade.key.F:
            self.grab_pressed = True
            self.handle_interact()
        
        # toggle crouch state
        if key == arcade.key.C:
            if self.player_sprite_crouching == False:
                self.player_sprite_crouching = True
                self.player_sprite_speed = PLAYER_CROUCH_SPEED

            elif self.player_sprite_crouching == True:
                self.player_sprite_crouching = False
                self.player_sprite_speed = PLAYER_SPEED

        # toggle crouch state
        if key == arcade.key.R:

            if self.player_flash_light.radius == PLAYER_FLASH_LIGHT_RADIUS:
                self.player_flash_light.radius = 0
                self.player_light.radius = 0

            elif self.player_flash_light.radius == 0:
                self.player_flash_light.radius = PLAYER_FLASH_LIGHT_RADIUS
                self.player_light.radius = PLAYER_LIGHT_RADIUS
            
        # reset the map
        if key == arcade.key.L:
            self.setup()

        # player melee attack
        if key == arcade.key.SPACE and self.player_sprite.melee_uses > 0:
            self.player_sprite.attacking = True

        self.process_keychange()

    def on_key_release(self, key, modifiers):
        #Called when the user releases a key. 

        if key == arcade.key.UP or key == arcade.key.W:
            self.up_pressed = False
        elif key == arcade.key.DOWN or key == arcade.key.S:
            self.down_pressed = False
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.left_pressed = False
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.right_pressed = False
        elif key == arcade.key.Q:
            self.left_dodge_pressed = False
        elif key == arcade.key.E:
            self.right_dodge_pressed = False
        elif key == arcade.key.F:
            self.grab_pressed = False
            self.interact_needs_reset = False
            
        self.process_keychange()
        
    def center_camera_to_player(self):
            self.screen_left = self.player_sprite.center_x - (self.camera.viewport_width / 2)
            self.screen_bottom = self.player_sprite.center_y - (self.camera.viewport_height / 2)
            player_centered = self.screen_left, self.screen_bottom
            self.camera.move_to(player_centered)

    def on_mouse_press(self, x, y ,botton, modifiers):
        #Called whenever the mouse button is clicked. 
        self.manage_weapon_firing(x, y)

    def on_mouse_release (self, x, y ,botton, modifiers):
        self.autofire = False
        self.cross_hair.scale = CROSS_HAIR_SCALING
        self.cross_hair.angle = 0
        
    def on_mouse_motion(self, x, y, dx, dy):
        """ Called whenever the mouse button is clicked. """
        
        self.mouse_x = self.screen_left + x 
        self.mouse_y = self.screen_bottom + y

        # Get from the mouse the destination location for the bullet
        # IMPORTANT! If you have a scrolling screen, you will also need
        # to add in self.view_bottom and self.view_left.git pull origin master

        x_diff = self.mouse_x - self.player_sprite.center_x
        y_diff = self.mouse_y - self.player_sprite.center_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        # Angle the bullet sprite so it doesn't look like it is flying
        # sideways.
        self.player_sprite.angle = math.degrees(angle_in_radians)

        """light object rotation section"""

        if self.grab_pressed == True:
        
            for lo in self.scene[LAYER_NAME_LIGHT_OBJECT]:

                x_diff = self.player_sprite.center_x - lo.center_x
                y_diff = self.player_sprite.center_y - lo.center_y
                distance_to_player = math.hypot(x_diff, y_diff)

                if  distance_to_player < GRABBING_DISTANCE:

                    x_diff = self.mouse_x - self.player_sprite.center_x
                    y_diff = self.mouse_y - self.player_sprite.center_y
                    angle_in_radians = math.atan2(y_diff, x_diff)

                    lo.center_x = self.player_sprite.center_x + HOLDING_DISTANCE * math.cos(angle_in_radians)
                    lo.center_y = self.player_sprite.center_y + HOLDING_DISTANCE * math.sin(angle_in_radians) 
                    lo.angle = self.player_sprite.angle

    def manage_weapon_firing(self, x, y):

        dest_x = self.screen_left + x
        dest_y = self.screen_bottom + y

        if isinstance(self.player_sprite.weapon, AutomaticRifle):
            if self.player_sprite.weapon.ammo > 0:
                self.autofire = True
            self.ar_autofiring()
        else:    
            self.cross_hair.angle = 0
            self.cross_hair.scale = CROSS_HAIR_SCALING_WHEN_FIRED

            new_bullets = self.player_sprite.weapon.fire(self.light_layer, self.player_sprite.center_x, self.player_sprite.center_y, dest_x, dest_y)
            for bullet in new_bullets:
                self.shake_screen(4.5, 0.7)
                # self.bullet_list.append(bullet)
                self.scene.add_sprite("Bullet", bullet) 

    def ar_autofiring(self):
        dest_x = self.screen_left + self.window._mouse_x 
        dest_y = self.screen_bottom + self.window._mouse_y
        if isinstance(self.player_sprite.weapon, AutomaticRifle) and self.autofire == True:
            self.cross_hair.scale = CROSS_HAIR_SCALING_WHEN_FIRED
            self.cross_hair.angle += 25
            new_bullets = self.player_sprite.weapon.fire(self.light_layer, self.player_sprite.center_x, self.player_sprite.center_y, dest_x, dest_y)
            for bullet in new_bullets:
                self.shake_screen(4.5, 0.7)
                # self.bullet_list.append(bullet)
                self.scene.add_sprite("Bullet", bullet) 
            timer = Timer(AR_FIRERATE, self.ar_autofiring)
            timer.start()

    def enemy_detecting_player(self, enemy, angle_to_player_r):
        """when the target is in the focus cone we will slowly start alerting it """
        return self.target_in_enemy_focus_fov(enemy, angle_to_player_r) and self.target_visually_exposed(enemy)

    def enemy_instantly_detects_player(self, enemy, angle_to_player_r, x_diff, y_diff, distance_to_player):
        """# enemy can detect target by sight or sound or touch"""
        distance_to_player = math.hypot(x_diff, y_diff)
        return  self.enemy_can_instantly_see_target(enemy, angle_to_player_r, distance_to_player) or self.enemy_can_hear_target(distance_to_player, enemy) or self.enemy_can_feel_target(enemy)

    def enemy_can_feel_target(self, enemy):

        return len(arcade.check_for_collision_with_list(enemy,self.scene["Player"])) > 0 or len(arcade.check_for_collision_with_list(enemy, self.scene["Bullet"])) > 0

    def enemy_can_hear_target(self, distance_to_player, enemy):   

        return arcade.has_line_of_sight(self.player_sprite.position, enemy.position, self.scene["Wall"]) and (distance_to_player < ENEMY_DETECTS_RUNNING_D and self.player_sprite_crouching == False and (self.player_sprite.change_x > 0 or self.player_sprite.change_y > 0) or distance_to_player < ENEMY_DETECTS_FIRING_D and self.autofire ==True)

    def enemy_can_instantly_see_target(self, enemy, angle_to_player_r, distance_to_player):

        return self.target_in_enemy_peripheral_fov(enemy, angle_to_player_r, distance_to_player) and self.target_visually_exposed(enemy) 

    def target_visually_exposed(self,enemy):
          
        if not arcade.has_line_of_sight(self.player_sprite.position,
                enemy.position,
                self.scene["Wall"]): return False

        return self.player_sprite_crouching == True and arcade.has_line_of_sight(self.player_sprite.position,
                enemy.position,
                self.scene["Cover"])

    def target_in_enemy_focus_fov(self, enemy, angle_to_player_r):
        """target fov""" 
        enemy_angle_r = math.radians(enemy.angle)
        angle_diff = abs(enemy_angle_r - angle_to_player_r)
        return angle_diff < ENEMY_FOCUS_FOV

    def target_in_enemy_peripheral_fov(self, enemy, angle_to_player_r, distance_to_player):
        enemy_angle_r = math.radians(enemy.angle)
        angle_diff = abs(enemy_angle_r - angle_to_player_r)
        return distance_to_player < ENEMY_PERIPHERAL_FOV_RANGE and angle_diff < ENEMY_PERIPHERAL_FOV 

    # for melee attack
    def target_in_attack_cone(self, target):

        x_diff = target.center_x - self.player_sprite.center_x 
        y_diff = target.center_y - self.player_sprite.center_y 
        distance_to_player = math.hypot(x_diff, y_diff)
        angle_to_target_r = math.atan2(y_diff, x_diff)
        self.player_sprite_angle_r = math.radians(self.player_sprite.angle)
        angle_diff = abs( self.player_sprite_angle_r - angle_to_target_r)
        return distance_to_player < PLAYER_MELEE_RANGE and angle_diff < PLAYER_MELEE_CONE

    """make it so the dianglinal run speed is the same as the lateral for better code here"""
    
    def handle_interact(self):

        #this triggers a function based on the name of a property
        interactables = arcade.check_for_collision_with_list(self.player_sprite, self.scene["Interactable"])
        for interactable in interactables:
            getattr(self, interactable.properties['on_interact'])(interactable)

        #this opens the corilating gate if the access key for that gate is in the inventory when the player interacts with the paired terminal
        #sit stands for static interactable terminal and sig stands for s.. i.. gate
        for sit in self.scene["Static_interactable"]:
            dist = math.dist(sit.position, self.player_sprite.position)
            if dist > 170: return
            if not sit.properties["type"] == "terminal" or not sit.properties["access"] in self.player_sprite.inventory: return
            for sig in self.scene["Static_interactable"]:
                if sig.properties["type"] == "gate" and sig.properties["access"] == sit.properties["access"]:
                    sig.kill() 
                    arcade.play_sound(self.gate_open_sound, volume= 2)
            
    def text(self, interactable):
        #  window shows inspect view of text item
        self.window.item_view.setup(interactable)
        self.window.show_view(self.window.item_view)

    def access(self, interactable):
        #this shows the card in inspect view and then collects the item and holds it in 
        # the players inventory using its name
        self.window.item_view.setup(interactable)
        self.window.show_view(self.window.item_view)
        self.player_sprite.inventory.append(interactable.properties["name"])
        interactable.kill()

    def weapon_pickup(self, interactable):

        # using a varrable to temorarily hold the pre swap equiped weapon type,
        # so that we can know what to replace the pick up on the ground with
        if isinstance(self.player_sprite.weapon, Handgun):
            w = "Hg"
        elif isinstance(self.player_sprite.weapon, AutomaticRifle):
            w = "Ar"
        elif isinstance(self.player_sprite.weapon, Shotgun):
            w = "Sg"
        else:
            w = "Empty"
        
        # weapons equiping from pickups
        if interactable.properties["type"] == "Hg":
            self.player_sprite.weapon = self.player_sprite_hg 
            self.cross_hair.texture = arcade.load_texture("assets\hg cross_hair.png")
            self.player_sprite.main_path = "assets\character_sprites\stock_suit_hg"
            self.player_sprite.load_textures()

        elif interactable.properties["type"] == "Ar":
            self.player_sprite.weapon = self.player_sprite_ar
            self.cross_hair.texture = arcade.load_texture("assets/ar cross hair.png")
            self.player_sprite.main_path = "assets\character_sprites\stock_suit_ar"
            self.player_sprite.load_textures()

        elif interactable.properties["type"] == "Sg":  
            self.player_sprite.weapon = self.player_sprite_sg
            self.cross_hair.texture = arcade.load_texture("assets\sg cross hair.png")
            self.player_sprite.main_path = "assets\character_sprites\stock_suit_sg"
            self.player_sprite.load_textures()
            
        # gives weapons uses
        if interactable.properties["type"] == "Mw":
            self.player_sprite.melee_uses += 6
            interactable.kill()

        # ammo up dependent on type property so.. use names Hg, Ar or Sg_ammo on interactions dubed pickup
        if interactable.properties["type"] == "Hg_ammo":
            self.player_sprite_hg.ammo += HG_START_AMMO
            interactable.kill()

        elif interactable.properties["type"] == "Ar_ammo":
            self.player_sprite_ar.ammo += AR_START_AMMO
            interactable.kill()

        elif interactable.properties["type"] == "Sg_ammo":
            self.player_sprite_sg.ammo += SG_START_AMMO
            interactable.kill()

        # replaces interactable with what u had equiped and if thats empty it removes the interactable
        interactable.properties["type"] = w
        if interactable.properties["type"] == "Empty":
            interactable.kill()

    def on_update(self, delta_time):  
        
    #updates the screen and changes frames
        for engine in self.engine_list:
            engine.update() 
        # self.player_list.update_animation(delta_time)
        #  self.bullet_list.update()
        self.scene.update()
        self.player_sprite.update()

        if len(arcade.check_for_collision_with_list(self.player_sprite, self.scene["Enemy"])) > 0:
                self.player_sprite.health -= 10
                self.shake_screen(1.5, 0.9)

        if self.player_sprite.health <= 0:
            self.setup()

        # level switching
    
        for cm in self.scene["Change_map"]:
            if len(arcade.check_for_collision_with_list( self.player_sprite, self.scene["Change_map"])) > 0:
                self.map_name = cm.properties["map"]
                self.setup()

        # this makes the metal continuously try to stop and when it doesn the background music will player
        if self.music_2_player.volume > 0:
            self.music_2_player.volume += -0.01
        if self.music_1_player.volume < 0.025:
            self.music_1_player.volume += -0.003

        for enemy in self.scene["Enemy"]:

            x_diff = self.player_sprite.center_x - enemy.center_x
            y_diff = self.player_sprite.center_y - enemy.center_y

            distance_to_player = math.hypot(x_diff, y_diff)

            if distance_to_player < ENEMY_LOAD_IN_DISTANCE:
                angle_to_player_r = math.atan2(y_diff, x_diff)

                if  self.enemy_instantly_detects_player(enemy, angle_to_player_r, x_diff, y_diff, distance_to_player):      
                    enemy.can_chase = True
                    # enemy.chase_target(angle_to_player_r)

                elif self.enemy_detecting_player(enemy, angle_to_player_r):
                    # enemy.chase_target(angle_to_player_r)
                    enemy.alertness_meter += 10000 / distance_to_player 
                    if enemy. alertness_meter > 1000:
                        enemy.can_chase = True    
                else:
                    enemy.alertness_meter = 0 
                    enemy.unalertness_meter += 1
                    if enemy.unalertness_meter > 60:
                        enemy.can_chase = False
                        enemy.unalertness_meter = 0

                if enemy.can_chase == True:
                    enemy.chase_target(angle_to_player_r)
                    self.music_2_player.volume = 0.5
                    self.music_1_player.volume = 0

                # if enemy in attack radius/cone and player is at impact of swing kill enemy
                if self.target_in_attack_cone(enemy) and self.player_sprite.attack_impact():
                    enemy.health += -51
                    self.player_sprite.melee_uses -= 1

                if len(arcade.check_for_collision_with_list(enemy, self.scene["Bullet"])) > 0:
                    enemy.health -= 10 * len(arcade.check_for_collision_with_list(enemy, self.scene["Bullet"]))

                if len(arcade.check_for_collision_with_list(enemy, self.scene["Wall"])) > 0:
                    enemy.change_x *= -1
                    enemy.change_y *= -1

        for bullet in self.scene["Bullet"]:
            if len(arcade.check_for_collision_with_list(bullet, self.scene[LAYER_NAME_WALL])) > 0:
                bullet.kill()

        if self.grab_pressed == True:
            self.player_sprite.texture = arcade.load_texture("assets\character_sprites\stock_suit_grab.png")

        # light object interation
        for lo in self.scene[LAYER_NAME_LIGHT_OBJECT]:
            if len(arcade.check_for_collision_with_list(lo, self.scene["Enemy"])) > 0:
                lo.take_damage(-10)

            if len(arcade.check_for_collision_with_list(lo, self.scene["Bullet"])) > 0:
                damage = -10 * len(arcade.check_for_collision_with_list(lo, self.scene["Bullet"]))
                lo.take_damage(damage)

            # if lo in attack radius/cone and player is at impact of swing kill lo
            if self.target_in_attack_cone(lo) and self.player_sprite.attack_impact():
                lo.take_damage(-50)
                self.player_sprite.melee_uses -= 1

            x_diff = self.player_sprite.center_x - lo.center_x
            y_diff = self.player_sprite.center_y - lo.center_y
            distance_to_player = math.hypot(x_diff, y_diff)

            x_diff = self.mouse_x - self.player_sprite.center_x
            y_diff = self.mouse_y - self.player_sprite.center_y
            angle_in_radians = math.atan2(y_diff, x_diff)

            if  distance_to_player < GRABBING_DISTANCE and self.grab_pressed == True:
                lo.change_x = 1.5 * self.player_sprite.change_x
                lo.change_y = 1.5 * self.player_sprite.change_y
                 
            else:
                lo.change_x = 0
                lo.change_y = 0

        for ho in self.scene[LAYER_NAME_HEAVY_OBJECT]:
            if len(arcade.check_for_collision_with_list(ho, self.scene["Enemy"])) > 0:
                ho.take_damage(-10)

            if len(arcade.check_for_collision_with_list(ho, self.scene["Bullet"])) > 0:
                damage = -10 * len(arcade.check_for_collision_with_list(ho, self.scene["Bullet"]))
                ho.take_damage(damage)

            # if lo in attack radius/cone and player is at impact of swing kill lo
            if self.target_in_attack_cone(ho) and self.player_sprite.attack_impact():
                ho.take_damage(-50)
                self.player_sprite.melee_uses -= 1

            x_diff = self.player_sprite.center_x - ho.center_x
            y_diff = self.player_sprite.center_y - ho.center_y
            distance_to_player = math.hypot(x_diff, y_diff)

            if  distance_to_player < GRABBING_DISTANCE and self.grab_pressed == True:
                ho.change_x = 1.5 * self.player_sprite.change_x
                ho.change_y = 1.5 * self.player_sprite.change_y
                 
            else:
                ho.change_x = 0
                ho.change_y = 0

            if ho.change_x == 0 and ho.change_y == 0:
                self.book_shelf_moving_sound_player.volume = 0

            if not ho.change_x == 0 or not ho.change_y == 0:
                self.book_shelf_moving_sound_player.volume = 1.5
            
        self.cross_hair.center_x =  self.player_sprite.center_x - self.camera.viewport_width / 2 + self.window._mouse_x
        self.cross_hair.center_y =  self.player_sprite.center_y - self.camera.viewport_height / 2 + self.window._mouse_y  

         #--- player light related ---
        # We can easily move the light by setting the position,
        # or by center_x, center_y. this code gets the actual mouse location on the map and subtracts the player position leaving the difference between the two
        x_diff = (self.player_sprite.center_x - self.camera.viewport_width / 2 + self.window._mouse_x) - self.player_sprite.center_x
        y_diff = (self.player_sprite.center_y - self.camera.viewport_height / 2 + self.window._mouse_y) - self.player_sprite.center_y
        angle_in_radians = math.atan2(y_diff, x_diff)

        p = (self.player_sprite.position[0] + PLAYER_FLASH_LIGHT_DISTANCE * math.cos(angle_in_radians),
         self.player_sprite.position[1] + PLAYER_FLASH_LIGHT_DISTANCE * math.sin(angle_in_radians))
    
        self.player_flash_light.position = p

        self.player_light.position = self.player_sprite.position
        
        # Position the camera
        self.center_camera_to_player()

    def shake_screen(self, speed, damping):
        """ from python arcade"""
        # --- Shake the camera ---
        # Pick a random direction
        shake_direction = random.random() * 2 * math.pi
        # How 'far' to shake
        shake_amplitude = 5
        # Calculate a vector based on that
        shake_vector = (
            math.cos(shake_direction) * shake_amplitude,
            math.sin(shake_direction) * shake_amplitude
        )
        # Frequency of the shake
        shake_speed = speed 
        # How fast to damp the shake
        shake_damping = damping 
        # Do the shake
        self.camera.shake(shake_vector,
                                speed=shake_speed,
                                damping=shake_damping)