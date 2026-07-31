import math

import pygame

from config import WIDTH, HEIGHT
from utils import asset_path, collide, load_image, load_sound, play_sound, pulse

class Assets:
    SHIP_FILES = {
        "red": "pixel_ship_red_small.png",
        "green": "pixel_ship_green_small.png",
        "blue": "pixel_ship_blue_small.png",
    }

    def __init__(self):
        # Power-up images
        self.shield_powerup = load_image(self.SHIP_FILES["green"])
        self.supershot_powerup = load_image(self.SHIP_FILES["blue"])
        self.health_powerup = load_image(self.SHIP_FILES["red"])

        # Ships
        self.red_space_ship = load_image(self.SHIP_FILES["red"], divisor=2)
        self.green_space_ship = load_image(self.SHIP_FILES["green"], divisor=2)
        self.blue_space_ship = load_image(self.SHIP_FILES["blue"], divisor=2)
        self.yellow_space_ship = load_image("pixel_ship_yellow.png", size=(150, 113))

        # Lasers
        self.red_laser = load_image("pixel_laser_red.png", divisor=6, flip_vertical=True)
        self.green_laser = load_image("pixel_laser_green.png", divisor=6, flip_vertical=True)
        self.blue_laser = load_image("pixel_laser_blue.png", divisor=4, flip_vertical=True)

        yellow_laser = load_image("pixel_laser_yellow.png", divisor=3)
        self.yellow_laser = pygame.transform.scale(
            yellow_laser,
            (int(yellow_laser.get_width() * 0.85 * 0.9), int(yellow_laser.get_height() * 0.85 * 0.9)))

        # Background
        self.bg = load_image("background-black.png", size=(WIDTH, HEIGHT))

        # Sound effects
        self.laser_sound = load_sound("laser.wav")
        self.explosion_sound = load_sound("explosion.wav")
        pygame.mixer.music.load(asset_path("sounds", "background.ogg"))

