# Profile validator, ported from Week 2 profile-validator.ts.
# API responses often leave out optional fields. This reads them safely
# and returns False instead of crashing when something is missing.

from typing import NotRequired, TypedDict


# The profile shape. NotRequired is Python's version of the ? in TypeScript.
class Settings(TypedDict):
    notifications: NotRequired[bool]


class UserProfile(TypedDict):
    id: int
    username: str
    settings: NotRequired[Settings]


# One user with notifications set
user_with_notifications: UserProfile = {
    'id': 1,
    'username': 'christine',
    'settings': {'notifications': True},
}

# One user with no settings at all
user_without_settings: UserProfile = {
    'id': 2,
    'username': 'james',
}

# One user with settings but no notifications field
user_with_empty_settings: UserProfile = {
    'id': 3,
    'username': 'juma',
    'settings': {},
}

# One user who turned notifications off on purpose
user_with_notifications_off: UserProfile = {
    'id': 4,
    'username': 'khekame',
    'settings': {'notifications': False},
}


# .get returns None instead of crashing when a key is missing.
# We check for None ourselves, because Python has no ?. or ??.
def is_notified(user: UserProfile) -> bool:
    settings = user.get('settings')
    if settings is None:
        return False

    notifications = settings.get('notifications')
    if notifications is None:
        return False

    return notifications


users = [
    user_with_notifications,
    user_without_settings,
    user_with_empty_settings,
    user_with_notifications_off,
]

for user in users:
    print(f"User {user['id']} ({user['username']}): notified = {is_notified(user)}")
