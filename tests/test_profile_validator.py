import pytest
from profile_validator import is_notified


@pytest.mark.parametrize(
    "user, expected",
    [
        ({"name": "Mercy", "settings": {"notifications": True}}, True),
        ({"name": "John"}, False),
        ({"name": "Amina", "settings": {}}, False),
        ({"name": "David", "settings": None}, False),
    ],
    ids=[
        "notifications_enabled",
        "missing_settings",
        "missing_notifications_key",
        "none_settings",
    ],
)
def test_is_notified(user, expected):
    assert is_notified(user) is expected