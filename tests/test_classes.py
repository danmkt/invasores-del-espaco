"""Unit tests for classes.py (core game entities and logic)."""
import math

import pygame
import pytest

import classes
from classes import (
    collide,
    Laser,
    Ship,
    Player,
    Enemy,
    EnemyStalker,
    EnemyCircular,
    PowerUp,
    ShieldPowerUp,
    SuperShotPowerUp,
    HealthPowerUp,
)
from config import HEIGHT


# --------------------------------------------------------------------------- #
# collide
# --------------------------------------------------------------------------- #
def _make_laser(assets, x=0, y=0):
    return Laser(x, y, assets.yellow_laser, "yellow")


def test_collide_true_when_overlapping(assets):
    a = _make_laser(assets, 0, 0)
    b = _make_laser(assets, 0, 0)
    assert collide(a, b) is True


def test_collide_false_when_far_apart(assets):
    a = _make_laser(assets, 0, 0)
    b = _make_laser(assets, 5000, 5000)
    assert collide(a, b) is False


# --------------------------------------------------------------------------- #
# Assets
# --------------------------------------------------------------------------- #
def test_assets_load_all_surfaces(assets):
    for attr in (
        "shield_powerup",
        "supershot_powerup",
        "health_powerup",
        "red_space_ship",
        "green_space_ship",
        "blue_space_ship",
        "yellow_space_ship",
        "red_laser",
        "green_laser",
        "blue_laser",
        "yellow_laser",
        "bg",
    ):
        assert isinstance(getattr(assets, attr), pygame.Surface)
    assert isinstance(assets.laser_sound, pygame.mixer.Sound)
    assert isinstance(assets.explosion_sound, pygame.mixer.Sound)


# --------------------------------------------------------------------------- #
# Laser
# --------------------------------------------------------------------------- #
def test_laser_move_changes_y(assets):
    laser = _make_laser(assets, 10, 10)
    laser.move(5)
    assert laser.y == 15
    laser.move(-3)
    assert laser.y == 12


def test_laser_off_screen(assets):
    laser = _make_laser(assets, 0, 10)
    assert laser.off_screen(HEIGHT) is False
    laser.y = HEIGHT
    assert laser.off_screen(HEIGHT) is True
    laser.y = -1
    assert laser.off_screen(HEIGHT) is True
    laser.y = 0
    assert laser.off_screen(HEIGHT) is False


def test_laser_collision(assets):
    laser = _make_laser(assets, 0, 0)
    other = _make_laser(assets, 0, 0)
    assert laser.collision(other) is True
    other.x = 5000
    other.y = 5000
    assert laser.collision(other) is False


def test_laser_draw_with_known_color(assets, surface):
    laser = _make_laser(assets, 100, 100)
    # Should apply the colour overlay branch without error.
    laser.draw(surface)


def test_laser_draw_without_color(assets, surface):
    laser = Laser(100, 100, assets.yellow_laser, color_name=None)
    laser.draw(surface)


def test_laser_draw_unknown_color_uses_plain_branch(assets, surface):
    laser = Laser(100, 100, assets.yellow_laser, color_name="purple")
    laser.draw(surface)


# --------------------------------------------------------------------------- #
# Ship
# --------------------------------------------------------------------------- #
def test_ship_cooldown_progression():
    ship = Ship(0, 0)
    # counter at 0 stays at 0
    ship.cooldown()
    assert ship.cool_down_counter == 0
    # once positive it increments each tick
    ship.cool_down_counter = 1
    ship.cooldown()
    assert ship.cool_down_counter == 2
    # at/above COOLDOWN it resets to 0
    ship.cool_down_counter = Ship.COOLDOWN
    ship.cooldown()
    assert ship.cool_down_counter == 0


def test_ship_get_dimensions(assets):
    player = Player(0, 0, assets)
    assert player.get_width() == player.ship_img.get_width()
    assert player.get_height() == player.ship_img.get_height()


def test_ship_shoot_single_when_ready(assets):
    player = Player(50, 50, assets)
    assert player.cool_down_counter == 0
    player.shoot()
    assert len(player.lasers) == 1
    assert player.cool_down_counter == 1


def test_ship_shoot_blocked_during_cooldown(assets):
    player = Player(50, 50, assets)
    player.cool_down_counter = 5
    player.shoot()
    assert player.lasers == []


def test_ship_shoot_super_shot_creates_two(assets):
    player = Player(50, 50, assets)
    player.super_shot = True
    player.shoot()
    assert len(player.lasers) == 2
    xs = sorted(laser.x for laser in player.lasers)
    assert xs == [40, 60]


def test_enemy_shoot_uses_its_color(assets):
    enemy = Enemy(10, 10, "red", assets)
    enemy.shoot()
    assert len(enemy.lasers) == 1
    assert enemy.lasers[0].color_name == "red"


def test_ship_move_lasers_removes_off_screen(assets):
    enemy = Enemy(10, 10, "red", assets)
    target = Player(2000, 2000, assets)
    laser = Laser(10, HEIGHT - 1, assets.red_laser, "red")
    enemy.lasers.append(laser)
    # moving down past the bottom removes it
    enemy.move_lasers(10, target)
    assert laser not in enemy.lasers


