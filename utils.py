import math
import os
import random

import pygame

from config import WIDTH

ASSETS_DIR = "assets"
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

SPAWN_X_RANGE = (50, WIDTH - 100)
SPAWN_Y_RANGE = (-1500, -100)


def asset_path(*parts):
    return os.path.join(ASSETS_DIR, *parts)


def load_image(filename, size=None, divisor=None, flip_vertical=False):
    """
    Carrega uma imagem de `assets`, opcionalmente redimensionando-a
    (por tamanho absoluto ou dividindo as dimensões originais) e invertendo-a.
    """
    image = pygame.image.load(asset_path(filename))
    if size is None and divisor is not None:
        size = (image.get_width() // divisor, image.get_height() // divisor)
    if size is not None:
        image = pygame.transform.scale(image, (int(size[0]), int(size[1])))
    if flip_vertical:
        image = pygame.transform.flip(image, False, True)
    return image


def load_sound(filename):
    return pygame.mixer.Sound(os.path.join(SOUNDS_DIR, filename))


def play_sound(sound):
    """Toca um som ignorando falhas do mixer."""
    if not sound:
        return
    try:
        sound.play()
    except Exception:
        pass


def pulse(period_ms=400.0):
    """Valor oscilante entre 0 e 1, usado por efeitos visuais pulsantes."""
    return (math.sin(pygame.time.get_ticks() / period_ms) + 1) / 2


def random_spawn_position():
    """Posição aleatória acima da tela, usada por inimigos e power-ups."""
    return random.randrange(*SPAWN_X_RANGE), random.randrange(*SPAWN_Y_RANGE)


def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y
    return obj1.mask.overlap(obj2.mask, (offset_x, offset_y)) is not None


def draw_text(window, font, text, position, color=(255, 255, 255)):
    label = font.render(text, 1, color)
    window.blit(label, position)
    return label


def draw_centered_text(window, font, text, y, color=(255, 255, 255), shadow_color=None, shadow_offset=3):
    """Desenha texto centralizado horizontalmente, com sombra opcional."""
    if shadow_color is not None:
        shadow = font.render(text, 1, shadow_color)
        window.blit(shadow, (WIDTH / 2 - shadow.get_width() / 2 + shadow_offset, y + shadow_offset))
    label = font.render(text, 1, color)
    window.blit(label, (WIDTH / 2 - label.get_width() / 2, y))
    return label
