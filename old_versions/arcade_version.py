import arcade
import os
import random
import math

# --- Constants ---
SCREEN_WIDTH = 750
SCREEN_HEIGHT = 750
SCREEN_TITLE = "Space Invaders - Arcade Version"

# --- Asset Paths ---
ASSET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# Ships
PLAYER_SHIP = os.path.join(ASSET_PATH, "pixel_ship_yellow.png")
RED_ENEMY_SHIP = os.path.join(ASSET_PATH, "pixel_ship_red_small.png")
GREEN_ENEMY_SHIP = os.path.join(ASSET_PATH, "pixel_ship_green_small.png")
BLUE_ENEMY_SHIP = os.path.join(ASSET_PATH, "pixel_ship_blue_small.png")

# Lasers
YELLOW_LASER = os.path.join(ASSET_PATH, "pixel_laser_yellow.png")
RED_LASER = os.path.join(ASSET_PATH, "pixel_laser_red.png")
GREEN_LASER = os.path.join(ASSET_PATH, "pixel_laser_green.png")
BLUE_LASER = os.path.join(ASSET_PATH, "pixel_laser_blue.png")

# Power-ups
SHIELD_POWERUP = os.path.join(ASSET_PATH, "shield_gold.png")
SUPERSHOT_POWERUP = os.path.join(ASSET_PATH, "bolt_gold.png")
HEALTH_POWERUP = os.path.join(ASSET_PATH, "flash_gold.png")


# Background
BACKGROUND_IMAGE = os.path.join(ASSET_PATH, "background-black.png")

# Sounds
LASER_SOUND = os.path.join(ASSET_PATH, "sounds", "laser.wav")
EXPLOSION_SOUND = os.path.join(ASSET_PATH, "sounds", "explosion.wav")
POWERUP_SOUND = os.path.join(ASSET_PATH, "sounds", "powerup.mp3")
BACKGROUND_MUSIC = os.path.join(ASSET_PATH, "sounds", "background.ogg")

# --- Game Classes ---

class Player(arcade.Sprite):
    """ Player class """
    def __init__(self, image, scale):
        super().__init__(image, scale)
        self.health = 100
        self.max_health = 100
        self.shield = False
        self.super_shot = False
        self.super_shot_timer = 0

    def update(self, delta_time):
        """ Move the player """
        # Move player.
        self.center_x += self.change_x
        self.center_y += self.change_y

        # Check for out-of-bounds
        if self.left < 0:
            self.left = 0
        elif self.right > SCREEN_WIDTH - 1:
            self.right = SCREEN_WIDTH - 1

        if self.bottom < 0:
            self.bottom = 0
        elif self.top > SCREEN_HEIGHT - 1:
            self.top = SCREEN_HEIGHT - 1

class Enemy(arcade.Sprite):
    """ Enemy class """
    def __init__(self, image, scale, laser_image):
        super().__init__(image, scale)
        self.laser_image = laser_image

class EnemyStalker(Enemy):
    """ Stalker enemy that follows the player """
    def __init__(self, image, scale, laser_image):
        super().__init__(image, scale, laser_image)
        self.stalker_vel = 2

    def update(self, player_sprite):
        # Move towards player
        if self.center_y > player_sprite.center_y:
            self.center_y -= 1
        if self.center_x < player_sprite.center_x:
            self.center_x += self.stalker_vel
        elif self.center_x > player_sprite.center_x:
            self.center_x -= self.stalker_vel

class EnemyCircular(Enemy):
    """ Circular enemy that moves in a circle """
    def __init__(self, image, scale, laser_image):
        super().__init__(image, scale, laser_image)
        self.angle = 0
        self.radius = 50
        self.center_x_start = self.center_x
        self.center_y_start = self.center_y

    def update(self):
        self.angle += 0.05
        self.center_x = self.center_x_start + self.radius * math.cos(self.angle)
        self.center_y = self.center_y_start + self.radius * math.sin(self.angle)
        self.center_y_start -= 1

class PowerUp(arcade.Sprite):
    """ Power-up class """
    def __init__(self, image, scale, type):
        super().__init__(image, scale)
        self.type = type

