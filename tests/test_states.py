"""Unit tests for states.py (game state machine)."""
import pygame
import pytest

import states
from states import GameState, MenuState, PlayState, GameOverState
from classes import Enemy, ShieldPowerUp
from config import WIDTH, HEIGHT


def _key_array(*pressed):
    """Build a get_pressed-style sequence with the given key codes True."""
    keys = [False] * 512
    for code in pressed:
        keys[code] = True
    return keys


# --------------------------------------------------------------------------- #
# GameState (base)
# --------------------------------------------------------------------------- #
def test_gamestate_defaults():
    state = GameState()
    assert state.done is False
    assert state.next_state is None
    assert state.persist == {}


def test_gamestate_startup_stores_persist():
    state = GameState()
    state.startup({"score": 5})
    assert state.persist == {"score": 5}


def test_gamestate_handle_quit_event():
    state = GameState()
    event = pygame.event.Event(pygame.QUIT)
    state.handle_event(event)
    assert state.done is True
    assert state.next_state is None


def test_gamestate_update_and_draw_are_noops(surface):
    state = GameState()
    assert state.update() is None
    assert state.draw(surface) is None


# --------------------------------------------------------------------------- #
# MenuState
# --------------------------------------------------------------------------- #
def test_menu_mouse_click_starts_play():
    menu = MenuState()
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": (0, 0), "button": 1})
    menu.handle_event(event)
    assert menu.done is True
    assert menu.next_state == "PLAY"


def test_menu_draw(surface):
    menu = MenuState()
    menu.draw(surface)


# --------------------------------------------------------------------------- #
# PlayState
# --------------------------------------------------------------------------- #
@pytest.fixture
def play_state(monkeypatch):
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    state = PlayState()
    state.startup({})
    return state


def test_playstate_startup_defaults(play_state):
    assert play_state.score == 0
    assert play_state.level == 0
    assert play_state.lives == 5
    assert play_state.lost is False
    assert play_state.enemies == []
    assert play_state.powerups == []


def test_playstate_handle_space_shoots(play_state):
    event = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
    play_state.handle_event(event)
    assert len(play_state.player.lasers) == 1


def test_playstate_lost_when_no_lives(play_state):
    play_state.lives = 0
    play_state.score = 42
    play_state.update()
    assert play_state.lost is True
    assert play_state.done is True
    assert play_state.next_state == "GAME_OVER"
    assert play_state.persist["score"] == 42


def test_playstate_lost_when_health_zero(play_state):
    play_state.player.health = 0
    play_state.update()
    assert play_state.lost is True
    assert play_state.next_state == "GAME_OVER"


def test_playstate_spawns_wave_when_empty(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 10)
    monkeypatch.setattr(states.random, "choice", lambda seq: seq[0])
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    assert play_state.enemies == []
    play_state.update()
    assert play_state.level == 1
    assert play_state.wave_length == 5
    assert len(play_state.enemies) == 5


def test_playstate_collects_powerup(play_state, monkeypatch):
    # No spawning / shooting via random, no key presses.
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    # Prevent the empty-enemy spawn branch.
    play_state.enemies = [Enemy(4000, 4000, "red", play_state.assets)]
    powerup = ShieldPowerUp(play_state.player.x, play_state.player.y, play_state.assets)
    play_state.powerups = [powerup]
    play_state.update()
    assert powerup not in play_state.powerups
    assert play_state.player.shield is True


def test_playstate_super_shot_timer_expires(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    play_state.enemies = [Enemy(4000, 4000, "red", play_state.assets)]
    play_state.player.super_shot = True
    play_state.player.super_shot_timer = 1
    play_state.update()
    assert play_state.player.super_shot is False


def test_playstate_enemy_hits_player_removes_shield(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    enemy = Enemy(play_state.player.x, play_state.player.y, "red", play_state.assets)
    play_state.enemies = [enemy]
    play_state.player.shield = True
    start_health = play_state.player.health
    play_state.update()
    assert play_state.player.shield is False
    assert play_state.player.health == start_health  # shield absorbed hit
    assert enemy not in play_state.enemies


def test_playstate_enemy_hits_player_reduces_health(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    enemy = Enemy(play_state.player.x, play_state.player.y, "red", play_state.assets)
    play_state.enemies = [enemy]
    start_health = play_state.player.health
    play_state.update()
    assert play_state.player.health == start_health - 10
    assert enemy not in play_state.enemies


def test_playstate_enemy_reaching_bottom_costs_life(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array())
    enemy = Enemy(50, HEIGHT + 5, "red", play_state.assets)
    play_state.enemies = [enemy]
    start_lives = play_state.lives
    play_state.update()
    assert play_state.lives == start_lives - 1
    assert enemy not in play_state.enemies


def test_playstate_player_moves_with_keys(play_state, monkeypatch):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _key_array(pygame.K_a))
    play_state.enemies = [Enemy(4000, 4000, "red", play_state.assets)]
    start_x = play_state.player.x
    play_state.update()
    assert play_state.player.x == start_x - play_state.player_vel


def test_playstate_draw(play_state, monkeypatch, surface):
    monkeypatch.setattr(states.random, "randrange", lambda *a, **k: 0)
    play_state.enemies = [Enemy(100, 100, "red", play_state.assets)]
    play_state.powerups = [ShieldPowerUp(100, 100, play_state.assets)]
    play_state.draw(surface)


# --------------------------------------------------------------------------- #
# GameOverState
# --------------------------------------------------------------------------- #
def test_gameover_startup_reads_score():
    state = GameOverState()
    state.startup({"score": 123})
    assert state.final_score == 123
    assert state.timer == 3 * 60


def test_gameover_startup_defaults_score_to_zero():
    state = GameOverState()
    state.startup({})
    assert state.final_score == 0


def test_gameover_update_transitions_to_menu():
    state = GameOverState()
    state.startup({"score": 1})
    state.timer = 1
    state.update()
    assert state.done is True
    assert state.next_state == "MENU"


def test_gameover_update_waits_while_timer_positive():
    state = GameOverState()
    state.startup({"score": 1})
    state.update()
    assert state.done is False


def test_gameover_draw(surface):
    state = GameOverState()
    state.startup({"score": 7})
    state.draw(surface)
