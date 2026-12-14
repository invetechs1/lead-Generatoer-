import pytest


@pytest.fixture(scope="module", autouse=True)
def _reset_rate_limits():
    """Each test module logs in once; the in-memory login limiter (10 / 5 min / IP) would otherwise trip across modules."""
    from app import auth
    from app.common import limiter
    auth._attempts.clear()
    limiter.reset()
    yield