class GameView(arcade.View):
    """
    Main application class.
    """

    def __init__(self):
        super().__init__()
        arcade.set_background_color(arcade.color.BLACK)

        # --- Sprite lists ---
        self.player_list = None
        self.enemy_list = None
        self.player_laser_list = None
        self.enemy_laser_list = None
        self.powerup_list = None

        # --- Player data ---
        self.player_sprite = None
        self.player_score = 0
        self.player_lives = 5

        # --- Game data ---
        self.level = 1
        self.wave_count = 5
        self.game_over = False

        # --- UI Text ---
        self.score_text = None
        self.lives_text = None
        self.level_text = None
        self.game_over_text = None

        # --- Sounds ---
        self.laser_sound = arcade.load_sound(LASER_SOUND)
        self.explosion_sound = arcade.load_sound(EXPLOSION_SOUND)
        self.powerup_sound = arcade.load_sound(POWERUP_SOUND)
        self.background_music = arcade.load_sound(BACKGROUND_MUSIC)
        self.background_music_player = None

    def setup(self):
        """ Set up the game here. Call this function to restart the game. """
        self.game_over = False
        # --- Sprite lists ---
        self.player_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.player_laser_list = arcade.SpriteList()
        self.enemy_laser_list = arcade.SpriteList()
        self.powerup_list = arcade.SpriteList()

        # --- Player ---
        self.player_sprite = Player(PLAYER_SHIP, 0.5)
        self.player_sprite.center_x = SCREEN_WIDTH / 2
        self.player_sprite.center_y = 50
        self.player_list.append(self.player_sprite)

        # --- UI Text ---
        self.score_text = arcade.Text(f"Score: {self.player_score}", 10, 10, arcade.color.WHITE, 14)
        self.lives_text = arcade.Text(f"Lives: {self.player_lives}", 10, 30, arcade.color.WHITE, 14)
        self.level_text = arcade.Text(f"Level: {self.level}", SCREEN_WIDTH - 80, 10, arcade.color.WHITE, 14)
        self.game_over_text = arcade.Text("Game Over", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, arcade.color.WHITE, 50, anchor_x="center")

        # --- Music ---
        if not self.background_music_player or not self.background_music_player.playing:
            self.background_music_player = arcade.play_sound(self.background_music)


        # --- Enemies ---
        self.create_enemies()

    def create_enemies(self):
        for _ in range(self.wave_count):
            enemy_type = random.choice(["normal", "stalker", "circular"])
            color = random.choice(["red", "green", "blue"])

            if color == "red":
                enemy_image = RED_ENEMY_SHIP
                laser_image = RED_LASER
            elif color == "green":
                enemy_image = GREEN_ENEMY_SHIP
                laser_image = GREEN_LASER
            else:
                enemy_image = BLUE_ENEMY_SHIP
                laser_image = BLUE_LASER

            if enemy_type == "stalker":
                enemy = EnemyStalker(enemy_image, 0.5, laser_image)
            elif enemy_type == "circular":
                enemy = EnemyCircular(enemy_image, 0.5, laser_image)
            else:
                enemy = Enemy(enemy_image, 0.5, laser_image)

            enemy.center_x = random.randrange(SCREEN_WIDTH)
            enemy.center_y = random.randrange(SCREEN_HEIGHT, SCREEN_HEIGHT * 2)
            self.enemy_list.append(enemy)

    def on_draw(self):
        """ Render the screen. """
        self.clear()

        # Draw all the sprite lists.
        self.enemy_list.draw()
        self.player_laser_list.draw()
        self.enemy_laser_list.draw()
        self.player_list.draw()
        self.powerup_list.draw()

        # Draw the score and other UI elements
        self.score_text.draw()
        self.lives_text.draw()
        self.level_text.draw()

        # Draw player health bar
        health_bar_width = self.player_sprite.width * (self.player_sprite.health / self.player_sprite.max_health)
        
        # Red background
        arcade.draw_lrbt_rectangle_filled(
            left=self.player_sprite.left,
            right=self.player_sprite.right,
            bottom=self.player_sprite.bottom - 12.5,
            top=self.player_sprite.bottom - 7.5,
            color=arcade.color.RED
        )
        
        # Green health
        if health_bar_width > 0:
            arcade.draw_lrbt_rectangle_filled(
                left=self.player_sprite.left,
                right=self.player_sprite.left + health_bar_width,
                bottom=self.player_sprite.bottom - 12.5,
                top=self.player_sprite.bottom - 7.5,
                color=arcade.color.GREEN
            )
        
        if self.game_over:
            self.game_over_text.draw()


    def on_update(self, delta_time):
        """ Movement and game logic """
        if self.game_over:
            return

        self.player_list.update(delta_time)
        self.enemy_list.update()
        self.player_laser_list.update()
        self.enemy_laser_list.update()
        self.powerup_list.update()

        # --- Music ---
        if self.background_music_player and not self.background_music_player.playing:
            self.background_music_player = arcade.play_sound(self.background_music)

        # --- Enemy Movement and Shooting ---
        for enemy in self.enemy_list:
            if isinstance(enemy, EnemyStalker):
                enemy.update(self.player_sprite)
            elif isinstance(enemy, EnemyCircular):
                enemy.update()
            else:
                enemy.center_y -= 1

            if random.randrange(100) == 0:
                laser = arcade.Sprite(enemy.laser_image, 0.4)
                laser.center_x = enemy.center_x
                laser.top = enemy.bottom
                laser.change_y = -5
                self.enemy_laser_list.append(laser)

            if enemy.top < 0:
                enemy.remove_from_sprite_lists()
                self.player_lives -= 1
                self.lives_text.text = f"Lives: {self.player_lives}"

        # --- Power-up Spawning ---
        if random.randrange(1000) == 0:
            powerup_type = random.choice(["shield", "supershot", "health"])
            if powerup_type == "shield":
                powerup = PowerUp(SHIELD_POWERUP, 0.5, "shield")
            elif powerup_type == "supershot":
                powerup = PowerUp(SUPERSHOT_POWERUP, 0.5, "supershot")
            else:
                powerup = PowerUp(HEALTH_POWERUP, 0.5, "health")
            powerup.center_x = random.randrange(SCREEN_WIDTH)
            powerup.center_y = random.randrange(SCREEN_HEIGHT, SCREEN_HEIGHT * 2)
            self.powerup_list.append(powerup)

        # --- Power-up Movement and Collection ---
        for powerup in self.powerup_list:
            powerup.center_y -= 1
            if arcade.check_for_collision(self.player_sprite, powerup):
                powerup.remove_from_sprite_lists()
                arcade.play_sound(self.powerup_sound)
                if powerup.type == "shield":
                    self.player_sprite.shield = True
                elif powerup.type == "supershot":
                    self.player_sprite.super_shot = True
                    self.player_sprite.super_shot_timer = 5 # 5 seconds
                elif powerup.type == "health":
                    self.player_sprite.health = min(self.player_sprite.max_health, self.player_sprite.health + 20)

        # --- Collision Detection ---
        # Player lasers with enemies
        for laser in self.player_laser_list:
            hit_list = arcade.check_for_collision_with_list(laser, self.enemy_list)
            if hit_list:
                laser.remove_from_sprite_lists()
                for enemy in hit_list:
                    enemy.remove_from_sprite_lists()
                    self.player_score += 10
                    self.score_text.text = f"Score: {self.player_score}"
                    arcade.play_sound(self.explosion_sound)

        # Enemy lasers with player
        for laser in self.enemy_laser_list:
            if arcade.check_for_collision(self.player_sprite, laser):
                laser.remove_from_sprite_lists()
                if not self.player_sprite.shield:
                    self.player_sprite.health -= 10
                else:
                    self.player_sprite.shield = False

        # --- Check for game over ---
        if self.player_sprite.health <= 0:
            self.player_lives -= 1
            self.lives_text.text = f"Lives: {self.player_lives}"
            if self.player_lives <= 0:
                self.game_over = True
            else:
                self.player_sprite.health = self.player_sprite.max_health

        # --- Check if all enemies are gone ---
        if not self.enemy_list:
            self.level += 1
            self.level_text.text = f"Level: {self.level}"
            self.wave_count += 5
            self.create_enemies()


    def on_key_press(self, key, modifiers):
        """Called whenever a key. """
        if self.game_over:
            self.setup()

        # Movement
        if key == arcade.key.A:
            self.player_sprite.change_x = -5
        elif key == arcade.key.D:
            self.player_sprite.change_x = 5
        elif key == arcade.key.W:
            self.player_sprite.change_y = 5
        elif key == arcade.key.S:
            self.player_sprite.change_y = -5

        # Shooting
        if key == arcade.key.SPACE:
            if self.player_sprite.super_shot:
                laser = arcade.Sprite(YELLOW_LASER, 0.3)
                laser.center_x = self.player_sprite.center_x - 10
                laser.bottom = self.player_sprite.top
                laser.change_y = 10
                self.player_laser_list.append(laser)

                laser = arcade.Sprite(YELLOW_LASER, 0.3)
                laser.center_x = self.player_sprite.center_x + 10
                laser.bottom = self.player_sprite.top
                laser.change_y = 10
                self.player_laser_list.append(laser)
            else:
                laser = arcade.Sprite(YELLOW_LASER, 0.3)
                laser.center_x = self.player_sprite.center_x
                laser.bottom = self.player_sprite.top
                laser.change_y = 10
                self.player_laser_list.append(laser)
            arcade.play_sound(self.laser_sound)

    def on_key_release(self, key, modifiers):
        """Called when the user releases a key. """
        if key == arcade.key.A or key == arcade.key.D:
            self.player_sprite.change_x = 0
        elif key.key == arcade.key.W or key == arcade.key.S:
            self.player_sprite.change_y = 0


def main():
    """ Main method """
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    start_view = GameView()
    window.show_view(start_view)
    start_view.setup()
    arcade.run()


if __name__ == "__main__":
    main()