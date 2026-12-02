def is_notified(user: dict) -> bool:
    settings = user.get("settings")
    if not isinstance(settings, dict):
        return False
    return bool(settings.get("notifications", False))


user_with_notifications = {
    "name": "Mercy",
    "settings": {"notifications": True},
}

user_without_settings = {
    "name": "John",
}

user_without_notifications = {
    "name": "Amina",
    "settings": {},
}

if __name__ == "__main__":
    for user in [user_with_notifications, user_without_settings, user_without_notifications]:
        print(f"{user['name']}: {is_notified(user)}")
