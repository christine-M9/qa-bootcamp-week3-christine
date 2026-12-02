# Cases for is_notified, in plain English:
# 1. christine has settings with notifications True. Expect True.
# 2. james has no settings at all. Expect False, no crash.
# 3. juma has settings but no notifications field. Expect False, no crash.
# 4. My own case: the API sends settings as null (None in Python). Expect False, no crash.

import pytest

from profile_validator import is_notified


@pytest.mark.parametrize("user, expected", [
    ({'id': 1, 'username': 'christine', 'settings': {'notifications': True}}, True),
    ({'id': 2, 'username': 'james'}, False),
    ({'id': 3, 'username': 'juma', 'settings': {}}, False),
    ({'id': 5, 'username': 'cj', 'settings': None}, False),
], ids=[
    "notifications_on",
    "no_settings",
    "empty_settings",
    "settings_null",
])
def test_is_notified(user, expected):
    assert is_notified(user) == expected
