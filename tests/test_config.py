"""Unit tests for config.py."""
import config


def test_dimensions_are_positive_ints():
    assert isinstance(config.WIDTH, int)
    assert isinstance(config.HEIGHT, int)
    assert config.WIDTH > 0
    assert config.HEIGHT > 0


def test_default_dimensions():
    assert config.WIDTH == 750
    assert config.HEIGHT == 750