class Laser:
    COLOR_MAP = {
        "red": (255, 40, 40),
        "green": (0, 255, 100),
        "blue": (0, 180, 255),
        "yellow": (255, 255, 0)
    }

    def __init__(self, x, y, img, color_name=None):
        self.x = x
        self.y = y
        self.img = img
        self.color_name = color_name
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        if self.color_name and self.color_name in self.COLOR_MAP:
            color_overlay = self.COLOR_MAP[self.color_name]
            laser_img = self.img.copy()
            color_mask = pygame.Surface(laser_img.get_size(), pygame.SRCALPHA)
            color_mask.fill(color_overlay + (0,))
            laser_img.blit(color_mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            window.blit(laser_img, (self.x, self.y))
        else:
            window.blit(self.img, (self.x, self.y))

    def move(self, vel):
        self.y += vel

    def off_screen(self, height):
        return not(self.y < height and self.y >= 0)

    def collision(self, obj):
        return collide(obj, self)

class Ship:
    COOLDOWN = 30

    def __init__(self, x, y, health=100):
        self.x = x
        self.y = y
        self.health = health
        self.ship_img = None
        self.laser_img = None
        self.laser_sound = None
        self.lasers = []
        self.cool_down_counter = 0
        self.super_shot = False

    def draw(self, window):
        window.blit(self.ship_img, (self.x, self.y))
        for laser in self.lasers:
            laser.draw(window)

    def advance_lasers(self, vel, on_hit):
        """
        Move os lasers, descartando os que saem da tela, e delega colisões a
        `on_hit(laser)`; o laser é removido quando o callback retorna True.
        """
        self.cooldown()
        for laser in self.lasers[:]:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            elif on_hit(laser) and laser in self.lasers:
                self.lasers.remove(laser)

    def move_lasers(self, vel, obj):
        def on_hit(laser):
            if not laser.collision(obj):
                return False
            obj.health -= 10
            return True

        self.advance_lasers(vel, on_hit)

    def get_width(self):
        return self.ship_img.get_width()

    def get_height(self):
        return self.ship_img.get_height()

    def cooldown(self):
        if self.cool_down_counter >= self.COOLDOWN:
            self.cool_down_counter = 0
        elif self.cool_down_counter > 0:
            self.cool_down_counter += 1

    def shoot(self):
        if self.cool_down_counter == 0:
            laser_color = getattr(self, 'color', 'yellow') # Default to yellow for player
            if self.super_shot:
                laser1 = Laser(self.x - 10, self.y, self.laser_img, laser_color)
                laser2 = Laser(self.x + 10, self.y, self.laser_img, laser_color)
                self.lasers.extend([laser1, laser2])
            else:
                laser = Laser(self.x, self.y, self.laser_img, laser_color)
                self.lasers.append(laser)
            self.cool_down_counter = 1
            play_sound(self.laser_sound)

class Player(Ship):
    def __init__(self, x, y, assets, health=100):
        super().__init__(x, y, health)
        self.ship_img = assets.yellow_space_ship
        self.laser_img = assets.yellow_laser
        self.laser_sound = assets.laser_sound
        self.explosion_sound = assets.explosion_sound
        self.mask = pygame.mask.from_surface(self.ship_img)
        self.max_health = health
        self.shield = False
        self.super_shot = False
        self.super_shot_timer = 0

    def move_lasers(self, vel, objs):
        score_increase = 0

        def on_hit(laser):
            nonlocal score_increase
            hit = False
            for obj in objs[:]:
                if laser.collision(obj):
                    if obj in objs:
                        objs.remove(obj)
                    play_sound(self.explosion_sound)
                    score_increase += 10
                    hit = True
            return hit

        self.advance_lasers(vel, on_hit)
        return score_increase

    def healthbar(self, window):
        pygame.draw.rect(window, (255,0,0), (self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width(), 10))
        pygame.draw.rect(window, (0,255,0), (self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width() * (self.health/self.max_health), 10))

    def draw(self, window):
        super().draw(window)
        self.healthbar(window)
        if self.shield:
            pulse_value = pulse()
            color = (0, int(200 + 55 * pulse_value), int(255 * pulse_value))
            pygame.draw.circle(window, color, (self.x + self.get_width()//2, self.y + self.get_height()//2), self.get_width()//2 + 5, 4)

class Enemy(Ship):
    def __init__(self, x, y, color, assets, health=100):
        super().__init__(x, y, health)
        self.color = color
        color_map = {
            "red": (assets.red_space_ship, assets.red_laser),
            "green": (assets.green_space_ship, assets.green_laser),
            "blue": (assets.blue_space_ship, assets.blue_laser)
        }
        self.ship_img, self.laser_img = color_map[color]
        self.laser_sound = assets.laser_sound
        self.mask = pygame.mask.from_surface(self.ship_img)

    def move(self, vel):
        self.y += vel

class EnemyStalker(Enemy):
    def __init__(self, x, y, color, assets, health=100):
        super().__init__(x, y, color, assets, health)
        self.stalker_vel = 2

    def move(self, vel, player):
        if self.y < player.y:
            self.y += vel
        if self.x < player.x:
            self.x += self.stalker_vel
        elif self.x > player.x:
            self.x -= self.stalker_vel

class EnemyCircular(Enemy):
    def __init__(self, x, y, color, assets, health=100):
        super().__init__(x, y, color, assets, health)
        self.angle = 0
        self.radius = 50
        self.center_x = self.x
        self.center_y = self.y

    def move(self, vel):
        self.angle += 0.05
        self.x = self.center_x + self.radius * math.cos(self.angle)
        self.y = self.center_y + self.radius * math.sin(self.angle)
        self.center_y += vel

class PowerUp:
    def __init__(self, x, y, img, has_pulse_effect=False):
        self.x = x
        self.y = y
        self.img = img
        self.has_pulse_effect = has_pulse_effect
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        if self.has_pulse_effect:
            alpha = int(128 + 127 * pulse())
            img_copy = self.img.convert_alpha()
            img_copy.fill((255,255,255,alpha), special_flags=pygame.BLEND_RGBA_MULT)
            window.blit(img_copy, (self.x, self.y))
        else:
            window.blit(self.img, (self.x, self.y))

    def move(self, vel):
        self.y += vel

    def collision(self, obj):
        return collide(obj, self)

class ShieldPowerUp(PowerUp):
    def __init__(self, x, y, assets):
        super().__init__(x, y, assets.shield_powerup, has_pulse_effect=True)

    def activate(self, player):
        player.shield = True

class SuperShotPowerUp(PowerUp):
    def __init__(self, x, y, assets):
        super().__init__(x, y, assets.supershot_powerup, has_pulse_effect=True)

    def activate(self, player):
        player.super_shot = True
        player.super_shot_timer = 5 * 60

class HealthPowerUp(PowerUp):
    def __init__(self, x, y, assets):
        super().__init__(x, y, assets.health_powerup)

    def activate(self, player):
        player.health = min(player.max_health, player.health + 20)