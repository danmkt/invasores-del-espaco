"""Shared pytest fixtures and headless pygame setup.

The game relies on pygame, which normally needs a real display and audio
device. We force the SDL "dummy" drivers so the whole suite runs headlessly
in CI without a screen or sound card.
"""
import os

# Must be set before pygame is imported anywhere.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from config import WIDTH, HEIGHT


@pytest.fixture(scope="session", autouse=True)
def _pygame_session():
    """Initialise pygame once for the whole test session."""
    pygame.init()
    # A display surface is required by convert()/convert_alpha() and drawing.
    pygame.display.set_mode((WIDTH, HEIGHT))
    yield
    pygame.quit()


@pytest.fixture(scope="session")
def assets():
    """Load the real game assets once (loading is relatively expensive)."""
    import classes

    return classes.Assets()


@pytest.fixture
def surface():
    """A throwaway surface tests can draw onto."""
    return pygame.Surface((WIDTH, HEIGHT))
