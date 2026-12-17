"""Tests for jiggler core."""

from unittest.mock import MagicMock, patch

import pytest

from jiggler.jiggler import JiggleConfig, Jiggler


class TestJiggleConfig:
    def test_defaults(self) -> None:
        cfg = JiggleConfig()
        assert cfg.interval == 60.0
        assert cfg.distance == 1
        assert cfg.pattern == "circle"
        assert cfg.verbose is False


class TestJigglerInit:
    def test_unknown_pattern_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown pattern 'zigzag'"):
            Jiggler(JiggleConfig(pattern="zigzag"))


class TestNextDelta:
    def test_linear_pattern(self) -> None:
        j = Jiggler(JiggleConfig(pattern="linear", distance=5))
        dx, dy = j._next_delta()
        assert dx == 5
        assert dy == 0

    def test_random_pattern_within_range(self) -> None:
        j = Jiggler(JiggleConfig(pattern="random", distance=3))
        for _ in range(20):
            dx, dy = j._next_delta()
            assert -3 <= dx <= 3
            assert -3 <= dy <= 3

    def test_circle_pattern(self) -> None:
        j = Jiggler(JiggleConfig(pattern="circle", distance=2))
        dx, dy = j._next_delta()
        # magnitude should be <= distance (integer rounding)
        assert abs(dx) <= 2
        assert abs(dy) <= 2


class TestJiggle:
    @patch("jiggler.jiggler.MouseController")
    def test_jiggle_returns_to_origin(self, mock_controller: MagicMock) -> None:
        mock_mouse = MagicMock()
        mock_mouse.position = (100, 200)
        mock_controller.return_value = mock_mouse

        j = Jiggler(JiggleConfig(pattern="linear", distance=1))
        j._jiggle()

        # Should move away and return
        assert mock_mouse.position == (100, 200)


class TestLifecycle:
    @patch("jiggler.jiggler.MouseController")
    def test_start_stop(self, mock_controller: MagicMock) -> None:
        mock_mouse = MagicMock()
        mock_mouse.position = (0, 0)
        mock_controller.return_value = mock_mouse

        j = Jiggler(JiggleConfig(interval=0.01))
        j.start()
        assert j._thread is not None
        assert j._thread.is_alive()

        j.stop()
        assert not j._thread.is_alive()

    @patch("jiggler.jiggler.MouseController")
    def test_double_start_raises(self, mock_controller: MagicMock) -> None:
        mock_mouse = MagicMock()
        mock_mouse.position = (0, 0)
        mock_controller.return_value = mock_mouse

        j = Jiggler(JiggleConfig(interval=0.01))
        j.start()
        with pytest.raises(RuntimeError, match="already running"):
            j.start()
        j.stop()
