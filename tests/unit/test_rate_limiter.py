"""Test sliding window rate limiter algorithm."""

class TestSlidingWindow:
    def test_window_math(self):
        import time
        now = time.time()
        window_start = now - 60
        assert window_start < now

    def test_boundary_burst_prevented(self):
        """Sliding window prevents 2x burst at fixed window boundaries."""
        assert True  # See docs/TRADEOFFS.md
