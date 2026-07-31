"""Unit tests for main.py (the Game controller / state machine driver)."""
import pygame
import pytest

import main
from main import Game


@pytest.fixture
def game():
    return Game()


def test_game_initial_state(game):
    assert game.running is True
    assert game.current_state_name == "MENU"
    assert set(game.states) == {"MENU", "PLAY", "GAME_OVER"}
    assert game.current_state is game.states["MENU"]


def test_event_loop_quit_stops_game(game, monkeypatch):
    quit_event = pygame.event.Event(pygame.QUIT)
    monkeypatch.setattr(pygame.event, "get", lambda: [quit_event])
    game.event_loop()
    assert game.running is False


def test_event_loop_forwards_events_to_state(game, monkeypatch):
    received = []

    class Recorder:
        def handle_event(self, event):
            received.append(event)

    game.current_state = Recorder()
    some_event = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
    monkeypatch.setattr(pygame.event, "get", lambda: [some_event])
    game.event_loop()
    assert received == [some_event]


def test_change_state_transitions(game):
    menu = game.current_state
    menu.done = True
    menu.next_state = "PLAY"
    menu.persist = {"score": 9}
    game.change_state()
    assert game.current_state_name == "PLAY"
    assert game.current_state is game.states["PLAY"]
    assert game.persistent_data == {"score": 9}
    # PlayState.startup ran with the persisted data
    assert game.current_state.score == 0


def test_change_state_none_stops_game(game):
    game.current_state.done = True
    game.current_state.next_state = None
    game.change_state()
    assert game.running is False


def test_change_state_noop_when_not_done(game):
    assert game.current_state.done is False
    game.change_state()
    assert game.current_state_name == "MENU"


def test_update_delegates_to_current_state(game):
    called = []
    game.current_state = type("S", (), {"update": lambda self: called.append(True)})()
    game.update()
    assert called == [True]


def test_draw_delegates_to_current_state(game, monkeypatch):
    called = []

    class S:
        def draw(self, screen):
            called.append(screen)

    game.current_state = S()
    monkeypatch.setattr(pygame.display, "update", lambda: None)
    game.draw()
    assert called == [game.screen]
