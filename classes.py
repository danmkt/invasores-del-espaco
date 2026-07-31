import pygame
import logging
import os
import math

from config import WIDTH, HEIGHT

logger = logging.getLogger(__name__)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

class AssetLoadError(RuntimeError):
    """Erro ao carregar um arquivo de asset (imagem, som ou música)."""

def load_image(*path_parts):
    """
    Carrega uma imagem de `assets/`, propagando um erro com contexto do arquivo.
    """
    path = os.path.join(ASSETS_DIR, *path_parts)
    try:
        return pygame.image.load(path)
    except (pygame.error, FileNotFoundError) as exc:
        raise AssetLoadError(f"Não foi possível carregar a imagem '{path}': {exc}") from exc

def load_sound(*path_parts):
    """
    Carrega um som de `assets/`.

    Retorna None quando o mixer de áudio não está disponível (o jogo roda mudo),
    mas propaga AssetLoadError se o arquivo estiver ausente ou corrompido.
    """
    path = os.path.join(ASSETS_DIR, *path_parts)
    if pygame.mixer.get_init() is None:
        logger.warning("Mixer de áudio indisponível; som '%s' não será carregado.", path)
        return None
    if not os.path.isfile(path):
        raise AssetLoadError(f"Arquivo de som ausente: '{path}'")
    try:
        return pygame.mixer.Sound(path)
    except pygame.error as exc:
        raise AssetLoadError(f"Não foi possível carregar o som '{path}': {exc}") from exc

def load_music(*path_parts):
    """
    Carrega a música de fundo. Retorna True se a música ficou pronta para tocar.
    """
    path = os.path.join(ASSETS_DIR, *path_parts)
    if pygame.mixer.get_init() is None:
        logger.warning("Mixer de áudio indisponível; música '%s' não será tocada.", path)
        return False
    if not os.path.isfile(path):
        raise AssetLoadError(f"Arquivo de música ausente: '{path}'")
    try:
        pygame.mixer.music.load(path)
    except pygame.error as exc:
        raise AssetLoadError(f"Não foi possível carregar a música '{path}': {exc}") from exc
    return True

_warned_sounds = set()

def play_sound(sound):
    """
    Toca um som sem interromper o jogo se o dispositivo de áudio falhar.
    A falha é registrada uma vez por som para não poluir o log a cada frame.
    """
    if sound is None:
        return
    try:
        sound.play()
    except pygame.error as exc:
        if id(sound) not in _warned_sounds:
            _warned_sounds.add(id(sound))
            logger.warning("Falha ao tocar som: %s", exc)

# This function is needed by classes, so it's defined here.
def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y
    return obj1.mask.overlap(obj2.mask, (offset_x, offset_y)) is not None

class Assets:
    def __init__(self):
        # Power-up images
        self.shield_powerup = load_image("pixel_ship_green_small.png")
        self.supershot_powerup = load_image("pixel_ship_blue_small.png")
        self.health_powerup = load_image("pixel_ship_red_small.png")

        # Ships
        red_space_ship_original = load_image("pixel_ship_red_small.png")
        green_space_ship_original = load_image("pixel_ship_green_small.png")
        blue_space_ship_original = load_image("pixel_ship_blue_small.png")

        self.red_space_ship = pygame.transform.scale(red_space_ship_original, (red_space_ship_original.get_width() // 2, red_space_ship_original.get_height() // 2))
        self.green_space_ship = pygame.transform.scale(green_space_ship_original, (green_space_ship_original.get_width() // 2, green_space_ship_original.get_height() // 2))
        self.blue_space_ship = pygame.transform.scale(blue_space_ship_original, (blue_space_ship_original.get_width() // 2, blue_space_ship_original.get_height() // 2))

        yellow_space_ship_original = load_image("pixel_ship_yellow.png")
        self.yellow_space_ship = pygame.transform.scale(yellow_space_ship_original, (150, 113))

        # Lasers
        red_laser_original = load_image("pixel_laser_red.png")
        self.red_laser = pygame.transform.flip(
            pygame.transform.scale(red_laser_original, (red_laser_original.get_width() // 6, red_laser_original.get_height() // 6)),
            False, True)
        
        green_laser_original = load_image("pixel_laser_green.png")
        self.green_laser = pygame.transform.flip(
            pygame.transform.scale(green_laser_original, (green_laser_original.get_width() // 6, green_laser_original.get_height() // 6)),
            False, True)

        blue_laser_original = load_image("pixel_laser_blue.png")
        self.blue_laser = pygame.transform.flip(
            pygame.transform.scale(blue_laser_original, (blue_laser_original.get_width() // 4, blue_laser_original.get_height() // 4)),
            False, True)

        yellow_laser_original = load_image("pixel_laser_yellow.png")
        yellow_laser_width = int((yellow_laser_original.get_width() // 3) * 0.85 * 0.9)
        yellow_laser_height = int((yellow_laser_original.get_height() // 3) * 0.85 * 0.9)
        self.yellow_laser = pygame.transform.scale(yellow_laser_original, (yellow_laser_width, yellow_laser_height))

        # Background
        self.bg = pygame.transform.scale(load_image("background-black.png"), (WIDTH, HEIGHT))

        # Sound effects
        self.laser_sound = load_sound("sounds", "laser.wav")
        self.explosion_sound = load_sound("sounds", "explosion.wav")
        self.music_loaded = load_music("sounds", "background.ogg")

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

    def move_lasers(self, vel, obj):
        self.cooldown()
        for laser in self.lasers[:]:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            elif laser.collision(obj):
                obj.health -= 10
                if laser in self.lasers:
                    self.lasers.remove(laser)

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
        self.cooldown()
        for laser in self.lasers[:]:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            else:
                for obj in objs[:]:
                    if laser.collision(obj):
                        if obj in objs:
                            objs.remove(obj)
                        play_sound(self.explosion_sound)
                        score_increase += 10
                        if laser in self.lasers:
                            self.lasers.remove(laser)
        return score_increase

    def healthbar(self, window):
        pygame.draw.rect(window, (255,0,0), (self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width(), 10))
        pygame.draw.rect(window, (0,255,0), (self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width() * (self.health/self.max_health), 10))

    def draw(self, window):
        super().draw(window)
        self.healthbar(window)
        if self.shield:
            t = pygame.time.get_ticks() / 400.0
            pulse = (math.sin(t) + 1) / 2
            color = (0, int(200 + 55 * pulse), int(255 * pulse))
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
        if color not in color_map:
            raise ValueError(f"Cor de inimigo inválida: {color!r}. Use uma de {sorted(color_map)}.")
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
            t = pygame.time.get_ticks() / 400.0
            pulse = (math.sin(t) + 1) / 2
            alpha = int(128 + 127 * pulse)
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