def test_ship_move_lasers_hits_target_and_deals_damage(assets):
    enemy = Enemy(100, 100, "red", assets)
    target = Player(100, 100, assets)
    start_health = target.health
    laser = Laser(100, 100, assets.red_laser, "red")
    enemy.lasers.append(laser)
    enemy.move_lasers(0, target)
    assert target.health == start_health - 10
    assert laser not in enemy.lasers


# --------------------------------------------------------------------------- #
# Player
# --------------------------------------------------------------------------- #
def test_player_move_lasers_scores_and_removes_enemy(assets):
    player = Player(100, 100, assets)
    enemy = Enemy(100, 100, "red", assets)
    enemies = [enemy]
    laser = Laser(100, 100, assets.yellow_laser, "yellow")
    player.lasers.append(laser)
    score = player.move_lasers(0, enemies)
    assert score == 10
    assert enemy not in enemies
    assert laser not in player.lasers


def test_player_move_lasers_off_screen_returns_zero(assets):
    player = Player(100, 100, assets)
    enemy = Enemy(4000, 4000, "red", assets)
    enemies = [enemy]
    laser = Laser(0, 0, assets.yellow_laser, "yellow")
    player.lasers.append(laser)
    score = player.move_lasers(-5, enemies)  # moves to y=-5 => off screen
    assert score == 0
    assert laser not in player.lasers
    assert enemy in enemies


def test_player_healthbar_and_draw(assets, surface):
    player = Player(100, 100, assets)
    player.healthbar(surface)
    player.draw(surface)


def test_player_draw_with_shield(assets, surface):
    player = Player(100, 100, assets)
    player.shield = True
    player.draw(surface)


# --------------------------------------------------------------------------- #
# Enemy variants
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("color", ["red", "green", "blue"])
def test_enemy_color_mapping(assets, color):
    enemy = Enemy(0, 0, color, assets)
    assert enemy.color == color
    assert isinstance(enemy.ship_img, pygame.Surface)
    assert isinstance(enemy.laser_img, pygame.Surface)


def test_enemy_move_straight_down(assets):
    enemy = Enemy(0, 0, "red", assets)
    enemy.move(3)
    assert enemy.y == 3


def test_enemy_stalker_tracks_player(assets):
    stalker = EnemyStalker(100, 0, "green", assets)
    player = Player(0, 500, assets)  # player below and to the left
    stalker.move(2, player)
    assert stalker.y == 2  # moved down toward player
    assert stalker.x == 100 - stalker.stalker_vel  # moved left toward player


def test_enemy_stalker_moves_right_toward_player(assets):
    stalker = EnemyStalker(0, 0, "green", assets)
    player = Player(500, 500, assets)
    stalker.move(2, player)
    assert stalker.x == stalker.stalker_vel


def test_enemy_stalker_no_vertical_move_when_below_player(assets):
    stalker = EnemyStalker(100, 600, "green", assets)
    player = Player(100, 100, assets)  # player above stalker
    stalker.move(2, player)
    assert stalker.y == 600  # does not move up


def test_enemy_circular_moves_on_circle(assets):
    circ = EnemyCircular(100, 100, "blue", assets)
    start_center_y = circ.center_y
    circ.move(1)
    expected_x = circ.center_x + circ.radius * math.cos(circ.angle)
    # y is computed from the center BEFORE center_y is advanced by vel
    expected_y = start_center_y + circ.radius * math.sin(circ.angle)
    assert circ.angle == pytest.approx(0.05)
    assert circ.x == pytest.approx(expected_x)
    assert circ.y == pytest.approx(expected_y)
    assert circ.center_y == start_center_y + 1


# --------------------------------------------------------------------------- #
# PowerUps
# --------------------------------------------------------------------------- #
def test_powerup_move_and_collision(assets):
    powerup = PowerUp(100, 100, assets.shield_powerup)
    powerup.move(4)
    assert powerup.y == 104
    player = Player(100, 100, assets)
    assert powerup.collision(player) is True
    player.x = 5000
    player.y = 5000
    player.mask = pygame.mask.from_surface(player.ship_img)
    assert powerup.collision(player) is False


def test_powerup_draw_plain(assets, surface):
    powerup = PowerUp(100, 100, assets.health_powerup, has_pulse_effect=False)
    powerup.draw(surface)


def test_powerup_draw_with_pulse(assets, surface):
    powerup = PowerUp(100, 100, assets.shield_powerup, has_pulse_effect=True)
    powerup.draw(surface)


def test_shield_powerup_activate(assets):
    player = Player(0, 0, assets)
    powerup = ShieldPowerUp(0, 0, assets)
    assert powerup.has_pulse_effect is True
    powerup.activate(player)
    assert player.shield is True


def test_supershot_powerup_activate(assets):
    player = Player(0, 0, assets)
    powerup = SuperShotPowerUp(0, 0, assets)
    powerup.activate(player)
    assert player.super_shot is True
    assert player.super_shot_timer == 5 * 60


def test_health_powerup_activate_caps_at_max(assets):
    player = Player(0, 0, assets, health=100)
    player.health = 50
    powerup = HealthPowerUp(0, 0, assets)
    powerup.activate(player)
    assert player.health == 70
    # does not exceed max_health
    player.health = 95
    powerup.activate(player)
    assert player.health == player.max_health
